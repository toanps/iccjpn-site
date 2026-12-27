#!/usr/bin/env python3
"""Stamp a content hash onto css/app.css links.

Cloudflare Pages serves /css/* with `max-age=31536000, immutable` (see
_headers), so a browser will keep an already-downloaded app.css forever.
HTML is served `must-revalidate`, which means the HTML can change but the
CSS URL cannot -- unless the query string changes.

This script rewrites `css/app.css?v=<anything>` to the current content hash
of css/app.css across every live page, so shipping new CSS always ships a
new URL. Old hashes are never requested again.

Run automatically by `npm run build`. Idempotent: a second run with an
unchanged stylesheet rewrites nothing.
"""

from __future__ import annotations

import hashlib
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CSS = ROOT / "css" / "app.css"

# Live pages only. Deliberately excludes news.bak.*.html snapshots and any
# other archived copies, which must keep the URL they shipped with.
PAGES = [
    "index.html",
    "company.html",
    "haken.html",
    "faq.html",
    "news.html",
    # 404.html is intentionally self-contained with inline <style>; it has no
    # app.css link, so it is not stamped.
    "vi/index.html",
    "vi/cam-on.html",
    "vi/dang-ky.html",
    "vi/danh-gia.html",
]

PATTERN = re.compile(r'(app\.css\?v=)([A-Za-z0-9._-]+)')


def css_version() -> str:
    """Short content hash of the compiled stylesheet."""
    return hashlib.md5(CSS.read_bytes()).hexdigest()[:10]


def stamp(version: str) -> int:
    changed = 0
    for rel in PAGES:
        path = ROOT / rel
        if not path.exists():
            print(f"  skip (missing): {rel}", file=sys.stderr)
            continue
        text = path.read_text(encoding="utf-8")
        new_text, hits = PATTERN.subn(rf"\g<1>{version}", text)
        if hits == 0:
            print(f"  warn: no app.css?v= link in {rel}", file=sys.stderr)
            continue
        if new_text != text:
            path.write_text(new_text, encoding="utf-8")
            changed += 1
            print(f"  stamped {rel} ({hits} link{'s' if hits > 1 else ''})")
    return changed


def main() -> int:
    if not CSS.exists():
        print(f"error: {CSS} not found -- run `npm run css` first", file=sys.stderr)
        return 1
    version = css_version()
    print(f"css/app.css -> v={version}")
    changed = stamp(version)
    print(f"pages updated: {changed}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
