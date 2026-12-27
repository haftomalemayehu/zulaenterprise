// Cloudflare Pages Function. Delivery is disabled until the required secrets are configured.
const DEFAULT_ORIGINS = ["https://zulaenterprise.com", "https://www.zulaenterprise.com"];
const JSON_HEADERS = {
  "Content-Type": "application/json; charset=utf-8",
  "Cache-Control": "no-store",
  "X-Content-Type-Options": "nosniff"
};
const respond = (status, body) => new Response(JSON.stringify(body), { status, headers: JSON_HEADERS });
const configured = env => Boolean(
  env.TURNSTILE_SITE_KEY && env.TURNSTILE_SECRET_KEY &&
  /^[a-f0-9]{32}$/i.test(env.CF_EMAIL_ACCOUNT_ID || "") &&
  env.CF_EMAIL_API_TOKEN && env.ENQUIRY_FROM && env.ENQUIRY_TO
);
const allowedOrigin = (request, env) => {
  const origin = request.headers.get("Origin") || "";
  const allowed = env.ENQUIRY_ORIGINS
    ? env.ENQUIRY_ORIGINS.split(",").map(v => v.trim())
    : DEFAULT_ORIGINS;
  return allowed.includes(origin) && origin === new URL(request.url).origin;
};
const validEmail = value => value.length <= 254 &&
  /^[A-Z0-9.!#$%&'*+/=?^_\x60{|}~-]+@[A-Z0-9](?:[A-Z0-9-]*[A-Z0-9])?(?:\.[A-Z0-9](?:[A-Z0-9-]*[A-Z0-9])?)+$/i.test(value);

async function readLimited(request, limit) {
  if (!request.body) throw new Error("empty");
  const reader = request.body.getReader();
  const chunks = [];
  let size = 0;
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    size += value.byteLength;
    if (size > limit) {
      await reader.cancel();
      throw new Error("too large");
    }
    chunks.push(value);
  }
  const bytes = new Uint8Array(size);
  let offset = 0;
  for (const chunk of chunks) { bytes.set(chunk, offset); offset += chunk.length; }
  return new TextDecoder("utf-8", { fatal: true }).decode(bytes);
}

export async function onRequest({ request, env }) {
  if (request.method === "GET") {
    const allowed = (env.ENQUIRY_ORIGINS ? env.ENQUIRY_ORIGINS.split(",").map(v => v.trim()) : DEFAULT_ORIGINS)
      .includes(new URL(request.url).origin);
    return respond(200, { enabled: allowed && configured(env),
      siteKey: allowed && configured(env) ? env.TURNSTILE_SITE_KEY : null });
  }
  if (request.method !== "POST") return respond(405, { error: "Method not allowed." });
  if (!allowedOrigin(request, env)) return respond(403, { error: "Request not allowed." });
  if (!configured(env)) return respond(503, { error: "Enquiry delivery is currently unavailable." });
  if ((request.headers.get("Content-Type") || "").split(";")[0].trim().toLowerCase() !== "application/x-www-form-urlencoded")
    return respond(415, { error: "Unsupported request format." });
  if (Number(request.headers.get("Content-Length") || 0) > 16384)
    return respond(413, { error: "Request is too large." });

  let form;
  try { form = new URLSearchParams(await readLimited(request, 16384)); }
  catch { return respond(400, { error: "Invalid or oversized request." }); }
  const name = (form.get("name") || "").trim();
  const email = (form.get("email") || "").trim();
  const message = (form.get("message") || "").trim();
  const token = form.get("cf-turnstile-response") || "";
  if (form.get("website") || !name || name.length > 100 || /[\r\n\x00-\x1f\x7f]/.test(name) ||
      !validEmail(email) || !message || message.length > 4000 || /[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]/.test(message) ||
      !token || token.length > 2048)
    return respond(400, { error: "Please check your details and complete the security challenge." });

  try {
    const verification = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", {
      method: "POST",
      body: new URLSearchParams({
        secret: env.TURNSTILE_SECRET_KEY, response: token,
        ...(request.headers.get("CF-Connecting-IP") ? { remoteip: request.headers.get("CF-Connecting-IP") } : {})
      }),
      signal: AbortSignal.timeout(8000)
    });
    const result = await verification.json();
    if (!verification.ok || !result.success || result.action !== "enquiry" ||
        result.hostname !== new URL(request.url).hostname)
      return respond(400, { error: "Security challenge expired or failed. Please try again." });

    if (!validEmail(env.ENQUIRY_FROM) || !validEmail(env.ENQUIRY_TO))
      return respond(503, { error: "Enquiry delivery is currently unavailable." });

    const delivery = await fetch(
      "https://api.cloudflare.com/client/v4/accounts/" + env.CF_EMAIL_ACCOUNT_ID + "/email/sending/send",
      {
        method: "POST",
        headers: { Authorization: "Bearer " + env.CF_EMAIL_API_TOKEN, "Content-Type": "application/json" },
        body: JSON.stringify({
          from: env.ENQUIRY_FROM, to: env.ENQUIRY_TO, reply_to: email,
          subject: "ZULA website enquiry",
          text: "Name: " + name + "\nEmail: " + email + "\n\nEnquiry:\n" + message
        }),
        signal: AbortSignal.timeout(10000)
      }
    );
    const sent = await delivery.json();
    const recipient = env.ENQUIRY_TO.toLowerCase();
    const accepted = [...(sent.result?.delivered || []), ...(sent.result?.queued || [])]
      .some(address => address.toLowerCase() === recipient);
    if (!delivery.ok || !sent.success || !accepted)
      return respond(503, { error: "Delivery is unavailable. Please try again later." });
    return respond(200, { ok: true });
  } catch {
    return respond(503, { error: "Delivery is unavailable. Please try again later." });
  }
}
