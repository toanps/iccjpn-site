#!/usr/bin/env python3
"""Normalise navigation and accessibility across the static pages.

Adds on every page:
  * 会社案内 nav entry (the split-out company page)
  * aria-expanded / aria-controls on the mobile menu button
  * a skip link and a <main id="main"> landmark

Idempotent: re-running makes no further changes.
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = {
    "index.html": "",
    "company.html": "/",
    "haken.html": "/",
    "faq.html": "/",
    "news.html": "/",
    "404.html": "/",
}

NAV_LINKS = [
    ("services", "サービス", "#services", None),
    ("haken", "派遣事業", "/haken.html", "/haken.html"),
    ("company", "会社案内", "/company.html", "/company.html"),
    ("pricing", "料金", "#pricing", None),
    ("faq", "FAQ", "/faq.html", "/faq.html"),
    ("news", "ニュース", "/news.html", "/news.html"),
]


def build_nav(prefix, current):
    items = []
    for _key, label, home_href, abs_href in NAV_LINKS:
        if abs_href:
            href = abs_href
        elif home_href.startswith("#"):
            href = (prefix or "") + home_href
        else:
            href = home_href
        cur = ' aria-current="page"' if current and abs_href == current else ""
        items.append(f'<li><a href="{href}"{cur}>{label}</a></li>')
    contact = (prefix or "") + "#contact"
    items.append(f'<li><a href="{contact}" class="btn btn-primary">お問い合わせ</a></li>')
    inner = "\n".join("                        " + i for i in items)
    return (f'<nav class="nav" id="nav" aria-label="メインメニュー">\n'
            f'                    <ul class="nav-list">\n{inner}\n'
            f'                    </ul>\n                </nav>')


SKIP = '<a class="skip-link" href="#main">本文へスキップ</a>'

for name, prefix in PAGES.items():
    p = ROOT / name
    if not p.exists():
        continue
    s = p.read_text(encoding="utf-8")
    orig = s
    current = "/" + name if name not in ("index.html", "404.html") else None

    # nav
    s = re.sub(r'<nav class="nav".*?</nav>', build_nav(prefix, current), s, count=1, flags=re.S)

    # burger a11y
    s = s.replace(
        '<button class="mobile-menu-btn" aria-label="メニュー" id="mobileMenuBtn">',
        '<button class="mobile-menu-btn" aria-label="メニュー" aria-expanded="false" '
        'aria-controls="nav" id="mobileMenuBtn">',
    )

    # skip link
    if "skip-link" not in s:
        s = re.sub(r'(<body[^>]*>\s*\n)', lambda m: m.group(1) + "    " + SKIP + "\n", s, count=1)

    # main landmark
    if "<main" not in s:
        # wrap from the first <section> (or page-hero) through the last </section>
        first = re.search(r'[ \t]*<section\b', s)
        last = None
        for m in re.finditer(r"</section>", s):
            last = m
        if first and last:
            s = (s[: first.start()] + '    <main id="main">\n' + s[first.start(): last.end()]
                 + "\n    </main>" + s[last.end():])

    if s != orig:
        p.write_text(s, encoding="utf-8")
        print(f"{name}: updated  main={'<main' in s} skip={'skip-link' in s} "
              f"aria={'aria-expanded' in s}")
    else:
        print(f"{name}: unchanged")
