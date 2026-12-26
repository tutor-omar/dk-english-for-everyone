(function(){
  var D=window.DK||{units:[]};
  function el(t,c,h){var e=document.createElement(t);if(c)e.className=c;if(h!=null)e.innerHTML=h;return e;}
  var AR=["","١","٢","٣","٤","٥","٦","٧","٨","٩","١٠","١١","١٢","١٣","١٤","١٥","١٦","١٧","١٨","١٩","٢٠"];
  var ARD=['\u0660','\u0661','\u0662','\u0663','\u0664','\u0665','\u0666','\u0667','\u0668','\u0669'];
  function num(n){ if(AR[n])return AR[n]; return String(n).replace(/[0-9]/g,function(d){return ARD[+d];}); }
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
      '<div class="dk-search"><input id="dk-q" type="search" placeholder="دور على درس أو كلمة أو مصطلح" aria-label="بحث"><div class="dk-sres" id="dk-sres"></div></div>'+
      '<button type="button" class="dk-setbtn" id="dk-setbtn" aria-label="الإعدادات" title="الإعدادات">'+
      '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.9l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.9-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.9.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.9 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1A1.7 1.7 0 0 0 4.6 9a1.7 1.7 0 0 0-.3-1.9l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.9.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.9-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.9V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/></svg>'+
      '<span>Aa</span></button>'+
      '<div class="dk-setpanel" id="dk-setpanel" hidden>'+
      '<div class="dk-srow"><span class="dk-sl">التكبير</span>'+
      '<button type="button" data-z="-">A−</button><span id="dk-zval">١٠٠٪</span>'+
      '<button type="button" data-z="+">A+</button><button type="button" data-z="0">الأصل</button></div>'+
      '</div>'+
      '</div>';
    dkSetInit(); dkSearchInit(); dkBurgerInit();
  };
  /* موبايل: زرار قائمة بيفتح كل لينكات النافيجيشن بضغطة واحدة */
  function dkBurgerInit(){
    var h=document.getElementById('dk-top'); if(!h||document.getElementById('dk-burger')) return;
    var nav=h.querySelector('.dk-nav'), setb=h.querySelector('#dk-setbtn'), wrap=h.querySelector('.wrap');
    if(!nav||!wrap) return;
    var b=document.createElement('button');
    b.type='button'; b.id='dk-burger'; b.className='dk-burger';
    b.setAttribute('aria-label','القائمة'); b.setAttribute('aria-expanded','false');
    b.innerHTML='<span></span><span></span><span></span>';
    var panel=document.createElement('div');
    panel.id='dk-menu'; panel.className='dk-menu'; panel.hidden=true;
    panel.innerHTML=[].map.call(nav.querySelectorAll('a'),function(a){
      return '<a href="'+a.getAttribute('href')+'"'+(a.classList.contains('on')?' class="on"':'')+'>'+a.innerHTML+'</a>';
    }).join('');
    wrap.insertBefore(b,setb||null);
    h.appendChild(panel);
    function close(){ panel.hidden=true; panel.classList.remove('open'); b.setAttribute('aria-expanded','false'); b.classList.remove('open'); }
    b.onclick=function(e){ e.stopPropagation(); var open=!panel.classList.contains('open');
      panel.hidden=!open; panel.classList.toggle('open',open);
      b.setAttribute('aria-expanded',String(open)); b.classList.toggle('open',open); };
    panel.addEventListener('click',function(e){ if(e.target.tagName==='A') close(); });
    document.addEventListener('click',function(e){ if(!panel.hidden && !panel.contains(e.target) && e.target!==b && !b.contains(e.target)) close(); });
    document.addEventListener('keydown',function(e){ if(e.key==='Escape') close(); });
  }
  function dkSearchInit(){
    var q=document.getElementById('dk-q'), res=document.getElementById('dk-sres');
    if(!q||!res||q.__w) return; q.__w=1;
    var idx=[];
    ((window.DK||{}).units||[]).forEach(function(u){(u.lessons||[]).forEach(function(l){ idx.push({t:'lesson',id:l.id,title:l.title||l.id,unit:u.n}); });});
    var L=window.DK_LESSONS||{};
    Object.keys(L).forEach(function(id){
      var arr=L[id]||[];
      arr.forEach(function(c,k){
        if(c.t!=='learn') return;
        var txt=String(c.h||'').replace(/<[^>]+>/g,' ').replace(/\s+/g,' ').trim();
        if(!txt) return;
        idx.push({t:'word',id:id,card:k,title:txt.slice(0,70),unit:null});
      });
    });
    function norm(x){ return String(x||'').toLowerCase(); }
    function run(){
      var v=norm(q.value).trim();
      if(v.length<2){ res.classList.remove('on'); res.innerHTML=''; return; }
      var out=idx.filter(function(e){ return norm(e.title).indexOf(v)>=0; }).slice(0,12);
      if(!out.length){ res.innerHTML='<div class="s-e">مفيش نتيجة</div>'; res.classList.add('on'); return; }
      res.innerHTML=out.map(function(e){
        var href='lesson.html?id='+encodeURIComponent(e.id)+(e.t==='word'?('&card='+e.card):'');
        var sub=e.t==='word'?'كلمة · درس '+e.id:('درس · الوحدة '+e.id);
        return '<a href="'+href+'"><span class="s-l">'+e.title+'</span><span class="s-s">'+sub+'</span></a>';
      }).join('');
      res.classList.add('on');
    }
    var tm=null;
    q.addEventListener('input',function(){ clearTimeout(tm); tm=setTimeout(run,140); });
    q.addEventListener('focus',function(){ if(q.value.trim().length>=2) run(); });
    document.addEventListener('click',function(e){ if(!res.contains(e.target)&&e.target!==q) res.classList.remove('on'); });
  }
  function arNum(n){return String(n).replace(/[0-9]/g,function(d){return '٠١٢٣٤٥٦٧٨٩'[+d]});}
  function dkSetInit(){
    var K='dk_site_zoom';
    /* one zoom value, several keys: the legacy settings widget in app.js stores
       LS_KEY+':site_zoom' while the DK header stored 'dk_site_zoom'. Read them
       all and write them all so the two never disagree again. */
    function zkeys(){ var a=[K,'site_zoom'];
      try{ for(var i=0;i<localStorage.length;i++){ var k=localStorage.key(i);
        if(/site_zoom$/.test(k)&&a.indexOf(k)<0) a.push(k); } }catch(e){}
      return a; }
    function zsave(v){ zkeys().forEach(function(k){ try{ localStorage.setItem(k,String(v)); }catch(e){} }); }
    function zread(){ var ks=zkeys(); for(var i=0;i<ks.length;i++){ var v=parseFloat(localStorage.getItem(ks[i])); if(v) return Math.min(1.4,Math.max(.8,v)); } return 1; }
    var z=zread(); zsave(z);
    function ap(){document.documentElement.style.zoom=(z===1?'':String(z));var v=document.getElementById('dk-zval');if(v)v.textContent=arNum(Math.round(z*100))+'٪';}
    ap();
    var b=document.getElementById('dk-setbtn'),p=document.getElementById('dk-setpanel');
    if(!b||!p||b.__w)return; b.__w=1;
    var top=document.getElementById('dk-top');
    if(top&&p.parentNode!==top) top.appendChild(p);
    function shut(){ p.hidden=true; b.setAttribute('aria-expanded','false'); }
    b.setAttribute('aria-expanded','false');
    function place(){
      var vw=document.documentElement.clientWidth;
      if(vw<=760){ p.style.left=''; p.style.right=''; return; }
      var r=b.getBoundingClientRect(), pw=p.offsetWidth||284;
      var right=Math.max(12,Math.min(vw-r.right, vw-12-pw));
      p.style.right=Math.round(right)+'px'; p.style.left='auto';
    }
    b.onclick=function(e){ e.stopPropagation(); var open=p.hidden; p.hidden=!open; b.setAttribute('aria-expanded',String(open)); if(open) place(); };
    window.addEventListener('resize',function(){ if(!p.hidden) place(); });
    p.addEventListener('click',function(e){ e.stopPropagation(); });
    document.addEventListener('click',function(e){ if(!p.hidden && !p.contains(e.target) && !b.contains(e.target)) shut(); });
    document.addEventListener('keydown',function(e){ if((e.key==='Escape'||e.key==='Esc') && !p.hidden) shut(); });
    p.querySelectorAll('button').forEach(function(x){
      x.onclick=function(){
        var d=x.getAttribute('data-z');
        if(d==='+')z=Math.min(1.4,z+0.1); else if(d==='-')z=Math.max(0.8,z-0.1); else z=1;
        z=Math.round(z*100)/100;
        zsave(z);
        ap();
      };
    });
  }
})();

/* DK: the adab band sets its colour inline; force DK blue and keep it forced */
(function(){var busy=false, want=null;
/* Expected band colour for the active theme, measured once on a probe element
   (comparing inline strings is unreliable once var() is involved). */
function expected(){ if(want) return want;
  var p=document.createElement('span');
  p.style.cssText='position:absolute;left:-9999px;top:0;width:1px;height:1px;background:var(--dk-blue,#0088D0)';
  document.body.appendChild(p); want=getComputedStyle(p).backgroundColor; p.remove(); return want; }
function fix(){ var lh=document.getElementById('lhead'); if(!lh||busy) return;
  /* idempotent: stop as soon as the band already paints the theme blue, otherwise
     the MutationObserver below re-fires on its own write and the page locks up. */
  if(getComputedStyle(lh).backgroundColor===expected()) return;
  busy=true;
  try{ lh.style.setProperty('background','var(--dk-blue,#0088D0)','important');
       lh.style.setProperty('background-image','none','important');
       lh.style.setProperty('color','var(--dk-on-blue,#fff)','important'); }
  finally{ busy=false; } }
function go(){fix();var lh=document.getElementById('lhead');if(lh&&window.MutationObserver)new MutationObserver(fix).observe(lh,{attributes:true,attributeFilter:['style']});}
if(document.readyState!=='loading')go();else document.addEventListener('DOMContentLoaded',go);})();

/* DK: tap any exercise image -> full-screen viewer with pinch-zoom, drag and a close button */
(function(){
  function clamp(v,a,b){ return Math.max(a,Math.min(b,v)); }
  document.addEventListener('click',function(e){
    var b=e.target.closest?e.target.closest('.pl-cropbtn'):null;
    if(!b) return;
    var im=b.querySelector('img'); if(!im) return;
    e.preventDefault(); window.dkZoomImg(im.getAttribute('src'), im.alt);
  });
  window.dkZoomImg=function(src,alt){
    var old=document.getElementById('dkzfs'); if(old) old.remove();
    var o=document.createElement('div'); o.id='dkzfs'; o.className='dkzfs';
    o.innerHTML='<div class="dkzfs-bar"><button type="button" class="dkzfs-x" aria-label="قفل الصورة" title="قفل">✕</button></div>'+
      '<div class="dkzfs-stage"><img alt=""></div>';
    var im=o.querySelector('img'); im.src=src; im.alt=alt||'';
    document.body.appendChild(o);
    var prevOverflow=document.body.style.overflow; document.body.style.overflow='hidden';
    document.body.classList.add('dkz-on');
    var z=1, tx=0, ty=0;
    function paint(){ im.style.transform='translate('+tx+'px,'+ty+'px) scale('+z+')'; }
    function shut(){ o.remove(); document.body.style.overflow=prevOverflow; document.body.classList.remove('dkz-on'); document.removeEventListener('keydown',key); }
    function key(e){ if(e.key==='Escape') shut(); }
    o.querySelector('.dkzfs-x').onclick=shut;
    o.addEventListener('click',function(e){ if(e.target===o||e.target.classList.contains('dkzfs-stage')) shut(); });
    document.addEventListener('keydown',key);
    var d0=0,z0=1,px=0,py=0,panning=false;
    function dist(t){ var dx=t[0].clientX-t[1].clientX, dy=t[0].clientY-t[1].clientY; return Math.sqrt(dx*dx+dy*dy); }
    o.addEventListener('touchstart',function(e){
      if(e.touches.length===2){ d0=dist(e.touches); z0=z; panning=false; }
      else if(e.touches.length===1){ panning=true; px=e.touches[0].clientX; py=e.touches[0].clientY; }
    },{passive:true});
    o.addEventListener('touchmove',function(e){
      if(e.touches.length===2&&d0){ e.preventDefault(); z=clamp(z0*dist(e.touches)/d0,1,6); paint(); }
      else if(panning&&e.touches.length===1&&z>1){ e.preventDefault();
        tx+=e.touches[0].clientX-px; ty+=e.touches[0].clientY-py;
        px=e.touches[0].clientX; py=e.touches[0].clientY; paint(); }
    },{passive:false});
    o.addEventListener('touchend',function(e){ if(!e.touches.length){ d0=0; panning=false; if(z<=1.02){ z=1; tx=0; ty=0; paint(); } } });
    o.addEventListener('wheel',function(e){ e.preventDefault(); z=clamp(z*(e.deltaY<0?1.12:0.89),1,6); if(z<=1.02){z=1;tx=0;ty=0;} paint(); },{passive:false});
    o.addEventListener('dblclick',function(e){ e.preventDefault(); z=z>1.02?1:2.4; tx=0; ty=0; paint(); });
  };
})();

/* DK: «صفحة الكتاب» — book page in a LEFT PANEL (was a tab) + full-screen reader */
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

      var tabs=null;

      var pane=document.createElement('aside'); pane.className='dk-bk-pane'; pane.id='dk-book';
      pane.innerHTML='<div class="dk-bk-head"><b style="flex:1 1 auto;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;text-align:start">صفحة الكتاب</b>'+
        '<button type="button" class="dk-ico" id="dkb-zout" aria-label="تصغير">−</button>'+
        '<button type="button" class="dk-ico" id="dkb-zin" aria-label="تكبير">+</button>'+
        '<button type="button" class="dk-ico" id="dkb-openfs" aria-label="ملء الشاشة">⤢</button>'+
        '<a class="dk-ico" id="dkb-dl" href="#" download aria-label="تنزيل الصفحة">⤓</a>'+
        '<button type="button" class="dk-bk-x" id="dkb-x" aria-label="إغلاق">✕</button></div>'+
        '<div class="dk-book-bar"><button type="button" id="dkb-prev" aria-label="الصفحة السابقة">‹ السابقة</button>'+
        '<span class="dk-book-lbl" id="dkb-lbl"></span>'+
        '<button type="button" id="dkb-next" aria-label="الصفحة اللي بعدها">التالية ›</button></div>'+
        '<style>@keyframes dkb-shine{0%{background-position:200% 0}100%{background-position:-200% 0}}@keyframes dkb-spin{to{transform:rotate(360deg)}}'+
        '.dk-bk-load{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;'+
        'background:linear-gradient(100deg,#eef3f7 30%,#f9fcfe 50%,#eef3f7 70%);background-size:200% 100%;animation:dkb-shine 1.4s linear infinite;'+
        'color:#44607a;font-weight:800;font-size:15px;text-align:center;padding:20px}'+
        '.dk-bk-load i{width:26px;height:26px;border-radius:50%;border:3px solid #cfe0ee;border-top-color:#0069A8;display:block;animation:dkb-spin .9s linear infinite}'+
        '.dk-bk-load small{font-weight:600;font-size:13px;color:#6b8399}'+
        '@media (max-width:999px){'+
          'html body .dk-bk-pane{height:auto !important;max-height:100vh !important;top:0 !important;bottom:auto !important}'+
          'html body .dk-bk-pane .dk-book-stage{flex:0 0 auto !important;height:auto !important;max-height:none !important;display:block !important;overflow:visible !important}'+
          'html body .dk-bk-pane .dk-book-stage img{width:100% !important;height:auto !important;max-height:none !important;max-width:none !important;object-fit:contain !important}'+
        '}</style>'+
        '<div class="dk-book-stage" id="dkb-stage" style="position:relative"><img id="dkb-img" alt="صفحة من كتاب DK" decoding="async">'+
        '<div class="dk-bk-load" id="dkb-load"><i></i><span>بتحمّل صفحة الكتاب…</span><small>الصورة كبيرة، ثانية وتظهر</small></div></div>';
      document.body.appendChild(pane);

      var rail=document.createElement('button'); rail.type='button'; rail.className='dk-bk-rail';
      rail.innerHTML='صفحة الكتاب'; rail.setAttribute('aria-label','افتح صفحة الكتاب');
      document.body.appendChild(rail); document.body.classList.add('has-rail');

      /* ---- full-screen reader ---- */
      var fs=document.createElement('div'); fs.className='dk-bk-fs'; fs.id='dkb-fs'; fs.hidden=true;
      fs.innerHTML='<div class="dk-fs-top"><span class="dk-fs-lbl" id="dkfs-lbl"></span>'+
        '<button type="button" class="dk-fs-x" id="dkfs-x" aria-label="إغلاق ملء الشاشة">✕</button></div>'+
        '<button type="button" class="dk-fs-nav dk-fs-prev" id="dkfs-prev" aria-label="الصفحة السابقة">‹</button>'+
        '<button type="button" class="dk-fs-nav dk-fs-next" id="dkfs-next" aria-label="الصفحة اللي بعدها">›</button>'+
        '<div class="dk-fs-stage" id="dkfs-stage"><img id="dkfs-img" alt="صفحة من كتاب DK" decoding="async"></div>'+
        '<div class="dk-fs-tip">اسحب بإصبعين للتكبير · دوس مرتين للتكبير</div>';
      document.body.appendChild(fs);

      var i=0, zoom=100;
      var img=pane.querySelector('#dkb-img'), lbl=pane.querySelector('#dkb-lbl'), st=pane.querySelector('#dkb-stage'),
          dl=pane.querySelector('#dkb-dl'), pv=pane.querySelector('#dkb-prev'), nx=pane.querySelector('#dkb-next');
      var fsi=fs.querySelector('#dkfs-img'), fsl=fs.querySelector('#dkfs-lbl'),
          fst=fs.querySelector('#dkfs-stage'), fpv=fs.querySelector('#dkfs-prev'), fnx=fs.querySelector('#dkfs-next');
      function srcSmall(n){ return 'assets/pages/w1200/page-'+pad(n)+'.webp?v=261'; }
      function srcBig(n){ return 'assets/pages/page-'+pad(n)+'.jpg?v=101'; }
      function paint(){
        img.style.maxWidth=zoom+'%';
        lbl.textContent='صفحة '+num(pages[i]);
        dl.setAttribute('href',srcBig(pages[i])); dl.setAttribute('download','page-'+pad(pages[i])+'.jpg');
        pv.disabled=(i===0); nx.disabled=(i===pages.length-1);
        fsl.textContent='صفحة '+num(pages[i])+' · '+num(i+1)+' من '+num(pages.length);
        fpv.disabled=(i===0); fnx.disabled=(i===pages.length-1);
      }
      var loadEl=pane.querySelector('#dkb-load');
      function prefetch(k){ [k+1,k-1].forEach(function(j){ if(j>=0&&j<pages.length){ var im=new Image(); im.decoding='async'; im.src=srcSmall(pages[j]); } }); }
      function show(n){ if(n<0||n>=pages.length) return; i=n;
        if(loadEl){ loadEl.style.display='flex'; loadEl.innerHTML='<i></i><span>بتحمّل صفحة الكتاب…</span><small>الصورة كبيرة، ثانية وتظهر</small>'; }
        img.style.visibility='hidden'; img.dataset.fb=''; st.style.minHeight='62vh';
        img.onload=function(){ if(loadEl) loadEl.style.display='none'; img.style.visibility=''; st.style.minHeight=''; prefetch(i); };
        img.onerror=function(){ if(img.dataset.fb!=='1'){ img.dataset.fb='1'; img.src=srcBig(pages[i]); return; }
          if(loadEl){ loadEl.innerHTML='<span>الصفحة مش راضية تتحمّل. اضغط «التالية» وحاول تاني.</span>'; } };
        img.src=srcSmall(pages[i]);
        fsi.src=srcBig(pages[i]);
        reset(); paint(); st.scrollTop=0; }
      function open(on){
        document.body.classList.toggle('bk-open',on);
        if(tabs) tabs.querySelectorAll('.dk-tab').forEach(function(b){ b.classList.toggle('on', on?b.dataset.t==='book':b.dataset.t==='content'); });
        if(on && !img.getAttribute('src')) show(0);
        try{ localStorage.setItem('dk_bk', on?'1':'0'); }catch(e){}
      }
      rail.onclick=function(){ open(true); };
      window.__dkOpenBook=function(page){ open(true); var k=pages.indexOf(+page); if(k>=0) show(k); };
      pane.querySelector('#dkb-x').onclick=function(){ open(false); dkStopAudio(); };
      pv.onclick=function(){ show(i-1); }; nx.onclick=function(){ show(i+1); };
      pane.querySelector('#dkb-zin').onclick=function(){ zoom=Math.min(400,zoom+25); paint(); };
      pane.querySelector('#dkb-zout').onclick=function(){ zoom=Math.max(50,zoom-25); paint(); };

      /* ---- pan / pinch / double-tap in full screen ---- */
      var z=1, tx=0, ty=0;
      function apply(){ fsi.style.transform='translate('+tx+'px,'+ty+'px) scale('+z+')'; }
      function clampPan(){
        if(z<=1){ z=1; tx=0; ty=0; return; }
        var r=fst.getBoundingClientRect();
        var mx=Math.max(0,(fsi.clientWidth*z-r.width)/2), my=Math.max(0,(fsi.clientHeight*z-r.height)/2);
        tx=Math.max(-mx,Math.min(mx,tx)); ty=Math.max(-my,Math.min(my,ty));
      }
      function reset(){ z=1; tx=0; ty=0; apply(); }
      function zoomAt(f, cx, cy){
        var nz=Math.max(1,Math.min(6,z*f));
        if(nz===z) return;
        var r=fst.getBoundingClientRect();
        var ox=cx-(r.left+r.width/2), oy=cy-(r.top+r.height/2);
        tx=tx-(ox*(nz/z-1)); ty=ty-(oy*(nz/z-1)); z=nz;
        clampPan(); apply();
      }
      var pts={}, n=0, d0=0, z0=1, sx=0, sy=0, tx0=0, ty0=0, lastTap=0, lastX=0, lastY=0;
      function ptCount(){ return Object.keys(pts).length; }
      function dist(){ var k=Object.keys(pts); if(k.length<2) return 0;
        var a=pts[k[0]], b=pts[k[1]]; return Math.hypot(a.x-b.x,a.y-b.y); }
      fst.addEventListener('pointerdown',function(e){
        if(e.pointerType==='mouse'&&e.button!==0) return;
        try{ fst.setPointerCapture(e.pointerId); }catch(err){}
        pts[e.pointerId]={x:e.clientX,y:e.clientY}; n=ptCount();
        if(n===1){ sx=e.clientX; sy=e.clientY; tx0=tx; ty0=ty; }
        if(n===2){ d0=dist(); z0=z; }
      });
      fst.addEventListener('pointermove',function(e){
        if(!pts[e.pointerId]) return;
        pts[e.pointerId]={x:e.clientX,y:e.clientY};
        if(ptCount()>=2){
          if(!d0){ d0=dist(); z0=z; return; }
          var d=dist(); if(d0>0){ var f=d/d0; var k=Object.keys(pts);
            zoomAt(z0*f/z, (pts[k[0]].x+pts[k[1]].x)/2, (pts[k[0]].y+pts[k[1]].y)/2); }
          e.preventDefault(); return;
        }
        if(z>1){ tx=tx0+(e.clientX-sx); ty=ty0+(e.clientY-sy); clampPan(); apply(); e.preventDefault(); }
      });
      function up(e){
        var had=pts[e.pointerId]; if(!had) return;
        var dx=e.clientX-sx, dy=e.clientY-sy;
        delete pts[e.pointerId];
        if(ptCount()<2) d0=0;
        if(ptCount()===0){
          if(z<=1.02){
            reset();
            if(Math.abs(dx)>55&&Math.abs(dx)>Math.abs(dy)*1.4){ show(i+(dx<0?1:-1)); return; }
            var now=Date.now();
            if(now-lastTap<320&&Math.abs(e.clientX-lastX)<26&&Math.abs(e.clientY-lastY)<26){ zoomAt(2.4,e.clientX,e.clientY); lastTap=0; return; }
            lastTap=now; lastX=e.clientX; lastY=e.clientY;
          }
        }
      }
      fs.addEventListener('keydown',function(e){ if(e.key==='Escape') dkStopAudio(); });
      fst.addEventListener('pointerup',up); fst.addEventListener('pointercancel',up);
      fst.addEventListener('wheel',function(e){ if(!fs.hidden){ e.preventDefault(); zoomAt(e.deltaY<0?1.12:0.89, e.clientX, e.clientY); } },{passive:false});
      fst.addEventListener('dblclick',function(e){ e.preventDefault(); if(z>1.02) reset(); else zoomAt(2.4,e.clientX,e.clientY); });

      function fsOpen(on){
        fs.hidden=!on; document.body.classList.toggle('bk-fs-on',on);
        if(on){ if(!fsi.getAttribute('src')) fsi.src=src(pages[i]); reset(); paint(); }
      }
      pane.querySelector('#dkb-openfs').onclick=function(){ fsOpen(true); };
      fs.querySelector('#dkfs-x').onclick=function(){ fsOpen(false); dkStopAudio(); };
      fpv.onclick=function(){ show(i-1); }; fnx.onclick=function(){ show(i+1); };
      document.addEventListener('keydown',function(e){
        if(fs.hidden) return;
        if(e.key==='Escape') fsOpen(false);
        else if(e.key==='ArrowLeft') show(i+1);
        else if(e.key==='ArrowRight') show(i-1);
      });

      var scrim=document.createElement('div'); scrim.className='dk-bk-scrim'; document.body.appendChild(scrim);
      scrim.onclick=function(){ open(false); };

      var want=/[?&]bk=1/.test(location.search);
      if(!want){ try{ want=localStorage.getItem('dk_bk')==='1'; }catch(e){} }
      open(want);
      if(/[?&]fs=1/.test(location.search)) fsOpen(true);
    }catch(e){ window.__dkbook=String(e); }
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',init); else init();
})();

/* DK: lesson parts bar — sticky chips, one chip per real lesson section */
(function(){
  function txt(html){ var d=document.createElement('div'); d.innerHTML=html||''; return (d.textContent||'').replace(/\s+/g,' ').trim(); }
  function short(raw,idx,used){
    var t=txt(raw);
    t=String(t).replace(/<[^>]*>/g,' ').replace(/&nbsp;/g,' ').replace(/\s+/g,' ').trim();
    t=t.replace(/^\s*\d+(?:\.\d+)?\s*[—–\-]\s*/,'').trim();
    t=t.replace(/\(صفحة[^)]*\)/g,' ').replace(/صفحة\s*[٠-٩0-9]+/g,' ').replace(/\s+/g,' ').trim();
    var arRuns=(t.match(/[\u0600-\u06FF][\u0600-\u06FF\s،:.\-]*/g)||[]).map(function(x){return x.trim();}).filter(function(x){return x.length>1;});
    var enRuns=(t.match(/[A-Za-z][A-Za-z0-9'’\s,.:\-]*/g)||[]).map(function(x){return x.trim();}).filter(function(x){return x.length>1;});
    arRuns.sort(function(a,b){return b.length-a.length;});
    enRuns.sort(function(a,b){return b.length-a.length;});
    var MAP=[[/cross out/i,'اشطب الغلط'],[/further examples/i,'أمثلة إضافية'],
             [/negative/i,'النفي'],[/questions?/i,'الأسئلة'],[/key language/i,'مفاتيح لغوية'],
             [/vocabulary/i,'مفردات'],[/fill (?:in )?the gaps/i,'كمّل الفراغ'],
             [/answer the questions/i,'جاوب'],[/listen/i,'اسمع'],[/checklist|review|مراجعة/i,'مراجعة'],
             [/writing/i,'كتابة'],[/speaking/i,'كلام'],[/reading/i,'قراءة'],[/pronunciation/i,'نطق']];
    function ARD(v){ return String(v).replace(/[0-9]/g,function(d){return '٠١٢٣٤٥٦٧٨٩'[+d]}); }
    var lab='';
    for(var mi=0;mi<MAP.length;mi++){ if(MAP[mi][0].test(t)){ lab=MAP[mi][1]; break; } }
    if(!lab) lab=arRuns[0]||'';
    if(!lab && idx===0) lab='مقدمة';
    if(!lab) lab='جزء '+ARD(idx+1);
    if(idx===0 && !used[lab]) lab='مقدمة';
    if(lab.length>20) lab=lab.slice(0,19).replace(/[\s،,.\-]+$/,'')+'…';
    if(used[lab]){ var n=2; while(used[lab+' '+n]) n++; lab=lab+' '+ARD(n); }
    used[lab]=1;
    return lab;
  }
  function init(){
    try{
      var player=document.getElementById('player'); if(!player) return;
      if(!window.__plLen||!window.__plJump||!window.__plStep){ setTimeout(init,250); return; }
      var S=window.__plStep()||[], N=S.length; if(!N) return;
      var secs=[]; for(var i=0;i<N;i++) if(S[i]&&S[i].t==='section') secs.push(i);
      if(secs.length<2) return;
      var used={}, parts=secs.map(function(k,j){
        return {k:k, label:short(S[k].h||('جزء '+(j+1)), j===0?0:1, used)};
      });
      var host=document.createElement('nav'); host.className='dk-parts'; host.id='dk-parts';
      var row=''; /* شريحة صفحة الكتاب بتتحط الأول في آخر الدالة */
      for(var q=0;q<parts.length;q++) row+='<button type="button" class="dk-pc" data-k="'+parts[q].k+'">'+parts[q].label+'</button>';
      /* لعبة الكلمات بقت كارت حقيقي جوه كارت النهاية — مفيش شريحة هنا */
      row='<button type="button" class="dk-pc dk-bk-chip" id="dk-bk-chip">صفحة الكتاب</button>'+row;
      host.innerHTML='<div class="dk-prow" id="dk-prow">'+row+'</div>';
      player.parentNode.insertBefore(host,player);
      try{ var pr=host.querySelector('#dk-prow');
        if(pr){ var m='linear-gradient(to right,transparent 0,#000 18px,#000 calc(100% - 18px),transparent 100%)';
          pr.style.paddingInline='14px'; pr.style.scrollPaddingInline='14px';
          pr.style.webkitMaskImage=m; pr.style.maskImage=m; } }catch(e){}

      var lesson=(location.search.match(/[?&]id=([^&]+)/)||[])[1]||'';
      var KEY='dk_seen_'+lesson, seen={};
      try{ seen=JSON.parse(localStorage.getItem(KEY)||'{}'); }catch(e){ seen={}; }
      var chips=[].slice.call(host.querySelectorAll('.dk-pc[data-k]'));
      var lastI=-1, lastP=-1;
      function partOf(i){ var p=0; for(var q=0;q<parts.length;q++) if(i>=parts[q].k) p=q; return p; }
      function paint(){
        var cur=window.__plIdx?window.__plIdx():0;
        var p=partOf(cur);
        if(cur!==lastI){ lastI=cur; seen[cur]=1; try{ localStorage.setItem(KEY,JSON.stringify(seen)); }catch(e){} }
        if(p!==lastP){ lastP=p;
          chips.forEach(function(b,k){ b.classList.toggle('on',k===p); b.setAttribute('aria-current',k===p?'true':'false'); });
          /* scroll the chip row sideways only: scrollIntoView also scrolls the
             page vertically, which pushed the header off screen at 130% zoom */
          var cb=chips[p];
          if(cb){ try{ var box=cb.parentNode;
            if(box&&box.scrollWidth>box.clientWidth){ box.scrollLeft=cb.offsetLeft-box.clientWidth/2+cb.clientWidth/2; } }catch(e){} }
        }
      }
      chips.forEach(function(b){
        b.onclick=function(){ var k=+b.dataset.k, cur=window.__plIdx?window.__plIdx():0; if(k!==cur) window.__plJump(k-cur); paint(); };
      });
      var bkc=host.querySelector('#dk-bk-chip');
      if(bkc) bkc.onclick=function(){ var r=document.querySelector('.dk-bk-rail'); if(r) r.click(); };
      paint(); setInterval(paint,300);
    }catch(e){ window.__dkparts=String(e); }
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',init); else init();
})();

/* DK: keep --dk-head in sync with the real header height (search row makes it taller) */
(function(){
  function sync(){ var h=document.querySelector('.dk-top'); if(!h) return; var v=Math.round(h.getBoundingClientRect().height); if(v>20) document.documentElement.style.setProperty('--dk-head', v+'px'); }
  function go(){ sync(); window.addEventListener('resize',sync); window.addEventListener('load',sync); setTimeout(sync,600); }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',go); else go();
})();

/* وقف الصوت لما أي طبقة تتقفل (صفحة الكتاب / ملء الشاشة / الهينت) */
function dkStopAudio(){ try{ if(window.__dkStopAudio) window.__dkStopAudio(); }catch(e){} }

/* ===== UX-A: شريط سفلي ثابت + أرقام عربية ===== */
(function(){
  function arDigits(t){ return t.replace(/[0-9]/g,function(d){ return '\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669'[+d]; }); }
  var SEL='.num,.dk-num,.unit-num,.u-num,.dk-un-n,#plmeta .pm-n,.pl-count,.dk-book-lbl,.dk-pg,.lh-n';
  function fixNums(){
    document.querySelectorAll(SEL).forEach(function(e){
      if(e.dataset.dknum) return;
      if(e.closest('[dir="ltr"]')) return;
      var t=e.textContent; if(!/[0-9]/.test(t)) { return; }
      e.textContent=arDigits(t); e.dataset.dknum='1';
    });
  }
  function counterText(){
    var m=document.querySelector('#plmeta .pm-n'); if(m&&m.textContent.trim()) return m.textContent.trim();
    var c=document.querySelector('.pl-count'); if(c){ var t=c.textContent.replace(/\s+/g,' ').trim(); return t?('كارت '+t):''; }
    return '';
  }
  function tick(){
    var bar=document.querySelector('body > .pl-nav');
    var modal=document.querySelector('.dwg,.dk-sheet,.pl-review,#bkopen,.dk-bkopen');
    document.body.classList.toggle('dk-modal',!!modal);
    if(modal&&bar){ bar.style.setProperty('display','none','important'); }
    else if(bar){ bar.style.removeProperty('display'); }
    if(!bar) { fixNums(); return; }
    var c=bar.querySelector('.dk-nc');
    if(!c){ c=document.createElement('span'); c.className='dk-nc'; var n=bar.querySelector('.pl-next'); bar.insertBefore(c,n||null); }
    var t=counterText(); if(t&&c.textContent!==t) c.textContent=t;
    fixNums();
  }
  if(!window.__dkUxOpt){ window.__dkUxOpt=1;
    document.addEventListener('click',function(e){
      var b=e.target&&e.target.closest?e.target.closest('.pl-opt'):null; if(!b) return;
      if(b.disabled) return;
      b.classList.add('sel');
      setTimeout(function(){ b.classList.remove('sel'); },520);
      setTimeout(function(){ if(b.classList.contains('wrong')) b.classList.add('dk-wrong'); },560);
    },true);
  }
  if(!window.__dkUxA){ window.__dkUxA=1; setInterval(tick,150); document.addEventListener('DOMContentLoaded',tick);
    try{ new MutationObserver(function(){ try{ tick(); }catch(e){} }).observe(document.body,{childList:true,subtree:true}); }catch(e){}
  }
})();

/* ===== UX-B ===== */
(function(){
  var A='\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669';
  function toAscii(x){ return String(x||'').replace(/[\u0660-\u0669]/g,function(d){return String(A.indexOf(d));}); }
  function toNum(x){ var n=parseInt(toAscii(x).replace(/[^0-9]/g,''),10); return isNaN(n)?0:n; }
  function rd(k){ try{ return JSON.parse(localStorage.getItem(k)||'null'); }catch(e){ return null; } }
  function wr(k,v){ try{ localStorage.setItem(k,JSON.stringify(v)); }catch(e){} }
  var top=document.querySelector('.dk-top');
  function head(){ if(!top) return; document.documentElement.style.setProperty('--dk-head',top.offsetHeight+'px'); }
  function onScroll(){ document.body.classList.toggle('dk-scrolled',(window.pageYOffset||0)>56); head(); }
  if(top){ window.addEventListener('scroll',onScroll,{passive:true}); window.addEventListener('resize',head);
    setTimeout(onScroll,200); setTimeout(head,900); }
  var player=document.getElementById('player');
  if(player&&player.getAttribute('data-lesson')){
    setInterval(function(){
      var cnt=document.querySelector('.pl-count'); if(!cnt) return;
      var sp=cnt.querySelectorAll('span'); if(sp.length<3) return;
      var c=toNum(sp[0].textContent), tt=toNum(sp[2].textContent); if(!c||!tt) return;
      var id=player.getAttribute('data-lesson'), key=id+'|'+c;
      if(window.__dkLastKey===key) return; window.__dkLastKey=key;
      var tag=document.querySelector('#l-tags span'), un=toNum(tag?tag.textContent:'');
      var ttl=document.getElementById('l-title');
      wr('dk_last',{id:id,unit:un,title:ttl?ttl.textContent:'',card:c,total:tt,ts:Date.now()});
      if(un){ var m=rd('dk_units')||{}; if(!m[un]){ m[un]=Date.now(); wr('dk_units',m); } }
    },900);
  }
  document.addEventListener('click',function(e){
    var b=e.target&&e.target.closest?e.target.closest('#plhint'):null; if(!b) return;
    setTimeout(function(){
      var hb=document.getElementById('plhintbody');
      if(!hb||hb.hidden){ dkStopAudio(); return; }
      var bar=document.querySelector('body > .pl-nav'), bh=bar?bar.offsetHeight:0;
      var r=hb.getBoundingClientRect(), lim=window.innerHeight-bh-12;
      if(r.bottom>lim){ window.scrollBy(0,Math.min(r.bottom-lim+10,Math.max(0,r.top-64))); }
    },140);
  },false);
  document.addEventListener('click',function(e){
    var a=e.target&&e.target.closest?e.target.closest('.pl-croplink'):null; if(!a) return;
    e.preventDefault(); var pg=a.getAttribute('data-page');
    if(window.__dkOpenBook) window.__dkOpenBook(pg);
  },false);
  function soonChips(){
    document.querySelectorAll('.dk-nav a').forEach(function(a){
      var h=a.getAttribute('href')||'';
      if(h==='appendix.html'&&!a.querySelector('.soon')){
        var s=document.createElement('span'); s.className='soon'; s.textContent='\u0642\u0631\u064a\u0628'; a.appendChild(s);
      }
    });
  }
  soonChips(); document.addEventListener('DOMContentLoaded',soonChips); setTimeout(soonChips,400);
  function home(){
    if(document.body.getAttribute('data-page')!=='home') return;
    var D=window.DK||{units:[]};
    var last=rd('dk_last'), units=rd('dk_units')||{};
    var live=(D.units||[]).filter(function(u){return !u.soon;});
    var total=live.length, started=Object.keys(units).length;
    var prog=document.querySelector('.dk-prog i');
    if(prog){ prog.style.width=Math.min(100,Math.round(started/Math.max(1,total)*100))+'%'; }
    var bar=document.querySelector('.dk-prog');
    if(bar&&bar.nextElementSibling){ bar.nextElementSibling.textContent='بدأت '+dkNum(started)+' من '+dkNum(total)+' وحدة'; }
    var hero=document.querySelector('.dk-hero'); if(!hero) return;
    var sec=document.createElement('section'); sec.className='dk-sec dk-cont-sec';
    var href,t1,t2;
    if(last&&last.id){
      href='lesson.html?id='+encodeURIComponent(last.id)+'&card='+Math.max(0,(last.card||1)-1);
      t1='الوحدة '+(last.unit?dkNum(last.unit):'')+(last.title?' · <span dir="ltr" style="unicode-bidi:isolate;display:inline-block">'+last.title+'</span>':'');
      t2='واقف عند كارت '+dkNum(last.card)+' من '+dkNum(last.total);
    } else {
      var u0=live[0]||{}, l0=(u0.lessons||[])[0]||{};
      href=l0.id?('lesson.html?id='+encodeURIComponent(l0.id)):'units.html';
      t1='الوحدة '+dkNum(u0.n||1)+(u0.title?' · <span dir="ltr" style="unicode-bidi:isolate;display:inline-block">'+u0.title+'</span>':'');
      t2='لسه ما بدأتش — ابدأ من أول وحدة.';
    }
    sec.innerHTML='<h2>كمّل من هنا</h2><a class="dk-card dk-cont" href="'+href+'"><span class="dk-cont-t">'+t1+'<small>'+t2+'</small></span><span class="dk-btn">كمّل الدرس</span></a>';
    hero.insertAdjacentElement('afterend',sec);
  }
  if(document.readyState!=='loading') home(); else document.addEventListener('DOMContentLoaded',home);
})();

/* ===== UX-C: صوت — ٣ سرعات + أعد الجملة + تمييز الجملة اللي بتتسمع ===== */
(function(){
  function segs(key){ var m=(window.DK_AUDIO_SEG||{})[key]; return (m&&m.length)?m:[0]; }
  function idxAt(key,t){ var S=segs(key), i=0; for(var k=0;k<S.length;k++){ if(t>=S[k]) i=k; } return i; }
  function linesOf(card){
    var q=card.querySelectorAll('.bi-qe'); if(q.length) return [].slice.call(q);
    var box=card.querySelector('.pl-text'); if(!box) return [];
    var out=[];
    [].forEach.call(box.querySelectorAll('*'),function(e){
      if(e.children.length) return;
      var s=(e.textContent||'').trim(); if(s.length<2) return;
      var en=(s.match(/[A-Za-z]/g)||[]).length, ar=(s.match(/[\u0600-\u06FF]/g)||[]).length;
      if(en>ar) out.push(e);
    });
    return out;
  }
  var card=null, lines=[], key='', last=-2;
  function paint(){
    var c=document.getElementById('plc');
    document.querySelectorAll('.pl-audio .pl-row').forEach(function(r){
      if(r.querySelector('.dk-rep')) return;
      var b=document.createElement('button');
      b.type='button'; b.className='dk-rep'; b.textContent='\u21ba \u0623\u0639\u062f \u0627\u0644\u062c\u0645\u0644\u0629';
      var sp=r.querySelector('.pl-spds'); if(sp) r.insertBefore(b,sp); else r.appendChild(b);
    });
    if(!c) return;
    var a=window.__plAudio?window.__plAudio():null; if(!a) return;
    var k=c._aid||'';
    if(c!==card||k!==key){ card=c; key=k; lines=linesOf(c); last=-2; }
    if(!key||!lines.length) return;
    var playing=!a.paused&&!a.ended;
    if(!playing){ if(last!==-1){ last=-1; lines.forEach(function(e){ e.classList.remove('dk-hl'); }); } return; }
    var S=segs(key), i=idxAt(key,a.currentTime||0);
    if(i===last) return; last=i;
    var one=(S.length===lines.length);
    lines.forEach(function(e,j){ e.classList.toggle('dk-hl', one? j===i : lines.length===1); });
  }
  setInterval(paint,220);
  document.addEventListener('click',function(e){
    var b=e.target&&e.target.closest?e.target.closest('.dk-rep'):null; if(!b) return;
    var c=document.getElementById('plc'), a=window.__plAudio?window.__plAudio():null;
    if(!c||!a) return;
    var S=segs(c._aid), i=idxAt(c._aid,a.currentTime||0);
    try{ a.currentTime=S[i]||0; }catch(err){}
    var pr=a.play(); if(pr&&pr.catch) pr.catch(function(){});
  },false);
})();
