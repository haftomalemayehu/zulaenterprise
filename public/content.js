(function(){
  function el(tag, cls, text){var e=document.createElement(tag);if(cls)e.className=cls;if(text!=null)e.textContent=text;return e;}
  function safeUrl(u){try{var x=new URL(u,location.origin);return (x.origin===location.origin)?x.pathname+x.search:null;}catch(e){return null;}}
  function fmt(d){var t=new Date(d+'T00:00:00');return isNaN(t)?d:t.toLocaleDateString('en-GB',{day:'numeric',month:'long',year:'numeric'});}
  var render={
    news:function(box,items){items.sort(function(a,b){return (b.date||'').localeCompare(a.date||'');}).forEach(function(n){
      var a=el('article','card news-item');a.appendChild(el('span',null,fmt(n.date||'')));a.appendChild(el('h3',null,n.title||''));a.appendChild(el('p',null,n.summary||''));box.appendChild(a);});},
    gallery:function(box,items){items.forEach(function(g){var src=safeUrl(g.image);if(!src)return;
      var f=el('figure','gallery-item');var img=el('img');img.src=src;img.alt=g.caption||'';img.loading='lazy';f.appendChild(img);
      if(g.caption)f.appendChild(el('figcaption',null,g.caption));box.appendChild(f);});},
    publications:function(box,items){items.forEach(function(p){var href=safeUrl(p.file);if(!href)return;
      var a=el('article','card');a.appendChild(el('span',null,p.date?fmt(p.date):'DOCUMENT'));a.appendChild(el('h3',null,p.title||''));
      if(p.description)a.appendChild(el('p',null,p.description));var l=el('a','button secondary-dark','Download');l.href=href;l.setAttribute('download','');a.appendChild(l);box.appendChild(a);});}
  };
  document.querySelectorAll('[data-content]').forEach(function(box){
    var kind=box.getAttribute('data-content');if(!render[kind])return;
    fetch('/content/'+kind+'.json',{cache:'no-cache'}).then(function(r){return r.json();}).then(function(d){
      var items=(d&&d.items)||[];if(!items.length)return;box.innerHTML='';render[kind](box,items);
      if(!box.children.length)box.appendChild(el('p','cms-empty',box.getAttribute('data-empty')));
    }).catch(function(){});
  });
})();
