# ZULA Capital and Trading PLC Corporate Website

Responsive, dependency-free corporate website for **zulaenterprise.com**.

## Source status and approvals
GitHub main is the production source branch. A successful commit or GitHub test does **not** establish that Cloudflare has deployed the corresponding version. The website's strategy and company information remain subject to founders' formal approval.

**Logo:** The website renders the exact selected PNG from ZULA’s Google Drive archive as `zula-selected-logo.png` (original 1254×1254 image; identical Git blob hash `7b802806e185ea9a91b25c59feb871173fb7e445`). Pages load resized copies made from it (`zula-selected-logo-108.png`, `zula-selected-logo-730.webp`/`.png`, favicons, app icons, `og-image.jpg`), so visitors never download the 1.1MB master. The earlier traced `logo.svg` has been removed. Build an optimized vector master only after visual approval.

## Run and test locally
```sh
python3 -m http.server 8000
# In another terminal:
python3 -m unittest discover -s tests -v
```
Browse http://localhost:8000.

## Cloudflare Pages deployment
- Repository: `haftomalemayehu/zulaenterprise`
- Production branch: `main`
- Framework preset: None
- Build command: empty
- Output directory: `.` (repository root)
- Custom domain: `zulaenterprise.com`, with `www.zulaenterprise.com` redirected to canonical hostname after DNS verification
- Do not replace unrelated DNS records. Confirm domain ownership and the specific Cloudflare project before changes.

## Production acceptance checklist (requires live access)
1. Verify Cloudflare Pages project is bound to this GitHub repository and its latest main commit.
2. Confirm successful deployment, Pages preview URL, apex/www routing and valid HTTPS.
3. Request homepage, `styles.css`, `script.js`, `zula-selected-logo-108.png`, `robots.txt`, `sitemap.xml`; verify HTTP 200 and appropriate content types.
4. Compare live logo against the original selected PNG on desktop and mobile. Verify all three images and favicon refresh.
5. Check keyboard navigation, responsive menus at 320/375/768/1440px, focus indicators and screen-reader labels.
6. Confirm Cloudflare is serving security headers from `_headers`; test Lighthouse performance, accessibility and SEO.
7. Add verified corporate contact channel and complete approvals before presenting site as finalized.
8. Configure deployment status alerts and rollback process; validate post-deploy behavior after each main merge.

CI validates structural invariants on pushes and pull requests; it is not a replacement for browser or production checks. No fabricated contact information, tracking scripts, or third-party runtime dependencies are included.

## Additional production assets from site review
- `404.html`: branded 404 response for unknown paths.
- `favicon-32.png`: browser tab icon; `apple-touch-icon.png`, `icon-192.png`, `icon-512.png`, `site.webmanifest`: home-screen icons.
- `og-image.jpg`: 1200 × 630 social preview built from the approved logo.
- `_headers`: security headers and static asset caching. The policy allows Cloudflare Web Analytics endpoints, but deployment and live headers require verification.
- Configure and verify a 301 `www.zulaenterprise.com/*` → `https://zulaenterprise.com/$1` in Cloudflare after confirming ownership and DNS.
- Avoid presenting Cloudflare hosting as verified solely because the code or a PR says deployed.

## Logo consistency
The homepage header, hero image, footer, 404 page, browser icon, manifest, and social metadata all reference the original approved ZULA PNG. Older icon files are retained for reference but are not linked. Cache-busting query `v=20261129d` is intentional.

## Pages
- `/` home, `/trade` Trade & Supply (China sourcing, product categories, process), `/about` company, mission, founders, registration, `/contact` phone, Telegram, email, office.
- Cloudflare Pages serves `trade.html` at `/trade` without the extension.

## Placeholders to replace before launch
Search the HTML for `data-todo="founders"`. Each placeholder renders as a highlighted, non-clickable label:
- Phone, email and Telegram handle (header bar, footer, contact page)
- Office address (footer, about, contact). Bole Sub-City comes from the HM Trading & Technologies bylaw draft.
- Registration number / TIN, founder names and bios (about page). The registered legal name is ZULA Capital and Trading PLC.
When real values arrive, turn phone and email into `tel:` and `mailto:` links.
