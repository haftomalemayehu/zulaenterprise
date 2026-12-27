// Completes GitHub sign-in and hands the token to the Decap CMS window that opened it.
// Needs GITHUB_CLIENT_ID and GITHUB_CLIENT_SECRET set in Cloudflare Pages settings.
export async function onRequestGet({ request, env }) {
  const url = new URL(request.url);
  const code = url.searchParams.get("code");
  const state = url.searchParams.get("state");
  const cookie = (request.headers.get("Cookie") || "").match(/(?:^|; )oauth_state=([^;]+)/);
  if (!code || !state || !cookie || cookie[1] !== state) return reply("error", { message: "Sign-in could not be verified. Please try again." });
  const res = await fetch("https://github.com/login/oauth/access_token", {
    method: "POST",
    headers: { "Content-Type": "application/json", Accept: "application/json", "User-Agent": "zulaenterprise-admin" },
    body: JSON.stringify({ client_id: env.GITHUB_CLIENT_ID, client_secret: env.GITHUB_CLIENT_SECRET, code }),
  });
  const data = await res.json();
  if (!data.access_token) return reply("error", { message: "GitHub did not return an access token." });
  return reply("success", { token: data.access_token, provider: "github" });
}

function reply(status, payload) {
  const msg = JSON.stringify(`authorization:github:${status}:${JSON.stringify(payload)}`);
  const origin = JSON.stringify(new URL("https://zulaenterprise.com").origin);
  const nonce = crypto.randomUUID();
  const html = `<!doctype html><html><body><p>Completing sign-in…</p><script nonce="${nonce}">
(function(){
  function receive(e){ if(e.origin!==${origin}) return; window.opener.postMessage(${msg}, e.origin); window.removeEventListener("message", receive); }
  window.addEventListener("message", receive);
  window.opener && window.opener.postMessage("authorizing:github", ${origin});
})();
</script></body></html>`;
  return new Response(html, {
    headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store", "Set-Cookie": "oauth_state=; Path=/api; Max-Age=0; HttpOnly; Secure; SameSite=Lax", "Content-Security-Policy": `default-src 'none'; script-src 'nonce-${nonce}'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'`, "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer" },
  });
}
