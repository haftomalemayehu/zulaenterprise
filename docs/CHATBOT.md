# ZULA Help Desk

The public website includes a help widget for company information, import and export, sourcing, partnerships, business areas, quotations, and jobs. Answers come from the reviewed catalog in `functions/api/chat.js` and link to existing pages. The assistant cannot place orders, quote prices, submit enquiries, or connect visitors to staff. Contact channels remain subject to the site's published information.

## Deployment

1. Connect the repository to Cloudflare Pages and select `main` as the production branch. Use no framework preset, no build command, and `public` as the output directory.
2. Deploy from GitHub with Pages Functions enabled. The `functions/` directory at the repository root provides `POST /api/chat`.
3. Open the preview or production site and select **ZULA Help Desk**. Ask about sourcing, jobs, and quotations. Check the linked pages and the mobile layout.
4. The catalog works without AI bindings. For optional AI topic classification, add a Workers AI binding named `AI` to the Pages project, configure an AI Gateway, and set `CHAT_AI_ENABLED=true` and `CHAT_AI_GATEWAY_ID` to the gateway ID in the appropriate environment. Configure gateway access, spending limits and logging/retention to match your policy before enabling it. Redeploy after changing bindings. AI is used only when the keyword matcher cannot select a topic, and its output is restricted to catalog keys.

## Privacy and operations

The widget sends the question and previous topic to the same-origin endpoint. The application does not persist conversations or collect contact details. Cloudflare and any enabled AI services may process request data under their configured policies. Review provider logging and retention before launch. Do not ask visitors for sensitive information. Configure Cloudflare rate limiting and appropriate usage limits before enabling paid AI traffic.

The endpoint accepts JSON with a `message` of up to 500 characters and an optional `topic`. Requests must include an Origin matching the site origin. Unsupported questions receive a link to FAQs. Network failures show a fallback link. No chat history is stored in the browser.

## Updating answers

Edit the topic catalog and its links in `functions/api/chat.js` when approved public content changes. Keep the client link allowlist in `public/chatbot.js` in sync. The widget styles are in `public/chatbot.css`. The public site loads the widget from `public/script.js`. Admin pages are excluded.

The branded avatar is stored at `public/zula-help-desk.webp` and appears in the header trigger and chat panel.
