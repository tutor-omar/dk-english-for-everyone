/* DK — real progress: reads the player's own saved state (whatever key it uses),
   fills the home strip, marks finished lessons on the units page, and offers
   «كمّل من حيث وقفت». No new storage format, no server. */
(function(){
  'use strict';
  function ARD(v){ return String(v).replace(/[0-9]/g,function(d){return '٠١٢٣٤٥٦٧٨٩'[+d]}); }
  function readDone(){
    var done={}, L=window.localStorage;
    try{
      for(var i=0;i<L.length;i++){
        var k=L.key(i); if(!k) continue;
        var v=L.getItem(k); if(!v||v.charAt(0)!=='{') continue;
        var o; try{ o=JSON.parse(v); }catch(e){ continue; }
        if(o&&o.done&&typeof o.done==='object'){ for(var id in o.done){ if(o.done[id]) done[id]=1; } }
      }
    }catch(e){}
    return done;
  }
  function lessons(){
    var out=[]; ((window.DK||{}).units||[]).forEach(function(u){ (u.lessons||[]).forEach(function(l){ out.push({unit:u,lesson:l}); }); });
    return out;
  }
  function last(){ try{ return localStorage.getItem('dk.last')||''; }catch(e){ return ''; } }
  function findLesson(id){ var all=lessons(); for(var i=0;i<all.length;i++) if(all[i].lesson.id===id) return all[i]; return null; }

  function home(){
    var sec=[].slice.call(document.querySelectorAll('.dk-sec')).filter(function(s){ return /تقدمك في الكتاب/.test(s.textContent); })[0];
    if(!sec) return;
    var all=lessons(), done=readDone();
    var nDone=all.filter(function(x){ return done[x.lesson.id]; }).length;
    var n=all.length;
    var bar=sec.querySelector('.dk-prog i'); if(bar) bar.style.width=(n?Math.round(nDone/n*100):0)+'%';
    var sub=sec.querySelector('.sub');
    var lastId=last(), l=lastId?findLesson(lastId):null;
    if(sub){
      if(!n) sub.textContent='الوحدات بتتضاف واحدة واحدة.';
      else if(!nDone) sub.innerHTML='أنت في درس <b>'+ARD(nDone+1)+'</b> من <b>'+ARD(n)+'</b>'+(l?' · آخر درس فتحته: <b>'+l.lesson.title+'</b>':'');
      else sub.innerHTML='خلّصت <b>'+ARD(nDone)+'</b> من <b>'+ARD(n)+'</b> درس'+(l?' · آخر درس: <b>'+l.lesson.title+'</b>':'');
    }
    if(!document.getElementById('dk-resume') && l){
      var a=document.createElement('a');
      a.id='dk-resume'; a.className='dk-btn'; a.href='lesson.html?id='+encodeURIComponent(l.lesson.id);
      a.textContent='▶ كمّل من حيث وقفت — '+l.lesson.title;
      a.style.cssText='display:inline-block;margin-top:12px;text-decoration:none';
      sec.appendChild(a);
    }
  }

  function units(){
    var host=document.getElementById('dk-units'); if(!host) return;
    var done=readDone(), lastId=last();
    var allL=lessons(), lastL=lastId?findLesson(lastId):null;
    function unitState(n){
      var ls=allL.filter(function(x){ return x.unit.n===n; });
      var d=ls.filter(function(x){ return done[x.lesson.id]; }).length;
      if(ls.length && d===ls.length) return 'done';
      if(lastL && lastL.unit.n===n) return 'here';
      if(d>0) return 'here';
      return '';
    }
    host.querySelectorAll('a[href*="unit.html?u="]').forEach(function(a){
      if(a.querySelector('.dk-done')||a.querySelector('.dk-here')) return;
      var m2=/u=(\d+)/.exec(a.getAttribute('href')); if(!m2) return;
      var st=unitState(+m2[1]); if(!st) return;
      var t2=document.createElement('span'); t2.className=(st==='done'?'dk-done':'dk-here');
      t2.textContent=(st==='done'?'✓ خلصت':'إنت هنا');
      t2.style.cssText='margin-inline-start:8px;font-size:12px;font-weight:800;color:'+(st==='done'?'var(--dk-ok,#009880)':'var(--dk-blue-d,#0069A8)');
      /* الحالة بتتحط تحت العنوان مش جواه — عشان عنوان الوحدة ما يتقسمش على سطرين */
      var host2=a.querySelector('.dk-cardsub')||a.querySelector('p')||a.querySelector('h3')||a;
      host2.appendChild(t2);
    });
    host.querySelectorAll('a[href*="lesson.html?id="]').forEach(function(a){
      var m=/id=([^&]+)/.exec(a.getAttribute('href')); if(!m) return;
      var id=decodeURIComponent(m[1]);
      if(a.querySelector('.dk-done')) return;
      if(done[id]){
        var t=document.createElement('span'); t.className='dk-done'; t.textContent=' ✓ خلصت';
        t.style.cssText='margin-inline-start:8px;font-size:.82em;font-weight:800;color:var(--dk-ok,#009880)';
        a.appendChild(t); a.style.opacity='.85';
      }
      if(id===lastId){
        var b=document.createElement('span'); b.textContent=' · إنت هنا';
        b.style.cssText='margin-inline-start:6px;font-size:.82em;font-weight:800;color:var(--dk-blue-d,#0069A8)';
        a.appendChild(b);
      }
    });
  }
  function stretch(){
    if(document.getElementById('dk-ustretch')) return;
    var st=document.createElement('style'); st.id='dk-ustretch';
    st.textContent='#dk-units .dk-grid{align-items:stretch}#dk-units a.dk-card{height:100%}#dk-units a.dk-card h3 .dk-done,#dk-units a.dk-card h3 .dk-here{white-space:nowrap}';
    document.head.appendChild(st);
  }
  function go(){ stretch(); try{ home(); units(); }catch(e){} }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',function(){ setTimeout(go,400); });
  else setTimeout(go,400);
  setTimeout(go,1200);
})();
