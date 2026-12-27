(function(){
/*paths: every asset URL is resolved from this script's own location, so pages work at the repo root or in a subfolder*/
const SITE_BASE=(function(){ try{ var L=[].slice.call(document.querySelectorAll('script[src]')); for(var i=0;i<L.length;i++){ var r=L[i].getAttribute('src')||''; if(/(^|\/)player\.js(\?|$)/.test(r)){ return new URL(r.replace(/[^\/]*$/,''),location.href).href; } } }catch(e){} return new URL('assets/',location.href).href; })();
const SITE_ROOT=new URL('../',SITE_BASE).href, AUDIO_BASE=new URL('../audio/',SITE_BASE).href;
function AR(n){ return String(n).replace(/[0-9]/g,function(d){return '\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669'[+d];}); }

const MICBAR='<div class="pl-mic" id="plmicbar"><button type="button" class="pl-micb" id="plrec">⏺ سجّل صوتك</button><span class="pl-micst" id="plmst"></span><div id="plaudio"></div></div>';
let _sr=null,_mr=null,_stream=null,_lang='ar-EG',_act=false;
function _st(t){ const e=document.getElementById('plmst'); if(e) e.textContent=t||''; }
function _db(cb){ try{ const r=indexedDB.open('adab-rec',1); r.onupgradeneeded=()=>r.result.createObjectStore('r'); r.onsuccess=()=>cb(r.result); r.onerror=()=>cb(null); }catch(e){ cb(null); } }
function _saveRec(key,blob){ _db(d=>{ if(!d) return; try{ d.transaction('r','readwrite').objectStore('r').put(blob,key); }catch(e){} }); }
function _loadRec(key,cb){ _db(d=>{ if(!d) return cb(null); try{ const q=d.transaction('r').objectStore('r').get(key); q.onsuccess=()=>cb(q.result||null); q.onerror=()=>cb(null); }catch(e){ cb(null); } }); }
function _showAudio(blob){ const box=document.getElementById('plaudio'); if(!box) return; box.innerHTML=''; const a=document.createElement('audio'); a.controls=true; a.src=URL.createObjectURL(blob); a.style.cssText='width:100%;margin-top:8px'; box.appendChild(a); }
function micStop(){ _act=false; try{ _sr&&_sr.stop(); }catch(e){} _sr=null; try{ if(_mr&&_mr.state!=='inactive') _mr.stop(); }catch(e){} _mr=null; if(_stream){ _stream.getTracks().forEach(t=>t.stop()); _stream=null; } const m=document.getElementById('plmic'), r=document.getElementById('plrec'); if(m){ m.textContent='🎤 اكتب بصوتك'; m.classList.remove('on'); } if(r){ r.textContent='⏺ سجّل صوتك'; r.classList.remove('on'); } }
function micInit(key){ const bar=document.getElementById('plmicbar'); if(!bar) return; const ta=document.getElementById('plw');
  const rec=document.getElementById('plrec');
  if(!(navigator.mediaDevices&&window.MediaRecorder)) rec.style.display='none';
  _loadRec(key,b=>{ if(b) _showAudio(b); });
  rec.onclick=async()=>{ if(_mr&&_mr.state==='recording'){ micStop(); return; } micStop(); if(ta.readOnly&&false) return;
    try{ _stream=await navigator.mediaDevices.getUserMedia({audio:true}); }catch(e){ _st('الميكروفون مش مسموح.'); return; }
    const chunks=[]; _mr=new MediaRecorder(_stream); _mr.ondataavailable=e=>{ if(e.data&&e.data.size) chunks.push(e.data); };
    const mr=_mr; mr.onstop=()=>{ const b=new Blob(chunks,{type:mr.mimeType||'audio/webm'}); if(b.size){ _saveRec(key,b); _showAudio(b); _st('اتحفظ التسجيل على جهازك.'); } };
    mr.start(); rec.textContent='⏹ وقّف التسجيل'; rec.classList.add('on'); _st('بيسجّل…'); }; }
const root=document.getElementById('player'); if(!root||!window.STEPS) return;
const S=(function(){ const raw=window.STEPS.filter(s=>!s.hide); const out=[]; let run=0;
  for(let i=0;i<raw.length;i++){ const x=raw[i];
    if(run>=12&&x.t!=='end'&&x.t!=='section'&&(i+1>=raw.length||(raw[i+1].t!=='end'&&raw[i+1].t!=='section'))){ out.push({t:'checkpoint'}); run=0; }
    out.push(x); run=(x.t==='section')?0:run+1; }
  const hasRW=out.some(x=>x.t==='recall'||x.t==='write'); const endi=out.findIndex(x=>x.t==='end');
  if(!hasRW&&endi>4){ out.splice(endi,0,{t:'write',key:(window.LESSON_ID||'l')+':sum',q:'اكتب بكلماتك: إيه أهم ٣ حاجات اتعلمتهم في الدرس ده؟ (إجابتك بتتحفظ عندك، وبتقدر ترجعلها من كارت الدرس)'}); }
  return out; })(), LID=window.LESSON_ID, M=window.AUDIO_MANIFEST||{audio:{},pdf:{}}; window.__plSteps=S;
try{ localStorage.setItem('dk.last',LID); }catch(e){}
try{ if(window.__dkQFix) window.__dkQFix(S); }catch(e){ window.__qfixErr=String(e); }
/* ٣ أجزاء الدرس: شرح المحتوى / تمارين كتاب الطالب / كتاب الواجب (مخفي لحد ما ملفاته توصل) */
(function(){
  try{
    const EX={mc:1,tf:1,recall:1,write:1};
    const expl=[],exer=[],tail=[];
    S.forEach(function(x){ if(x.t==='end') tail.push(x); else if(EX[x.t]) exer.push(x); else expl.push(x); });
    const pb=(window.DK_PRACTICE&&window.DK_PRACTICE[LID]&&window.DK_PRACTICE[LID].steps)||null;
    const ord=expl.concat(exer,tail);
    if(ord.length===S.length){ for(let i=0;i<ord.length;i++) S[i]=ord[i]; }
    window.__dkSplit={expl:expl.length,exer:exer.length,practice:pb?pb.length:0};
  }catch(e){ window.__dkSplit=null; }
})();
function st(){ const s=state(); s.steps=s.steps||{}; s.sx=s.sx||{}; s.combo=s.combo||0; return s; }
function sv(s){ save(s); refreshHeader(); }
let idx=Math.min((st().steps[LID]||0),S.length-1); if(idx>=S.length-1) idx=0; // finished lessons restart
try{ const hm=location.hash.match(/^#s=(\d+)/); if(hm) idx=Math.max(0,Math.min(+hm[1],S.length-1)); }catch(e){}
const QC=new URLSearchParams(location.search).get('card'); const PEEK=QC!==null&&/^\d+$/.test(QC); if(PEEK) idx=Math.min(+QC,S.length-1);
/*parts*/
const PARTS=(function(){ const sp=window.__dkSplit;
  if(sp&&sp.expl&&sp.exer){ const a=[[0,sp.expl],[sp.expl,sp.expl+sp.exer]]; if(sp.practice) a.push([sp.expl+sp.exer,S.length]); return a; }
  const n=S.length; if(n<=48) return [[0,n]]; const k=Math.ceil(n/40); const sec=[]; S.forEach((x,i)=>{ if(x.t==='section'&&i>0) sec.push(i); });
  const cuts=[0]; for(let i=1;i<k;i++){ const ideal=Math.round(i*n/k); let best=-1,bd=1e9; sec.forEach(c=>{ if(c-cuts[cuts.length-1]>=12&&n-c>=12&&Math.abs(c-ideal)<bd){ bd=Math.abs(c-ideal); best=c; } }); if(best>0&&best>cuts[cuts.length-1]) cuts.push(best); }
  return cuts.map((c,i)=>[c,i+1<cuts.length?cuts[i+1]:n]); })();
window.__parts=PARTS; const NP=PARTS.length; function partOf(i){ for(let k=0;k<NP;k++) if(i<PARTS[k][1]) return k; return NP-1; }
let pend=false;
try{ const pq=new URLSearchParams(location.search).get('part'); if(NP>1&&pq&&/^\d+$/.test(pq)&&!PEEK&&!/^#s=\d+/.test(location.hash)&&+pq>=1&&+pq<=NP) idx=PARTS[+pq-1][0]; }catch(e){}
try{ if(NP>1){ const q0=st(); q0.np=q0.np||{}; if(q0.np[LID]!==NP){ q0.np[LID]=NP; save(q0); } } }catch(e){}
function partsUI(){ if(NP<2) return; let bar=document.getElementById('plparts'); if(!bar){ bar=document.createElement('div'); bar.className='parts'; bar.id='plparts'; root.parentNode.insertBefore(bar,root); }
  const cp=pend?partOf(idx):partOf(idx), pd=(st().pd||{})[LID]||[]; let h='';
  const NM=['شرح المحتوى','تمارين كتاب الطالب','كتاب الواجب'];
  PARTS.forEach((r_,k)=>{ const done=pd.indexOf(k)>=0||k<cp; h+='<a href="?part='+(k+1)+'" data-p="'+k+'"'+(k===cp?' aria-current="page"':'')+'>'+(done&&k!==cp?'✓ ':'')+AR(k+1)+' · '+(NM[k]||('جزء '+(k+1)))+(k===cp?' <span class="pc">· إنت هنا</span>':'')+'</a>'; });
  if(!(window.__dkSplit&&window.__dkSplit.practice)) h+='<span class="pp-soon" aria-disabled="true">'+AR(3)+' · '+NM[2]+' <b>قريب</b></span>';
  try{ if(!PEEK){ const q1=st(); q1.pp=q1.pp||{}; if(q1.pp[LID]!==cp+1){ q1.pp[LID]=cp+1; save(q1); } } }catch(e){}
  bar.innerHTML=h; bar.querySelectorAll('a').forEach(a=>{ a.onclick=e=>{ e.preventDefault(); const k=+a.dataset.p; pend=false; idx=PARTS[k][0]; back=false; window.__dkNav=1; render(); scrollTo(0,0); }; });
  const cur=bar.querySelector('[aria-current]'); if(cur&&cur.scrollIntoView) try{ bar.scrollLeft=cur.offsetLeft-bar.clientWidth/2+cur.clientWidth/2; }catch(e){}
  try{ const u=new URL(location.href); if(u.searchParams.get('part')!==String(cp+1)){ u.searchParams.set('part',cp+1); history.replaceState(null,'',u.pathname+u.search+u.hash); } }catch(e){ window.__e=String(e) } }
function pendCard(){ stopAudio(); const k=partOf(idx), nx=PARTS[k+1]; const pd0=st(); pd0.pd=pd0.pd||{}; pd0.pd[LID]=pd0.pd[LID]||[]; if(pd0.pd[LID].indexOf(k)<0) pd0.pd[LID].push(k); if(!PEEK) pd0.steps[LID]=nx[0]; save(pd0);
  let h='<div class="pl-top"><div class="pl-bar"><i style="width:100%"></i></div><div class="pl-count" dir="ltr">'+(PARTS[k][1]-PARTS[k][0])+' / '+(PARTS[k][1]-PARTS[k][0])+'</div></div><div class="pl-card pl-end" id="plc"><div class="big">🎉</div><h2>خلصت الجزء '+(k+1)+' من '+NP+'</h2><div class="pl-sec-sub">الجزء الجاي فيه '+(nx[1]-nx[0])+' خطوة (شرح وأسئلة)</div><button class="pl-next" id="plnp">ابدأ الجزء '+(k+2)+'</button><a class="pl-btn2" id="plbk" href="'+((document.querySelector('a[href*="track-"]')||{}).getAttribute?document.querySelector('a[href*="track-"]').getAttribute('href'):SITE_ROOT+'index.html')+'" style="display:block;text-align:center">رجوع للكورس</a></div>';
  root.innerHTML=h; document.getElementById('plnp').onclick=()=>{ unlocked=true; sfx('jump'); pend=false; idx=nx[0]; window.__dkNav=1; render(); scrollTo(0,0); };
  /* شريط سفلي ثابت بكارت نهاية الجزء: الزرار الأساسي «كمّل الجزء» لازم يبان دايمًا،
     مش يبقى تحت الطية ولا تحت شريط «التالي» القديم اللي كان بيلفّ ويرجع لنفس الكارت */
  try{
    document.querySelectorAll('body > .pl-nav').forEach(function(e){ e.remove(); });
    var _bar=document.createElement('div'); _bar.className='pl-nav'; _bar.id='plnpbar';
    var _done=S.slice(0,idx+1).filter(function(x){return x.t!=='end'}).length;
    var _tot=S.filter(function(x){return x.t!=='end'}).length;
    _bar.innerHTML='<button class="pl-back" type="button" aria-label="رجوع">→ السابق</button>'+
      '<span class="dk-nc">كارت '+AR(_done)+' من '+AR(_tot)+'</span>'+
      '<button class="pl-next" type="button" id="plnpgo">كمّل الجزء '+AR(k+2)+' ←</button>';
    _bar.querySelector('.pl-back').onclick=function(){ unlocked=true; sfx('click'); pend=false; idx=Math.max(0,idx-1); window.__dkNav=1; render(); scrollTo(0,0); };
    _bar.querySelector('#plnpgo').onclick=function(){ var b=document.getElementById('plnp'); if(b) b.click(); };
    document.body.appendChild(_bar);
    /* على كارت نهاية الجزء مش محتاجين شريط الأقسام ولا أدوات الدرس — نشيلهم ونظبّط الكارت في الشاشة */
    document.body.classList.add('dk-pend');
    setTimeout(function(){
      try{
        var _c=document.getElementById('plc'), _b=document.getElementById('plnpbar'), _h=document.querySelector('.dk-top');
        if(!_c) return;
        var cr=_c.getBoundingClientRect(), bh=_b?_b.offsetHeight:0;
        var hb=_h?Math.max(0,_h.getBoundingClientRect().bottom):0;
        var over=cr.bottom-(window.innerHeight-bh-12);
        if(over>0){
          /* لو الهيدر مش لازق (اتسكرول بعيد) نستخدم طول الشاشة كله، وإلا نوقف عند حد الهيدر */
          var room=hb>0?Math.max(0,cr.top-hb-8):(over+18);
          window.scrollBy(0, Math.min(over+18, room));
          /* ضبط تاني بعد ما المتصفح يثبت السكرول */
          setTimeout(function(){
            try{
              var c2=document.getElementById('plc'), b2=document.getElementById('plnpbar');
              if(!c2||!b2) return;
              var r2=c2.getBoundingClientRect(), bh2=b2.offsetHeight;
              var o2=r2.bottom-(window.innerHeight-bh2-10);
              if(o2>0) window.scrollBy(0, o2);
            }catch(e){}
          },90);
        }
      }catch(e){}
    },80);
  }catch(e){ window.__pendBarErr=String(e); }
  partsUI(); refreshHeader(); }
let gained=0, back=false, missed=[], reviewed=false;
const RM=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
function burst(el){ if(RM||!el) return; const r=el.getBoundingClientRect(); const cols=['#009880','#0088D0','#ffc800','#D9534F','#40A8E0']; for(let i=0;i<16;i++){ const p=document.createElement('i'); p.className='pl-cf'; p.style.left=(r.left+r.width/2)+'px'; p.style.top=(r.top+r.height/2+scrollY)+'px'; p.style.background=cols[i%5]; const a=Math.random()*Math.PI*2, d=50+Math.random()*70; p.style.setProperty('--dx',Math.cos(a)*d+'px'); p.style.setProperty('--dy',(Math.sin(a)*d-30)+'px'); document.body.appendChild(p); setTimeout(()=>p.remove(),1000); } }
function xp(n,label){ const s=st(); s.xp+=n; gained+=n; sv(s); sfx('xp'); const d=document.createElement('div'); d.className='pl-xp'; d.textContent='+'+n+(label?' '+label:''); document.body.appendChild(d); setTimeout(()=>d.remove(),1150); }
function once(k,n,label){ const s=st(); if(s.sx[k]) return; s.sx[k]=1; sv(s); xp(n,label); }
// ---- sound: shared <audio> element (unlocked by the first tap) + WebAudio sfx
const IC=(function(){var w='width:1em;height:1em;vertical-align:-0.15em;fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round';return{
play:'<svg viewBox="0 0 24 24" aria-hidden="true" style="'+w+'"><path d="M8 5l11 7-11 7z" fill="currentColor" stroke="none"/></svg>',
vol:'<svg viewBox="0 0 24 24" aria-hidden="true" style="'+w+'"><path d="M4 9v6h4l5 4V5L8 9z" fill="currentColor" stroke="none"/><path d="M17 9a4 4 0 010 6"/><path d="M19.5 6.5a8 8 0 010 11"/></svg>',
mute:'<svg viewBox="0 0 24 24" aria-hidden="true" style="'+w+'"><path d="M4 9v6h4l5 4V5L8 9z" fill="currentColor" stroke="none"/><path d="M17 9l5 6M22 9l-5 6"/></svg>',
doc:'<svg viewBox="0 0 24 24" aria-hidden="true" style="'+w+'"><path d="M14 3H7a2 2 0 00-2 2v14a2 2 0 002 2h10a2 2 0 002-2V8z"/><path d="M14 3v5h5"/><path d="M9 13h6M9 17h4"/></svg>',
check:'<svg viewBox="0 0 24 24" aria-hidden="true" style="'+w+'"><path d="M4 12.5l5 5L20 6.5"/></svg>',
cross:'<svg viewBox="0 0 24 24" aria-hidden="true" style="'+w+'"><path d="M6 6l12 12M18 6L6 18"/></svg>',
pin:'<svg viewBox="0 0 24 24" aria-hidden="true" style="'+w+'"><path d="M12 21s7-6.2 7-11a7 7 0 10-14 0c0 4.8 7 11 7 11z"/><circle cx="12" cy="10" r="2.6"/></svg>',
hint:'<svg viewBox="0 0 24 24" aria-hidden="true" style="'+w+'"><path d="M9 18h6"/><path d="M10 21h4"/><path d="M12 3a6 6 0 00-3.5 10.9V16h7v-2.1A6 6 0 0012 3z"/></svg>',

  b3:'<svg viewBox="0 0 24 24" aria-hidden="true" style="width:1em;height:1em;vertical-align:-0.15em;fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round"><path d="M11 5 4 12l7 7"/><path d="M20 5l-7 7 7 7"/></svg>',
  f3:'<svg viewBox="0 0 24 24" aria-hidden="true" style="width:1em;height:1em;vertical-align:-0.15em;fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round"><path d="M13 5l7 7-7 7"/><path d="M4 5l7 7-7 7"/></svg>',head:'<svg viewBox="0 0 24 24" aria-hidden="true" style="'+w+'"><path d="M4 14v-2a8 8 0 0116 0v2"/><rect x="2.5" y="13" width="4" height="7" rx="2" fill="currentColor" stroke="none"/><rect x="17.5" y="13" width="4" height="7" rx="2" fill="currentColor" stroke="none"/></svg>',
load:'<svg viewBox="0 0 24 24" aria-hidden="true" style="'+w+'"><circle cx="12" cy="12" r="9" opacity=".25"/><path d="M21 12a9 9 0 00-9-9"/></svg>'
};})();
const A=new Audio(); A.preload='none'; window.__plAudio=()=>A; const PRE={};
/* قاعدة واحدة: صوت واحد بس في نفس الوقت — أي تشغيل لصوت الكارت بيوقف الشرح، وأي شرح بيوقف صوت الكارت */
A.addEventListener('play', function(){ try{ stopNarr(); }catch(e){} });
window.__dkStopNarr=function(){ try{ stopNarr(); }catch(e){} };
let unlocked=false, speed=1;
let listen=false, listenI=-1; // listen mode: learn cards play one after another, no questions

/* الشرح: إنجليزي وتحته ترجمة عربي (باتشات وكيل المحتوى)، وتفاصيل القاعدة من الكتاب تتحت في «تفاصيل» */

/* التغذية الراجعة: ما ينفعش نص «إجابتك مش صح» يقول الإجابة الصح — ده بيكرّر اللي تحت ويكون متناقض */
function cleanWrong(txt,correct){
  try{
    let t=String(txt||'').trim();
    const c=String(correct||'').replace(/<[^>]*>/g,'').replace(/^\s*(صح|✅)[:：]?\s*/,'').trim();
    if(!t) return '';
    if(c && t.indexOf(c)>=0) return 'مش ده.';
    if(/(^|[^\p{L}])(الصح|الإجابة الصح|correct answer)/u.test(t)) return 'مش ده — الإجابة الصح تحت.';
    return t;
  }catch(e){ return String(txt||''); }
}
window.__cleanWrong=cleanWrong;
/* شرح الإجابة: ex[] مش مضمون إنه مرتب حسب الاختيارات — بنجيب سطر «صح» لسطر الإجابة الصح، وسطر «غلط» لسطر الغلط */
function __exPick(list, want){
  try{
    var L=(list||[]).map(function(x){ return String(x==null?'':x); });
    var plain=function(x){ return x.replace(/<[^>]*>/g,' ').replace(/\s+/g,' ').trim(); };
    var isOK=function(x){ return /^(صح|✅|true|right|correct)\b/i.test(plain(x)); };
    var isNo=function(x){ return /^(غلط|❌|false|wrong|incorrect)\b/i.test(plain(x)); };
    if(want==='ok'){ for(var i=0;i<L.length;i++) if(isOK(L[i])) return L[i].replace(/^\s*(?:<[^>]*>\s*)*(?:صح|✅)[:：]?\s*/,''); return (L[0]||'').replace(/^\s*(?:<[^>]*>\s*)*(?:صح|✅)[:：]?\s*/,''); }
    for(var j=0;j<L.length;j++) if(isNo(L[j])) return L[j];
    return L.length>1?(L[1]||''):'';
  }catch(e){ return ''; }
}
window.__exPick=__exPick;
/* تشغيل تمرين استماع كامل: كارت عنده مصفوفة مقاطع بيشغّلهم ورا بعض */
document.addEventListener('click', function(e){
  var b = e.target && e.target.closest ? e.target.closest('.pl-all') : null;
  if(!b || !b.dataset.list) return;
  e.preventDefault();
  try{ stopNarr(); }catch(e){}
  var list = b.dataset.list.split('|'), i = 0;
  var pi = b.querySelector('.pl-pi'), pt = b.querySelector('.pl-pt');
  function step(){
    if(i >= list.length){ if(pi) pi.textContent='▶'; if(pt) pt.textContent='شغّل التمرين كله ('+list.length+' مقاطع)'; return; }
    if(pt) pt.textContent='مقطع '+(i+1)+' من '+list.length;
    if(pi) pi.textContent='❚❚';
    try{ A.src = clipUrl(list[i]); A.playbackRate = speed; }catch(err){ i++; return step(); }
    A.onended = function(){ i++; setTimeout(step, 260); };
    A.play().catch(function(){});
  }
  step();
});



function isoRepairHTML(h){
  if(!h||h.indexOf('<bdi')<0) return h;
  var L='\\u00C0-\\u024F\\u1E00-\\u1EFF\\u0300-\\u036F';
  var re1=new RegExp('(<bdi dir="ltr">)([^<]*)(</bdi>)(['+L+']+)([.!?,;:)\\]]?)','g');
  var re2=new RegExp('(['+L+']+)(<bdi dir="ltr">)([^<]*)(</bdi>)','g');
  var reJ=/<\/bdi><bdi dir="ltr">/g;
  for(var i=0;i<5;i++){ var p=h; h=h.replace(re1,'$1$2$4$5$3').replace(re2,'$2$1$3$4').replace(reJ,''); if(h===p) break; }
  return h;
}
function _nrm(t){ return String(t||'').replace(/<[^>]+>/g,' ').replace(/[\u200e\u200f\u202a-\u202e]/g,'').replace(/\s+/g,' ').trim(); }
function _isDup(a,b){ a=_nrm(a); b=_nrm(b); if(!a||!b) return false; if(a===b) return true;
  if(a.length>=20&&b.indexOf(a)>=0) return true; if(b.length>=20&&a.indexOf(b)>=0) return true;
  var w=a.split(' '), hit=0; for(var i=0;i<w.length;i++){ if(w[i].length>2&&b.indexOf(w[i])>=0) hit++; }
  return w.length>=6 && hit/w.length>=0.8; }
function explainHTML(ex,orig,seen){
  if(!ex) return null;
  const en=(ex.en||'').trim(), ar=(ex.ar||'').trim();
  if(!en&&!ar) return null;
  const sp=_nrm(orig||seen||'');
  let h='<div class="pl-ex">';
  if(orig) h+='<div class="pl-text pl-said">'+isoRepairHTML(orig)+'</div>';
  if(en&&!(sp&&_isDup(en,sp))) h+='<div class="pl-ex-en" dir="ltr" style="unicode-bidi:isolate">'+isoRepairHTML(en)+'</div>';
  if(ar&&!(sp&&_isDup(ar,sp))) h+='<div class="pl-ex-ar">'+isoRepairHTML(ar)+'</div>';
  h+='</div>';
  return h;
}


function listenFind(from){ for(let j=from;j<S.length;j++){ if(S[j].t==='learn') return j; } return -1; }
function listenAdv(){ if(!listen||idx!==listenI) return; const i=listenI; setTimeout(()=>{ if(listen&&idx===i) listenNext(); },500); }
function listenNext(){ const j=listenFind(idx+1); if(j<0){ listen=false; idx=S.length-1; } else idx=j; render(); const sc=()=>{ try{ const t=document.getElementById('plc'); if(t) window.scrollTo({top:Math.max(0,t.getBoundingClientRect().top+scrollY-90)}); }catch(e){} }; sc(); requestAnimationFrame(sc); setTimeout(sc,150); }
function soundOn(){ return st().mute!==true; }
function stopAudio(){ A.onplay=A.onplaying=A.onwaiting=A.onpause=A.onended=A.ontimeupdate=A.onerror=null; stopWA(); try{A.pause()}catch(e){} document.querySelectorAll('.pl-card.playing').forEach(c=>c.classList.remove('playing'));  try{ stopNarr(); }catch(e){} }
let ctx=null;
function ac(){ if(!ctx){ try{ctx=new (window.AudioContext||window.webkitAudioContext)()}catch(e){} } if(ctx&&ctx.state==='suspended') ctx.resume(); return ctx; }
function tone(f,t0,d,type,vol){ const c=ac(); if(!c) return; const o=c.createOscillator(), g=c.createGain(); o.type=type||'sine'; o.frequency.setValueAtTime(f,c.currentTime+t0);
  g.gain.setValueAtTime(0.0001,c.currentTime+t0); g.gain.exponentialRampToValueAtTime(vol||0.18,c.currentTime+t0+0.015); g.gain.exponentialRampToValueAtTime(0.0001,c.currentTime+t0+d);
  o.connect(g); g.connect(c.destination); o.start(c.currentTime+t0); o.stop(c.currentTime+t0+d+0.05); }
function bell(f,t0,d,vol){ tone(f,t0,d,'sine',vol); tone(f*2,t0,d*0.7,'sine',(vol||0.18)*0.45); tone(f*3,t0,d*0.4,'triangle',(vol||0.18)*0.18); }
const SFX={
  click(){ tone(520,0,0.05,'triangle',0.10); tone(780,0.03,0.06,'triangle',0.08); },
  right(){ bell(784,0,0.22,0.2); bell(1047,0.09,0.22,0.2); bell(1568,0.19,0.5,0.2); },
  wrong(){ tone(196,0,0.16,'triangle',0.2); tone(147,0.12,0.34,'triangle',0.2); tone(98,0.12,0.34,'sine',0.14); },
  combo(n){ const base=[784,880,988,1047,1175,1319]; const k=Math.min(n,8)-3; const f0=523*Math.pow(1.122,k);
    [0,4,7,12].forEach((st_,i)=>bell(f0*Math.pow(2,st_/12),i*0.07,0.3,0.18)); bell(f0*2*1.5,0.34,0.6,0.16); },
  done(){ const seq=[[523,0],[659,0.12],[784,0.24],[1047,0.36]]; seq.forEach(([f,t])=>bell(f,t,0.28,0.2)); [523,659,784,1047].forEach(f=>bell(f,0.6,0.9,0.14)); bell(1568,0.75,1.0,0.14); bell(2093,0.9,1.0,0.1); },
  xp(){ tone(1175,0,0.05,'square',0.05); tone(1568,0.05,0.09,'square',0.05); }
};
function sfx(n,a){ if(!soundOn()||st().nosfx===true) return; try{ if(window.CHIP&&CHIP[n]) CHIP[n](a); else SFX[n](a) }catch(e){ window.__e=String(e) } }
try{ if(window.CHIP) CHIP.voice=function(){ return !A.paused } }catch(e){}
const blobs={}, bufs={};
function rawUrl(id){ return M.audio[id]; }
function toBytes(u){ const m=u.match(/^data:([^;,]+)?(;base64)?,(.*)$/s); const bin=atob(m[3]); const a=new Uint8Array(bin.length); for(let i=0;i<bin.length;i++) a[i]=bin.charCodeAt(i); return {a,mime:m[1]||'audio/mpeg'}; }
function clipUrl(id){ const v=rawUrl(id);
  if(/^data:/.test(v)){ if(!blobs[id]){ try{ const r=toBytes(v); blobs[id]=URL.createObjectURL(new Blob([r.a],{type:r.mime})); }catch(e){ blobs[id]=v; } } return blobs[id]; }
  return /^\//.test(v)?v:AUDIO_BASE+v; }
function hasClip(id){ return id && M.audio && M.audio[id]; }
let cur=null; // WebAudio fallback source
let __autoBlocked=false; // المتصفح رفض التشغيل التلقائي — بنعيد المحاولة بعد أول لمسة
function stopWA(){ if(cur){ try{cur.stop()}catch(e){} cur=null; } }
function softHint(card){ try{ if(!card||localStorage.getItem(lsk('plhint1'))) return; localStorage.setItem(lsk('plhint1'),'1'); const h=document.createElement('div'); h.className='pl-tap'; h.innerHTML=IC.head+' اضغط ▶ مرة واحدة والصوت هيشتغل لوحده بعدها'; h.style.transition='opacity .6s'; card.insertBefore(h,card.firstChild); setTimeout(()=>{ h.style.opacity='0'; setTimeout(()=>h.remove(),700); },6000); }catch(e){ window.__e=String(e) } }
function showErr(card,msg){ if(!card) return; card.classList.remove('playing'); let e=card.querySelector('.pl-err'); if(!e){ e=document.createElement('div'); e.className='pl-err'; const ab=card.querySelector('.pl-audio'); (ab&&ab.parentNode)?ab.parentNode.insertBefore(e,ab.nextSibling):card.insertBefore(e,card.firstChild); } e.innerHTML=msg; }
function clearErr(card){ const e=card&&card.querySelector('.pl-err'); if(e) e.remove(); }
function playWA(id,card){ // fallback: decode with WebAudio
  const c=ac(); if(!c) { showErr(card,'🔇 المتصفح ده مش بيشغّل الصوت. جرّب تفتح الملف في Chrome.'); return; }
  const go=buf=>{ stopWA(); const src=c.createBufferSource(); src.buffer=buf; src.playbackRate.value=speed; src.connect(c.destination); src.onended=()=>{ if(card) card.classList.remove('playing'); listenAdv(); }; src.start(0); cur=src; if(card) card.classList.add('playing'); clearErr(card); };
  if(bufs[id]) return go(bufs[id]);
  try{ const r=/^data:/.test(rawUrl(id))?toBytes(rawUrl(id)).a.buffer:null;
    const dec=r?Promise.resolve(r):fetch(clipUrl(id)).then(x=>x.arrayBuffer());
    dec.then(ab=>new Promise((ok,no)=>c.decodeAudioData(ab,ok,no))).then(buf=>{ bufs[id]=buf; go(buf); }).catch(er=>showErr(card,'🔇 الصوت ما اشتغلش على الجهاز ده ('+(er&&er.name||'decode')+'). جرّب Chrome أو اضغط ▶ تاني.'));
  }catch(er){ showErr(card,'🔇 الصوت ما اشتغلش ('+er.message+')'); }
}
function setPlayUI(btn,playing){
  if(!btn) return;
  btn.classList.toggle('on',!!playing);
  btn.setAttribute('aria-label', playing?'إيقاف الصوت':'تشغيل الصوت');
  const i=btn.querySelector('.pl-pi'), t=btn.querySelector('.pl-pt');
  if(i) i.textContent=playing?'⏸':'▶';
  if(t) t.textContent=playing?'وقّف':'شغّل';
  if(!i&&!t) btn.textContent=playing?'⏸':'▶';
}
function playClip(id,card){
  if(!soundOn()||!hasClip(id)) return;
  stopNarr();
  stopWA();
  A.onplay=A.onplaying=A.onwaiting=A.onpause=A.onended=A.ontimeupdate=A.onerror=null;
  const btn=card&&card.querySelector('.pl-play'); let failed=false;
  A.preload='auto'; A.src=clipUrl(id); A._id=id; A.playbackRate=speed; if(card){ card.classList.add('loading'); } if(btn) setPlayUI(btn,false);
  A.onplay=()=>{ if(card&&A.currentTime<0.3) card._man=false; if(card) card._cur=null; autoTab(card); clearErr(card); if(card){ card.classList.add('loading'); } };
  A.onwaiting=()=>{ if(card) card.classList.add('loading'); };
  A.onplaying=()=>{ if(card){ card.classList.remove('loading'); card.classList.add('playing'); } setPlayUI(btn,true); uiTime(card); };
  A.onpause=()=>{ if(card){ card.classList.remove('playing'); card.classList.remove('loading'); } setPlayUI(btn,false); };
  A.onended=()=>{ if(card) card.classList.remove('playing'); setPlayUI(btn,false); listenAdv();
    /* سلسلة: بدأ بصوت الكتاب → الشرح بيكمّل بعده لوحده (مرة واحدة بس) */
    try{
      if(window.__dkArm==='clip'&&!listen&&soundOn()&&card){
        var _nb=card.querySelector('.pl-narrplay');
        if(_nb){ window.__dkArm=''; setTimeout(function(){ if(document.contains(_nb)) playNarr(_nb); },220); }
      }
    }catch(e){}
  };
  A.ontimeupdate=()=>{ uiTime(card); autoTab(card); }; A.onloadedmetadata=()=>uiTime(card); A.ondurationchange=()=>uiTime(card);
  A.onerror=()=>{ if(failed) return; failed=true; playWA(id,card); };
  const pr=A.play();
  if(pr&&pr.catch) pr.catch(er=>{
    if(er&&er.name==='NotAllowedError'){ __autoBlocked=true; softHint(card); const bb=card&&card.querySelector('.pl-play'); if(bb){ bb.classList.add('pulse'); setPlayUI(bb,false); } unlocked=false; }
    else if(!failed){ failed=true; playWA(id,card); }
  });
}
/* أول لمسة بعد رفض المتصفح: نشغّل كارت الحالي على طول */
if(!window.__dkAutoRetry){ window.__dkAutoRetry=1;
  const h=(e)=>{ try{
    if(!__autoBlocked) return;
    if(e.target&&e.target.closest&&e.target.closest('button,a,input,textarea,select')) return;
    const c=document.getElementById('plc'); const id=c&&c._aid; if(!id||!soundOn()) return;
    __autoBlocked=false; if(A.paused||A._id!==id) playClip(id,c);
  }catch(x){} };
  document.addEventListener('pointerdown',h,true); document.addEventListener('keydown',h,true);
}
window.__dkStopAudio=stopAudio;
function audioBox(id, label){
  if(Array.isArray(id)){
    var list=id.filter(function(k){ try{ return hasClip(k); }catch(e){ return false; } });
    if(!list.length) return '';
    return '<div class="pl-audio pl-yt"><div class="pl-row"><button class="pl-play pl-all" data-list="'+list.join('|')+'"><span class="pl-pi">▶</span><span class="pl-pt">شغّل التمرين كله ('+list.length+' مقاطع)</span></button></div></div>';
  }
  if(!hasClip(id)) return '';
  return '<div class="pl-audio pl-yt">'+(label?('<div class="pl-aulabel" style="font-weight:800;color:#0069A8;font-size:14px;margin:0 0 6px">'+label+'</div>'):'')+'<div class="pl-row"><button class="pl-skip" data-d="-3" aria-label="رجوع ٣ ثواني">'+IC.b3+' \u0663 \u062b</button><button class="pl-play" aria-label="تشغيل الصوت"><span class="pl-pi">▶</span><span class="pl-pt">'+(label||'شغّل')+'</span></button><button class="pl-skip" data-d="3" aria-label="تقدّم ٣ ثواني">\u0663 \u062b '+IC.f3+'</button><span class="pl-spds">'+[0.75,1,1.25].map(v=>'<button class="pl-spd'+(speed===v?' on':'')+'" data-s="'+v+'">'+v+'×</button>').join('')+'</span><button class="pl-ar" aria-label="روح للنص العربي">عربي ⬇</button></div><div class="pl-seekrow"><span class="pl-t pl-cur">0:00</span><div class="pl-wave pl-track" role="slider" aria-label="شريط الصوت" tabindex="0"><i></i><b class="pl-knob"></b></div><span class="pl-t pl-dur">--:--</span></div></div>';
}
/* التعليق الصوتي (narr): عربي الأول وبعده الإنجليزي في نفس المقطع — زرار منفصل عن صوت التمرين */
function narrBox(s){
  if(!s || !s.narr) return '';
  var v=String(s.narr);
  var ST='display:flex;width:100%;justify-content:center;align-items:center;gap:8px;padding:11px 12px;border-radius:14px;border:2px solid #CFE4F3;background:#F4FAFF;color:#0069A8;font-weight:800;font-size:15px;cursor:pointer;font-family:inherit';
  return '<div class="pl-audio pl-narr" style="margin:8px 0;display:block">'
    +'<button class="pl-narrplay" type="button" style="'+ST+'" data-narr="'+v.replace(/"/g,'&quot;')+'" aria-label="اسمع الشرح" aria-pressed="false" data-state="idle">'
    +'<span class="pl-ni" aria-hidden="true">🎧</span><span class="pl-nt">اسمع الشرح</span></button>'
    +'<div class="pl-nbar" aria-hidden="true" style="height:8px;border-radius:8px;background:#D7E7F3;overflow:hidden;margin:8px 2px 0;border:1px solid #CBE0F0"><i style="display:block;height:100%;width:0;background:#0088D0;transition:width .2s linear"></i></div>'
    +'</div>';
}

var NARR_A=null, NARR_BTN=null;
function stopNarr(){ try{ if(NARR_A&&!NARR_A.paused) NARR_A.pause(); }catch(e){} try{ if(NARR_BTN) narrUI(NARR_BTN,'idle'); }catch(e){} }
function narrUI(btn,state){
  if(!btn) return;
  btn.setAttribute('data-state',state);
  btn.setAttribute('aria-pressed',state==='playing'?'true':'false');
  try{ btn.style.background=(state==='playing')?'#E7F4FD':'#F4FAFF'; btn.style.borderColor=(state==='playing')?'#0088D0':'#CFE4F3'; }catch(e){}
  var t=btn.querySelector('.pl-nt'), i=btn.querySelector('.pl-ni');
  if(t) t.textContent = (state==='playing')?'وقف الشرح':'اسمع الشرح';
  if(i) i.textContent = (state==='playing')?'⏸':'🎧';
}
window.__plNarr=function(){ return NARR_A; }; /* مقبض للاختبار الآلي بس */
function narrBar(btn,p){ try{ var b=btn&&btn.parentNode&&btn.parentNode.querySelector('.pl-nbar i'); if(b) b.style.width=Math.max(0,Math.min(1,p))*100+'%'; }catch(e){} }
function playNarr(btn){
  var v=btn.getAttribute('data-narr')||''; if(!v) return;
  if(NARR_A && NARR_BTN===btn && !NARR_A.paused){ try{ NARR_A.pause(); }catch(e){} narrUI(btn,'paused'); return; }
  try{ stopAudio(); }catch(e){}
  try{ if(NARR_A) NARR_A.pause(); }catch(e){}
  if(NARR_BTN && NARR_BTN!==btn) narrUI(NARR_BTN,'idle');
  var src=/[\/]|\.mp3(\?|$)/i.test(v) ? (v.charAt(0)==='/'?'':('audio/'+v.replace(/^audio\//,''))) : null;
  try{ if(!src) src=clipUrl(v); }catch(e){ src=v; }
  NARR_A=NARR_A||new Audio();
  NARR_BTN=btn;
  NARR_A.onended=function(){ narrUI(btn,'idle'); narrBar(btn,1);
    /* سلسلة: بدأ بالشرح → صوت الكتاب بيكمّل بعده لوحده (مرة واحدة بس) */
    try{
      if(window.__dkArm==='narr'&&!listen&&soundOn()){
        window.__dkArm='';
        var _c=document.getElementById('plc');
        if(_c&&_c._aid&&hasClip(_c._aid)){ setTimeout(function(){ if(document.contains(_c)) playClip(_c._aid,_c); },220); }
      }
    }catch(e){}
  };
  NARR_A.ontimeupdate=function(){ if(NARR_A.duration) narrBar(btn, NARR_A.currentTime/NARR_A.duration); };
  NARR_A.src=src; NARR_A.playbackRate=speed;
  narrUI(btn,'playing'); narrBar(btn,0);
  var pr=null; try{ pr=NARR_A.play(); }catch(e){ btn.setAttribute('data-blocked','1'); narrUI(btn,'idle'); return; }
  if(pr&&pr.then) pr.then(function(){ btn.removeAttribute('data-blocked'); }).catch(function(){ btn.setAttribute('data-blocked','1'); narrUI(btn,'idle'); narrBar(btn,0); });
}
/* الصوت مقفول لحد أول لمسة حقيقية في الصفحة — بعدها كل كارت بيشتغل لوحده */
var __auOk=false;
function __auUnlock(ev){
  /* مفيش تشغيل تلقائي: أول لمسة بتفتح الصوت للمتصفح بس، ومش بتشغّل أي حاجة لوحدها */
  if(__auOk) return; __auOk=true;
}
['pointerdown','touchstart','keydown'].forEach(function(ev){ document.addEventListener(ev,__auUnlock,{once:true,capture:true,passive:true}); });
document.addEventListener('click', function(e){
  var b=e.target && e.target.closest ? e.target.closest('.pl-narrplay') : null;
  if(!b) return; e.preventDefault(); playNarr(b);
});
/* السلسلة بتتسلّح بضغطة من الطالب على زرار واحد بس، وبتنطفّي بعد أول قفلة */
document.addEventListener('click', function(e){
  var t=e.target && e.target.closest ? e.target : null; if(!t) return;
  if(t.closest('.pl-narrplay')){ window.__dkArm='narr'; return; }
  if(t.closest('.pl-play')&&!t.closest('.pl-all')){ window.__dkArm='clip'; return; }
  if(t.closest('.pl-all')||t.closest('.pl-skip')||t.closest('.pl-spd')){ window.__dkArm=''; }
}, true);
function fmtT(t){ if(!isFinite(t)||t<0) return '--:--'; t=Math.floor(t); return Math.floor(t/60)+':'+String(t%60).padStart(2,'0'); }
function uiTime(card){ if(!card) return; const id=card._aid; const live=A._id===id&&A.duration&&isFinite(A.duration); const d=live?A.duration:(card._dur||0); const c=live?A.currentTime:0;
  const bar=card.querySelector('.pl-wave i'), kn=card.querySelector('.pl-knob'), ce=card.querySelector('.pl-cur'), de=card.querySelector('.pl-dur'); const p=d?Math.min(100,c/d*100):0;
  if(bar) bar.style.width=p+'%'; if(kn) kn.style.left=p+'%'; if(ce) ce.textContent=fmtT(c); if(de) de.textContent=d?fmtT(d):'--:--'; }
function seekTo(card,id,t){ const live=A._id===id&&A.src;
  if(live){ try{ A.currentTime=Math.max(0,Math.min(t,(A.duration&&isFinite(A.duration))?A.duration-0.05:t)); }catch(e){} uiTime(card); }
  else { playClip(id,card); A.addEventListener('loadedmetadata',function(){ try{ A.currentTime=Math.max(0,t); }catch(e){} },{once:true}); } }
function arTarget(card){ const box=card.querySelector('.pl-text'); if(!box) return null;
  const sel='.u,.lead,.li,p,li,div'; const all=[...box.querySelectorAll(sel)].filter(e=>!e.querySelector(sel)&&e.textContent.trim().length>2);
  const isAr=e=>{ const t=e.textContent; const a=(t.match(/[\u0600-\u06FF]/g)||[]).length, l=(t.match(/[A-Za-z]/g)||[]).length; return a>l; };
  let seenEn=false; for(const e of all){ if(!isAr(e)) seenEn=true; else if(seenEn) return e; } return null; }
const AR_RE=/[\u0600-\u06FF]/g, EN_RE=/[A-Za-z]/g;
function leafBlocks(box){ const sel='.u,.lead,.li,p,li,div'; return [...box.querySelectorAll(sel)].filter(e=>!e.querySelector(sel)&&e.textContent.trim().length>2); }
function blockLang(e){ const t=e.textContent; const a=(t.match(AR_RE)||[]).length, l=(t.match(EN_RE)||[]).length; return a>l?'ar':'en'; }
function setupTabs(card){ const box=card&&card.querySelector('.pl-text'); if(!box||card.querySelector('.pl-tabs')) return;
  const bl=leafBlocks(box); bl.forEach(e=>e.dataset.l=blockLang(e)); const hasAr=bl.some(e=>e.dataset.l==='ar'), hasEn=bl.some(e=>e.dataset.l==='en'); if(!(hasAr&&hasEn)) return;
  const bar=document.createElement('div'); bar.className='pl-tabs'; bar.innerHTML='<button type="button" class="pl-tab" data-l="en">English</button><button type="button" class="pl-tab" data-l="ar">عربي</button>';
  /* both languages shown together, stacked (no tabs) */
  const apply=l=>{ bl.forEach(e=>e.classList.remove('pl-hid')); };
  let init=bl[0].dataset.l;
  apply(init); card._apply=apply;
  bar.querySelectorAll('.pl-tab').forEach(b=>{ b.onclick=()=>{ card._man=true; apply(b.dataset.l); try{ localStorage.setItem(lsk('pltab'),b.dataset.l); }catch(e){/* storage blocked or full: keep going without saving */} langSeek(card,b.dataset.l); }; }); }
/*pl-lm*/ let LM=null; /* no langmap.json here */
function autoTab(card){ try{ if(!card||card._man||!card._apply||!LM||A._id!==card._aid) return; const e=LM[card._aid]; if(!e) return; const other=e[0]==='en'?'ar':'en'; const t=(e[1]==null)?1e9:e[1]; const l=(A.currentTime<t-0.05)?e[0]:other; if(card._cur!==l){ card._cur=l; card._apply(l); } }catch(x){} }
function langSeek(card,l){ try{ const id=card._aid; const e=LM&&LM[id]; if(!e) return; if(e[1]==null) return; const t=(l===e[0])?0:e[1]; unlocked=true; seekTo(card,id,t); }catch(x){} }
function wireAudio(card,id){
  const b=card.querySelector('.pl-play'); if(!b) return; const card0=card; card._aid=id;
  /* no preload: clips load only after the first press */
  card.querySelectorAll('.pl-skip').forEach(k=>{ k.onclick=()=>{ unlocked=true; const base=(A._id===id)?A.currentTime:0; seekTo(card,id,base+(+k.dataset.d)); }; });
  const arb=card.querySelector('.pl-ar'); const tg=arTarget(card);
  if(arb){ if(!tg) arb.style.display='none'; else arb.onclick=()=>{ const tb=card.querySelector('.pl-tab[data-l="ar"]'); if(tb) tb.click(); const tx=card.querySelector('.pl-tabs')||tg; tx.scrollIntoView({behavior:'smooth',block:'center'}); tg.classList.add('pl-flash'); setTimeout(()=>tg.classList.remove('pl-flash'),1600); }; }
  const tr=card.querySelector('.pl-track');
  if(tr){ let drag=false; const at=ev=>{ const r=tr.getBoundingClientRect(); const p=Math.max(0,Math.min(1,(ev.clientX-r.left)/r.width)); const d=(A._id===id&&A.duration&&isFinite(A.duration))?A.duration:(card._dur||0); if(!d) return; unlocked=true; seekTo(card,id,p*d); };
    tr.onpointerdown=ev=>{ drag=true; try{ tr.setPointerCapture(ev.pointerId); }catch(e){} at(ev); ev.preventDefault(); };
    tr.onpointermove=ev=>{ if(drag) at(ev); }; tr.onpointerup=tr.onpointercancel=()=>{ drag=false; };
    tr.onkeydown=ev=>{ if(ev.key==='ArrowLeft'||ev.key==='ArrowRight'){ const base=(A._id===id)?A.currentTime:0; seekTo(card,id,base+(ev.key==='ArrowRight'?5:-5)); ev.preventDefault(); } }; }
  card.querySelectorAll('.pl-spd').forEach(sp=>{ sp.onclick=()=>{ speed=+sp.dataset.s; A.playbackRate=speed; card.querySelectorAll('.pl-spd').forEach(x=>x.classList.toggle('on',+x.dataset.s===speed)); }; });
  b.onclick=()=>{ unlocked=true; ac();
    if((!A.paused&&!A.ended&&A._id===id)||cur){ stopWA(); try{A.pause()}catch(e){} if(card0) card0.classList.remove('playing'); setPlayUI(b,false);
      const s1=st(); s1.mute=true; save(s1); try{ const mm=document.getElementById('plmute'); if(mm) mm.innerHTML=IC.mute; }catch(e){} }
    else { const s0=st(); if(s0.mute){ s0.mute=false; save(s0); try{ const mm=document.getElementById('plmute'); if(mm) mm.innerHTML=IC.vol; }catch(e){} } playClip(id,card); } };
  /* مفيش autoplay لصوت الكتاب: بيتشغّل بالضغط بس (ووضع «الدرس كله» ليه مساره لوحده) */

}
/* بركة إنجليزي: pool بيتاخد منه عشوائي، بيشتغل فوق صوت المكافأة، وعمره ما بيغطي سؤال بيتقري */
window.__dkPraise=function(){
  try{
    const arr=window.DK_PRAISE||[]; if(!arr.length) return;
    if(!soundOn()) return;
    if(!A.paused&&!A.ended&&A._id) return;        // السؤال لسه بيتقري
    const i=Math.floor(Math.random()*arr.length);
    if(!window.__dkPrAu){ window.__dkPrAu=new Audio(); window.__dkPrAu.volume=0.85; }
    window.__dkPrAu.src=arr[i]; window.__dkPrAu.play().catch(function(){});
  }catch(e){}
};
/* خطوة الكلام: تسجيل/سماع/مقارنة — إذن الميكروفون بيتطلب عند الضغط بس */
if(!window.__dkSpeak){ window.__dkSpeak=1;
  document.addEventListener('click',function(e){
    const t=e.target; if(!t||!t.closest) return;
    const box=t.closest('.pl-speak'); if(!box) return;
    const msg=box.querySelector('.pl-sp-msg'), rb=box.querySelector('.pl-sp-rec'),
          mb=box.querySelector('.pl-sp-mine');
    if(t.closest('.pl-sp-book')){ const id=box.getAttribute('data-a'), card=box.closest('.pl-card'); if(id&&card) playClip(id,card); return; }
    if(t.closest('.pl-sp-mine')){ if(box._url){ try{ if(box._au) box._au.pause(); box._au=new Audio(box._url); box._au.play(); }catch(x){} } return; }
    if(t.closest('.pl-sp-rec')){
      if(box._rec&&box._rec.state==='recording'){ try{box._rec.stop()}catch(x){} return; }
      if(!navigator.mediaDevices||!navigator.mediaDevices.getUserMedia){ msg.textContent='المتصفح ده مش بيسجّل صوت. تقدر تسمع صوت الكتاب وتكمّل عادي.'; return; }
      try{ if(window.__dkStopAudio) window.__dkStopAudio(); }catch(x){}
      navigator.mediaDevices.getUserMedia({audio:true}).then(function(st){
        const chunks=[]; const rec=new MediaRecorder(st); box._rec=rec;
        rec.ondataavailable=function(ev){ if(ev.data&&ev.data.size) chunks.push(ev.data); };
        rec.onstop=function(){
          try{ st.getTracks().forEach(function(k){k.stop();}); }catch(x){}
          const b=new Blob(chunks,{type:rec.mimeType||'audio/webm'});
          if(box._url){ try{ URL.revokeObjectURL(box._url); }catch(x){} }
          box._url=URL.createObjectURL(b);
          if(mb) mb.disabled=false; if(rb) rb.textContent='🎤 سجّل تاني';
          if(msg) msg.textContent='سجّلت. اسمع نفسك وقارن بصوت الكتاب.';
        };
        rec.start(); if(rb) rb.textContent='⏹ وقّف التسجيل'; if(msg) msg.textContent='بيسجّل…';
      }).catch(function(){
        if(msg) msg.textContent='الميكروفون مش مسموح. تقدر تسمع صوت الكتاب وتكمّل عادي.';
        if(rb) rb.disabled=false;
      });
    }
  },false);
}
function esc(t){ return t; }

function review(q0){
  stopAudio(); const _isQuiz=!!(q0&&q0.length); const queue=_isQuiz?q0.slice():missed.slice(); let qi=0;
  function one(){
    if(qi>=queue.length){ if(!_isQuiz){ reviewed=true; missed=[]; } sfx('done'); render(); scrollTo(0,0); return; }
    const o=queue[qi]; let opts, ans, idxs0=[0,1,2,3];
    if(o.t==='tf'){ opts=['صح','غلط']; ans=o.ans?0:1; }
    else { const idxs=o.opts.map((_,i)=>i); for(let i=idxs.length-1;i>0;i--){ const j=Math.floor(Math.random()*(i+1)); [idxs[i],idxs[j]]=[idxs[j],idxs[i]]; } opts=idxs.map(i=>o.opts[i]); ans=idxs.indexOf(o.ans); idxs0=idxs; }
    let h='<div class="pl-top"><div class="pl-bar"><i style="width:'+Math.round(qi/queue.length*100)+'%"></i></div><div class="pl-count">سؤال '+AR(qi+1)+' من '+AR(queue.length)+'</div></div>';
    var HDR=_isQuiz?['🎯','كويز الدرس','أسئلة من الدرس ده. مفيش إجابة بتظهر قبل ما تختار.']:['🔁','مراجعة الأخطاء','الأسئلة اللي غلطت فيها، حلّها صح قبل ما تخلّص.'];
    h+='<div class="pl-card" id="plc"><div class="big">'+HDR[0]+'</div><h2 style="margin:0 0 6px">'+HDR[1]+'</h2><div class="pl-hint" style="color:#666;margin-bottom:10px">'+HDR[2]+'</div><div class="pl-q">'+o.q+'</div>';
    opts.forEach((t,k)=>{ h+='<button class="pl-opt" data-k="'+k+'">'+t+'</button>'; });
    h+='<div id="plfb" aria-live="polite"></div></div>';
    root.innerHTML=h;
    root.querySelectorAll('.pl-opt').forEach(b=>b.onclick=()=>{
      const k=+b.dataset.k, fb=document.getElementById('plfb'); unlocked=true; ac();
      if(k===ans){ b.classList.add('right'); try{window.__dkExMark&&window.__dkExMark(true);}catch(e){} sfx('right'); burst(b); if(window.__dkPraise) window.__dkPraise(); const q=st(); const key=LID+':rv:'+S.indexOf(o); if(!q.sx[key]){ q.sx[key]=1; save(q); xp(3); }
        fb.innerHTML='<div class="pl-fb ok">✅ صح! '+(o.why?'<div style="font-size:17px;font-weight:600;margin-top:4px">'+o.why+'</div>':'')+'<button class="pl-next" id="plgo">كمّل</button></div>';
        document.getElementById('plgo').onclick=()=>{ sfx('click'); qi++; one(); scrollTo(0,0); };
      } else { sfx('wrong'); b.classList.add('wrong'); const oix=(o.t==='tf'?k:idxs0[k]); fb.innerHTML='<div class="pl-fb no">❌ لأ، '+((o.ex&&o.ex[oix])?o.ex[oix]:'جرّب تاني')+'<div style="font-weight:800;margin-top:6px">جرّب اختيار تاني 👆</div></div>'; setTimeout(()=>{b.classList.remove('wrong');b.style.opacity=.45;b.disabled=true;},420); }
    });
  }
  one(); scrollTo(0,0);
}
function wireBar(){ const bar=document.querySelector('.pl-top .pl-bar'), cnt=document.querySelector('.pl-top .pl-count'); if(!bar||!cnt||S.length<2) return; const N=S.length, _R=PARTS[partOf(idx)], NL=S.filter(function(x){return x.t!=='end'}).length, IL=S.slice(0,idx+1).filter(function(x){return x.t!=='end'}).length-1;
  bar.className='pl-bar pl-stepper'; bar.removeAttribute('role'); bar.removeAttribute('tabindex'); bar.innerHTML='<button type="button" class="pl-st pl-stp">\u2192 \u0633\u0627\u0628\u0642</button><span class="pl-stl"></span><button type="button" class="pl-st pl-stn">\u062a\u0627\u0644\u064a \u2190</button>';
  const p=bar.querySelector('.pl-stp'), n=bar.querySelector('.pl-stn'), l=bar.querySelector('.pl-stl');
  const q0=S[idx]&&(S[idx].t==='mc'||S[idx].t==='tf'||S[idx].t==='recall'||S[idx].t==='write');
  l.textContent=(q0?'\u0633\u0624\u0627\u0644 ':'\u0643\u0627\u0631\u062a ')+AR(IL+1)+' \u0645\u0646 '+AR(NL); cnt.innerHTML='<span>'+AR(IL+1)+'</span><span>/</span><span>'+AR(NL)+'</span>'; cnt.onclick=null; cnt.style.cursor='default';
  p.disabled=idx<=_R[0]; n.disabled=idx>=N-1;
  window.__ans=window.__ans||{};
  const go=k=>{ if(k<0||k>=N||k===idx) return; if(k>=_R[1]&&NP>1){ pend=true; window.__dkNav=1; render(); window.scrollTo(0,0); return; } if(k<_R[0]) return; const y=window.scrollY;
    try{ const c=document.getElementById('plc'); if(c&&c.querySelector('.pl-opt.right,.pl-opt.wrong')){ window.__ans[idx]={o:[].map.call(c.querySelectorAll('.pl-opt'),x=>x.className),f:(document.getElementById('plfb')||{}).innerHTML||''}; } }catch(e){}
    idx=k; back=false; window.__dkNav=1; render();
    try{ const r=window.__ans[idx]; if(r&&(S[idx].t==='mc'||S[idx].t==='tf')){ const c=document.getElementById('plc'); [].forEach.call(c.querySelectorAll('.pl-opt'),(x,i)=>{ if(r.o[i]){ x.className=r.o[i]; } x.disabled=true; }); const fb=document.getElementById('plfb'); if(fb){ fb.innerHTML=r.f; const g=document.getElementById('plgo'); if(g) g.onclick=()=>go(idx+1); } } }catch(e){}
    window.scrollTo(0,y); requestAnimationFrame(()=>window.scrollTo(0,y)); };
  p.onclick=ev=>{ ev.preventDefault(); go(idx-1); }; n.onclick=ev=>{ ev.preventDefault(); go(idx+1); }; window.__plgo=go;
}
function lcAward(){ const cur=S[idx]; if(PEEK||!cur||cur.t!=='learn') return; const q=st(); q.sx=q.sx||{}; const k=LID+':lc:'+idx; if(q.sx[k]) return; q.sx[k]=1; const n=(q.sx[LID+':lcn']||0)+1; q.sx[LID+':lcn']=n; save(q); if(n%4===0) xp(10,'📖'); }
window.__ans=window.__ans||{};
function snapAns(){ try{ const c=document.getElementById('plc'); if(c&&S[idx]&&(S[idx].t==='mc'||S[idx].t==='tf')&&c.querySelector('.pl-opt.right,.pl-opt.wrong')){ window.__ans[idx]={o:[].map.call(c.querySelectorAll('.pl-opt'),x=>x.className),f:(document.getElementById('plfb')||{}).innerHTML||''}; } }catch(e){ window.__e=String(e) } }
function restoreAns(){ try{ const r=window.__ans[idx]; if(r&&(S[idx].t==='mc'||S[idx].t==='tf')){ const c=document.getElementById('plc'); [].forEach.call(c.querySelectorAll('.pl-opt'),(x,i)=>{ if(r.o[i]){ x.className=r.o[i]; } x.disabled=true; }); const fb=document.getElementById('plfb'); if(fb){ fb.innerHTML=r.f; const g=document.getElementById('plgo'); if(g) g.onclick=()=>{ go(1); }; } } }catch(e){ window.__e=String(e) } }
if(!window.__ansWired){ window.__ansWired=1; document.addEventListener('click',e=>{ if(e.target.closest&&e.target.closest('.pl-opt')) setTimeout(snapAns,30); },true); }
let PERM={};
function permOf(s){ if(s.t!=='mc'||s.ns||!s.opts||s.opts.length<2) return null; const k=S.indexOf(s); if(!PERM[k]){ const a=s.opts.map((_,i)=>i); for(let i=a.length-1;i>0;i--){ const j=Math.floor(Math.random()*(i+1)); [a[i],a[j]]=[a[j],a[i]]; } PERM[k]=a; } return PERM[k]; }
function hoistNav(){ const gh=document.getElementById('plghost'); const real=document.querySelector('#plc .pl-nav, main .pl-nav');
  const tag=String(idx);
  if(real){ if(real.id==='plnavw'&&real.style.display==='none'){ real.style.setProperty('display','none','important'); if(gh) gh.remove(); return; } if(gh) gh.remove();
    /* شريط الكارت هو الصالح — أي شريط قديم متسيّب من كارت سابق بيتشال */
    document.querySelectorAll('body > .pl-nav:not(#plghost)').forEach(e=>{ if(e!==real) e.remove(); });
    real.setAttribute('data-nav-card',tag);
    if(real.parentElement!==document.body){ document.body.appendChild(real); } return; }
  /* الكارت مالوش شريط (أسئلة/كتابة): شيل أي شريط قديم قبل ما نعمل واحد جديد */
  document.querySelectorAll('body > .pl-nav[data-nav-card]').forEach(e=>{ if(e.getAttribute('data-nav-card')!==tag) e.remove(); });
  const bn=document.querySelector('body > .pl-nav:not(#plghost)'); if(bn) return;
  const cur=S[idx]; if(!cur||cur.t==='end'||!document.getElementById('plc')){ if(gh) gh.remove(); return; }
  if(gh){ const cb=document.querySelector('#plc #plfb button'); const gn=gh.querySelector('.pl-next');
    /* «التالي» مفتوح دايمًا: التنقل حر على كل الكروت، مفيش بوابة استماع أو إجابة */
    if(gn){ gn.disabled=false; gn.style.opacity='1'; gn.style.pointerEvents='auto';
      if(cb){ gn.style.display='none'; } else { gn.style.display=''; }
      /* «التالي» تحت = كارت واحد بالظبط، ومش بيغطي على «كمّل» */
      gn.onclick=()=>{ unlocked=true; sfx('click'); go(1); }; } return; }
  const g=document.createElement('div'); g.className='pl-nav'; g.id='plghost';
  g.innerHTML=(idx>0?'<button class="pl-back" aria-label="رجوع">→ السابق</button>':'')+'<button class="pl-next">التالي</button>';
  const b=g.querySelector('.pl-back'); if(b) b.onclick=()=>{ unlocked=true; sfx('click'); if(idx>0){ idx--; back=true; window.__dkNav=1; render(); scrollTo(0,0);} };
  const gx=g.querySelector('.pl-next'); gx.onclick=()=>{ unlocked=true; sfx('click'); go(1); };
  document.body.appendChild(g); }
if(!window.__navObs){ window.__navObs=1; const go=()=>{ try{ if(document.getElementById('plc')) hoistNav(); }catch(e){} }; new MutationObserver(()=>{ clearTimeout(window.__navT); window.__navT=setTimeout(go,30); }).observe(document.body,{childList:true,subtree:true}); }
function bandUI(){ try{ const h=document.getElementById('lhead'); if(!h) return; let ring=h.querySelector('.lh-ring'); if(!ring){ ring=document.createElement('div'); ring.className='lh-ring'; ring.innerHTML='<i></i><b></b>'; h.appendChild(ring); }
  document.querySelectorAll('.pl-stepper').forEach(e=>e.style.setProperty('display','none','important'));
  { const m=document.getElementById('plmute'); if(m&&!h.contains(m)){ h.querySelectorAll('.pl-mute').forEach(x=>x.remove()); m.classList.add('lh-mute'); const at=h.querySelector('.lh-att'); h.insertBefore(m,at||null); } }
  document.querySelectorAll('.pl-nav .pl-back').forEach(e=>{ if(e.textContent.trim()==='\u2192'){ e.textContent='\u2192 \u0627\u0644\u0633\u0627\u0628\u0642'; } });
  try{ hoistNav(); }catch(e){}
  try{ const hd=document.getElementById('lhead'); if(hd&&S.some(x=>x.t==='learn'&&hasClip(x.a))){ let lb=document.getElementById('lhlisten'); if(!lb){ lb=document.createElement('button'); lb.id='lhlisten'; lb.type='button'; hd.insertAdjacentElement('afterend',lb); lb.onclick=()=>{ if(listen){ listen=false; stopAudio(); render(); return; } listen=true; unlocked=true; ac(); const s0=st(); if(s0.mute){ s0.mute=false; save(s0); } render(); }; } lb.className=listen?'on':''; lb.innerHTML=listen?'<span>\u23f9</span> \u0625\u064a\u0642\u0627\u0641 \u0627\u0644\u062a\u0634\u063a\u064a\u0644 \u0627\u0644\u0645\u062a\u0648\u0627\u0635\u0644':'<span>\u25b6</span> \u0634\u063a\u0651\u0644 \u0627\u0644\u062f\u0631\u0633 \u0643\u0644\u0647 \u0645\u0646 \u063a\u064a\u0631 \u0623\u0633\u0626\u0644\u0629'; } }catch(e){}
  let rl=document.getElementById('plrail'); if(!rl){ rl=document.createElement('div'); rl.id='plrail'; rl.className='pl-rail'; rl.setAttribute('aria-hidden','true'); h.insertAdjacentElement('afterend',rl); }
  { const N=S.length; if(rl.children.length!==N){ rl.innerHTML=new Array(N+1).join('<i></i>'); } const cur=Math.min(N-1,Math.floor(idx/S.length*N)); [].forEach.call(rl.children,(e,k)=>{ e.className=k<cur?'d':(k===cur?'c':''); }); const ce=rl.children[cur]; if(ce&&ce.scrollIntoView){ try{ rl.scrollLeft=ce.offsetLeft-rl.clientWidth/2+ce.clientWidth/2; }catch(e){} } }
  try{ rl.removeAttribute('aria-hidden'); if(!rl.__wired){ rl.__wired=1; rl.onclick=e=>{ const t=e.target.closest&&e.target.closest('i'); if(!t||t.parentNode!==rl) return; const k=[].indexOf.call(rl.children,t); if(k>=0&&window.__plgo){ unlocked=true; window.__plgo(k); } }; }
    let mt=document.getElementById('plmeta'); if(!mt){ mt=document.createElement('div'); mt.id='plmeta'; mt.innerHTML='<span class="pm-n"></span><button type="button" class="pm-r"><svg viewBox="0 0 24 24" width="1.1em" height="1.1em" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="vertical-align:-.18em;margin:0 .4em"><path d="M3 12a9 9 0 1 0 3-6.7"/><path d="M3 4v5h5"/></svg>\u0645\u0646 \u0627\u0644\u0623\u0648\u0644</button>'; rl.insertAdjacentElement('afterend',mt); mt.querySelector('.pm-r').onclick=()=>{ inConfirm('تبدأ الدرس من الأول؟','أيوه، من الأول','لأ',function(){ unlocked=true; sfx('click'); idx=0; gained=0; missed=[]; reviewed=false; PERM={}; render(); scrollTo(0,0); }); }; }
    const _N2=S.filter(x=>x.t!=='end').length; const _X2=S.slice(0,idx+1).filter(x=>x.t!=='end').length; mt.querySelector('.pm-n').textContent='\u0643\u0627\u0631\u062a '+AR(_X2)+' \u0645\u0646 '+AR(_N2); }catch(e){}
  const pr=Math.round((idx+1)/S.length*100); ring.style.setProperty('--p',pr+'%'); ring.querySelector('b').textContent=AR(pr)+'\u066a';
  const d=document.querySelector('details.accx'); let ch=h.querySelector('.lh-att');
  if(!ch){ if(!d){ if(!window.__bt){ window.__bt=1; setTimeout(()=>{ window.__bt=0; try{ bandUI(); }catch(e){} },700); } return; } ch=document.createElement('button'); ch.type='button'; ch.className='lh-att'; ch.innerHTML='<span class="lh-ic">☰</span> <span>ملحقات الدرس</span>'; ch.setAttribute('aria-label','ملحقات الدرس'); ch.title='ملحقات الدرس'; h.appendChild(ch); d.open=true; ch.onclick=(ev)=>{ ev.stopPropagation(); const dd=document.querySelector('details.accx'); dd.open=true; dd.style.top=(h.getBoundingClientRect().bottom+8)+'px'; dd.classList.toggle('sheet'); ch.setAttribute('aria-expanded',dd.classList.contains('sheet')?'true':'false'); }; document.addEventListener('click',e=>{ const dd=document.querySelector('details.accx'); if(dd&&dd.classList.contains('sheet')&&!dd.contains(e.target)&&!ch.contains(e.target)) dd.classList.remove('sheet'); }); } }catch(e){ window.__e=String(e) } }
/* تشغيل تلقائي عند التقليب: الشرح الأول، وبعد ما يخلص صوت الكتاب — واحد بس في نفس الوقت */
function navAuto(auto){
  if(!auto) return;
  try{ if(!soundOn()) return; }catch(e){ return; }
  var c=document.getElementById('plc'); if(!c) return;
  var nb=c.querySelector('.pl-narrplay');
  if(nb){ window.__dkArm='narr'; try{ playNarr(nb); }catch(e){} return; }
  var id=c._aid;
  if(id){ try{ if(hasClip(id)){ window.__dkArm=''; playClip(id,c); } }catch(e){} }
}

function render(){ var _nav=window.__dkNav; window.__dkNav=0; try{ document.body.classList.remove('dk-pend'); document.querySelectorAll('body>.pl-nav').forEach(e=>e.remove()); }catch(e){} if(pend){ pendCard(); try{ bandUI(); }catch(e){ window.__e2=String(e) } return; } render0(); try{ bandUI(); }catch(e){ window.__e=String(e) } try{ partsUI(); }catch(e){} try{ lcAward(); }catch(e){} try{ addRev(); }catch(e){} try{ wireBar(); }catch(e){} try{ document.querySelectorAll('.pl-stepper').forEach(e=>e.style.setProperty('display','none','important')); }catch(e){} restoreAns();  try{ navAuto(_nav); }catch(e){} }
function addRev(){ const cur=S[idx]; if(cur&&cur.t==='learn'){ return; } if(false){ const r=document.createElement('button'); r.className='pl-btn2'; r.type='button'; r.id='plrestart'; r.style.cssText='margin:10px auto 0;display:block'; r.textContent='🔁 أعيد الدرس من الأول'; r.onclick=()=>{ idx=0; back=false; render(); window.scrollTo(0,0); }; document.getElementById('plc').appendChild(r); return; } if(!cur||['mc','tf','recall','write'].indexOf(cur.t)<0||!document.getElementById('plc')) return;
  const b=document.createElement('button'); b.className='pl-btn2'; b.id='plrev'; b.type='button'; b.style.cssText='margin:10px auto 0;display:block'; b.textContent='📖 ارجع لنص الدرس';
  const host=document.getElementById('plc'); host.appendChild(b);
  b.onclick=()=>{ if(document.getElementById('plrevbox')) return; const o=document.createElement('div'); o.id='plrevbox'; o.setAttribute('role','dialog'); o.style.cssText='position:fixed;inset:0;z-index:9999;background:rgba(0,0,0,.45);display:flex;align-items:flex-end;justify-content:center';
    let body=''; for(let i=0;i<idx;i++){ const x=S[i]; if(x.t==='section') body+='<h3 style="margin:16px 0 6px;color:#009880">'+x.h.replace(/^(<span class="em">.*?<\/span>\s*)+/,'')+'</h3>'; else if(x.t==='learn') body+='<div class="pl-text" style="margin:0 0 12px;padding:10px 12px;border:1px solid #D6E6F2;border-radius:14px">'+x.h+'</div>'; }
    o.innerHTML='<div style="background:#fff;width:100%;max-width:680px;max-height:86vh;overflow:auto;border-radius:22px 22px 0 0;padding:16px 16px 24px;direction:rtl"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px"><b style="font-size:1.05rem;flex:1;min-width:0">📖 نص الدرس</b><button type="button" class="pl-btn2" id="plrevx" style="margin:0;width:auto;flex:none;padding:6px 12px;font-size:.85rem;white-space:nowrap;min-height:0">رجوع للسؤال ✖</button></div>'+(body||'<div class="u">لسه ما فيش نص قبل السؤال ده.</div>')+'</div>';
    document.body.appendChild(o); const close=()=>{ o.remove(); }; document.getElementById('plrevx').onclick=close; o.addEventListener('click',e=>{ if(e.target===o) close(); }); }; }
function exInfo(){
  let si=-1; for(let i=idx;i>=0;i--){ if(S[i].t==='section'){ si=i; break; } }
  if(si<0) return null;
  let sj=S.length; for(let i=si+1;i<S.length;i++){ if(S[i].t==='section'||S[i].t==='end'){ sj=i; break; } }
  const items=[]; for(let i=si+1;i<sj;i++){ const t=S[i].t; if(t==='mc'||t==='tf') items.push(i); }
  if(items.length<2) return null;
  const mm=String(S[si].h||'').match(/(\d+\.\d+)/); const key=LID+':'+(mm?mm[1]:si);
  const q=st(); q.ex=q.ex||{}; const e=q.ex[key]||{r:[]};
  const pos=items.indexOf(idx); if(pos<0) return null;
  return {key:key,sec:mm?mm[1]:'',n:items.length,pos:pos+1,right:(e.r||[]).length,items:items};
}
window.__dkExMark=function(ok){
  try{ const x=exInfo(); if(!x||!ok) return; const q=st(); q.ex=q.ex||{}; const e=q.ex[x.key]||{r:[]}; e.r=e.r||[];
    if(e.r.indexOf(idx)<0){ e.r.push(idx); q.ex[x.key]=e; save(q); }
    const bar=document.querySelector('.pl-exbar'); if(bar){ const sc=bar.querySelector('.pl-exsc'); if(sc) sc.textContent='صح '+AR(e.r.length); }
  }catch(e){}
};
function exBar(){
  const x=exInfo(); if(!x) return '';
  const pct=Math.round((x.pos-1)/Math.max(1,x.n)*100);
  return '<div class="pl-exbar"><span class="pl-exq">سؤال '+AR(x.pos)+' من '+AR(x.n)+'</span><span class="pl-exsc">صح '+AR(x.right)+'</span><i style="width:'+pct+'%"></i></div>';
}
function speakBox(id){
  if(!id||!hasClip(id)) return '';
  return '<div class="pl-speak" data-a="'+id+'"><div class="pl-sp-h">اتكلم إنجليزي: اسمع، سجّل صوتك، قارن</div>'+
    '<div class="pl-sp-row"><button type="button" class="pl-sp-rec">🎤 سجّل</button>'+
    '<button type="button" class="pl-sp-mine" disabled>▶ تسجيلك</button>'+
    '<button type="button" class="pl-sp-book">🔊 صوت الكتاب</button></div>'+
    '<div class="pl-sp-msg" aria-live="polite"></div></div>';
}
function cropFor(sec){ try{ const m=(window.DK_CROPS||{})[LID]; if(!m) return null; for(let i=0;i<m.length;i++){ if(m[i].sec===sec) return m[i]; } }catch(e){} return null; }
function cropHTML(s){
  /* section headings may number the exercise in Arabic-Indic digits (٥.٣) */
  const hh=String(s.h||'').replace(/[\u0660-\u0669]/g,d=>String(d.charCodeAt(0)-0x0660));
  const mm=hh.match(/(\d+\.\d+)/); if(!mm) return '';
  const c=cropFor(mm[1]); if(!c) return '';
  const imgs=c.imgs||[c.img], ws=c.w||[0], hs=c.hs||[];
  let im='';
  for(let i=0;i<imgs.length;i++){ im+='<button type="button" class="pl-cropbtn" aria-label="افتح الصورة بالحجم الكامل"><img class="pl-crop" src="'+imgs[i]+'" alt="صفحة الكتاب — القسم '+mm[1]+'"'+(ws[i]?(' width="'+ws[i]+'" height="'+(hs[i]||c.h)+'"'):'')+' loading="lazy"></button>'; }
  if(c.cols) im='<div class="pl-cropgrid" style="--n:'+c.cols+'">'+im+'</div>';
  return '<figure class="pl-cropfig">'+im+
    '<figcaption><a href="#" class="pl-croplink" data-page="'+c.page+'">الصفحة كاملة</a></figcaption></figure>';
}
function render0(){ try{ stopNarr(); }catch(e){} try{ stopAudio(); }catch(e){}
  stopAudio();
  if(listen&&S[idx].t!=='learn'&&S[idx].t!=='end'&&S[idx].t!=='checkpoint'){ const j=listenFind(idx); if(j>=0) idx=j; else { listen=false; idx=S.length-1; } }
  if(S[idx].t==='end') listen=false;
  listenI=idx;
  if(S[idx].t==='end'&&missed.length&&!reviewed){ review(); return; }
  const s=S[idx]; const _pr=PARTS[partOf(idx)]; const pct=Math.round(idx/Math.max(1,S.length-1)*100);
  const st0=st(); if(!PEEK) st0.steps[LID]=idx; if(!PEEK) st0.last={id:LID,t:Date.now(),title:(document.querySelector('#lhead h1')||{}).textContent||LID}; save(st0);
  let h='<div class="pl-top"><div class="pl-bar"><i style="width:'+pct+'%"></i></div><div class="pl-count" dir="ltr">'+'<span>'+AR(S.slice(0,idx+1).filter(function(x){return x.t!=='end'}).length)+'</span><span>/</span><span>'+AR(S.filter(function(x){return x.t!=='end'}).length)+'</span>'+'</div><button class="pl-mute" id="plmute" aria-label="الصوت">'+(soundOn()?IC.vol:IC.mute)+'</button></div>';
  h+='<div class="pl-card'+(back?' back':'')+(s.t==='section'?' pl-section':'')+(s.t==='end'?' pl-end':'')+'" id="plc">';
  if(s.t==='mc'||s.t==='tf') h+=exBar();

  { if(s.narr&&s.t!=='learn') h+=narrBox(s); const _au=(s.t==='learn')?null:(s.au||null); if(_au) h+=audioBox(_au, s.narr?'🎧 اسمع السؤال':null); }  const nxt='<div class="pl-nav">'+(idx>0&&s.t!=='end'?'<button class="pl-back" aria-label="رجوع">→</button>':'')+'<button class="pl-next" id="plnext">التالي</button></div>';
  if(s.t==='learn'){ const _ri=(window.STEPS?window.STEPS.indexOf(s):-1)+1; const _ex=(window.DK_EXPLAIN||{})[LID+'|'+_ri]; const _body=explainHTML(_ex,s.h)||('<div class="pl-text">'+s.h+'</div>');
    h+=(s.narr?narrBox(s):'')+audioBox(s.a, s.narr?'🎧 اسمع الكلمة':null)+_body+((LID==='dk-04'&&s.a)?speakBox(s.a):'')+nxt; }
  else if(s.t==='section'){ const _t=s.h.replace(/^(<span class="em">.*?<\/span>\s*)+/,''), _r=/تذكّر واكتب/.test(s.h), _p=_t.replace(/<[^>]+>/g,'').trim(), _q=/^(الكويز|اختبر نفسك|Quiz)/i.test(_p);
    h+='<div class="big">'+(((document.querySelector('.lesson-head .emoji .em')||{}).textContent||'').trim()||IC.doc)+'</div><div class="pl-sec-kick">'+(_r?'تمرين قصير':(_q?'اختبار سريع':'بداية جزء جديد'))+'</div><h2>'+_t+'</h2>'+cropHTML(s)+((function(){const _ri=(window.STEPS?window.STEPS.indexOf(s):-1)+1;const _x=(window.DK_EXPLAIN||{})[LID+'|'+_ri];return _x?explainHTML(_x,null):'';})())+'<p class="pl-sec-sub">'+(s.sub?s.sub:(_r?'اقفل الصفحة وفكّر: إيه أهم فكرة في الجزء اللي فات؟ اكتبها في دماغك في سطر واحد، وبعدها شوف الإجابة.':(_q?'كام سؤال سريع يتأكدوا إنك فهمت. خد وقتك.':'الجزء ده بيشرح «'+_p+'» على كروت قصيرة. امشي كارت كارت، وفي الآخر سؤال بيتأكد إنك فهمت.')))+'</p>'+nxt.replace('>التالي<','>'+(_r?'شوف الإجابة':(_q?'يلا نختبر':'يلا نبدأ'))+'<'); }
  else if(s.t==='checkpoint'){ const doneN=S.slice(0,idx).filter(x=>x.t==='learn').length;
    h+='<div class="big">☕</div><h2>محطة استراحة</h2><div class="pl-sec-sub">خلّصت '+doneN+' كارت شرح. خد نفس، لو حابب وقفة دقيقة وقف، وبعدين كمّل.</div>'+nxt.replace('>التالي<','>كمّل<'); }
  else if(s.t==='rule'){ const _ri=(window.STEPS?window.STEPS.indexOf(s):-1)+1; const _x=(window.DK_EXPLAIN||{})[LID+'|'+_ri];
    const _box='<div class="pl-rule"><div class="pl-rule-h">'+IC.pin+' القاعدة بالعامية</div><div class="pl-rule-b">'+s.h+'</div></div>';
    if(_x){ var _en=explainHTML({en:(_x.en||'')},null); h+=_box+(_en||'')+nxt; }
    else { h+=_box+nxt; } }
  else if(s.t==='mc'||s.t==='tf'){
    h+='<div class="pl-q">'+s.q+'</div>';
    if(s.hint) h+='<div class="pl-hintbox"><button type="button" class="pl-hintbtn" id="plhint">'+IC.hint+' إزاي أحل السؤال؟</button><div class="pl-hintbody" id="plhintbody" hidden>'+s.hint+'</div></div>';
    const P0=permOf(s); const opts=s.t==='tf'?(s.tfo||['صح','غلط']):(P0?P0.map(i=>s.opts[i]):s.opts);
    opts.forEach((o,k)=>{ h+='<button class="pl-opt" data-k="'+k+'">'+o+'</button>'; });
    h+='<div id="plfb" aria-live="polite"></div>';
  }
  else if(s.t==='recall'){ h+='<div class="pl-q">'+s.q+'</div><div class="pl-hint" style="color:#666;margin-bottom:10px">اكتب إجابتك بإيدك الأول، وبعدين اضغط.</div><textarea class="pl-write" id="plrw" placeholder="اكتب إجابتك هنا… بتتحفظ عندك"></textarea><button class="pl-next" id="plshow" style="background:#0088D0;box-shadow:0 6px 0 #0069A8">الإجابة النموذجية</button><button class="pl-btn2" id="plskip" style="margin-top:8px">تخطي السؤال</button><div id="plfb" aria-live="polite"></div>'; }
  else if(s.t==='write'){ h+='<div class="pl-q">'+s.q+'</div>'+(s.a?'<div id="plmodel"></div>':'')+'<textarea class="pl-write" id="plw" placeholder="اكتب إجابتك هنا… بتتحفظ عندك"></textarea>'+MICBAR+(s.a?'<button class="pl-next" id="plsub" style="background:#0088D0;box-shadow:0 6px 0 #0069A8">سلّم إجابتي وقارنها</button><button class="pl-btn2" id="plshowm" style="margin-top:8px">الإجابة النموذجية</button><button class="pl-btn2" id="plskip" style="margin-top:8px">تخطي السؤال</button>':'')+(s.a?'<div id="plhw" style="margin:10px 0;padding:8px 12px;border-radius:12px;background:#eef6fb;color:#35566b;font-weight:700;font-size:15px;text-align:center">✍️ اكتب إجابتك، وبعدين اضغط «الإجابة النموذجية» تقارن — زر «التالي» بيظهر بعدها</div>':'')+'<div class="pl-nav" id="plnavw">'+(idx>0?'<button class="pl-back" aria-label="رجوع">→</button>':'')+'<button class="pl-next" id="plnext">التالي</button></div>'+(s.a?'<div class="pl-hint" id="plnexthint" style="color:#888;font-size:13px;margin-top:8px;text-align:center">«التالي» شغال في أي وقت — مش لازم تسلّم</div>':''); }
  else if(s.t==='end'){
    const pdf=M.pdf&&M.pdf[LID];
    h+='<div class="big">🏆</div><h2>برافو! خلصت الدرس</h2><div class="xps">'+(gained>0?'⭐ كسبت '+AR(gained)+' نقطة في الدرس ده':'⭐ خلّصت الدرس — كل خطوة عدّت، واللي غلطت فيه مستني في المراجعة')+'</div>';
    h+=pdf?'<a class="pl-btn2" href="/poetry-journey-pdf/pdf/'+pdf+'" target="_blank" rel="noopener">'+IC.doc+' حمّل PDF الدرس كامل بالتمارين</a>':'<div class="pl-btn2 off">📄 PDF الدرس كامل بالتمارين — قريبًا</div>';
    if(s.teaser) h+='<div class="pl-text" style="font-size:20px;line-height:1.9;margin:8px 0">'+s.teaser+'</div>';
    h+='<button class="pl-btn2" id="plquiz" style="background:#009880;color:#fff;border-color:#009880">🎯 كويز الدرس — '+AR(Math.min(8,S.filter(function(x){return x.t==='mc'||x.t==='tf';}).length))+' أسئلة من الدرس</button>';
    h+='<button class="pl-next" id="plfin">أنهي الدرس ✅</button><button class="pl-btn2" id="plrest"><svg viewBox="0 0 24 24" width="1.1em" height="1.1em" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="vertical-align:-.18em;margin:0 .4em"><path d="M3 12a9 9 0 1 0 3-6.7"/><path d="M3 4v5h5"/></svg>ابدأ الدرس من الأول</button>';
    if(s.extra) h+='<div class="pl-src">'+s.extra+'</div>';
  }
  h+='</div>';
  root.innerHTML=h; back=false;
  try{ const _b=document.getElementById('plshowm')||document.getElementById('plshow'); if(_b){ _b.style.display=''; } }catch(e){}
  const _sk=document.getElementById('plskip'); if(_sk) _sk.onclick=()=>{ unlocked=true; sfx('click'); go(1); };
  const card=document.getElementById('plc'); try{ setupTabs(card); }catch(e){} wireAudio(card,(s.t==='learn')?s.a:(s.au||null));
  /* مفيش تشغيل تلقائي للشرح: الطالب هو اللي بيضغط */
  try{ const hb=document.getElementById('plhint'); if(hb){ hb.onclick=()=>{ const b=document.getElementById('plhintbody'); if(!b) return; b.hidden=!b.hidden; hb.classList.toggle('open',!b.hidden); sfx('click'); }; } }catch(e){}
  document.getElementById('plmute').onclick=()=>{ const q=st(); q.mute=soundOn(); save(q); if(q.mute){ stopNarr(); stopAudio(); } else { ac(); sfx('click'); } document.getElementById('plmute').innerHTML=soundOn()?IC.vol:IC.mute; };
  if(s.t==='section'&&!back&&idx>0) sfx('power');
  if(s.t==='learn'&&unlocked&&listen) playClip(s.a,card);
  if(s.t==='learn'&&listen&&!hasClip(s.a)){ const i0=idx; setTimeout(()=>{ if(listen&&idx===i0) listenNext(); },3500); }
  if((s.t==='learn'||s.t==='section')&&(idx===0||s.t==='section')&&S.some(x=>x.t==='learn'&&hasClip(x.a))){ const lb=document.createElement('button'); lb.className='pl-listen'; lb.innerHTML=listen?'⏹ إيقاف وضع الاستماع':IC.head+' استمع للدرس كله من غير أسئلة'; lb.onclick=()=>{ if(listen){ listen=false; stopAudio(); lb.innerHTML=IC.head+' استمع للدرس كله من غير أسئلة'; return; } listen=true; unlocked=true; ac(); const s0=st(); if(s0.mute){ s0.mute=false; save(s0); } render(); }; card.insertBefore(lb,card.firstChild); }
  if(s.t==='learn'&&!unlocked&&hasClip(s.a)){ const bb=card.querySelector('.pl-play'); if(bb) bb.classList.add('pulse'); const hint=document.createElement('div'); hint.className='pl-tap'; hint.innerHTML=IC.head+' اضغط ▶ مرة واحدة وبعدها الصوت هيشتغل لوحده'; card.insertBefore(hint,card.firstChild); }
  const bk=card.querySelector('.pl-back'); if(bk) bk.onclick=()=>{ unlocked=true; sfx('click'); if(idx>0){ idx--; back=true; window.__dkNav=1; render(); scrollTo(0,0);} };
  const nb=document.getElementById('plnext');
  if(nb) nb.onclick=()=>{ unlocked=true; ac(); sfx('jump');
    if(s.t==='write'){ const v=document.getElementById('plw').value; const q=st(); q.answers=q.answers||{}; q.answers[s.key]=v; save(q); if(v.trim()){ const wc=v.trim().split(/\s+/).length; once(LID+':'+idx,wc>=15?10:3,wc>=15?'كتبت!':''); } }
    go(1);
  };
  function addRub(host){ try{ if(!host||document.getElementById('plrub')) return; const d=document.createElement('div'); d.id='plrub'; d.className='pl-fb'; d.style.cssText='background:#F3F6FB;border:1px solid #B8D8F0;margin-top:10px'; d.innerHTML='<div style="font-weight:800;margin-bottom:6px">🧭 قيّم نفسك بنفسك قبل ما تكمل:</div>'+['غطيت كل النقاط اللي السؤال طلبها','استخدمت كلمات ومصطلحات الدرس صح','راجعت الإملاء والقواعد والترقيم'].map(function(t,i){return '<label style="display:flex;gap:8px;align-items:flex-start;margin:6px 0;font-weight:600;cursor:pointer"><input type="checkbox" class="plrubc" style="margin-top:4px;min-width:18px;min-height:18px"><span>'+t+'</span></label>'}).join('')+'<div id="plrubm" style="margin-top:6px;color:#666"></div><button type="button" class="pl-btn2" id="plredo" style="margin-top:8px">🔁 أعيد كتابة إجابتي</button>'; host.appendChild(d); const cs=d.querySelectorAll('.plrubc'),m=d.querySelector('#plrubm'); d.addEventListener('change',function(){ const n=[].filter.call(cs,function(c){return c.checked}).length; m.textContent=n===3?'ممتاز! إجابتك في مستوى النموذج ✅':(n>0?'باقي '+(3-n)+' نقطة راجعها في إجابتك':''); }); d.querySelector('#plredo').onclick=function(){ unlocked=true; sfx('click'); render(); }; }catch(e){} }
if(s.t==='write'&&s.a){ const nv0=document.getElementById('plnavw'); if(nv0) nv0.style.setProperty('display','none','important'); document.getElementById('plshowm').onclick=()=>{ unlocked=true; sfx('click'); const w=document.getElementById('plw'); const q=st(); q.answers=q.answers||{}; if(w.value.trim()){ q.answers[s.key]=w.value; save(q); } w.readOnly=true; micStop(); document.getElementById('plmodel').insertAdjacentHTML('afterbegin','<div class="pl-fb info"><div style="font-size:17px;font-weight:600">الإجابة النموذجية:</div>'+s.a+'</div>'); document.getElementById('plmodel').scrollIntoView({behavior:'smooth',block:'center'}); document.getElementById('plsub').remove(); document.getElementById('plshowm').remove(); addRub(document.getElementById('plmodel')); const nv=document.getElementById('plnavw'); if(nv){ nv.style.removeProperty('display'); nv.style.setProperty('display','flex','important'); } const hw=document.getElementById('plhw'); if(hw) hw.remove(); const hh=document.getElementById('plnexthint'); if(hh) hh.remove(); }; document.getElementById('plsub').onclick=()=>{ unlocked=true; sfx('click'); const w=document.getElementById('plw'); const v=w.value.trim(); if(!v){ w.focus(); return; } const q=st(); q.answers=q.answers||{}; q.answers[s.key]=w.value; save(q); const wc=v.split(/\s+/).length; once(LID+':'+idx,wc>=15?10:3,wc>=15?'كتبت!':''); if(wc<15){ const n=document.createElement('div'); n.className='pl-hint'; n.style.cssText='color:#666;margin:8px 0'; n.textContent='جرّب تكتب أكتر من كده المرة الجاية (١٥ كلمة أو أكتر تديك نقاط أكتر).'; document.getElementById('plmodel').appendChild(n); } w.readOnly=true; micStop(); document.getElementById('plmodel').insertAdjacentHTML('afterbegin','<div class="pl-fb info"><div style="font-size:17px;font-weight:600">الإجابة النموذجية:</div>'+s.a+'</div>'); document.getElementById('plmodel').scrollIntoView({behavior:'smooth',block:'center'}); document.getElementById('plsub').remove(); const sm=document.getElementById('plshowm'); if(sm) sm.remove(); addRub(document.getElementById('plmodel')); const nv=document.getElementById('plnavw'); if(nv){ nv.style.removeProperty('display'); nv.style.setProperty('display','flex','important'); } const hw=document.getElementById('plhw'); if(hw) hw.remove(); const hh=document.getElementById('plnexthint'); if(hh) hh.remove(); }; }
  if(s.t==='write'){ const q=st(); const w=document.getElementById('plw'); if(q.answers&&q.answers[s.key]) w.value=q.answers[s.key]; micInit(s.key); }
  if(s.t==='mc'||s.t==='tf'){
    let tries=0, done=false; const PP=permOf(s), dA=PP?PP.indexOf(s.ans):s.ans, oi=k=>PP?PP[k]:k;
    card.querySelectorAll('.pl-opt').forEach(b=>b.onclick=()=>{
      if(done) return; const k=+b.dataset.k;
      const ok=s.t==='tf'? ((k===0)===s.ans) : (k===dA);
      const fb=document.getElementById('plfb');
      unlocked=true; ac(); if(ok){ done=true; b.classList.add('right'); try{window.__dkExMark&&window.__dkExMark(true);}catch(e){} const q=st(); q.combo=(q.combo||0)+1; save(q); if(q.combo>=3&&tries===0) sfx('combo',q.combo); else sfx('right');
        burst(b); const pts=tries===0?10:4; if(!q.sx[LID+':'+idx]){ q.sx[LID+':'+idx]=1; save(q); xp(pts, tries===0&&q.combo>=3?'🔥':''); }
        fb.innerHTML='<div class="pl-fb ok">✅ صح! '+(s.why?'<div style="font-size:17px;font-weight:600;margin-top:4px">'+s.why+'</div>':'')+'<button class="pl-next" id="plgo">كمّل</button></div>';
        document.getElementById('plgo').onclick=()=>{ sfx('jump'); go(1); };
      } else { sfx('wrong'); tries++; if(missed.indexOf(s)<0){ missed.push(s); try{ const _q=st(); _q.sr=_q.sr||{}; const _id=LID+':'+S.indexOf(s); if(!_q.sr[_id]){ _q.sr[_id]={st:0,due:Date.now()}; save(_q); } }catch(e){} } b.classList.add('wrong'); const q=st(); q.combo=0; save(q);
        if(s.ex){ done=true; card.querySelectorAll('.pl-opt').forEach(o=>{ o.disabled=true; if(+o.dataset.k===(s.t==='tf'?(s.ans?0:1):dA)) o.classList.add('right'); });
          const ra=(s.t==='tf'?(s.ans?0:1):s.ans); fb.innerHTML='<div class="pl-fb no"><div style="font-weight:800">'+IC.cross+' إجابتك مش صح</div><div style="font-size:17px;margin:6px 0">'+((window.__cleanWrong?window.__cleanWrong(window.__exPick(s.ex,'no'), window.__exPick(s.ex,'ok')):window.__exPick(s.ex,'no')))+'</div></div><div class="pl-fb ok"><div style="font-weight:800">✅ الإجابة الصح</div><div style="font-size:17px;margin:6px 0">'+(s.why||window.__exPick(s.ex,'ok')||'')+'</div><div style="font-size:13px;color:#666">📘 الشرح من إعداد الموقع</div><button class="pl-next" id="plgo">فهمت، كمّل</button></div>';
          document.getElementById('plgo').onclick=()=>{ sfx('jump'); go(1); };
        } else { fb.innerHTML='<div class="pl-fb no">❌ لأ، جرّب تاني</div>'; setTimeout(()=>{b.classList.remove('wrong');b.style.opacity=.45;b.disabled=true;},420); } }
    });
  }
  if(s.t==='recall'){
    const rw=document.getElementById('plrw'),rk=LID+':r'+idx; { const q0=st(); q0.answers=q0.answers||{}; if(q0.answers[rk]) rw.value=q0.answers[rk]; }
    document.getElementById('plshow').onclick=()=>{ unlocked=true; ac(); sfx('click'); const qq=st(); qq.answers=qq.answers||{}; if(rw.value.trim()){ qq.answers[rk]=rw.value; save(qq); } rw.readOnly=true;
      document.getElementById('plshow').remove();
      document.getElementById('plfb').innerHTML='<div class="pl-fb info"><div style="font-size:17px;font-weight:600">الإجابة:</div>'+s.a+'<button class="pl-next" id="plknew">كتبتها وعرفتها '+IC.check+'</button><button class="pl-btn2" id="plreview" style="margin-top:8px">ماكتبتهاش، هراجعها '+IC.load+'</button></div>';
      document.getElementById('plknew').onclick=()=>{ sfx('right'); once(LID+':'+idx,5); go(1); };
      document.getElementById('plreview').onclick=()=>{ once(LID+':'+idx,1); go(1); };
    };
  }
  if(s.t==='end'){
    try{ if(!document.getElementById('plnextlesson')){ const na=[].filter.call(document.querySelectorAll('.navrow a[href]'),function(a){return /بعده/.test(a.textContent)})[0]; const pf=document.getElementById('plfin'); if(na&&pf){ const nx=document.createElement('a'); nx.id='plnextlesson'; nx.className='pl-btn2'; nx.href=na.getAttribute('href'); nx.textContent='الدرس التالي ←'; nx.style.cssText='display:block;text-align:center;margin-top:10px;text-decoration:none'; pf.parentNode.insertBefore(nx,pf.nextSibling); } } }catch(e){}
    try{ fetch(SITE_ROOT+'assets/lessonexam.json').then(r=>r.ok?r.json():null).then(j=>{ const id=j&&j[LID]; const f=document.getElementById('plfin'); if(!id||!f||document.getElementById('plexam')) return; const x=document.createElement('a'); x.id='plexam'; x.className='pl-btn2'; x.href='exam.html?u='+encodeURIComponent(id); x.textContent='📝 امتحان الدرس'; x.style.cssText='display:block;text-align:center;margin-top:10px;text-decoration:none'; f.parentNode.insertBefore(x,f.nextSibling); }).catch(()=>{}); }catch(e){}
    document.getElementById('plrest').onclick=()=>{ unlocked=true; sfx('click'); idx=0; gained=0; missed=[]; reviewed=false; PERM={}; render(); scrollTo(0,0); };
    document.getElementById('plquiz').onclick=()=>{ unlocked=true; sfx('click'); const qs=S.filter(x=>x.t==='mc'||x.t==='tf').slice();
      for(let i=qs.length-1;i>0;i--){ const j=Math.floor(Math.random()*(i+1)); const t=qs[i]; qs[i]=qs[j]; qs[j]=t; }
      const pick=qs.slice(0,Math.min(8,qs.length)); if(!pick.length) return; review(pick); };
    document.getElementById('plfin').onclick=()=>{ sfx('done'); const q=st(); if(!q.done[LID]){ q.done[LID]=Date.now(); q.xp+=20; save(q); xp(20,'🎉'); } else sv(q); const b=document.getElementById('plfin'); b.innerHTML=IC.check+' الدرس متكمل'; b.disabled=true; confetti(); };
    if(st().done[LID]){ const b=document.getElementById('plfin'); b.innerHTML=IC.check+' الدرس متكمل'; b.disabled=true; }
    else { try{confetti()}catch(e){} setTimeout(()=>sfx('done'),50); }
  }
  refreshHeader();
}
function go(d){ if(idx+d<0||idx+d>=S.length) return; if(d>0&&NP>1&&PARTS.some((r_,k)=>k>0&&r_[0]===idx+d)){ pend=true; window.__dkNav=1; render(); window.scrollTo(0,0); return; } idx+=d; window.__dkNav=1; render(); const t=document.getElementById('plc'); if(t) window.scrollTo({top:Math.max(0,t.getBoundingClientRect().top+scrollY-90)}); }
render();
window.__plJump=go;window.__plIdx=function(){return idx;};window.__plLen=function(){return S.length;};window.__plStep=function(){return S;};

// ---- offline download for this lesson
(function(){ if(!('caches' in window)) return; const head=document.getElementById('lhead'); if(!head) return;
  const SITE=({'poetry-journey':'poetry-offline','learn-tefl':'tefl-offline','tefl-practical':'tefl2-offline'})[location.pathname.split('/')[1]]||'__nosite-offline'
  const CN=SITE;
  const urls=()=>{ const u=[location.pathname]; const pdf=M.pdf&&M.pdf[LID]; if(pdf&&location.pathname.split('/')[1]==='poetry-journey') u.push(new URL('/poetry-journey-pdf/pdf/'+pdf,location.href).pathname);
    S.forEach(x=>{ if(x.a&&M.audio&&M.audio[x.a]&&!/^data:/.test(M.audio[x.a])) u.push(/^\//.test(M.audio[x.a])?M.audio[x.a]:AUDIO_BASE+M.audio[x.a]); });
    return Array.from(new Set(u)); };
  const b=document.createElement('button'); b.type='button'; b.className='pl-offbtn'; b.id='ploffbtn'; b.setAttribute('aria-label','حمّل الدرس للأوفلاين');
  const row=document.createElement('div'); row.className='pl-offrow'; row.appendChild(b); head.insertAdjacentElement('afterend',row);
  const fmt=n=>(n/1048576).toFixed(1)+' MB';
  async function paint(){ const q=st(); const o=q.off&&q.off[LID]; b.disabled=false; b.innerHTML=o?'متحمّل ('+fmt(o)+') · اضغط للحذف':'حمّل الدرس للأوفلاين'; }
  b.onclick=async()=>{ const q0=st(); if(q0.off&&q0.off[LID]){ const c=await caches.open(CN); for(const u of urls()) await c.delete(u); delete q0.off[LID]; save(q0); return paint(); }
    b.disabled=true; const c=await caches.open(CN); const L=urls(); let tot=0, i=0;
    try{ for(const u of L){ const r=await fetch(u,{cache:'reload'}); if(!r.ok) throw new Error(u); const bl=await r.clone().blob(); tot+=bl.size; await c.put(u,r); i++; b.textContent='⏳ بيتحمّل '+i+' / '+L.length; }
      const q=st(); q.off=q.off||{}; q.off[LID]=tot; save(q); paint(); }
    catch(e){ b.disabled=false; b.textContent='⚠️ فشل التحميل. جرّب تاني وإنت على النت'; } };
  paint(); })();

// ---- glossary: tap an English term to see its meaning and jump to the lesson that explains it
(function(){ const G=(window.GLOSSARY||[]).concat(window.GGLOSSARY||[]); if(!G.length) return; const map={}; G.forEach(e=>{ map[e.t]=e; });
  const hostC=document.getElementById('player');
  function norm(t){ t=t.trim().toLowerCase(); if(map[t]) return map[t]; if(t.endsWith('s')&&map[t.slice(0,-1)]) return map[t.slice(0,-1)]; if(t.endsWith('es')&&map[t.slice(0,-2)]) return map[t.slice(0,-2)]; return null; }
  function sheet(e){ const old=document.getElementById('glsheet'); if(old) old.remove(); const here=(e.l===LID);
    const d=document.createElement('div'); d.id='glsheet'; d.style.cssText='position:fixed;inset:0;z-index:60;background:rgba(0,0,0,.35);display:flex;align-items:flex-end;justify-content:center';
    d.innerHTML='<div style="background:#fff;width:100%;max-width:640px;border-radius:22px 22px 0 0;padding:20px 20px 24px;font-size:19px;line-height:1.8"><div style="font-weight:900;font-size:24px;direction:ltr;text-align:start">'+e.t+' <span style="font-size:18px;color:#666;direction:rtl">· '+e.a+'</span></div><div style="margin:8px 0 14px">'+e.d+'</div>'+(e.e?'<div class="en" dir="ltr">'+e.e+'</div>':'')+''+(here?'':'<a class="pl-next" style="display:block;text-align:center;text-decoration:none" href="'+(location.pathname.replace(/[^\/]*$/,''))+e.l+'.html?card='+e.k+'">📖 شوف الشرح في الدرس</a>')+'<a href="'+SITE_ROOT+((window.GGLOSSARY||[]).indexOf(e)>-1?'grammar-glossary.html':(location.pathname.split('/')[1]==='tefl-practical'?'glossary-tefl2.html':'glossary.html'))+'" style="display:block;text-align:center;margin-top:12px;font-weight:900;color:#0069A8">كل المصطلحات</a></div>';
    const x=document.createElement('button'); x.type='button'; x.id='glclose'; x.setAttribute('aria-label','إغلاق'); x.textContent='✕'; x.style.cssText='position:absolute;top:10px;inset-inline-end:10px;width:42px;height:42px;border-radius:50%;border:0;background:#EBF0F4;color:#0069A8;font-size:22px;font-weight:900;line-height:1;cursor:pointer;z-index:2'; x.onclick=ev=>{ ev.stopPropagation(); d.remove(); }; d.firstElementChild.style.position='relative'; const ttl=d.firstElementChild.firstElementChild; if(ttl) ttl.style.paddingInlineStart='52px'; d.firstElementChild.appendChild(x); d.onclick=ev=>{ if(ev.target===d) d.remove(); }; document.body.appendChild(d); }
  function mark(){ root.querySelectorAll('.en').forEach(sp=>{ if(sp.dataset.gl||sp.closest('.pl-opt,button,a,input,select,textarea,label,[role="button"]')) return; const e=norm(sp.textContent); if(!e) return; sp.dataset.gl=1; sp.style.cssText+=';border-bottom:2px dotted #0088D0;cursor:pointer'; sp.addEventListener('click',ev=>{ ev.stopPropagation(); ev.preventDefault(); sheet(e); }); }); }
  new MutationObserver(mark).observe(root,{childList:true,subtree:true}); mark();
  if(PEEK&&hostC){ const b=document.createElement('a'); b.href='#'; b.textContent='→ رجوع للدرس اللي كنت فيه'; b.className='pdf-link'; b.style.cssText+=';display:block;text-align:center;margin:0 0 12px'; b.onclick=ev=>{ ev.preventDefault(); if(history.length>1) history.back(); else location.href=SITE_ROOT+'index.html'; }; hostC.parentNode.insertBefore(b,hostC); }
})();
})();

/* ملحقات: per-lesson extra links (assets/appendix.js: window.APPENDIX={lessonId:[[label,url,kind],...]}); hidden when the list is empty */
/* appendix loader removed (no assets/appendix.js here) */

/* no-clip state: visible "sound coming soon" badge when a lesson has no audio clips */
(function(){function go(){try{var p=document.getElementById('player');if(!p||!window.STEPS||document.querySelector('.nosound'))return;var M=window.AUDIO_MANIFEST||{audio:{}};var A=M.audio||{};var any=window.STEPS.some(function(s){return s.a&&A[s.a]});if(any)return;var d=document.createElement('div');d.className='nosound';d.textContent='🔇 الصوت قريبًا';d.style.cssText='margin:10px 0;padding:10px 14px;border-radius:14px;background:#f3f4f6;color:#555;font-weight:800;text-align:center';p.parentNode.insertBefore(d,p)}catch(e){}}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',function(){setTimeout(go,300)});else setTimeout(go,300)})();


/* pronunciation tab for verb lessons: UK|US toggle, per-lesson (all 5) and per-verb clips; clip ids L01-all5-uk, L01V1-f0-uk (looked up in AUDIO_MANIFEST.audio); 'soon' state until the clip exists */
(function(){try{var id=window.LESSON_ID||'';var m=/^verb-(\d+)$/.exec(id);if(!m||!window.STEPS)return;var n=('0'+parseInt(m[1],10)).slice(-2);var K=lsk('poetry-pron-acc');var acc=localStorage.getItem(K)||'uk';
function go(){var p=document.getElementById('player');if(!p||document.getElementById('pron'))return;var M=window.AUDIO_MANIFEST||{audio:{}};var A=M.audio||{};if(window.STEPS.some(function(x){return x.a&&A[x.a]}))return;
var verbs=window.STEPS.filter(function(s){return s.t==='section'&&/الفعل/.test(s.h||'')}).map(function(s){return (s.h||'').replace(/<[^>]+>/g,'').replace('الفعل','').trim()});
var d=document.createElement('details');d.id='pron';d.style.cssText='margin:12px 0;padding:12px 14px;border:2px solid #D6E6F2;border-radius:16px;background:#fff';
var au=new Audio();
function url(c){var u=A[c];return u?(typeof u==='string'?u:u.url||''):''}
function row(label,cid){var r=document.createElement('div');r.style.cssText='display:flex;align-items:center;gap:10px;margin:8px 0;font-weight:800';var b=document.createElement('button');b.type='button';b.style.cssText='min-width:48px;min-height:44px;border-radius:12px;border:2px solid #0088D0;background:#fff;font-size:1.1em';var t=document.createElement('span');var u=url(cid);t.textContent=label;r.appendChild(b);r.appendChild(t);if(u){b.innerHTML=IC.play;b.setAttribute('aria-label','تشغيل');b.onclick=function(){try{au.pause();au.src=u;au.play()}catch(e){}}}else{b.textContent='🔇';b.disabled=true;b.style.opacity='.6';var s=document.createElement('small');s.textContent='الصوت قريبًا';s.style.cssText='color:#777;font-weight:700';r.appendChild(s)}return r}
function paint(){d.innerHTML='';var sm=document.createElement('summary');sm.textContent='🔊 النطق (بريطاني وأمريكي)';sm.style.cssText='font-weight:900;font-size:1.1em;cursor:pointer';d.appendChild(sm);
var tg=document.createElement('div');tg.style.cssText='display:flex;gap:8px;margin:10px 0';[['uk','🇬🇧 UK'],['us','🇺🇸 US']].forEach(function(x){var b=document.createElement('button');b.type='button';b.textContent=x[1];b.style.cssText='flex:1;min-height:44px;border-radius:12px;border:2px solid #0088D0;font-weight:900;background:'+(acc===x[0]?'#0088D0;color:#fff':'#fff');b.onclick=function(){acc=x[0];try{localStorage.setItem(K,acc)}catch(e){/* storage blocked or full: keep going without saving */}var o=d.open;paint();d.open=o};tg.appendChild(b)});d.appendChild(tg);
d.appendChild(row('الدرس كله (الخمس أفعال)','L'+n+'-all5-'+acc));verbs.forEach(function(v,i){d.appendChild(row(v,'L'+n+'V'+(i+1)+'-f0-'+acc))})}
paint();var els=document.querySelectorAll('.pdf-link,details.mm,details.appendix');var last=els.length?els[els.length-1]:null;if(last&&last.parentNode)last.parentNode.insertBefore(d,last.nextSibling);else p.parentNode.insertBefore(d,p)}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',function(){setTimeout(go,450)});else setTimeout(go,450)}catch(e){}})();
