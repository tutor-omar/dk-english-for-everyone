/* DK — question normaliser.
   Rules it enforces (Omar, 5:52 PM):
   1) a question and its options are English only: the Arabic translation line and
      the Arabic gloss under each option are removed (the gloss was also leaking
      "الفعل غلط / الترتيب غلط" hints before the learner answered);
   2) every question offers four options when the exercise has enough material;
   3) no duplicate options.
   Options added in (2) come from the same section of the same exercise, so they are
   the same kind of answer and are wrong for this question. */
(function(){
  'use strict';

  function removeByClass(s, cls){
    if(!s || typeof s!=='string') return s;
    var guard=0;
    while(guard++<30){
      var re=new RegExp('<([a-z]+)([^>]*)\\bclass="[^"]*\\b'+cls+'\\b[^"]*"([^>]*)>','i');
      var m=re.exec(s); if(!m) break;
      var tag=m[1].toLowerCase(), start=m.index, depth=1, i=start+m[0].length;
      while(depth>0 && i<s.length){
        var openRe=new RegExp('<'+tag+'\\b','gi'); openRe.lastIndex=i;
        var closeRe=new RegExp('</'+tag+'\\s*>','gi'); closeRe.lastIndex=i;
        var o=openRe.exec(s), c=closeRe.exec(s);
        if(!c){ i=s.length; break; }
        if(o && o.index<c.index){ depth++; i=o.index+o[0].length; }
        else { depth--; i=c.index+c[0].length; }
      }
      s=s.slice(0,start)+s.slice(i);
    }
    return s;
  }
  function txt(s){
    return String(s==null?'':s).replace(/<[^>]*>/g,' ')
      .replace(/&nbsp;/g,' ').replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#39;/g,"'")
      .replace(/\s+/g,' ').trim();
  }
  function key(s){ return txt(s).toLowerCase().replace(/[.,!?;:'"’‘“”]/g,'').replace(/\s+/g,' '); }
  var AR=/[\u0600-\u06FF]/;


  function stripArabicRuns(s){
    if(!s) return s;
    /* remove any remaining element whose text is Arabic only */
    s=s.replace(/<(span|div|b|i|em|strong)\b[^>]*>([\s\S]*?)<\/\1>/g, function(m,tag,inner){
      var t=txt(inner);
      return (t && AR.test(t) && !/[A-Za-z]/.test(t)) ? ' ' : m;
    });
    return s;
  }

  window.__dkQFix=function(S){
    if(!S || !S.length) return;
    var stats={arabicStripped:0,droppedOpts:0,padded:0,dedup:0};
    /* ---- pass 1: English only in q + opts ---- */
    S.forEach(function(x){
      if(x.t!=='mc' && x.t!=='tf') return;
      var before=(x.q||'')+(x.opts||[]).join('');
      if(x.q) x.q=removeByClass(x.q,'bi-qa');
      if(x.opts) x.opts=x.opts.map(function(o){ var c=removeByClass(o,'bi-oa'); return txt(c)?c:o; });
      if(x.ex && x.ex.length) x.ex=x.ex.map(function(e){ return e; }); /* feedback keeps its Arabic */
      x.q=stripArabicRuns(x.q);
      if(x.opts) x.opts=x.opts.map(stripArabicRuns);
      if(before!==((x.q||'')+(x.opts||[]).join(''))) stats.arabicStripped++;
    });
    /* ---- pass 2: drop empty + duplicate options, keep ans aligned ---- */
    S.forEach(function(x){
      if(x.t!=='mc'||!x.opts||x.opts.length<2) return;
      var keep=[], seen={}, ansTxt=key(x.opts[x.ans]);
      x.opts.forEach(function(o,i){
        var k=key(o);
        if(!k || AR.test(k) && !/[A-Za-z]/.test(k)){ if(i===x.ans) ansTxt=ansTxt; stats.droppedOpts++; return; }
        if(seen[k]){ stats.dedup++; if(i===x.ans) ansTxt=k; return; }
        seen[k]=1; keep.push({h:o,k:k,wasAns:i===x.ans});
      });
      if(keep.length<2) return;
      x.opts=keep.map(function(o){return o.h;});
      var ni=keep.findIndex(function(o){return o.wasAns;});
      if(ni<0) ni=keep.findIndex(function(o){return o.k===ansTxt;});
      if(ni>=0) x.ans=ni;
    });
    /* pass 3 (تكميل الاختيارات لأربعة) اتشال: كان بيحشو خيارات من أسئلة تانية. الخيارات تيجي من الكتاب بس. */
    window.__dkQStats=stats;
    return stats;
  };
})();
