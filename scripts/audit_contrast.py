"""Audit text contrast (WCAG AA) and design-token consistency on the local site."""
import json
import sys

from playwright.sync_api import sync_playwright

PAGES = ["", "company", "haken", "faq", "news", "vi/"]

JS = r"""
() => {
  const parse = (c) => {
    const m = c.match(/rgba?\(([^)]+)\)/);
    if (!m) return null;
    const p = m[1].split(/[,\s/]+/).filter(Boolean).map(Number);
    return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 };
  };
  const lum = ({ r, g, b }) => {
    const f = (v) => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); };
    return .2126 * f(r) + .7152 * f(g) + .0722 * f(b);
  };
  const blend = (fg, bg) => ({
    r: fg.r * fg.a + bg.r * (1 - fg.a),
    g: fg.g * fg.a + bg.g * (1 - fg.a),
    b: fg.b * fg.a + bg.b * (1 - fg.a),
    a: 1,
  });
  const bgOf = (el) => {
    let stack = [];
    for (let n = el; n && n.nodeType === 1; n = n.parentElement) {
      const cs = getComputedStyle(n);
      const img = cs.backgroundImage;
      if (img && img !== 'none' && !img.startsWith('linear-gradient(rgba(0, 0, 0, 0)')) {
        const c = parse(img.match(/rgba?\([^)]+\)/g)?.slice(-1)[0] || 'rgba(0,0,0,0)');
        if (c && c.a > .85) return c;
      }
      const c = parse(cs.backgroundColor);
      if (c && c.a > 0) stack.push(c);
      if (c && c.a >= .999) break;
    }
    let base = { r: 255, g: 255, b: 255, a: 1 };
    for (let i = stack.length - 1; i >= 0; i--) base = blend(stack[i], base);
    return base;
  };
  const ratio = (a, b) => {
    const l1 = lum(a), l2 = lum(b);
    return (Math.max(l1, l2) + .05) / (Math.min(l1, l2) + .05);
  };
  const out = [];
  const seen = new Set();
  document.querySelectorAll('body *').forEach(el => {
    if (!el.childNodes.length) return;
    const hasText = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 1);
    if (!hasText) return;
    const cs = getComputedStyle(el);
    if (cs.visibility === 'hidden' || cs.display === 'none' || +cs.opacity === 0) return;
    const r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) return;
    const fg = parse(cs.color);
    if (!fg) return;
    const bg = bgOf(el);
    const eff = fg.a < 1 ? blend(fg, bg) : fg;
    const cr = ratio(eff, bg);
    const px = parseFloat(cs.fontSize);
    const bold = +cs.fontWeight >= 700;
    const large = px >= 24 || (px >= 18.66 && bold);
    const need = large ? 3 : 4.5;
    if (cr < need) {
      const key = el.tagName + '|' + (el.className || '') + '|' + cs.color;
      if (seen.has(key)) return;
      seen.add(key);
      out.push({
        sel: el.tagName.toLowerCase() + (el.className ? '.' + String(el.className).trim().split(/\s+/).join('.') : ''),
        text: el.textContent.trim().slice(0, 42),
        color: cs.color, bg: `rgb(${Math.round(bg.r)},${Math.round(bg.g)},${Math.round(bg.b)})`,
        ratio: +cr.toFixed(2), need, px: +px.toFixed(1),
      });
    }
  });
  return out;
}
"""


def main() -> None:
    total = 0
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for width in (1440, 390):
            ctx = b.new_context(viewport={"width": width, "height": 1000})
            pg = ctx.new_page()
            for slug in PAGES:
                pg.goto(f"http://127.0.0.1:8800/{slug}", wait_until="load")
                pg.wait_for_timeout(700)
                bad = pg.evaluate(JS)
                if bad:
                    print(f"\n=== /{slug} @{width} — {len(bad)} failing ===")
                    for x in bad:
                        print(f"  {x['ratio']:>5} (need {x['need']}) {x['px']}px  {x['sel'][:52]}")
                        print(f"        fg {x['color']} on {x['bg']}  «{x['text']}»")
                    total += len(bad)
            ctx.close()
        b.close()
    print(f"\nTOTAL failing text nodes: {total}")
    return 0 if total == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
