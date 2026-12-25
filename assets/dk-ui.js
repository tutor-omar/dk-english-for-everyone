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

/* DK: the adab band sets its colour inline; force DK teal and keep it forced */
(function(){function fix(){var lh=document.getElementById('lhead');if(!lh)return;var cur=getComputedStyle(lh).backgroundColor;if(cur==='rgb(15, 118, 110)')return;lh.style.setProperty('background','#0f766e','important');lh.style.setProperty('background-image','none','important');lh.style.setProperty('color','#fff','important');}
function go(){fix();var lh=document.getElementById('lhead');if(lh&&window.MutationObserver)new MutationObserver(fix).observe(lh,{attributes:true,attributeFilter:['style']});}
if(document.readyState!=='loading')go();else document.addEventListener('DOMContentLoaded',go);})();
