(function(){
  var D=window.DK||{units:[]};
  function el(t,c,h){var e=document.createElement(t);if(c)e.className=c;if(h!=null)e.innerHTML=h;return e;}
  var AR=["","١","٢","٣","٤","٥","٦","٧","٨","٩","١٠","١١","١٢","١٣","١٤","١٥","١٦","١٧","١٨","١٩","٢٠"];
  function num(n){return AR[n]||String(n);}
  window.dkNum=num;
  window.dkUnitCard=function(u){
    if(u.soon){
      var s=el("div","dk-card is-soon");
      s.innerHTML='<h3><span class="num">'+(u.title&&u.title.indexOf("باقي")===0?'…':num(u.n))+'</span> '+(u.title&&u.title.indexOf("باقي")===0?u.title:"قريبًا")+'</h3>'+
        '<p>'+(u.title&&u.title.indexOf("باقي")===0?'الوحدات اللي جاية بتتضاف بنفس النظام':'لسه بتتبني')+'</p>';
      return s;
    }
    var a=el("a","dk-card"+(u.placeholder?" is-soon":""));
    a.href="unit.html?u="+u.n;
    a.innerHTML='<h3><span class="num">'+num(u.n)+'</span>'+(u.title||"الوحدة "+num(u.n))+'</h3>'+
      '<p>'+(u.lessons&&u.lessons.length?(u.lessons.length===1?'درس واحد':num(u.lessons.length)+' دروس'):'لسه من غير دروس')+(u.placeholder?' · الشكل جاهز، المحتوى لسه':'')+'</p>';
    return a;
  };
  window.dkRenderUnits=function(host,limit){
    var g=el("div","dk-grid");
    D.units.slice(0,limit||D.units.length).forEach(function(u){g.appendChild(window.dkUnitCard(u));});
    host.appendChild(g);
  };
  window.dkNav=function(page){
    var h=document.getElementById("dk-top");
    if(!h)return;
    h.innerHTML='<div class="wrap"><a class="dk-logo" href="index.html"><span class="badge">DK</span>'+
      '<span>DK · Level 1</span></a>'+
      '<nav class="dk-nav">'+
      ['index:الرئيسية','units:الوحدات','exams:الامتحانات','appendix:الملحقات'].map(function(p){
        var s=p.split(":");return '<a href="'+s[0]+'.html" class="'+(page===s[0]?"on":"")+'">'+s[1]+'</a>';
      }).join("")+'</nav>'+
      '<button type="button" class="dk-setbtn" id="dk-setbtn" aria-label="الإعدادات" title="الإعدادات">'+
      '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.9l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.9-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.9.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.9 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1A1.7 1.7 0 0 0 4.6 9a1.7 1.7 0 0 0-.3-1.9l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.9.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.9-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.9V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/></svg>'+
      '<span>Aa</span></button>'+
      '<div class="dk-setpanel" id="dk-setpanel" hidden>'+
      '<button type="button" data-z="-">A−</button><span id="dk-zval">١٠٠٪</span>'+
      '<button type="button" data-z="+">A+</button><button type="button" data-z="0">الأصل</button></div>'+
      '</div>';
    dkSetInit();
  };
  function arNum(n){return String(n).replace(/[0-9]/g,function(d){return '٠١٢٣٤٥٦٧٨٩'[+d]});}
  function dkSetInit(){
    var K='dk_site_zoom';
    var z=Math.min(1.4,parseFloat(localStorage.getItem(K))||1);
    function ap(){document.documentElement.style.zoom=(z===1?'':String(z));var v=document.getElementById('dk-zval');if(v)v.textContent=arNum(Math.round(z*100))+'٪';}
    ap();
    var b=document.getElementById('dk-setbtn'),p=document.getElementById('dk-setpanel');
    if(!b||!p||b.__w)return; b.__w=1;
    b.onclick=function(){p.hidden=!p.hidden;};
    p.querySelectorAll('button').forEach(function(x){
      x.onclick=function(){
        var d=x.getAttribute('data-z');
        if(d==='+')z=Math.min(1.4,z+0.1); else if(d==='-')z=Math.max(0.8,z-0.1); else z=1;
        z=Math.round(z*100)/100;
        try{localStorage.setItem(K,String(z))}catch(e){}
        ap();
      };
    });
  }
})();

/* DK: the adab band sets its colour inline; force DK blue and keep it forced */
(function(){function fix(){var lh=document.getElementById('lhead');if(!lh)return;var cur=getComputedStyle(lh).backgroundColor;if(cur==='rgb(0, 136, 208)')return;lh.style.setProperty('background','#0088D0','important');lh.style.setProperty('background-image','none','important');lh.style.setProperty('color','#fff','important');}
function go(){fix();var lh=document.getElementById('lhead');if(lh&&window.MutationObserver)new MutationObserver(fix).observe(lh,{attributes:true,attributeFilter:['style']});}
if(document.readyState!=='loading')go();else document.addEventListener('DOMContentLoaded',go);})();

/* DK: «صفحة الكتاب» tab — the book's own page inside the lesson (lazy loaded) */
(function(){
  function pagesFor(id){ var out=null; ((window.DK||{}).units||[]).forEach(function(u){(u.lessons||[]).forEach(function(l){ if(l.id===id&&l.pages&&l.pages.length) out=l.pages; });}); return out; }
  function num(n){ return (typeof dkNum==='function')?dkNum(n):String(n); }
  function pad(n){ return ('000'+n).slice(-3); }
  function init(){
    try{
      var id=(location.search.match(/[?&]id=([^&]+)/)||[])[1]; id=id?decodeURIComponent(id):'';
      var pages=pagesFor(id); if(!pages) return;
      var head=document.getElementById('lhead'), player=document.getElementById('player');
      if(!head||!player||document.getElementById('dk-book')) return;
      var tabs=document.createElement('div'); tabs.className='dk-tabs';
      tabs.innerHTML='<button type="button" class="dk-tab on" data-t="content">المحتوى</button><button type="button" class="dk-tab" data-t="book">صفحة الكتاب</button>';
      head.parentNode.insertBefore(tabs, head.nextSibling);
      var box=document.createElement('div'); box.className='dk-book'; box.id='dk-book';
      box.innerHTML='<div class="dk-book-bar"><span class="dk-book-lbl" id="dkb-lbl"></span>'+
        '<button type="button" id="dkb-prev">→ الصفحة السابقة</button><button type="button" id="dkb-next">الصفحة اللي بعدها ←</button>'+
        '<button type="button" id="dkb-zin">تكبير +</button><button type="button" id="dkb-zout">تصغير −</button>'+
        '<a id="dkb-dl" href="#" download>تنزيل الصفحة</a></div>'+
        '<div class="dk-book-stage" id="dkb-stage"><img id="dkb-img" alt="صفحة من كتاب DK" decoding="async"></div>';
      player.parentNode.insertBefore(box, player.nextSibling);
      var i=0, zoom=100;
      var img=box.querySelector('#dkb-img'), lbl=box.querySelector('#dkb-lbl'), st=box.querySelector('#dkb-stage'),
          dl=box.querySelector('#dkb-dl'), pv=box.querySelector('#dkb-prev'), nx=box.querySelector('#dkb-next');
      function src(n){ return 'assets/pages/page-'+pad(n)+'.jpg'; }
      function paint(){
        img.style.width=zoom+'%';
        lbl.textContent='صفحة '+num(pages[i])+' من '+num(pages[pages.length-1]);
        dl.setAttribute('href',src(pages[i])); dl.setAttribute('download','page-'+pad(pages[i])+'.jpg');
        pv.disabled=(i===0); nx.disabled=(i===pages.length-1);
      }
      function show(n){ if(n<0||n>=pages.length) return; i=n; img.src=src(pages[i]); paint(); st.scrollTop=0; }
      function tab(which){
        var onBook=(which==='book');
        box.classList.toggle('on',onBook); player.style.display=onBook?'none':'';
        tabs.querySelectorAll('.dk-tab').forEach(function(b){ b.classList.toggle('on',b.dataset.t===which); });
        if(onBook && !img.getAttribute('src')) show(0);
      }
      tabs.addEventListener('click',function(e){ var b=e.target.closest('.dk-tab'); if(b) tab(b.dataset.t); });
      pv.onclick=function(){ show(i-1); }; nx.onclick=function(){ show(i+1); };
      box.querySelector('#dkb-zin').onclick=function(){ zoom=Math.min(400,zoom+25); paint(); };
      box.querySelector('#dkb-zout').onclick=function(){ zoom=Math.max(50,zoom-25); paint(); };
      if(/[?&]tab=book/.test(location.search)) tab('book'); else paint();
    }catch(e){ window.__dkbook=String(e); }
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',init); else init();
})();
