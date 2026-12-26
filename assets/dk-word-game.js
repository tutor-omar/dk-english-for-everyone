/*! DK English for Everyone — لعبة الدرس (dk-word-game.js) v1.0
 *  حزمة مستقلة: بتقرا خطوات الدرس من window.STEPS (أو window.DK_LESSONS[id])
 *  والصوتيات من window.AUDIO_MANIFEST، وبتعمل جولات من محتوى الدرس نفسه.
 *  مفيش أي تعديل على player.js ولا على منطق الكروت.
 *
 *  الاستخدام:
 *    DKWordGame.mount(el, {steps, lessonId})   → كارت مدخل اللعبة جوه el
 *    DKWordGame.autoMount()                    → يلقط [data-dk-word-game] أو آخر كارت الدرس
 *    DKWordGame.open({steps, lessonId, round}) → يفتح اللعبة على طول
 */
(function () {
  'use strict';

  var VERSION = '1.0.0';
  if (window.DKWordGame && window.DKWordGame.version === VERSION) return;

  /* ---------------------------------------------------------------- أدوات */
  var AR_D = ['٠', '١', '٢', '٣', '٤', '٥', '٦', '٧', '٨', '٩'];
  function ar(n) {
    return String(n).replace(/[0-9]/g, function (d) { return AR_D[+d]; });
  }
  var EN_RE = /[A-Za-z]/, AR_RE = /[\u0600-\u06FF]/;
  var ICON_PLAY = '<svg viewBox="0 0 24 24" width="14" height="14" fill="currentColor" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>';

  function mulberry32(a) {
    return function () {
      a |= 0; a = a + 0x6D2B79F5 | 0;
      var t = Math.imul(a ^ a >>> 15, 1 | a);
      t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  }
  function hash(s) {
    var h = 2166136261;
    for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); }
    return h >>> 0;
  }
  function shuffle(a, rnd) {
    for (var i = a.length - 1; i > 0; i--) {
      var j = Math.floor(rnd() * (i + 1));
      var t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a;
  }
  function norm(s) {
    return String(s == null ? '' : s)
      .replace(/<[^>]*>/g, ' ')
      .replace(/[\u064B-\u0652\u0640]/g, '')
      .replace(/[أإآ]/g, 'ا')
      .replace(/ى/g, 'ي')
      .replace(/ة/g, 'ه')
      .replace(/[^\u0600-\u06FFA-Za-z0-9]+/g, ' ')
      .trim().toLowerCase();
  }
  /* مفتاح الكلمة: من غير a/an/the ومن غير علامات، عشان مانكررش نفس الكلمة في الاختيارات */
  function wordKey(w) {
    return norm(w).replace(/^(a|an|the) /, '');
  }
  /* دور على صورة المفردات: الكلمة زي ما هي، أو بديلها، أو أي جزء بعد الشرطة المائلة، أو المفرد */
  function wgLookup(M, word, alt) {
    if (!M) return null;
    var cands = [];
    function add(w) { if (w && String(w).trim()) cands.push(String(w).trim()); }
    add(word); add(alt);
    cands.slice().forEach(function (w) { w.split(/\s*\/\s*/).forEach(add); });
    cands.slice().forEach(function (w) {
      if (/ies$/i.test(w)) add(w.slice(0, -3) + 'y');
      else if (/(ch|sh|x|ss)es$/i.test(w)) add(w.slice(0, -2));
      else if (/[^s]s$/i.test(w)) add(w.slice(0, -1));
    });
    for (var i = 0; i < cands.length; i++) {
      var k = wordKey(cands[i]);
      if (k && M[k]) return M[k];
    }
    return null;
  }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }
  function plain(html) {
    var d = document.createElement('div');
    d.innerHTML = html == null ? '' : html;
    return (d.textContent || '').replace(/\s+/g, ' ').trim();
  }

  /* الإنجليزي اللي اتقسم على سبانين ورا بعض (زي «My name» + ' + s Charlotte)
     بيتلم تاني في سبان واحد عشان ما يتقلبش ترتيبه جوه العربي */
  function tidyBidi(html) {
    var d = document.createElement('div');
    d.innerHTML = html == null ? '' : html;
    [].slice.call(d.querySelectorAll('span[dir="ltr"]')).forEach(function (sp) {
      var nx = sp.nextSibling;
      if (!nx || nx.nodeType !== 3) return;
      var sep = (nx.textContent || '').trim();
      if (!/^['’\-\.]{0,2}$/.test(sep)) return;
      var after = nx.nextSibling;
      if (!after || after.nodeType !== 1 || after.getAttribute('dir') !== 'ltr') return;
      sp.appendChild(document.createTextNode(nx.textContent));
      sp.appendChild(after);
      nx.remove();
    });
    return d.innerHTML;
  }

  /* شيل الترجمة العربي المكررة لما تبقى نفس الكلمة (أسماء أعلام مثلًا) */
  function tidyOptionHtml(html) {
    var d = document.createElement('div');
    d.innerHTML = html == null ? '' : html;
    [].slice.call(d.querySelectorAll('.bi-oe')).forEach(function (e) {
      var a = e.nextElementSibling;
      if (a && a.classList.contains('bi-oa') && norm(a.textContent) === norm(e.textContent)) a.remove();
    });
    return d.innerHTML;
  }

  /* ------------------------------------------------------- مسارات الموقع */
  var SCRIPT_SRC = (document.currentScript && document.currentScript.src) || '';
  var ASSETS_BASE = SCRIPT_SRC ? new URL('./', SCRIPT_SRC) : new URL('assets/', location.href);
  var SITE_ROOT = new URL('../', ASSETS_BASE);
  var AUDIO_BASE = new URL('audio/', SITE_ROOT);

  function audioUrl(id) {
    var M = window.AUDIO_MANIFEST || {};
    var a = (M.audio || {})[id];
    if (!a) return null;
    if (/^data:/.test(a) || /^\//.test(a)) return a;
    return AUDIO_BASE.href + a;
  }
  function imgUrl(src) {
    if (!src) return null;
    if (/^(https?:|data:|\/)/.test(src)) return src;
    return new URL(src, SITE_ROOT).href;
  }

  /* --------------------------------------------- استخراج محتوى الدرس */
  function leafDivs(root) {
    return [].slice.call(root.querySelectorAll('div')).filter(function (d) {
      return !d.querySelector('div');
    });
  }
  function linesOf(el) {
    var c = el.cloneNode(true);
    [].slice.call(c.querySelectorAll('br')).forEach(function (b) {
      b.parentNode.replaceChild(document.createTextNode('\n'), b);
    });
    return (c.textContent || '').split('\n')
      .map(function (s) { return s.replace(/\s+/g, ' ').trim(); })
      .filter(Boolean);
  }
  function cleanWord(s) {
    return String(s || '')
      .replace(/\((?:US|UK|formal|informal)\)/gi, '')
      .replace(/[“”"«»]/g, '')
      .replace(/\s*[—–]\s*$/, '')
      .replace(/\s+/g, ' ')
      .trim();
  }
  function isWordish(s) {
    if (!s) return false;
    if (!/^[A-Za-z][A-Za-z'’\-.,!?&/ ]*$/.test(s)) return false;
    if (s.length > 30) return false;
    if (s.split(/\s+/).filter(Boolean).length > 4) return false;
    return true;
  }

  /* كارت مفردات: كلمة إنجليزي + معناها بالمصري (+ صورة + صوت) */
  function parseVocab(step) {
    if (!step || step.t !== 'learn' || !step.h) return null;
    var d = document.createElement('div');
    d.innerHTML = step.h;
    var img = d.querySelector('img');
    var en = null, arEl = null;
    leafDivs(d).forEach(function (el) {
      var t = (el.textContent || '').replace(/\s+/g, ' ').trim();
      if (!t) return;
      var ltr = el.getAttribute('dir') === 'ltr' || el.classList.contains('pl-en') || el.classList.contains('en');
      if (ltr && EN_RE.test(t) && !en) en = el;
      else if (AR_RE.test(t) && !arEl) arEl = el;
    });
    /* نمط الوحدة ٢٥: سطر واحد «old — قديم» */
    var splitMeaning = null;
    if (!en && arEl) {
      var t0 = (arEl.textContent || '').replace(/\s+/g, ' ').trim();
      var parts = t0.split(/\s*[—–]\s*/);
      if (parts.length >= 2 && EN_RE.test(parts[0]) && AR_RE.test(parts.slice(1).join(' '))) {
        var fake = document.createElement('div');
        fake.textContent = parts[0];
        en = fake;
        splitMeaning = parts.slice(1).join(' — ').trim();
      }
    }
    if (!en || !arEl) return null;

    var wl = linesOf(en).filter(function (s) { return EN_RE.test(s); });
    var word = cleanWord(wl[0] || en.textContent);
    var alt = wl[1] ? cleanWord(wl[1]) : null;
    var meaning = (splitMeaning || arEl.textContent || '').replace(/\s+/g, ' ').trim();
    if (meaning && EN_RE.test(meaning) && /[—–]/.test(meaning)) {
      meaning = meaning.split(/[—–]/).slice(1).join(' — ').trim();
    }
    if (!isWordish(word)) return null;
    if (!AR_RE.test(meaning) || meaning.length > 70) return null;
    if (alt && !isWordish(alt)) alt = null;
    var card = {
      word: word,
      alt: alt,
      ar: meaning,
      img: img ? img.getAttribute('src') : null,
      a: step.a || null
    };
    /* صورة المفردات المعتمدة (manifest.json) بتحل مكان صورة الكارت لو موجودة.
       لو الكلمة مالهاش مقطع صوتي خاص بيها، بنشيل الصوت خالص عشان مانشغّلش صوت كارت مشترك. */
    var WGI = window.DK_WG_IMAGES || null;
    if (WGI) {
      var ov = wgLookup(WGI, word, alt);
      if (ov) {
        if (ov.f) card.img = ov.f;
        card.a = ov.au || null;
        card.wg = 1;
      }
    }
    return card;
  }

  /* سؤال من الدرس نفسه (mc) */
  function parseQuiz(step) {
    if (!step || (step.t !== 'mc' && step.t !== 'tf')) return null;
    if (step.t === 'tf') {
      return {
        q: step.q,
        opts: step.tfo || ['صح', 'غلط'],
        ans: step.ans ? 0 : 1,
        ex: step.ex || [],
        au: step.au || null
      };
    }
    if (!step.opts || step.opts.length < 2) return null;
    var ans = Array.isArray(step.ans) ? step.ans[0] : step.ans;
    if (typeof ans !== 'number' || ans < 0 || ans >= step.opts.length) return null;
    return { q: step.q, opts: step.opts.slice(), ans: ans, ex: step.ex || [], au: step.au || null };
  }

  /* اسم الجزء من عنوان الـsection */
  function partLabel(sec) {
    if (!sec) return { num: '', title: 'الدرس', key: '' };
    var raw = String(sec.h || '');
    var lines = raw.split(/<br\s*\/?>/i).map(function (x) {
      return plain(x).replace(/\(صفحة[^)]*\)/g, ' ').replace(/\s+/g, ' ').trim();
    }).filter(Boolean);
    var head = lines[0] || '';
    var num = '';
    var m = head.match(/^([0-9٠-٩]+[.][0-9٠-٩]+)\s*[—–-]?\s*(.*)$/);
    if (m) { num = m[1]; head = m[2]; }
    if (!AR_RE.test(head)) {
      var arLine = lines.filter(function (l) { return AR_RE.test(l); })[0];
      if (arLine) head = arLine;
    }
    var segs = head.split(/\s*[\/|·]\s*/).map(function (x) { return x.trim(); }).filter(Boolean);
    /* لو العنوان عربي وإنجليزي مع بعض، خد الجزء اللي عربي أكتر */
    function arRatio(t) {
      var a = (t.match(/[\u0600-\u06FF]/g) || []).length;
      var l = (t.match(/[A-Za-z]/g) || []).length;
      return a + l ? a / (a + l) : 0;
    }
    segs.sort(function (x, y) { return arRatio(y) - arRatio(x); });
    head = segs[0] || 'الدرس';
    if (!AR_RE.test(head) && segs.length > 1) head = segs.join(' · ');
    var title = head.length > 42 ? head.slice(0, 40).replace(/\s+\S*$/, '') + '…' : head;
    return { num: num, title: title, key: '' };
  }

  /* --------------------------------------------------- بناء الجولات */
  function splitParts(steps) {
    var parts = [], cur = null;
    steps.forEach(function (s) {
      if (s && s.hide) return;
      if (s.t === 'section') {
        cur = { sec: s, steps: [], label: null };
        parts.push(cur);
        return;
      }
      if (!cur) { cur = { sec: null, steps: [], label: null }; parts.push(cur); }
      cur.steps.push(s);
    });
    parts.forEach(function (p, i) {
      p.label = partLabel(p.sec, i + 1);
      p.label.key = 'p' + i;
    });
    return parts;
  }

  function choiceRound(o) { o.kind = 'choice'; return o; }

  function buildPartPools(part, allCards, rnd) {
    var cards = [], seenWords = {};
    part.steps.forEach(function (s) {
      var c = parseVocab(s);
      if (!c) return;
      var k = wordKey(c.word);
      if (seenWords[k]) return;
      seenWords[k] = 1;
      cards.push(c);
    });
    var quizzes = [];
    part.steps.forEach(function (s) {
      var q = parseQuiz(s);
      if (q) quizzes.push(q);
    });

    var withImg = cards.filter(function (c) { return c.img; });
    var withAudio = cards.filter(function (c) { return c.a && audioUrl(c.a); });
    var pool = cards.length >= 4 ? cards : allCards;
    var queue = [];

    function distract(n, from, key, excludeKey) {
      var seen = {};
      var out = [];
      var list = shuffle(from.slice(), rnd);
      for (var i = 0; i < list.length; i++) {
        var k = norm(key(list[i]));
        if (!k || seen[k] || k === excludeKey) continue;
        seen[k] = 1;
        out.push(list[i]);
        if (out.length >= n) break;
      }
      return out;
    }
    function wordsRound(type, card, from, promptHtml, media, fbRight, fbWrong) {
      var ds = distract(3, from.filter(function (x) { return x !== card; }), function (x) { return x.word; }, wordKey(card.word));
      if (ds.length < 3) return null;
      var opts = [{ html: '<span class="dwg-en" dir="ltr">' + esc(card.word) + '</span>', ok: true }];
      ds.forEach(function (x) {
        opts.push({ html: '<span class="dwg-en" dir="ltr">' + esc(x.word) + '</span>', ok: false });
      });
      opts = shuffle(opts, rnd);
      return choiceRound({
        type: type, part: part.label, promptHtml: promptHtml, media: media,
        options: opts, fbRight: fbRight, fbWrong: fbWrong
      });
    }
    function imgRound(card, from) {
      var ds = distract(3, from.filter(function (x) { return x !== card && x.img; }), function (x) { return x.word; }, wordKey(card.word));
      if (ds.length < 3) return null;
      var opts = [{ img: card.img, word: card.word, ok: true }];
      ds.forEach(function (x) { opts.push({ img: x.img, word: x.word, ok: false }); });
      opts = shuffle(opts, rnd);
      return choiceRound({
        type: 'audio2img', part: part.label,
        promptHtml: '<span class="dwg-q">اسمع واختار الصورة الصح</span>',
        media: { audio: card.a },
        options: opts, optionKind: 'image',
        fbRight: 'صح! اللي سمعته <b class="dwg-en" dir="ltr">' + esc(card.word) + '</b> — ' + esc(card.ar) + '.',
        fbWrong: 'لأ. اللي سمعته <b class="dwg-en" dir="ltr">' + esc(card.word) + '</b> — ' + esc(card.ar) + '.'
      });
    }
    function arRound(card, from) {
      var ds = distract(3, from.filter(function (x) { return x !== card; }), function (x) { return x.ar; }, norm(card.ar));
      if (ds.length < 3) return null;
      var opts = [{ html: '<span class="dwg-ar">' + esc(card.ar) + '</span>', ok: true }];
      ds.forEach(function (x) { opts.push({ html: '<span class="dwg-ar">' + esc(x.ar) + '</span>', ok: false }); });
      opts = shuffle(opts, rnd);
      return choiceRound({
        type: 'word2ar', part: part.label,
        promptHtml: '<span class="dwg-q">الكلمة دي معناها إيه؟</span>' +
          '<span class="dwg-word" dir="ltr">' + esc(card.word) + '</span>',
        media: { audio: card.a },
        options: opts,
        fbRight: 'صح! <b class="dwg-en" dir="ltr">' + esc(card.word) + '</b> = ' + esc(card.ar),
        fbWrong: 'لأ. <b class="dwg-en" dir="ltr">' + esc(card.word) + '</b> معناها ' + esc(card.ar)
      });
    }
    function meaning2word(card, from) {
      var ds = distract(3, from.filter(function (x) { return x !== card; }), function (x) { return x.word; }, wordKey(card.word));
      if (ds.length < 3) return null;
      var opts = [{ html: '<span class="dwg-en" dir="ltr">' + esc(card.word) + '</span>', ok: true }];
      ds.forEach(function (x) { opts.push({ html: '<span class="dwg-en" dir="ltr">' + esc(x.word) + '</span>', ok: false }); });
      opts = shuffle(opts, rnd);
      return choiceRound({
        type: 'ar2word', part: part.label,
        promptHtml: '<span class="dwg-q">المعنى ده كلمته إيه؟</span>' +
          '<span class="dwg-word dwg-word-ar">' + esc(card.ar) + '</span>',
        media: { audio: null },
        options: opts,
        fbRight: 'صح! «' + esc(card.ar) + '» = <b class="dwg-en" dir="ltr">' + esc(card.word) + '</b>',
        fbWrong: 'لأ. «' + esc(card.ar) + '» = <b class="dwg-en" dir="ltr">' + esc(card.word) + '</b>'
      });
    }

    /* جزء فيه كروت مفردات كفاية → جولات كلمات */
    var deck = shuffle(cards.slice(), rnd);
    var used = {};
    function take(filterFn) {
      for (var i = 0; i < deck.length; i++) {
        var c = deck[i];
        var k = wordKey(c.word);
        if (used[k]) continue;
        if (filterFn && !filterFn(c)) continue;
        used[k] = 1;
        return c;
      }
      return null;
    }

    if (cards.length >= 4) {
      if (withImg.length >= 4) {
        var cImg = take(function (c) { return !!c.img; });
        if (cImg) {
          var r1 = wordsRound('img2word', cImg, pool,
            '<span class="dwg-q">شوف الصورة واختار الكلمة</span>',
            { img: cImg.img },
            'صح! دي <b class="dwg-en" dir="ltr">' + esc(cImg.word) + '</b> — ' + esc(cImg.ar),
            'لأ، دي <b class="dwg-en" dir="ltr">' + esc(cImg.word) + '</b> — ' + esc(cImg.ar));
          if (r1) queue.push(r1);
        }
        var cA = take(function (c) { return !!c.img && !!c.a && !!audioUrl(c.a); });
        if (cA) { var r2 = imgRound(cA, withImg); if (r2) queue.push(r2); }
      }
      if (withAudio.length >= 4) {
        var cW = take(function (c) { return !!c.a && !!audioUrl(c.a); });
        if (cW) {
          var r3 = wordsRound('audio2word', cW, pool,
            '<span class="dwg-q">اسمع واختار الكلمة الصح</span>',
            { audio: cW.a },
            'صح! اللي سمعته <b class="dwg-en" dir="ltr">' + esc(cW.word) + '</b> — ' + esc(cW.ar) + '.',
            'لأ. اللي سمعته <b class="dwg-en" dir="ltr">' + esc(cW.word) + '</b> — ' + esc(cW.ar) + '.');
          if (r3) queue.push(r3);
        }
      }
      var cM = take();
      if (cM) { var r4 = arRound(cM, pool); if (r4) queue.push(r4); }
      var cM2 = take();
      if (cM2) { var r5 = meaning2word(cM2, pool); if (r5) queue.push(r5); }
      var cF = take() || cards[0];
      if (cF) {
        queue.push({
          kind: 'flip', type: 'flip', part: part.label,
          card: { word: cF.word, alt: cF.alt, ar: cF.ar, img: cF.img, a: cF.a }
        });
      }
    } else if (cards.length >= 2) {
      /* كروت قليلة: كارت مراجعة بس (مفيش ٤ اختيارات حقيقية) */
      var cF2 = cards[Math.floor(rnd() * cards.length)];
      queue.push({
        kind: 'flip', type: 'flip', part: part.label,
        card: { word: cF2.word, alt: cF2.alt, ar: cF2.ar, img: cF2.img, a: cF2.a }
      });
    }

    /* أسئلة الدرس نفسها (قاعدة / تمرين / جدول) */
    if (quizzes.length) {
      var qs = shuffle(quizzes.slice(), rnd).slice(0, 4);
      qs.forEach(function (q) {
        var idxs = q.opts.map(function (_, i) { return i; });
        shuffle(idxs, rnd);
        var opts = idxs.map(function (i) {
          return { html: tidyOptionHtml(q.opts[i]), ok: i === q.ans };
        });
        var au = (q.au && audioUrl(q.au)) ? q.au : null;
        queue.push(choiceRound({
          type: 'quiz', part: part.label,
          promptHtml: '<span class="dwg-q">' + (au ? 'اسمع وجاوب' : 'سؤال من الدرس') + '</span>' + tidyBidi(q.q || ''),
          promptRaw: true,
          media: { audio: au },
          options: opts,
          fbRight: (q.ex && q.ex[0]) || 'صح!',
          fbWrong: (q.ex && q.ex[1]) || (q.ex && q.ex[2]) || 'لأ، شوف الإجابة الصح.'
        }));
      });
    }

    return { queue: queue, cards: cards };
  }

  /* ترتيب الجولات: كل جزء خد فرصته، ومن غير جزئين ورا بعض */
  function spread(list) {
    var out = [], pending = list.slice();
    while (pending.length) {
      var pick = 0;
      if (out.length) {
        var last = out[out.length - 1].part && out[out.length - 1].part.key;
        for (var i = 0; i < pending.length; i++) {
          if (!pending[i].part || pending[i].part.key !== last) { pick = i; break; }
        }
      }
      out.push(pending.splice(pick, 1)[0]);
    }
    return out;
  }

  function plan(steps, lessonId, rnd) {
    if (!steps || !steps.length) return [];
    /* بذرة جديدة كل مرة: كانت ثابتة (hash(lessonId)) فاللعبة كانت بتتكرر حرفيًا. */
    if (!rnd) rnd = mulberry32((Date.now() ^ hash(String(lessonId || 'dk'))) >>> 0);
    var parts = splitParts(steps);

    var allCards = [];
    parts.forEach(function (p) {
      p.steps.forEach(function (s) {
        var c = parseVocab(s);
        if (c) allCards.push(c);
      });
    });

    var pools = parts.map(function (p) { return buildPartPools(p, allCards, rnd); });

    var TARGET = 12;
    var rounds = [];
    var vocabParts = [], otherParts = [];
    pools.forEach(function (p, i) {
      (p.cards.length >= 4 ? vocabParts : otherParts).push(i);
    });

    /* ١) جزء المفردات: أول ٣ جولات من محتواه */
    vocabParts.forEach(function (i) {
      var q = pools[i].queue;
      for (var k = 0; k < q.length && k < 3 && rounds.length < TARGET; k++) rounds.push(q[k]);
    });
    /* ٢) بعدها جولة واحدة من كل جزء تاني */
    otherParts.forEach(function (i) {
      var q = pools[i].queue;
      if (q.length && rounds.length < TARGET) rounds.push(q[0]);
    });
    /* ٣) كمّل بأي جولات باقية — بس من غير ما جزء ياخد أكتر من سؤالين من أسئلة الدرس */
    function fill(quizCap) {
      var quizN = {};
      rounds.forEach(function (r) { if (r.type === 'quiz') quizN[r.part.num] = (quizN[r.part.num] || 0) + 1; });
      pools.forEach(function (p) {
        p.queue.forEach(function (r) {
          if (rounds.length >= TARGET) return;
          if (rounds.indexOf(r) >= 0) return;
          if (r.type === 'quiz' && (quizN[r.part.num] || 0) >= quizCap) return;
          rounds.push(r);
          if (r.type === 'quiz') quizN[r.part.num] = (quizN[r.part.num] || 0) + 1;
        });
      });
    }
    fill(2);
    if (rounds.length < 6) fill(4);

    rounds = spread(rounds);
    if (rounds.length < 4) return [];
    return rounds;
  }

  /* ------------------------------------------------------------- الحالة */
  function readMuted() {
    try {
      var k = (typeof window.lsk === 'function') ? String(window.lsk('probe')).split(':')[0] : null;
      if (!k) return false;
      var s = JSON.parse(localStorage.getItem(k) || '{}') || {};
      return s.mute === true || s.nosfx === true;
    } catch (e) { return false; }
  }
  var MUTED = readMuted();
  var actx = null;
  function beep(kind) {
    if (MUTED) return;
    try {
      actx = actx || new (window.AudioContext || window.webkitAudioContext)();
      if (actx.state === 'suspended') actx.resume();
      var t = actx.currentTime;
      var seq = kind === 'right' ? [[660, 0], [880, 0.08], [1180, 0.16]]
        : kind === 'wrong' ? [[220, 0], [170, 0.1]]
          : [[520, 0]];
      seq.forEach(function (p) {
        var o = actx.createOscillator(), g = actx.createGain();
        o.type = 'sine';
        o.frequency.setValueAtTime(p[0], t + p[1]);
        g.gain.setValueAtTime(0.0001, t + p[1]);
        g.gain.exponentialRampToValueAtTime(0.06, t + p[1] + 0.02);
        g.gain.exponentialRampToValueAtTime(0.0001, t + p[1] + 0.22);
        o.connect(g); g.connect(actx.destination);
        o.start(t + p[1]); o.stop(t + p[1] + 0.24);
      });
    } catch (e) { /* الصوت مش أساسي */ }
  }

  var audioEl = null, audioId = null;
  function playClip(id) {
    var url = id && audioUrl(id);
    if (!url) return;
    if (!audioEl) { audioEl = new Audio(); audioEl.preload = 'auto'; }
    if (audioId !== id) { audioEl.src = url; audioId = id; }
    try { audioEl.currentTime = 0; } catch (e) { }
    var p = audioEl.play();
    if (p && p.catch) p.catch(function () { });
  }
  function stopClip() {
    if (!audioEl) return;
    try { audioEl.pause(); } catch (e) { }
  }

  /* --------------------------------------------------------- كارت المدخل */
  var CSS_CLASS = 'dwg';

  function bestKey(id) { return 'dwg:best:' + (id || 'x'); }
  function getBest(id) {
    try { return parseInt(localStorage.getItem(bestKey(id)) || '0', 10) || 0; } catch (e) { return 0; }
  }
  function setBest(id, v) {
    try { if (v > getBest(id)) localStorage.setItem(bestKey(id), String(v)); } catch (e) { }
  }

  function buildEntry(opts) {
    var rounds = plan(opts.steps, opts.lessonId);
    if (!rounds.length) return null;
    var nScored = rounds.filter(function (r) { return r.kind === 'choice'; }).length;
    var el = document.createElement('div');
    el.className = 'dwg-entry';
    var best = getBest(opts.lessonId);
    el.innerHTML =
      '<div class="dwg-entry-top">' +
      '<span class="dwg-entry-ico" aria-hidden="true">🎮</span>' +
      '<div><div class="dwg-entry-t">لعبة الدرس</div>' +
      '<div class="dwg-entry-s">' + ar(rounds.length) + ' جولات على كلمات وقواعد الدرس ده' +
      (best ? ' · أحسن نتيجة ليك: ' + ar(best) + ' نقطة' : '') + '</div></div>' +
      '</div>' +
      '<button type="button" class="dwg-entry-b">يلا نلعب' +
      '<span class="dwg-entry-bn">' + ar(nScored) + ' سؤال</span></button>';
    el.querySelector('.dwg-entry-b').addEventListener('click', function () {
      beep('tap');
      open(Object.assign({}, opts, { round: 0 }));
    });
    return el;
  }

  function mount(el, opts) {
    opts = opts || {};
    opts.steps = opts.steps || window.__plSteps || window.STEPS || [];
    opts.lessonId = opts.lessonId || window.LESSON_ID || '';
    if (!el) return null;
    var card = buildEntry(opts);
    if (!card) return null;
    el.innerHTML = '';
    el.appendChild(card);
    return { open: function (o) { return open(Object.assign({}, opts, o || {})); }, rounds: plan(opts.steps, opts.lessonId) };
  }

  /* ------------------------------------------------------------- الشاشة */
  var current = null; /* كونترولر اللعبة المفتوحة */

  function open(opts) {
    opts = opts || {};
    opts.steps = opts.steps || window.__plSteps || window.STEPS || [];
    opts.lessonId = opts.lessonId || window.LESSON_ID || '';
    var rnd = mulberry32(((Date.now() % 1e9) ^ hash(opts.lessonId || '')) >>> 0);
    var rounds = plan(opts.steps, opts.lessonId, rnd);
    if (!rounds.length) return null;
    var state = {
      i: 0, score: 0, streak: 0, firstTry: 0, answered: 0, scored: 0,
      queue: rounds.slice(), done: [], picked: null, revealed: false, requeued: {}
    };
    var maxScore = rounds.filter(function (r) { return r.kind === 'choice'; }).length * 10;

    var root = document.createElement('div');
    root.className = 'dwg';
    root.setAttribute('dir', 'rtl');
    root.setAttribute('role', 'dialog');
    root.setAttribute('aria-modal', 'true');
    root.setAttribute('aria-label', 'لعبة الدرس');
    root.innerHTML =
      '<div class="dwg-head">' +
      '<button type="button" class="dwg-x" aria-label="اقفل اللعبة">✕</button>' +
      '<div class="dwg-head-mid">' +
      '<div class="dwg-count" aria-live="polite"></div>' +
      '<div class="dwg-bar"><i></i></div>' +
      '</div>' +
      '<div class="dwg-score" aria-live="polite"></div>' +
      '</div>' +
      '<div class="dwg-body" id="dwg-body"></div>' +
      '<div class="dwg-foot"><button type="button" class="dwg-main"></button></div>';
    document.body.appendChild(root);
    document.documentElement.classList.add('dwg-lock');

    var body = root.querySelector('#dwg-body');
    var mainBtn = root.querySelector('.dwg-main');
    var countEl = root.querySelector('.dwg-count');
    var barEl = root.querySelector('.dwg-bar i');
    var scoreEl = root.querySelector('.dwg-score');

    function close() {
      stopClip();
      root.remove();
      document.documentElement.classList.remove('dwg-lock');
      current = null;
      if (typeof opts.onClose === 'function') opts.onClose();
    }

    function round() { return state.queue[state.i]; }

    function paintHead() {
      var total = Math.max(state.queue.length, state.i + 1);
      var cur = Math.min(state.i + 1, total);
      countEl.innerHTML = '<span class="dwg-c1">جولة ' + ar(cur) + '</span>' +
        '<span class="dwg-c2"> من ' + ar(total) + '</span>';
      barEl.style.width = Math.round((state.i / total) * 100) + '%';
      scoreEl.innerHTML = '⭐ <span>' + ar(state.score) + '</span><small>نقطة</small>';
    }

    function mediaHtml(r) {
      var h = '';
      if (r.media && r.media.img) {
        h += '<div class="dwg-imgbox"><img src="' + esc(imgUrl(r.media.img)) + '" alt=""></div>';
      }
      if (r.media && r.media.audio && audioUrl(r.media.audio)) {
        h += '<button type="button" class="dwg-play" data-play="' + esc(r.media.audio) + '">' +
          '<span class="dwg-play-ico" aria-hidden="true">' + ICON_PLAY + '</span><span>اسمع</span></button>';
      }
      return h;
    }

    function optionsHtml(r) {
      if (r.kind !== 'choice') return '';
      var cls = r.optionKind === 'image' ? ' dwg-opts-img' : '';
      var h = '<div class="dwg-opts' + cls + '" role="group">';
      r.options.forEach(function (o, k) {
        if (r.optionKind === 'image') {
          h += '<button type="button" class="dwg-opt dwg-opt-img" data-k="' + k + '">' +
            '<img src="' + esc(imgUrl(o.img)) + '" alt=""><span class="dwg-opt-w" dir="ltr">' + esc(o.word) + '</span></button>';
        } else {
          h += '<button type="button" class="dwg-opt" data-k="' + k + '">' + o.html + '</button>';
        }
      });
      return h + '</div>';
    }

    function flipHtml(r) {
      var c = r.card;
      return '<div class="dwg-flip" tabindex="0">' +
        '<div class="dwg-flip-in">' +
        '<div class="dwg-face dwg-front">' +
        (c.img ? '<img src="' + esc(imgUrl(c.img)) + '" alt="">' : '<div class="dwg-flip-ico">🃏</div>') +
        '<div class="dwg-flip-word" dir="ltr">' + esc(c.word) + '</div>' +
        '</div>' +
        '<div class="dwg-face dwg-back">' +
        '<div class="dwg-flip-word" dir="ltr">' + esc(c.word) + '</div>' +
        (c.alt ? '<div class="dwg-flip-alt" dir="ltr">' + esc(c.alt) + '</div>' : '') +
        '<div class="dwg-flip-ar">' + esc(c.ar) + '</div>' +
        (c.a ? '<button type="button" class="dwg-play dwg-play-sm" data-play="' + esc(c.a) + '">' +
          '<span class="dwg-play-ico" aria-hidden="true">' + ICON_PLAY + '</span><span>اسمع الكلمة</span></button>' : '') +
        '</div>' +
        '</div></div>';
    }

    function render() {
      var r = round();
      state.picked = null;
      state.revealed = false;
      paintHead();

      if (r.kind === 'flip') {
        body.innerHTML =
          '<div class="dwg-part">' + partChip(r.part) + '<span class="dwg-tag">مراجعة</span></div>' +
          '<div class="dwg-q">اقلب البطاقة وشوف الكلمة ومعناها</div>' +
          flipHtml(r);
        mainBtn.textContent = 'اقلب البطاقة';
        mainBtn.disabled = false;
        mainBtn.dataset.act = 'flip';
        bindFlip();
      } else {
        body.innerHTML =
          '<div class="dwg-part">' + partChip(r.part) + '</div>' +
          '<div class="dwg-prompt' + (r.promptRaw ? ' dwg-prompt-raw' : '') + '">' + r.promptHtml + '</div>' +
          mediaHtml(r) +
          optionsHtml(r) +
          '<div class="dwg-fb" id="dwg-fb" aria-live="polite"></div>';
        mainBtn.textContent = 'اختار إجابة';
        mainBtn.disabled = true;
        mainBtn.dataset.act = 'next';
        bindOptions();
        if (r.media && r.media.audio) {
          setTimeout(function () { playClip(r.media.audio); }, 220);
        }
      }
      body.scrollTop = 0;
    }

    function partChip(p) {
      if (!p) return '';
      return '<span class="dwg-chip">' +
        (p.num ? '<span class="dwg-chip-n">' + esc(p.num) + '</span>' : '') +
        '<span class="dwg-chip-t">' + esc(p.title) + '</span></span>';
    }

    function bindFlip() {
      var fl = body.querySelector('.dwg-flip');
      if (!fl) return;
      fl.addEventListener('click', function () { doFlip(); });
    }

    function doFlip() {
      var fl = body.querySelector('.dwg-flip');
      if (!fl || fl.classList.contains('on')) return;
      fl.classList.add('on');
      beep('tap');
      var r = round();
      if (r.card.a) setTimeout(function () { playClip(r.card.a); }, 260);
      mainBtn.textContent = 'يلا بينا';
      mainBtn.disabled = false;
      mainBtn.dataset.act = 'next';
    }

    function bindOptions() {
      [].slice.call(body.querySelectorAll('.dwg-opt')).forEach(function (b) {
        b.addEventListener('click', function () { pick(+b.dataset.k); });
      });
      var pl = body.querySelector('.dwg-play');
      if (pl) pl.addEventListener('click', function () {
        beep('tap');
        playClip(pl.dataset.play);
        pl.classList.add('ping');
        setTimeout(function () { pl.classList.remove('ping'); }, 500);
      });
    }

    function pick(k) {
      var r = round();
      if (r.kind !== 'choice' || state.picked != null) return;
      var opt = r.options[k];
      if (!opt) return;
      state.picked = k;
      state.answered++;
      var right = !!opt.ok;
      var first = !state.requeued[r._rid];
      if (right) {
        state.firstTry += first ? 1 : 0;
        state.streak++;
        state.score += first ? 10 : 5;
        beep('right');
      } else {
        state.streak = 0;
        beep('wrong');
        /* إعادة السؤال في آخر اللعبة مرة واحدة */
        if (!state.requeued[r._rid]) {
          state.requeued[r._rid] = 1;
          state.queue.push(Object.assign({}, r, { _rid: r._rid, _retry: true }));
        }
      }
      state.scored++;
      paintHead();

      [].slice.call(body.querySelectorAll('.dwg-opt')).forEach(function (b, i) {
        b.disabled = true;
        if (r.options[i].ok) b.classList.add('ok');
        else if (i === k) b.classList.add('bad');
      });
      var fb = body.querySelector('#dwg-fb');
      if (fb) {
        fb.className = 'dwg-fb on ' + (right ? 'good' : 'bad');
        fb.innerHTML = '<div class="dwg-fb-ico" aria-hidden="true">' + (right ? '✅' : '💡') + '</div>' +
          '<div class="dwg-fb-tx">' + (right ? (r.fbRight || 'صح!') : (r.fbWrong || 'شوف الإجابة الصح.')) + '</div>';
      }
      mainBtn.disabled = false;
      mainBtn.textContent = 'التالي';
      mainBtn.dataset.act = 'next';
      if (right && r.media && r.media.audio) { /* الصوت خلص دوره */ }
      try {
        var el = body.querySelector('.dwg-opt.ok');
        if (el && el.scrollIntoView) el.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
      } catch (e) { }
    }

    function next() {
      var r = round();
      if (r.kind === 'flip') {
        if (!body.querySelector('.dwg-flip.on')) { doFlip(); return; }
      } else if (state.picked == null) {
        return;
      }
      state.done.push(r);
      stopClip();
      if (state.i + 1 >= state.queue.length) { result(); return; }
      state.i++;
      render();
    }

    function result() {
      stopClip();
      var scored = state.done.filter(function (r) { return r.kind === 'choice'; }).length;
      var pct = maxScore ? Math.min(1, state.score / maxScore) : 0;
      var stars = pct >= 0.85 ? 3 : pct >= 0.65 ? 2 : pct >= 0.4 ? 1 : 0;
      var msg = stars === 3 ? 'جامد جدًا! الدرس ده قافل معاك.'
        : stars === 2 ? 'حلو! كام كلمة كمان وتقفله.'
          : stars === 1 ? 'ماشي الحال — جرّب تاني وهتلاقي فرق.'
            : 'لسه محتاج لفة كمان على الدرس. جرّب تاني.';
      setBest(opts.lessonId, state.score);
      barEl.style.width = '100%';
      countEl.innerHTML = '<span class="dwg-c1">خلصت</span>';
      body.innerHTML =
        '<div class="dwg-res">' +
        '<div class="dwg-res-ico" aria-hidden="true">' + (stars >= 2 ? '🏆' : '🎯') + '</div>' +
        '<div class="dwg-res-stars" aria-hidden="true">' +
        [0, 1, 2].map(function (i) { return '<span class="' + (i < stars ? 'on' : '') + '">★</span>'; }).join('') +
        '</div>' +
        '<div class="dwg-res-score"><span>' + ar(state.score) + '</span> نقطة</div>' +
        '<div class="dwg-res-msg">' + msg + '</div>' +
        '<div class="dwg-res-rows">' +
        '<div class="dwg-res-row"><span>صح من أول مرة</span><b>' + ar(state.firstTry) + ' من ' + ar(scored) + '</b></div>' +
        '<div class="dwg-res-row"><span>أحسن نتيجة ليك</span><b>' + ar(getBest(opts.lessonId)) + '</b></div>' +
        '</div>' +
        '</div>';
      mainBtn.textContent = 'العب تاني';
      mainBtn.disabled = false;
      mainBtn.dataset.act = 'again';
      beep('right');
    }

    mainBtn.addEventListener('click', function () {
      var act = mainBtn.dataset.act;
      if (act === 'flip') { doFlip(); return; }
      if (act === 'next') { next(); return; }
      if (act === 'again') {
        stopClip();
        state = {
          i: 0, score: 0, streak: 0, firstTry: 0, answered: 0, scored: 0,
          queue: rounds.slice(), done: [], picked: null, revealed: false, requeued: {}
        };
        render();
        return;
      }
    });
    root.querySelector('.dwg-x').addEventListener('click', close);

    /* ترقيم الجولات للتمييز في إعادة السؤال */
    state.queue.forEach(function (r, i) { r._rid = i; });

    render();

    function jump(n) {
      if (typeof n !== 'number' || n < 0 || n >= state.queue.length) return;
      stopClip();
      state.i = n;
      state.done = state.queue.slice(0, n);
      render();
    }
    if (opts.round) jump(+opts.round);

    current = {
      el: root,
      state: function () {
        return {
          i: state.i, total: state.queue.length, score: state.score,
          picked: state.picked, act: mainBtn.dataset.act,
          type: round() ? round().type : null, part: round() ? round().part : null
        };
      },
      rounds: rounds,
      info: function () {
        var r = round();
        if (!r) return null;
        return {
          type: r.type, kind: r.kind, part: r.part,
          prompt: r.promptHtml ? plain(r.promptHtml) : '',
          options: r.options ? r.options.map(function (o) { return plain(o.html || o.word || ''); }) : [],
          ok: r.options ? r.options.map(function (o) { return !!o.ok; }).indexOf(true) : -1
        };
      },
      jump: jump,
      pick: pick,
      pickCorrect: function () {
        var r = round();
        if (!r || !r.options) return false;
        for (var i = 0; i < r.options.length; i++) if (r.options[i].ok) { pick(i); return true; }
        return false;
      },
      pickWrong: function () {
        var r = round();
        if (!r || !r.options) return false;
        for (var i = 0; i < r.options.length; i++) if (!r.options[i].ok) { pick(i); return true; }
        return false;
      },
      next: next,
      flip: doFlip,
      close: close
    };
    return current;
  }

  /* --------------------------------------------------- التركيب التلقائي */
  /* أرقام عربي/لاتيني → رقم */
  function toNum(t) {
    var s = String(t || '').replace(/[٠-٩]/g, function (d) { return String('٠١٢٣٤٥٦٧٨٩'.indexOf(d)); });
    var m = s.match(/\d+/);
    return m ? parseInt(m[0], 10) : 0;
  }

  /* الدروس اللي مفيهاش كارت «خلصت الدرس»: المدخل بيظهر مع آخر كارت بس */
  function syncFallback() {
    var host = document.getElementById('dwg-host-after-player');
    if (!host) return;
    var c = document.querySelector('#player .pl-top .pl-count');
    var spans = c ? c.querySelectorAll('span') : null;
    if (!spans || spans.length < 2) { host.style.display = ''; return; }
    var cur = toNum(spans[0].textContent), tot = toNum(spans[spans.length - 1].textContent);
    host.style.display = (cur && tot && cur >= tot) ? '' : 'none';
  }

  function injectEntry() {
    var steps = window.__plSteps || window.STEPS;
    if (!steps || !steps.length) return false;
    var opts = { steps: steps, lessonId: window.LESSON_ID || '' };
    var hasEnd = false;
    for (var i = 0; i < steps.length; i++) if (steps[i] && steps[i].t === 'end') { hasEnd = true; break; }

    if (hasEnd) {
      var end = document.querySelector('#player .pl-card.pl-end');
      if (!end || end.querySelector('.dwg-entry')) return false;
      var card = buildEntry(opts);
      if (!card) return false;
      var fin = end.querySelector('#plfin');
      if (fin && fin.parentNode === end) end.insertBefore(card, fin);
      else end.appendChild(card);
      return true;
    }

    syncFallback();
    if (document.getElementById('dwg-host-after-player')) return false;
    var player = document.getElementById('player');
    if (!player || !player.parentNode) return false;
    var host = document.createElement('div');
    host.id = 'dwg-host-after-player';
    player.parentNode.insertBefore(host, player.nextSibling);
    if (!mount(host, opts)) { host.remove(); return false; }
    syncFallback();
    return true;
  }

  function autoMount() {
    var host = document.querySelector('[data-dk-word-game]');
    if (host) return mount(host, {});
    var tries = 0;
    function boot() {
      injectEntry();
      if (window.MutationObserver) {
        var mo = new MutationObserver(function () { injectEntry(); syncFallback(); });
        mo.observe(document.body, { childList: true, subtree: true });
      }
      /* شبكة أمان لو الـobserver مش متاح */
      var t = setInterval(function () {
        tries++;
        var done = injectEntry();
        syncFallback();
        if (done || tries > 40) clearInterval(t);
      }, 400);
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
    else boot();
    return true;
  }

  window.DKWordGame = {
    version: VERSION,
    plan: plan,
    plain: plain,
    parseVocab: parseVocab,
    canPlay: function (steps, id) { return plan(steps, id).length > 0; },
    mount: mount,
    open: open,
    autoMount: autoMount,
    audioUrl: audioUrl,
    imgUrl: imgUrl,
    current: function () { return current; }
  };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () { autoMount(); });
  } else {
    autoMount();
  }
})();
