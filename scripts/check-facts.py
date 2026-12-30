#!/usr/bin/env python3
"""Keep every copy of the company numbers in agreement with data/facts.json.

The figures 250名 / 300名以上 / 15名以上 / 25校以上 are written by hand into
index.html, into the og:/twitter: descriptions of index.html and company.html,
into vi/index.html, and into llms.txt. This script fails the build when any of
them drifts from the canonical value in data/facts.json.

    python3 scripts/check-facts.py          # exit 1 on drift
    python3 scripts/check-facts.py --json   # machine-readable report
"""
import html
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FACTS = json.loads((ROOT / "data" / "facts.json").read_text(encoding="utf-8"))

TR = FACTS["track_record"]
ITEMS = {it["key"]: it for it in TR["items"]}
# What each stat-card in index.html #track-record is expected to say, in order.
TRACK_ORDER = ["placements", "registered", "dispatched", "partner_schools"]


def display(it: dict) -> str:
    return f"{it['value']}{it['suffix_ja']}"


def stat_cards(src: str) -> list[str]:
    """Every <div class="stat-number-lg">…</div> body, tags stripped."""
    out = []
    for raw in re.findall(r'<div class="stat-number-lg">(.*?)</div>', src, re.S):
        out.append(html.unescape(re.sub(r"<[^>]+>", "", raw)).strip())
    return out


def track_descs(src: str) -> list[str]:
    return [
        html.unescape(re.sub(r"<[^>]+>", "", raw)).strip()
        for raw in re.findall(r'<div class="stat-desc">(.*?)</div>', src, re.S)
    ]


def meta(src: str, name: str) -> list[str]:
    return re.findall(
        rf'<meta (?:name|property)="{re.escape(name)}" content="([^"]*)"', src
    )


def main() -> int:
    errors: list[str] = []

    # 1. homepage track-record cards, value and label
    index = (ROOT / "index.html").read_text(encoding="utf-8")
    values = stat_cards(index)
    labels = track_descs(index)
    want_v = [display(ITEMS[k]) for k in TRACK_ORDER]
    want_l = [ITEMS[k]["label_ja"] for k in TRACK_ORDER]
    if values != want_v:
        errors.append(f"index.html track-record values {values} != facts.json {want_v}")
    if labels != want_l:
        errors.append(f"index.html track-record labels {labels} != facts.json {want_l}")

    # 2. og:/twitter: descriptions must quote the same placement figure
    placements = display(ITEMS["placements"])
    for page in ("index.html", "company.html"):
        src = (ROOT / page).read_text(encoding="utf-8")
        for tag in ("description", "og:description", "twitter:description"):
            for body in meta(src, tag):
                if "実績" not in body:
                    continue
                if placements not in body:
                    errors.append(
                        f"{page} {tag} mentions 実績 without {placements}: {body[:60]}…"
                    )
                stale = re.findall(r"\d+名以上の紹介実績", body)
                for s in stale:
                    if s != f"{placements}の紹介実績":
                        errors.append(f"{page} {tag} still says {s}")

    # 3. Vietnamese homepage counter
    vi = (ROOT / "vi" / "index.html").read_text(encoding="utf-8")
    vi_stats = re.findall(r"<strong>(.*?)</strong>", vi)
    if f"{ITEMS['placements']['value']}+" not in vi_stats:
        errors.append(
            f"vi/index.html hero counter {vi_stats} missing "
            f"{ITEMS['placements']['value']}+"
        )

    # 4. llms.txt, the file assistants quote
    llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
    for key in TRACK_ORDER:
        if display(ITEMS[key]) not in llms:
            errors.append(f"llms.txt does not state {ITEMS[key]['label_ja']} {display(ITEMS[key])}")
    for bad in re.findall(r"\d+名以上の紹介実績", llms):
        if bad != f"{placements}の紹介実績":
            errors.append(f"llms.txt still says {bad}")

    # 5. generated data/site.json must have been rebuilt from these facts
    site_json = ROOT / "data" / "site.json"
    if site_json.exists():
        data = json.loads(site_json.read_text(encoding="utf-8"))
        got = [i["display"] for i in data.get("track_record", {}).get("items", [])]
        if got != want_v:
            errors.append(f"data/site.json track_record {got} != {want_v} (run build-agent-assets.py)")

    if "--json" in sys.argv:
        print(json.dumps({"ok": not errors, "errors": errors}, ensure_ascii=False, indent=2))
    else:
        for e in errors:
            print(f"FACT DRIFT: {e}")
        print(
            "FACTS OK ✓" if not errors
            else f"{len(errors)} fact error(s) — fix the copy or data/facts.json"
        )
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
