#!/usr/bin/env python3
"""Regenerate machine-readable assets for iccjpn.com.

Outputs (all static, no dependencies beyond stdlib):
  - feed.xml          Atom feed of the news page (for bots / RSS readers)
  - llms-full.txt     full plain-text content of every public page (for LLM agents)
  - data/site.json    page index + key facts as JSON (for agents/APIs)

Run after any content edit:
    python3 scripts/build-agent-assets.py
"""
import json
import re
import html
import pathlib
import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://iccjpn.com"
SITE_NAME = "株式会社ICC JAPAN（ICC JAPAN）"

PAGES = [
    ("index.html", "/", "トップページ／外国人材の採用・派遣",
     "Merged recruitment + staffing entry point, track record, pricing, company profile, contact"),
    ("company.html", "/company", "サービス詳細",
     "Engineer placement, technical intern training, Specified Skilled Worker, offshore IT team, why ICC JAPAN"),
    ("haken.html", "/haken", "人材派遣事業（労働者派遣）", "Licensed worker dispatching, license 派27-305782"),
    ("faq.html", "/faq", "よくある質問", "Cost, Japanese level, visa, hiring process FAQ"),
    ("news.html", "/news", "最新ニュース", "Immigration and foreign-employment policy updates"),
]

FACTS = json.loads((ROOT / "data" / "facts.json").read_text(encoding="utf-8"))

TAG_RE = re.compile(r"<[^>]+>")
SCRIPT_RE = re.compile(r"<(script|style)[^>]*>.*?</\1>", re.S | re.I)


def page_text(path: pathlib.Path) -> str:
    s = path.read_text(encoding="utf-8")
    s = SCRIPT_RE.sub(" ", s)
    # Navigation-only chrome is not page content, and its repeated CTA label
    # otherwise ends up in every page dump.
    s = re.sub(r'<div class="mobile-cta-bar">.*?</div>', " ", s, flags=re.S)
    s = re.sub(r'<a[^>]*class="back-to-top"[^>]*>.*?</a>', " ", s, flags=re.S)
    body = re.search(r"<body[^>]*>(.*)</body>", s, re.S)
    s = body.group(1) if body else s
    s = re.sub(r"<(br|/p|/div|/li|/h[1-6]|/tr|/section|/article)[^>]*>", "\n", s, flags=re.I)
    s = TAG_RE.sub(" ", s)
    s = html.unescape(s)
    lines = [" ".join(l.split()) for l in s.splitlines()]
    out, blank = [], False
    for l in lines:
        if not l:
            if not blank and out:
                out.append("")
            blank = True
            continue
        blank = False
        out.append(l)
    return "\n".join(out).strip()


def news_items() -> list[dict]:
    s = (ROOT / "news.html").read_text(encoding="utf-8")
    items = []
    for block in re.findall(r'<article class="news-card">(.*?)</article>', s, re.S):
        d = re.search(r'<time class="news-date">(.*?)</time>', block, re.S)
        t = re.search(r'<h3 class="news-title">(.*?)</h3>', block, re.S)
        if not (d and t):
            continue
        raw_date = html.unescape(TAG_RE.sub("", d.group(1))).strip()
        title = html.unescape(TAG_RE.sub("", t.group(1))).strip()
        body = re.search(r'<div class="news-content">(.*?)</div>', block, re.S)
        summary = ""
        if body:
            summary = html.unescape(TAG_RE.sub(" ", body.group(1)))
            summary = " ".join(summary.split())[:300]
        m = re.match(r"(\d{4})年(\d{1,2})月(?:(\d{1,2}))?", raw_date)
        if m:
            y, mo = int(m.group(1)), int(m.group(2))
            day = int(m.group(3)) if m.group(3) else 1
            dt = datetime.date(y, mo, day)
        else:
            dt = datetime.date.today()
        items.append({"date": dt.isoformat(), "date_label": raw_date, "title": title, "summary": summary})
    return items


def build_feed(items: list[dict]) -> str:
    # Feed <updated> is derived from content, not the build clock, so repeated
    # builds produce byte-identical output (no spurious commits / cache misses).
    if items:
        latest = max(it["date"] for it in items) + "T00:00:00+09:00"
    else:
        latest = datetime.datetime.now(datetime.timezone.utc).isoformat(
            timespec="seconds"
        ).replace("+00:00", "Z")
    entries = []
    for it in items:
        stamp = it["date"] + "T00:00:00+09:00"
        entries.append(
            f"""  <entry>
    <title>{html.escape(it['title'])}</title>
    <link href="{BASE}/news"/>
    <id>{BASE}/news#{it['date']}</id>
    <updated>{stamp}</updated>
    <summary type="text">{html.escape(it['summary'])}</summary>
  </entry>"""
        )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="ja">
  <title>{html.escape(SITE_NAME)} — 最新ニュース</title>
  <subtitle>外国人雇用に関する最新情報</subtitle>
  <link href="{BASE}/feed.xml" rel="self" type="application/atom+xml"/>
  <link href="{BASE}/news"/>
  <id>{BASE}/feed.xml</id>
  <updated>{latest}</updated>
  <author><name>{html.escape(SITE_NAME)}</name><uri>{BASE}/</uri></author>
{chr(10).join(entries)}
</feed>
"""


def content_date(items: list[dict]) -> str:
    """Date derived from content, so regeneration never creates a phantom diff."""
    return max(it["date"] for it in items) if items else datetime.date.today().isoformat()


def build_llms_full(items: list[dict]) -> str:
    parts = [
        "# ICC JAPAN — full site text",
        "",
        f"Source: {BASE} · Content date: {content_date(items)}",
        "Plain-text dump of every public page, for AI agents and crawlers.",
        "Summary and key facts: " + BASE + "/llms.txt · JSON: " + BASE + "/data/company.json",
        "",
    ]
    for fname, path, title, desc in PAGES:
        f = ROOT / fname
        if not f.exists():
            continue
        parts += [
            "=" * 72,
            f"# {title}",
            f"URL: {BASE}{path}",
            f"Purpose: {desc}",
            "=" * 72,
            "",
            page_text(f),
            "",
        ]
    return "\n".join(parts)


def build_site_json(items: list[dict]) -> dict:
    return {
        "site": BASE,
        "name": SITE_NAME,
        "content_date": content_date(items),
        "language": "ja",
        "company": {
            "legal_name_ja": "株式会社ICC JAPAN",
            "legal_name_en": "ICC JAPAN Co., Ltd.",
            "founded": "2019-03-08",
            "capital_jpy": 20000000,
            "representative": "カオ テイ トウ",
            "address": {
                "postal_code": "560-0051",
                "prefecture": "大阪府",
                "city": "豊中市",
                "street": "永楽荘1-9-21",
                "country": "JP",
            },
            "email": "thucao@iccjpn.com",
            "hours": "Mon-Fri 09:00-18:00 JST",
            "languages": ["ja", "vi"],
        },
        "licenses": [
            {"type": "有料職業紹介事業", "number": "27-ユ-302779"},
            {
                "type": "労働者派遣事業",
                "number": "派27-305782",
                "authority": "厚生労働省",
            },
        ],
        "pricing": {
            "placement": "250000 JPY initial + 20000 JPY/month x 12 (tax excl., success-based)",
            "cad_outsourcing": "3000 JPY/hour",
        },
        "pages": [
            {"path": path, "title": title, "description": desc} for _, path, title, desc in PAGES
        ],
        "news": items,
        "track_record": {
            "as_of": FACTS["track_record"]["as_of"],
            "source": f"{BASE}{FACTS['track_record']['source_page']}",
            "items": [
                {
                    "key": it["key"],
                    "value": it["value"],
                    "display": f"{it['value']}{it['suffix_ja']}",
                    "label": it["label_ja"],
                    "label_en": it["label_en"],
                    "scope": it["scope"],
                }
                for it in FACTS["track_record"]["items"]
            ],
        },
        "machine_readable": {
            "llms_txt": f"{BASE}/llms.txt",
            "llms_full_txt": f"{BASE}/llms-full.txt",
            "company_json": f"{BASE}/data/company.json",
            "facts_json": f"{BASE}/data/facts.json",
            "site_json": f"{BASE}/data/site.json",
            "atom_feed": f"{BASE}/feed.xml",
            "sitemap": f"{BASE}/sitemap.xml",
        },
    }


def main() -> None:
    items = news_items()
    (ROOT / "feed.xml").write_text(build_feed(items), encoding="utf-8")
    (ROOT / "llms-full.txt").write_text(build_llms_full(items), encoding="utf-8")
    data_dir = ROOT / "data"
    data_dir.mkdir(exist_ok=True)
    (data_dir / "site.json").write_text(
        json.dumps(build_site_json(items), ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"feed.xml: {len(items)} items")
    print(f"llms-full.txt: {(ROOT / 'llms-full.txt').stat().st_size} bytes")
    print(f"data/site.json: {(data_dir / 'site.json').stat().st_size} bytes")


if __name__ == "__main__":
    main()
