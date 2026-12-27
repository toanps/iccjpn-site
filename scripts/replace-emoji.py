#!/usr/bin/env python3
"""Replace emoji glyphs in page markup with inline SVG icons.

Emoji render differently on every OS, are read aloud by screen readers and
were the one visual element that looked unprofessional next to daisyUI
components. Each emoji is mapped to a small stroke icon that inherits
currentColor, so it themes correctly in the dark bands.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

W = 'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"'


def svg(body, size=28):
    return (f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" '
            f'stroke="currentColor" {W} aria-hidden="true" focusable="false">'
            f'{body}</svg>')


ICONS = {
    # 言葉の壁を解消 — bridge
    "🌉": svg('<path d="M2 17h20"/><path d="M4 17V9"/><path d="M20 17V9"/>'
              '<path d="M4 9c3.5 0 5.5 3 8 3s4.5-3 8-3"/>'),
    # 継続サポート — handshake
    "🤝": svg('<path d="M3 12l3-3 3 3 2-2 3 3"/><path d="M14 13l3-3 4 4-3 3z"/>'
              '<path d="M6 9l3 3"/>'),
    # 料金 — yen coin
    "💰": svg('<circle cx="12" cy="12" r="9"/><path d="M9 8l3 4 3-4"/>'
              '<path d="M12 12v5"/><path d="M9 13h6"/><path d="M9 16h6"/>'),
    # エンジニア — code
    "👨‍💻": svg('<path d="M9 8l-4 4 4 4"/><path d="M15 8l4 4-4 4"/><path d="M13 6l-2 12"/>'),
    # 技能実習生 — factory
    "🏭": svg('<path d="M3 20V10l5 3V10l5 3V10l5 3v7z"/><path d="M3 20h18"/>'
              '<path d="M7 20v-3"/><path d="M12 20v-3"/><path d="M17 20v-3"/>'),
    # 特定技能 — star
    "⭐": svg('<path d="M12 3.5l2.6 5.4 5.9.8-4.3 4.1 1.1 5.8L12 17l-5.3 2.6 '
              '1.1-5.8-4.3-4.1 5.9-.8z"/>'),
    # 求職者 — person
    "🙋": svg('<circle cx="12" cy="8" r="3.2"/><path d="M5 20c0-3.4 3.1-5.6 7-5.6s7 2.2 7 5.6"/>'),
    # メール — envelope
    "📧": svg('<rect x="3" y="5.5" width="18" height="13" rx="2"/>'
              '<path d="M3.5 7l8.5 6 8.5-6"/>'),
    # 所在地 — pin
    "📍": svg('<path d="M12 21s7-5.3 7-11a7 7 0 10-14 0c0 5.7 7 11 7 11z"/>'
              '<circle cx="12" cy="10" r="2.6"/>'),
    # 人数 — users
    "👥": svg('<circle cx="9" cy="8" r="3"/><path d="M3 19c0-3 2.7-4.8 6-4.8s6 1.8 6 4.8"/>'
              '<path d="M16 11a3 3 0 100-6"/><path d="M17.5 19c0-2.2-.7-3.4-2-4.1"/>'),
    # 取引企業 — building
    "🏢": svg('<rect x="5" y="4" width="14" height="16" rx="1.5"/>'
              '<path d="M9 8h2M13 8h2M9 12h2M13 12h2M9 16h6"/>'),
    # 定着率 — chart
    "📈": svg('<path d="M4 19V5"/><path d="M4 19h16"/><path d="M7 15l4-4 3 2 5-6"/>'),
    # グローバル
    "🌏": svg('<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/>'
              '<path d="M12 3c3 3.5 3 14 0 18M12 3c-3 3.5-3 14 0 18"/>'),
    # メッセージ
    "💬": svg('<path d="M4 6h16v10H9l-5 4z"/>'),
    # 方位
    "🧭": svg('<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>'),
    # 飛行機
    "✈️": svg('<path d="M3 13l18-7-7 18-3-7z"/>'),
}

# extra icons used by the track-record template
TRACK_ICONS = {
    "{{ICON_USERS}}": svg('<circle cx="9" cy="8" r="3"/>'
                          '<path d="M3 19c0-3 2.7-4.8 6-4.8s6 1.8 6 4.8"/>'
                          '<path d="M16 11a3 3 0 100-6"/>'
                          '<path d="M17.5 19c0-2.2-.7-3.4-2-4.1"/>', 32),
    "{{ICON_ID}}": svg('<rect x="3" y="6" width="18" height="12" rx="2"/>'
                       '<circle cx="8.5" cy="12" r="2"/>'
                       '<path d="M13 11h4M13 14h4"/>', 32),
    "{{ICON_BRIEFCASE}}": svg('<rect x="3" y="8" width="18" height="11" rx="2"/>'
                              '<path d="M9 8V6h6v2"/><path d="M3 13h18"/>', 32),
    "{{ICON_SCHOOL}}": svg('<path d="M12 4l9 4-9 4-9-4z"/>'
                           '<path d="M6 10v5c0 1.7 2.7 3 6 3s6-1.3 6-3v-5"/>', 32),
}

PAGES = ["index.html", "company.html", "haken.html", "faq.html", "news.html"]

total = 0
for name in PAGES:
    p = ROOT / name
    if not p.exists():
        continue
    s = p.read_text(encoding="utf-8")
    before = s
    for emoji, markup in {**ICONS, **TRACK_ICONS}.items():
        if emoji in s:
            n = s.count(emoji)
            s = s.replace(emoji, markup)
            total += n
    if s != before:
        p.write_text(s, encoding="utf-8")
        print(f"{name}: replaced")

# fail loudly if any emoji survives in markup
leftover = {}
for name in PAGES:
    p = ROOT / name
    if not p.exists():
        continue
    s = p.read_text(encoding="utf-8")
    hits = [e for e in ICONS if e in s]
    if hits:
        leftover[name] = hits
if leftover:
    print("LEFTOVER:", leftover)
    sys.exit(1)
print(f"total emoji replaced: {total}")
