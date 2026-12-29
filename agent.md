# agent.md — iccjpn-site

## Purpose
Static corporate website for **株式会社ICC JAPAN**, which recruits foreign engineers/workers to Japan and provides offshore IT teams.

- **Primary audience:** Japanese employers (hiring managers, HR). Main-site copy is Japanese only.
- **Scope of copy:** no longer Vietnam-only. Site copy was generalized to cover **Vietnam, Nepal, Indonesia, and Myanmar** (`ef69404`). Do not reintroduce "Vietnamese-only" phrasing unless asked.
- **Live URL:** https://iccjpn.com
- **GitHub repo:** https://github.com/toanps/iccjpn-site.git
- **Hosting:** Cloudflare Pages — auto-deploys on `git push` to `main`.

---

## Status

- Site is **live and stable** on Cloudflare Pages. Deploy = `git push` to `main`.
- **UI was modernized and restructured** (`7a99d03`, `1c13370`): mobile-first layout, homepage restructure, synced copy with the corporate profile.
- **daisyUI 5 is now built as part of the project** (`1c13370`). There is a Node build step — see Quick Start. Do not edit the generated CSS by hand.
- **Mobile layout regression fixed** (`ba0af9f`): daisyUI's `.hero`, `.footer`, `.stat`, and `.container` classes were overriding site CSS. Site rules that override daisyUI must stay in place — do not "clean them up".
- **Haken (worker dispatching) page is public:** `haken.html` → `/haken`, published with license **派27-305782**. The old private `haken-preview.html` is deleted and 301-redirects to `/haken`. License issue date / validity period are intentionally not shown (`46949a7`).
- **No partner page.** A hidden partner-program page was added in `2e2ede4` and removed in `ed80998`. Do not recreate it unless explicitly asked.
- **Phone number removed** from the site (`ed80998`). Contact is via the form only.
- Company profile: `従業員数` row removed (`6f963ad`); capital / business record / recruitment process text updated, and a **success-only fee note** added (`ed80998`).
- **資本金 is ¥20,000,000** (raised from ¥5,000,000). Keep this figure consistent in `index.html`, `llms.txt`, `data/company.json`, and `data/site.json`.
- **Assets are versioned by content hash** (`875c0be`) via `scripts/stamp-assets.py`. The old manual `?v=YYYYMMDDx` scheme is gone — do not hand-edit version strings; run the script instead.
- News pipeline is automated (weekly) and last ran **2026-12-01** (`20ed05a`), adding 2 items.
- **Agent/machine-readable assets** are published: `/llms.txt`, `/llms-full.txt`, `/data/company.json`, `/data/site.json`.

---

## Quick Start

```bash
cd /Users/phamtoan/projects/iccjpn-site
npm install                 # installs Tailwind/daisyUI toolchain (package.json / package-lock.json)
npm run build               # rebuild CSS (see "scripts" in package.json for the exact task names)
python3 scripts/stamp-assets.py   # rewrite css/js URLs with content hashes
git add -A && git commit && git push origin main   # deploy
```

- Local preview: open `index.html` directly, or serve the folder (`python3 -m http.server`) since the site is fully static.
- **Always run the CSS build + `scripts/stamp-assets.py` before committing** if you touched styles, JS, or HTML that references them — otherwise visitors get stale hashed assets.

---

## Files & Layout

Top-level:
- `index.html` — homepage (hero, offshore IT team section, services, company profile, contact form).
- `haken.html` — public worker-dispatching page (`/haken`).
- `llms.txt`, `llms-full.txt` — agent-readable site summaries (mirror of the main copy; keep in sync when copy changes).
- `data/company.json`, `data/site.json` — machine-readable company/site facts. Capital, address, license number must match `index.html`.
- `css/`, `js/main.js` — site styles and behavior (CSS is generated/processed; `main.js` handles nav and form UX).
- `package.json`, `package-lock.json` — Node toolchain for the daisyUI 5 build.

Scripts (`scripts/`):
- `stamp-assets.py` — rewrites `css/style.css` / `js/main.js` references with content hashes (replaces manual `?v=` bumping).
- `build-agent-assets.py` — regenerates `llms.txt`, `llms-full.txt`, and the `data/*.json` files.
-