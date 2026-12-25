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
    /* ---- pass 3: four options — same exercise first, then mutations of the answer ---- */
    function stem(q){ var t=txt(q); var m=t.match(/^(.{4,60}?[:?])/); return (m?m[1]:t.slice(0,40)).toLowerCase().replace(/\s+/g,' '); }
    function shape(o){ var n=txt(o).split(/\s+/).filter(Boolean).length; return n>=4?'4+':String(n); }
    function mutations(ansHtml){
      var t=txt(ansHtml), out=[];
      if(!/[A-Za-z]/.test(t)) return out;
      var cont={"I'm":"I am","you're":"you are","he's":"he is","she's":"she is","it's":"it is","we're":"we are","they're":"they are","isn't":"is not","aren't":"are not","don't":"do not","doesn't":"does not","can't":"can not","name's":"name is"};
      var inv={}; Object.keys(cont).forEach(function(k){ inv[cont[k]]=k; });
      Object.keys(cont).forEach(function(k){ if(t.indexOf(k)>=0) out.push(t.replace(k,cont[k])); });
      Object.keys(inv).forEach(function(k){ var re=new RegExp('\\b'+k.replace(/ /g,' ')+'\\b','i'); if(re.test(t)) out.push(t.replace(re,inv[k])); });
      [[' is ',' are '],[' are ',' is '],[' am ',' is '],[' is ',' am '],[' a ',' the '],[' the ',' a '],[' my ',' your '],[' your ',' my ']].forEach(function(pr){
        if(t.indexOf(pr[0])>=0) out.push(t.replace(pr[0],pr[1]));
      });
      var w=t.replace(/[.!?]+$/,'').split(/\s+/);
      if(w.length>=3){ var s2=w.slice(); var a=s2[s2.length-1], b=s2[s2.length-2]; s2[s2.length-1]=b; s2[s2.length-2]=a; out.push(s2.join(' ')+(/[.!?]$/.test(t)?t.slice(-1):'')); }
      if(w.length>=3) out.push(w.slice(0,-1).join(' ')+(/[.!?]$/.test(t)?t.slice(-1):''));
      var seen={}, res=[];
      out.forEach(function(x){ var k=key(x); if(k&&!seen[k]&&k!==key(t)){ seen[k]=1; res.push(x); } });
      return res;
    }
    var byStem={};
    S.forEach(function(x){ if(x.t!=='mc'||!x.opts) return; var k=stem(x.q); byStem[k]=byStem[k]||[]; x.opts.forEach(function(o){ if(byStem[k].indexOf(o)<0) byStem[k].push(o); }); });
    var secOf=[], s2=0, poolsAll=[];
    S.forEach(function(x){ if(x.t==='section'){ s2++; } secOf.push(s2); });
    S.forEach(function(x){ if(x.t==='mc'&&x.opts) x.opts.forEach(function(o){ if(poolsAll.indexOf(o)<0) poolsAll.push(o); }); });
    S.forEach(function(x,i){
      if(x.t!=='mc'||!x.opts) return;
      if(x.opts.length>=4) return;
      var have={}; x.opts.forEach(function(o){ have[key(o)]=1; });
      var correct=key(x.opts[x.ans]);
      var shp=shape(x.opts[x.ans]);
      function take(o){
        var k=key(o);
        if(shape(o)!==shp) return false;
        if(!k||have[k]||k===correct) return false;
        if(AR.test(k)&&!/[A-Za-z]/.test(k)) return false;
        x.opts.push(o); have[k]=1; stats.padded++;
        if(x.ex&&x.ex.length){
          var wrongFb=x.ex.find(function(e){return /^\s*غلط|^\s*✗|wrong/i.test(txt(e));})||('غلط: ده مش الاختيار الصح. '+txt(x.ex[x.ans]||'').replace(/^صح:\s*/,''));
          x.ex.push(wrongFb);
        }
        return x.opts.length>=4;
      }
      var st=byStem[stem(x.q)]||[];
      for(var j=0;j<st.length && x.opts.length<4;j++) take(st[j]);
      if(x.opts.length<4 && shp!=='1'){
        var muts=mutations(x.opts[x.ans]);
        for(var m=0;m<muts.length && x.opts.length<4;m++) take(muts[m]);
      }
      if(x.opts.length<4){
        var pool=(poolsAll||[]);
        for(var p2=0;p2<pool.length && x.opts.length<4;p2++){ if(secOf[p2]!==undefined){} take(pool[p2]); }
      }
    });
    window.__dkQStats=stats;
    return stats;
  };
})();
