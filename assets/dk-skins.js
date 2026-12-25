/* DK — theme + font switcher. Choice lives in localStorage and follows the learner
   across every page and lesson. Default = the site's own palette. */
(function(){
  var KEY='dk.skin';
  var LIST=[['default','الأساسي',['#0088D0','#40A8E0','#F3F6FB']],
            ['album','ألبوم العيلة',['#5B2A86','#F5A524','#FFF4E8']],
            ['night','خط الليل',['#FFC24B','#38D6A8','#0A1622']],
            ['comic','لوحة كوميك',['#2456E8','#FF3D31','#FFFBF2']]];
  function valid(s){ for(var i=0;i<LIST.length;i++) if(LIST[i][0]===s) return true; return false; }
  function saved(){ try{ var v=localStorage.getItem(KEY); if(v&&valid(v)) return v; }catch(e){} return null; }
  function fromUrl(){ try{ var m=location.search.match(/[?&]skin=([a-z]+)/); if(m&&valid(m[1])) return m[1]; }catch(e){} return null; }
  function apply(s){ var d=document.documentElement;
    if(s==='default') d.removeAttribute('data-skin'); else d.setAttribute('data-skin',s);
    d.setAttribute('data-skin-set',s);
    try{ window.dispatchEvent(new CustomEvent('dkskin',{detail:{skin:s}})); }catch(e){}
  }
  apply(fromUrl()||saved()||'default');

  function build(){
    var panel=document.getElementById('dk-setpanel')||document.getElementById('zpanel');
    if(!panel||document.getElementById('zskin')) return !!(panel&&document.getElementById('zskin'));
    var wrap=document.createElement('div'); wrap.id='zskin';
    var lab=document.createElement('span'); lab.className='zsl'; lab.textContent='المظهر والخط:'; wrap.appendChild(lab);
    LIST.forEach(function(it){
      var b=document.createElement('button'); b.type='button'; b.dataset.skin=it[0];
      var sw=document.createElement('span'); sw.className='sw';
      it[2].forEach(function(c){ var i=document.createElement('i'); i.style.background=c; sw.appendChild(i); });
      b.appendChild(sw);
      var t=document.createElement('span'); t.textContent=it[1]; b.appendChild(t);
      b.setAttribute('aria-pressed', String((saved()||fromUrl()||'default')===it[0]));
      b.onclick=function(){
        apply(it[0]);
        try{ localStorage.setItem(KEY,it[0]); }catch(e){}
        [].forEach.call(wrap.querySelectorAll('button'),function(x){ x.setAttribute('aria-pressed',String(x.dataset.skin===it[0])); });
        try{ if(window.sfx) window.sfx('click'); }catch(e){}
      };
      wrap.appendChild(b);
    });
    panel.appendChild(wrap);
    return true;
  }
  function boot(){
    if(build()) return;
    var n=0; var t=setInterval(function(){ if(build()||++n>40) clearInterval(t); },150);
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',function(){setTimeout(boot,320)});
  else setTimeout(boot,320);
  window.DK_SKIN={get:function(){return document.documentElement.getAttribute('data-skin-set')||'default'},set:apply,list:LIST};
})();
