# Website enquiries and business email

## Two separate services

* A staff mailbox for info@zulaenterprise.com must support authenticated sending and receiving. Cloudflare Email Routing forwards incoming mail only. Until a mailbox is provisioned, replies from the Gmail inbox may reveal the Gmail address. Do not send quotations from it as the corporate address.
* The website form uses Cloudflare Email Service for transactional delivery to a fixed corporate recipient. It does not create a staff mailbox or authorize staff to send mail. The form stays unavailable until its production settings are present.

## Staff mailbox cutover

Choose and provision the mailbox provider first. Follow that provider's domain verification and MX, SPF and DKIM instructions. Preserve existing DNS records unrelated to email. Cloudflare Routing MX and a mailbox provider's MX must not be combined for the same domain: plan the cutover and preserve incoming service. Publish a single SPF record per hostname, incorporating all authorized senders. Enable DKIM at the provider. Publish DMARC at _dmarc.zulaenterprise.com, initially with monitoring (p=none) and a monitored report address if available; tighten only after checking alignment and legitimate senders. Check DNS and send an external message from the actual mailbox; inspect Authentication-Results for aligned SPF or DKIM and DMARC pass. Confirm inbound delivery and replies show info@zulaenterprise.com. Keep forwarding until the planned cutover.

## Secure form configuration

1. In Cloudflare Email Service, onboard a sending domain and verify the required DNS records. Check current plan limits and recipient restrictions. Do not replace mailbox MX records. Choose a sender on the onboarded domain (for example website@zulaenterprise.com). The destination must be fixed by the administrator, normally info@zulaenterprise.com.
2. Create a Turnstile widget restricted to zulaenterprise.com (and www only if used). Configure the widget's site key and secret in the Pages production environment.
3. Create a least-privilege API token scoped to the relevant account with Email Sending: Edit. Set the following Pages production variables/secrets; never commit tokens:
   * TURNSTILE_SITE_KEY (public key)
   * TURNSTILE_SECRET_KEY (secret)
   * CF_EMAIL_ACCOUNT_ID (account ID)
   * CF_EMAIL_API_TOKEN (secret)
   * ENQUIRY_FROM (verified sender address)
   * ENQUIRY_TO (fixed recipient address)
   * ENQUIRY_ORIGINS (optional comma-separated exact HTTPS origins; defaults to the apex and www)
4. Redeploy the Pages project. Submit a harmless enquiry from an external browser and confirm it arrives, with the visitor's address in Reply-To. Check Cloudflare delivery logs if needed. Verify invalid challenges and requests from other origins are rejected. Preview hosts are disabled by default; add an exact preview origin only for an intentional review.
5. Apply Cloudflare rate limiting to POST /api/enquiry where available and monitor delivery failures and abuse. Turnstile is checked server-side and tokens are single use. The endpoint does not store enquiries or log message contents. Provider retention and account access still apply.

The endpoint accepts only same-origin form posts, limits request size and field lengths, verifies Turnstile hostname and action, and sends plain text to the configured recipient. No automatic message is sent to the visitor. A successful response means the provider accepted delivery or queued it, not proof of inbox arrival.
