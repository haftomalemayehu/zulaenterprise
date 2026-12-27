# ZULA Capital and Trading PLC Corporate Website

Responsive, dependency-free corporate website for **zulaenterprise.com**.

## Source status and approvals
GitHub main is the production source branch. A successful commit or GitHub test does **not** establish that Cloudflare has deployed the corresponding version. The website's strategy and company information remain subject to founders' formal approval.

**Logo:** The website renders the exact selected PNG from ZULA’s Google Drive archive as `zula-selected-logo.png` (original 1254×1254 image; identical Git blob hash `7b802806e185ea9a91b25c59feb871173fb7e445`). Pages load resized copies made from it (`zula-selected-logo-108.png`, `zula-selected-logo-730.webp`/`.png`, favicons, app icons, `og-image.jpg`), so visitors never download the 1.1MB master. The earlier traced `logo.svg` has been removed. Build an optimized vector master only after visual approval.

## Run and test locally
```sh
python3 -m http.server 8000 --directory public
# In another terminal:
python3 -m unittest discover -s tests -v
```
Browse http://localhost:8000.

## Cloudflare Pages deployment
- Repository: `haftomalemayehu/zulaenterprise`
- Production branch: `main`
- Framework preset: None
- Build command: empty
- Output directory: `public`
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


## Public information release controls
Only verified corporate email, phone, office, founder biography, registration and legally permitted product or service details may be added to public pages. Avoid unverified placeholders in rendered HTML. The detailed business plan, expansion sequencing, risk assessment, capital strategy and governance records remain in restricted ZULA Drive documentation.

## Site hierarchy (reference: rarastechnologies.com)
Primary navigation, in this order on every page:
- Home `/`
- Envisions (dropdown): Vision `/#vision`, Mission `/#mission`, Values `/#values`, Strategic Pillars `/#strategic-pillars`, Strategic Objectives `/#strategic-objectives` (the strategic section targets await approved public content)
- About Us `/about`
- What We Do `/what-we-do` (dropdown): Import & Export `/import-export`, Product Sourcing `/product-sourcing`, Trade Partnerships `/trade-partnerships`
- Why Us? `/why-us`
- Contact Us `/contact`
- Jobs `/jobs`

Inner pages carry a breadcrumb (Home › What We Do › page). The footer has Quick Links, What We Do and Contact Us columns.
`/trade`, `/solutions`, `/sourcing` and `/business-partnerships` redirect to the current URLs (301, `_redirects`). Add a new solution by adding a page with the same layout, then list it in the
dropdown, the footer What We Do column, `sitemap.xml` and `PAGES` in `tests/test_site.py`. Partners and Clients sections from the reference site are left out until there is verified content for them.


## Public-facing navigation terminology
Use **What We Do** in navigation and headings, with **Import & Export**, **Product Sourcing** and **Trade Partnerships** as descriptive categories. Keep legacy URLs (`/what-we-do`, `/product-sourcing`, `/trade-partnerships`) stable for existing links and SEO. Do not imply that prospective supplier markets, product availability or partnerships are already operational without independent confirmation.

## Terms of Reference coverage
The ToR (Drive: 07 — Partnerships & Communications) is implemented in stages.

Step 1 (static pages): Envisions sections on the home page (`#vision`, `#mission`, `#values`, `#strategic-pillars`, `#strategic-objectives`), `/operations` (operating approach and prospective partnership development; specific licence areas and benefit-sharing models withheld pending verification and legal review), `/faqs`, `/links`, `/site-map`. Export of khat is deliberately not listed publicly. Unverifiable claims from the ToR overview (track record, 24/7 support team, regional recognition) are not published and a test blocks them.

Step 2 (content management): `/news`, `/gallery` and `/publications` render from `public/content/*.json`. Staff edit them at `/admin` (Decap CMS), which commits to this repo. Only GitHub users with write access to the repo can sign in, so repo collaborators are the user list and GitHub permissions are the privilege levels.

### One-time admin setup
1. GitHub → Settings → Developer settings → OAuth Apps → New OAuth App. Homepage URL `https://zulaenterprise.com`, callback URL `https://zulaenterprise.com/api/callback`.
2. Cloudflare → Workers & Pages → zulaenterprise (Pages) → Settings → Variables and secrets: add `GITHUB_CLIENT_ID` and `GITHUB_CLIENT_SECRET` (secret) for Production, then redeploy.
3. Optional extra layer: protect `zulaenterprise.com/admin*` with Cloudflare Access.
4. Add each editor as a collaborator on the GitHub repo.

Until step 2 is done, `/api/auth` returns 503 and `/admin` cannot sign in; the public site is unaffected.

## Website assistant

The public ZULA Help widget answers questions from a curated catalog through a Pages Function. Optional Workers AI topic classification is disabled by default. See [chatbot setup](docs/CHATBOT.md) for configuration and privacy considerations.

Visitor accounts, messaging, forums and PDF/Excel reports remain unimplemented. Future personal-data features require review against Ethiopia's Personal Data Protection Proclamation 1321/2024.
