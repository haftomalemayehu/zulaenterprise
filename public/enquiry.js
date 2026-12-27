(() => {
  const form = document.querySelector(".contact-form");
  if (!form) return;
  const button = form.querySelector("[type=submit]");
  const status = document.getElementById("contact-submit-status");
  const container = document.getElementById("enquiry-challenge");
  let widget, token = "", sending = false;
  const update = () => { button.disabled = !token || sending; };
  const reset = () => {
    token = "";
    update();
    if (widget !== undefined && window.turnstile) window.turnstile.reset(widget);
  };
  async function init() {
    try {
      const response = await fetch("/api/enquiry", { cache: "no-store" });
      const config = await response.json();
      if (!response.ok || !config.enabled || !config.siteKey) return;
      const script = document.createElement("script");
      script.src = "https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit";
      script.async = true;
      script.onload = () => {
        try {
          widget = window.turnstile.render(container, {
            sitekey: config.siteKey, action: "enquiry",
            callback: value => { token = value; update(); status.textContent = "Ready to send."; },
            "expired-callback": () => { token = ""; update(); status.textContent = "Security challenge expired. Please complete it again."; },
            "error-callback": () => { token = ""; update(); status.textContent = "Security challenge unavailable. Please use the email link."; }
          });
          status.textContent = "Complete the security challenge to send your enquiry.";
        } catch { status.textContent = "Online delivery is unavailable. Please use the email link."; }
      };
      script.onerror = () => { status.textContent = "Online delivery is unavailable. Please use the email link."; };
      document.head.append(script);
    } catch { status.textContent = "Online delivery is unavailable. Please use the email link."; }
  }
  form.addEventListener("submit", async event => {
    event.preventDefault();
    if (!token || sending || !form.reportValidity()) return;
    sending = true;
    update();
    status.textContent = "Sending your enquiry…";
    const data = new URLSearchParams();
    for (const key of ["name", "email", "message", "website"]) data.set(key, form.elements[key].value);
    data.set("cf-turnstile-response", token);
    try {
      const response = await fetch("/api/enquiry", { method: "POST", body: data });
      const result = await response.json();
      if (!response.ok || !result.ok) throw new Error("Delivery failed");
      form.reset();
      status.textContent = "Your enquiry was submitted. Thank you.";
    } catch {
      status.textContent = "Your enquiry could not be confirmed. Please try again or use the email link.";
    } finally {
      sending = false;
      reset();
    }
  });
  init();
})();
