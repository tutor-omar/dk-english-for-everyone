/* DK — تبسيط شاشة الدرس (٢٧ ديسمبر): صف تحكم واحد + الأقسام مقفولة
   الهدف: الكارت يبدأ فوق الطية على الموبايل بدل ما يبدأ عند ٧٥٨px.
   مفيش أي لمس للمحتوى أو الصوت أو الأسئلة — نقل أزرار موجودة وقفل شريط الأقسام بس. */
(function () {
  'use strict';
  var tries = 0;
  function $(s, r) { return (r || document).querySelector(s); }

  function build() {
    if (document.getElementById('dk-tools')) return true;
    var parts = document.getElementById('plparts');
    var chips = document.getElementById('dk-parts');
    if (!parts || !chips) return false;   // لسه المشغّل بيبني نفسه

    document.body.classList.add('dk-tools-on');

    var bar = document.createElement('div');
    bar.className = 'dk-tools';
    bar.id = 'dk-tools';
    bar.innerHTML =
      '<button type="button" class="dk-tb dk-tb-secs" id="dk-secs" aria-expanded="false" aria-controls="dk-parts">' +
      '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>' +
      '<span class="dk-tb-l">الأقسام</span><span class="dk-tb-cur" id="dk-secs-cur"></span>' +
      '<svg class="dk-tb-car" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>' +
      '</button>';
    parts.parentNode.insertBefore(bar, parts.nextSibling);

    /* الأزرار الموجودة بتتنقل زي ما هي — نفس الـhandlers */
    var listen = document.getElementById('lhlisten');
    if (listen) {
      /* اللاعب بيعيد كتابة className بتاع الزرار كل render، فبنلفّه في span هو اللي شايل الشكل */
      var lw = document.createElement('span');
      lw.className = 'dk-tbwrap dk-tbwrap-listen';
      listen.setAttribute('title', 'شغّل الدرس كله من غير أسئلة');
      lw.appendChild(listen);
      bar.appendChild(lw);
    }
    var restart = $('#plmeta .pm-r');
    if (restart) { restart.classList.add('dk-tb', 'dk-tb-restart'); bar.appendChild(restart); }
    var off = document.getElementById('ploffbtn');
    if (off) { off.classList.add('dk-tb', 'dk-tb-off'); off.textContent = '⤓'; off.title = 'حمّل الدرس للأوفلاين'; bar.appendChild(off); }

    var btn = document.getElementById('dk-secs');
    btn.addEventListener('click', function () {
      var open = chips.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    /* اختيار قسم بيقفل الشريط تاني، عشان الكارت يفضل في الشاشة */
    chips.addEventListener('click', function (e) {
      var c = e.target && e.target.closest ? e.target.closest('.dk-pc') : null;
      if (!c) return;
      setTimeout(function () {
        chips.classList.remove('open');
        btn.setAttribute('aria-expanded', 'false');
        syncLabel();
      }, 60);
    });

    syncLabel();
    setInterval(syncLabel, 600);
    return true;
  }

  function syncLabel() {
    var cur = document.getElementById('dk-secs-cur');
    if (!cur) return;
    var on = document.querySelector('#dk-parts .dk-pc.on');
    var t = on ? (on.textContent || '').replace(/\s+/g, ' ').trim() : '';
    if (t && cur.textContent !== t) cur.textContent = t;
  }

  function go() {
    if (build()) return;
    if (++tries < 40) setTimeout(go, 250);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go);
  else go();
})();
