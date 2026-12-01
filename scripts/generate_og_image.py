#!/usr/bin/env python3
"""Generate OG image (1200x630) for ICC JAPAN website."""
import tempfile, os
from playwright.sync_api import sync_playwright

HTML = """<!DOCTYPE html>
<html><head><meta charset="UTF-8"><style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body {
    width: 1200px; height: 630px;
    background: linear-gradient(135deg, #0d1147 0%, #1a1f5e 40%, #2a3080 100%);
    font-family: 'Helvetica Neue', Arial, sans-serif;
    display: flex; flex-direction: column; justify-content: center; align-items: center;
    color: white; position: relative; overflow: hidden;
}
.decoration {
    position: absolute; top: -100px; right: -100px;
    width: 400px; height: 400px; border-radius: 50%;
    background: rgba(255,255,255,0.03);
}
.decoration2 {
    position: absolute; bottom: -150px; left: -100px;
    width: 500px; height: 500px; border-radius: 50%;
    background: rgba(255,255,255,0.02);
}
.flags { font-size: 48px; margin-bottom: 20px; letter-spacing: 10px; }
.arrow { color: #ffd700; margin: 0 15px; }
.title { font-size: 72px; font-weight: 800; letter-spacing: 8px; margin-bottom: 16px; text-shadow: 0 2px 20px rgba(0,0,0,0.3); }
.tagline { font-size: 32px; font-weight: 500; margin-bottom: 14px; opacity: 0.95; }
.subtitle { font-size: 22px; color: #7eb8ff; letter-spacing: 3px; }
.domain { position: absolute; bottom: 25px; right: 40px; font-size: 18px; opacity: 0.6; letter-spacing: 2px; }
.line { width: 80px; height: 3px; background: #ffd700; margin: 18px 0; border-radius: 2px; }
</style></head><body>
<div class="decoration"></div>
<div class="decoration2"></div>
<div class="flags">🇻🇳 <span class="arrow">→</span> 🇯🇵</div>
<div class="title">ICC JAPAN</div>
<div class="line"></div>
<div class="tagline">ベトナム人材と日本企業をつなぐ架け橋</div>
<div class="subtitle">外国人材紹介 ｜ 特定技能 ｜ 技能実習</div>
<div class="domain">iccjpn.com</div>
</body></html>"""

def main():
    out = os.path.join(os.path.dirname(__file__), '..', 'images', 'og-image.jpg')
    out = os.path.abspath(out)
    
    with tempfile.NamedTemporaryFile(suffix='.html', mode='w', delete=False, encoding='utf-8') as f:
        f.write(HTML)
        tmp = f.name
    
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={'width': 1200, 'height': 630})
            page.goto(f'file://{tmp}')
            page.wait_for_timeout(500)
            page.screenshot(path=out, type='jpeg', quality=90, clip={'x': 0, 'y': 0, 'width': 1200, 'height': 630})
            browser.close()
            print(f'Generated: {out}')
    finally:
        os.unlink(tmp)

if __name__ == '__main__':
    main()
