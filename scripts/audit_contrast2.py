"""Contrast audit v2 — samples the REAL rendered background pixel behind each text node.

v1 guessed the background from computed styles, which mis-read gradients and gave
false passes. This version screenshots each page with the text hidden, then reads
the actual pixel under every text element.
"""
import io
import sys

from PIL import Image
from playwright.sync_api import sync_playwright

PAGES = ["", "company.html", "haken.html", "faq.html", "news.html", "vi/index.html"]
BASE = "http://127.0.0.1:8800/"


def lum(rgb):
    def f(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = rgb[:3]
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def ratio(a, b):
    l1, l2 = lum(a), lum(b)
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


COLLECT = r"""
() => {
  const out = [];
  const parse = (c) => {
    const m = c.match(/rgba?\(([^)]+)\)/);
    if (!m) return null;
    const p = m[1].split(/[,\s/]+/).filter(Boolean).map(Number);
    return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 };
  };
  document.querySelectorAll('body *').forEach(el => {
    if (el.closest('svg')) return;
    // Skip anything painted by a fixed overlay: those are cropped out of the
    // backdrop screenshot, so their coordinates no longer match the artwork.
    if (el.closest('.mobile-cta-bar, .header, .back-to-top')) return;
    const hasText = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 1);
    if (!hasText) return;
    const cs = getComputedStyle(el);
    if (cs.visibility === 'hidden' || cs.display === 'none' || +cs.opacity === 0) return;
    const r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2 || r.bottom < 0) return;
    const fg = parse(cs.color);
    if (!fg) return;
    out.push({
      sel: el.tagName.toLowerCase() + (el.className ? '.' + String(el.className).trim().split(/\s+/).join('.') : ''),
      text: el.textContent.trim().replace(/\s+/g, ' ').slice(0, 40),
      fg: [fg.r, fg.g, fg.b], alpha: fg.a,
      px: parseFloat(cs.fontSize), bold: +cs.fontWeight >= 700,
      x: window.scrollX + r.left + Math.min(r.width / 2, 60),
      y: window.scrollY + r.top + r.height / 2,
    });
  });
  return out;
}
"""


def main() -> None:
    total = 0
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for width in (1440, 390):
            ctx = b.new_context(viewport={"width": width, "height": 900}, device_scale_factor=1)
            pg = ctx.new_page()
            for slug in PAGES:
                pg.goto(BASE + slug, wait_until="load")
                pg.wait_for_timeout(600)
                items = pg.evaluate(COLLECT)
                if not items:
                    continue
                # Hide text AND fixed/sticky overlays: the mobile CTA bar and the
                # header are painted over content in a full-page screenshot, so
                # sampling them reported text-on-itself (spurious 1.00:1) and
                # covered the navy CTA over white cards.
                pg.add_style_tag(content="""
                    *{color:transparent!important;text-shadow:none!important}
                    .mobile-cta-bar,.header,.back-to-top{visibility:hidden!important}
                """)
                pg.wait_for_timeout(200)
                shot = Image.open(io.BytesIO(pg.screenshot(full_page=True))).convert("RGB")
                pg.reload(wait_until="load")
                pg.wait_for_timeout(400)

                bad = []
                for it in items:
                    x, y = int(it["x"]), int(it["y"])
                    if not (0 <= x < shot.width and 0 <= y < shot.height):
                        continue
                    bg = shot.getpixel((x, y))
                    if bg == (0, 0, 0):
                        continue  # unscrolled region of a full-page shot
                    fg = it["fg"]
                    if it["alpha"] < 1:
                        a = it["alpha"]
                        fg = tuple(fg[i] * a + bg[i] * (1 - a) for i in range(3))
                    cr = ratio(fg, bg)
                    need = 3.0 if (it["px"] >= 24 or (it["px"] >= 18.66 and it["bold"])) else 4.5
                    if cr < need:
                        bad.append((cr, need, it, bg))
                if bad:
                    print(f"\n=== /{slug} @{width} — {len(bad)} failing ===")
                    for cr, need, it, bg in sorted(bad, key=lambda t: t[0]):
                        print(f"  {cr:.2f} < {need}  {it['px']:.0f}px  {it['sel'][:56]}")
                        print(f"      fg rgb{tuple(round(v) for v in it['fg'])} on bg rgb{bg}  «{it['text']}»")
                    total += len(bad)
            ctx.close()
        b.close()
    print(f"\nTOTAL failing text nodes: {total}")
    return 0 if total == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
