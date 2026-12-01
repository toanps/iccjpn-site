# ICC JPN Website — Static Company Site

Static website for 株式会社ICC JAPAN — Vietnamese engineer recruitment to Japan.
Targets Japanese employers (hiring managers, HR). All main-site copy is Japanese; a Vietnamese section exists at /vi but stays unlisted.

## Stack
- Static HTML/CSS/JS (no build system)
- Hosting: Cloudflare Pages (auto-deploy on `git push main`)
- DNS: Cloudflare
- Contact form: Formspree
- Analytics: GA4 (G-J0CHSYTLVM)

## Machine-readable assets
After editing page content, regenerate the agent files and commit them with the change:

```bash
python3 scripts/build-agent-assets.py   # feed.xml, llms-full.txt, data/site.json
```

Keep `llms.txt` and `data/company.json` factually in sync by hand when licenses/pricing/services change.

## Deploy
```bash
git add -A && git commit -m "message" && git push origin main
# Auto-deploys to https://iccjpn.com within ~60 seconds
```

## Architecture
```
iccjpn-site/
├── index.html      # Homepage
├── faq.html        # FAQ page
├── news.html       # News page
├── haken.html      # Public 人材派遣事業 (worker dispatching) page with license 派27-305782
├── 404.html        # Custom 404
├── css/style.css   # All styles (responsive, single file)
├── js/main.js      # Animations, form handling
├── images/
│   ├── logo.png          # Company logo
│   ├── og-image.jpg      # OG image 1200×630px
│   └── favicon.svg       # Favicon
├── llms.txt        # AI-agent summary (licenses, pricing, pages)
├── llms-full.txt   # Full plain-text dump for AI agents
├── feed.xml        # Atom feed of the news page
├── data/           # company.json (schema.org) + site.json (page index)
├── robots.txt      # Crawl rules + explicit AI-crawler allowlist
├── sitemap.xml     # All pages + priorities
├── _redirects      # Cloudflare: www → apex 301
└── _headers        # Cloudflare: HTTP security headers
```

## GitHub
- Repo: https://github.com/toanps/iccjpn-site.git
- Push to `main` → auto-deploy (no manual action needed)

## Code Conventions
- Pure HTML/CSS/JS — no frameworks, no build tools, no npm
- Single CSS file (css/style.css) — do not split
- Single JS file (js/main.js) — do not split
- Mobile-first responsive design
- OG images must be 1200×630px

## Anti-patterns
- NEVER add npm/node_modules — this is a static site
- NEVER add backend code — static only
- NEVER change hosting from Cloudflare Pages without Toan's approval
- NEVER commit secrets (Formspree ID, API keys) to the repo
- NEVER add a Vietnamese version — Japanese employers only
