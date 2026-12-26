(() => {
  if (location.pathname.startsWith("/admin") || document.getElementById("zula-chat")) return;
  const css = document.createElement("link");
  css.rel = "stylesheet";
  css.href = "/chatbot.css?v=3";
  document.head.append(css);

  const element = (tag, className, text) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text) node.textContent = text;
    return node;
  };
  const root = element("div", "zula-chat");
  root.id = "zula-chat";
  const toggle = element("button", "zula-chat-toggle");
  const logo = element("img", "zula-chat-logo");
  logo.src = "/zula-selected-logo-108.png";
  logo.alt = "";
  logo.width = 32;
  logo.height = 32;
  toggle.append(logo, element("span", "", "ZULA Help"));
  toggle.type = "button";
  toggle.setAttribute("aria-expanded", "false");
  toggle.setAttribute("aria-controls", "zula-chat-panel");
  const panel = element("section", "zula-chat-panel");
  panel.id = "zula-chat-panel";
  panel.hidden = true;
  panel.setAttribute("aria-label", "ZULA website assistant");
  const header = element("div", "zula-chat-header");
  header.append(element("strong", "", "ZULA Help"));
  const close = element("button", "zula-chat-close", "Close");
  close.type = "button";
  header.append(close);
  const log = element("div", "zula-chat-log");
  log.setAttribute("role", "log");
  log.setAttribute("aria-live", "polite");
  const addMessage = (speaker, message) => {
    const bubble = element("div", "zula-chat-message " + (speaker === "You" ? "from-user" : "from-zula"));
    bubble.append(element("strong", "", speaker), element("p", "", message));
    log.append(bubble);
    while (log.children.length > 40) log.firstElementChild.remove();
    log.scrollTop = log.scrollHeight;
    return bubble;
  };
  addMessage("ZULA Help", "Hello! Ask me about ZULA, trade, sourcing, partnerships or jobs.");
  const suggestions = element("div", "zula-chat-suggestions");
  const form = element("form", "zula-chat-form");
  const label = element("label", "zula-chat-label", "Your question");
  label.htmlFor = "zula-chat-input";
  const input = element("input", "zula-chat-input");
  input.id = "zula-chat-input";
  input.type = "text";
  input.maxLength = 500;
  input.placeholder = "Ask a question";
  input.required = true;
  const send = element("button", "zula-chat-send", "Send");
  send.type = "submit";
  form.append(label, input, send);
  const notice = element("p", "zula-chat-notice", "Questions are sent to Cloudflare to answer. Optional AI may process questions. Do not share sensitive information.");
  panel.append(header, log, suggestions, form, notice);
  root.append(panel);
  const jobsLink = document.querySelector('.header #nav > a[href="/jobs"]');
  if (jobsLink) {
    jobsLink.after(toggle);
  } else {
    root.append(toggle);
  }
  document.body.append(root);

  let topic = null;
  let busy = false;
  function show(open) {
    panel.hidden = !open;
    toggle.setAttribute("aria-expanded", String(open));
    if (open) {
      const nav = document.getElementById("nav");
      const menu = document.querySelector(".menu");
      if (matchMedia("(max-width: 1100px)").matches && nav?.classList.contains("open")) {
        nav.classList.remove("open");
        menu?.setAttribute("aria-expanded", "false");
      }
      input.focus();
    } else if (toggle.getClientRects().length) {
      toggle.focus();
    } else {
      document.querySelector(".menu")?.focus();
    }
  }
  toggle.addEventListener("click", () => show(panel.hidden));
  close.addEventListener("click", () => show(false));
  root.addEventListener("keydown", event => {
    if (event.key === "Escape" && !panel.hidden) { event.preventDefault(); show(false); }
  });
  const allowedLinks = new Set([
    "/about", "/what-we-do", "/import-export", "/operations", "/operations#licences",
    "/operations#benefit-sharing", "/product-sourcing", "/trade-partnerships",
    "/contact", "/jobs", "/faqs", "/#vision", "/#mission", "/#values"
  ]);
  async function ask(value) {
    const question = value.trim();
    if (!question || question.length > 500 || busy) return;
    busy = true;
    send.disabled = true;
    suggestions.hidden = true;
    input.value = "";
    addMessage("You", question);
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 20000);
    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: question, topic }),
        signal: controller.signal
      });
      if (!response.ok) throw new Error("Chat unavailable");
      const data = await response.json();
      if (typeof data.answer !== "string") throw new Error("Invalid response");
      topic = typeof data.topic === "string" ? data.topic : null;
      const bubble = addMessage("ZULA Help", data.answer);
      if (Array.isArray(data.links)) {
        const links = element("div", "zula-chat-links");
        for (const pair of data.links) {
          if (!Array.isArray(pair) || typeof pair[0] !== "string" || !allowedLinks.has(pair[1])) continue;
          const link = element("a", "", pair[0]);
          link.href = pair[1];
          links.append(link);
        }
        bubble.append(links);
        log.scrollTop = log.scrollHeight;
      }
    } catch {
      topic = null;
      const bubble = addMessage("ZULA Help", "The assistant is unavailable right now. Please visit FAQs & Help.");
      const link = element("a", "", "FAQs & Help");
      link.href = "/faqs";
      bubble.append(link);
    } finally {
      clearTimeout(timer);
      busy = false;
      send.disabled = false;
      if (!panel.hidden) input.focus();
    }
  }
  for (const question of ["What does ZULA do?", "Product sourcing", "Trade partnerships", "How do I request a quote?"]) {
    const button = element("button", "", question);
    button.type = "button";
    button.addEventListener("click", () => ask(question));
    suggestions.append(button);
  }
  form.addEventListener("submit", event => { event.preventDefault(); ask(input.value); });
})();
