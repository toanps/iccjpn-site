# agent.md — iccjpn-site

## What This Is
Static company website for **株式会社ICC JAPAN** — Vietnamese engineer recruitment to Japan.
Targets Japanese employers (hiring managers, HR). All main-site content is Japanese; no Vietnamese version is linked from the main site.

**Live URL:** https://iccjpn.com
**GitHub repo:** https://github.com/toanps/iccjpn-site.git
**Hosting:** Cloudflare Pages (auto-deploys on `git push` to `main`)

---

## Status

- Site is **live and stable** on Cloudflare Pages. Deploy = `git push` to `main`.
- Homepage includes an **offshore IT team section** (added in `a7ab47e`).
- **Haken (worker dispatching) page is public**: `haken.html` → `/haken`, published 2026-12-01 with license 派27-305782. The old private `haken-preview.html` is deleted and 301-redirects to `/haken`.
- **No partner page.** A hidden partner-program page was added in `2e2ede4` and removed in `ed80998`. Do not recreate it unless explicitly asked.
- **Phone number removed** from the site (`ed80998`). Contact is via the form only.
- Company profile: `従業員数` row removed (`6f963ad`); capital / business record / recruitment process text updated, and a **success-only fee note** added (`ed80998`).
- **資本金 is ¥20,000,000** (increased from ¥5,000,000; confirmed by Toan 2026-12-01). Keep this figure in `index.html`, `llms.txt`, `data/company.json`, and `data/site.json` consistent.
- Static assets are **cache-busted via a version query string** (currently `?v=20261201a`) on `css/style.css` and `js/main.js`. Bump this version on every CSS/JS change or visitors will see stale assets.
- News pipeline is automated (weekly) and last ran **2026-12-01** (`20ed05a`), adding 2 items.
- **Agent/machine-readable assets** are published: `/llms.txt`, `/llms-full.txt`, `/data/company.json`, `/data/site.json`, `/feed.xml` (Atom). Regenerate with `python3 scripts/build-agent-assets.py`; the weekly news script also runs it.
- **Vietnamese section** exists in `/vi` (job-seeker registration + company reviews). It is a **draft and unlisted** — keep it unlinked from the main Japanese site unless explicitly requested.
  - Revised in `e36388d`: cross-links and salary mentions dropped, email made optional, `desired_location` field added, Japan map added to the review page, contact address changed to `lienhe@`.
  - Introduced in `0579461`.

---

## Quick Start

```bash
# 1. Edit files locally — plain HTML/CSS/JS. No build step, no npm, no bundler.
# 2. Preview locally:
python3 -m http.server 8000
#    then open http://localhost:8000

# 3. If you changed css/style.css or js/main.js, bump the version query string
#    in the HTML files (?v=YYYYMMDDx) so returning visitors get fresh assets.

# 4. Commit and deploy:
git add -A
git commit -m "feat(site): <short description>"
git push origin main        # Cloudflare Pages auto-deploys
```

There is **no** `npm install`, no test suite, no linter, no CI beyond the Cloudflare Pages build.

---

## Files & Layout

Known structure (plain static site at repo root):

- `index.html` — main Japanese homepage (hero, services, offshore IT team section, company profile, contact form).
- Other top-level `.html` pages as needed for the Japanese site.
- `css/style.css` — single stylesheet; referenced with `?v=...` query string.
- `js/main.js` — single script; referenced with `?v=...` query string.
- `vi/` — **unlisted Vietnamese section** (job-seeker registration + company reviews + Japan map on the review page). Separate audience; do not link it from the Japanese pages without being asked.
- `haken.html` — public 人材派遣事業 page: hero, license band, target fields, license table (`/haken`).
- `llms.txt` / `llms-full.txt` — curated summary and full plain-text dump for AI agents/crawlers.
- `data/company.json`, `data/site.json` — schema.org company record (both licenses) and site/page index as JSON.
- `feed.xml` — Atom feed of the news page.
- `scripts/news-update.py` — weekly news refresh script. Pulls items via a **web search source (exa/tavily)** — the previous Brave source was replaced in `2a44791`.
- `scripts/build-agent-assets.py` — regenerates `feed.xml`, `llms-full.txt`, `data/site.json` from the HTML. **Run after any content edit.**

If a path is not listed above, inspect the repo before assuming it exists — the site is small and flat.

---

## Conventions & Rules

- **Japanese-first.** All main-site copy is Japanese, written for Japanese hiring managers / HR. Keep tone polite (です・ます), no casual phrasing.
- **No build pipeline.** Never introduce a bundler, framework, or `package.json` unless explicitly requested. Edit HTML/CSS/JS directly.
- **Cache busting is mandatory.** Every change to `css/style.css` or `js/main.js` requires bumping `?v=` in every HTML file that references it (currently `?v=20261201a` — next bump should be `20261201b` or a new date stamp).
- **Contact = form only.** Do not re-add a phone number.
- **Never publish the phone number in JSON-LD or agent files** — it was removed from visible copy but lingered in schema until 2026-12-01.
- **Never publish license dates.** Do not show 許可年月日 / 有効期間 (issue date or expiry) for either license anywhere on the site or in agent files — only the license numbers (有料職業紹介 27-ユ-302779, 労働者派遣 派27-305782), the issuing authority, and the 許可事業所 address. No `dateCreated` / `validUntil` in JSON-LD. Owner instruction 2026-12-02.
- **Machine-readable files must stay in sync with the HTML.** After editing page content run `python3 scripts/build-agent-assets.py` and commit `feed.xml`, `llms-full.txt`, `data/site.json` along with the page change.
- **Keep `robots.txt` AI-crawler allowlist** (GPTBot, ClaudeBot, PerplexityBot, Google-Extended, CCBot, …). Do not replace it with a bare `User-agent: * / Allow: /`.
- **No partner page.** Do not recreate the removed partner-program page.
- **Fee messaging:** only the success-only fee note is present; do not add upfront-cost language.
- **`/vi` stays unlisted.** Do not add navigation links to `/vi` from the Japanese site. Contact for that section is `lienhe@`.
- **Employee count** is intentionally absent from the company profile; do not reintroduce a `従業員数` row.

---

## News Pipeline

- Script: `scripts/news-update.py` — runs weekly, appends new items to the site's news section.
- Last successful run: **2026-12-01**, 2 items added (`20ed05a`). Prior run: 2026-10-12, 3 items (`d066e48`).
- Recent fixes to be aware of before editing the script:
  - `2a44791` — search source switched to **web (exa/tavily)**; the Brave source is gone.
  - `2af7333` — default model is **`gemini-3.8-flash`**; synthesis token budget raised to **4000**.
  - `1cc130a` — fallback chain is **coder → bestsep → gemini-3.7-flash**.
- Commit message convention for automated runs: `chore(news): weekly refresh YYYY-MM-DD (added=N)`.
- If the pipeline produces bad items, revert the generated commit rather than hand-editing the script's output format.

---

## Deploy & Verification

1. `git push origin main` → Cloudflare Pages builds and deploys automatically.
2. Verify at https://iccjpn.com — hard-refresh (Cmd+Shift+R) to bypass cached assets.
3. If styles/scripts look stale in production, the `?v=` query string was not bumped (see Conventions).
4. Cloudflare Pages deploy logs (Cloudflare dashboard → Pages → iccjpn).
5. Verify agent assets: `curl -s https://iccjpn.com/llms.txt | head -5` and `curl -sI https://iccjpn.com/data/company.json`.