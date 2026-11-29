# ZULA Capital and Trading PLC Corporate Website

A responsive, dependency-free website prototype for the planned domain **zulaenterprise.com**.

## Status
Deployed on Cloudflare Pages at zulaenterprise.com. The ZULA strategy, values and vision are sourced from founders' working materials; formal approval is pending. The Z-and-globe SVG recreates the selected visual direction but is not a certified vector master.

## Local preview
Run: `python3 -m http.server 8000` then open `http://localhost:8000`.

## Hosting
For Cloudflare Pages, use the repository root as the output directory with no build command. Connect the custom domain only after it has been registered and verified. No automatic deployment is configured here.

## Files
- `404.html`: served by Cloudflare Pages with status 404 for unknown paths.
- `favicon.svg`, `favicon-32.png`: small-size icon (simplified globe) for browser tabs.
- `apple-touch-icon.png`, `icon-192.png`, `icon-512.png`, `site.webmanifest`: home-screen and app icons.
- `og-image.png`: 1200x630 link preview for WhatsApp, Telegram, LinkedIn and others.
- `_headers`: security headers (including HSTS) and asset caching. The CSP allows Cloudflare Web Analytics only.

## Dashboard settings (not in this repo)
- Redirect `www.zulaenterprise.com/*` to `https://zulaenterprise.com/$1` with a 301 (Cloudflare Rules > Redirect Rules). The canonical URL, sitemap and robots.txt all use the bare domain.
- Keep "Always Use HTTPS" on.

## Prelaunch checklist
- Verify domain ownership and trademark/brand clearance.
- Obtain sign-off on company wording, activities, governance and legal disclosures.
- Replace prototype SVG with approved production vector artwork and small-size variants.
- Add verified corporate contact details and approved communication channel.
- Test accessibility, mobile browsers, security headers and search appearance.
- Configure DNS, HTTPS, deployment access and monitoring.
- Consider bilingual English/Amharic publishing and Tigrinya later.

No fake email addresses, customer claims, tracked scripts, cookies or external dependencies are used.
