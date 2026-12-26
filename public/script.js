const menu=document.querySelector('.menu');const nav=document.getElementById('nav');menu.addEventListener('click',()=>{const isOpen=menu.getAttribute('aria-expanded')==='true';menu.setAttribute('aria-expanded',String(!isOpen));nav.classList.toggle('open',!isOpen)});nav.querySelectorAll('a').forEach(a=>a.addEventListener('click',()=>{nav.classList.remove('open');menu.setAttribute('aria-expanded','false')}));document.addEventListener('keydown',e=>{if(e.key==='Escape'){nav.classList.remove('open');menu.setAttribute('aria-expanded','false')}});document.getElementById('year').textContent=new Date().getFullYear();

// Load the public help widget on all public pages.
if (!location.pathname.startsWith("/admin")) {
  const chatScript = document.createElement("script");
  chatScript.src = "/chatbot.js?v=1";
  chatScript.defer = true;
  document.head.append(chatScript);
}
