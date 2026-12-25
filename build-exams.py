# -*- coding: utf-8 -*-
"""يولّد assets/dk-exams.js (ورقة لكل وحدة + ورقة شاملة) + سيلف-تست للتصحيح.

قواعد السلامة:
  • سؤال فيه خيارين بنفس النص → يتشال (ممكن يتحسب غلط وإجابته صح).
  • سؤال صورة: لازم يتعرض مع الصورة نفسها، ونص السؤال ما يقولش الإجابة.
    لو مفيش صورة متاحة للدرس ده → السؤال يتشال.
"""
import json, re, glob, sys

AR = '٠١٢٣٤٥٦٧٨٩'
PIC = {
    'dk-08': {'tpl': 'assets/img/u8/p86%d.jpg', 'ask': 'الصورة — اكتب الجمع (plural)'},
    'dk-10': {'tpl': 'assets/img/u10/p1010%d.jpg', 'ask': 'الصورة — إيه الجملتين اللي بيوصفوا الصورة؟'},
}


AUX = ('is','are','was','were','am','has','have','had','do','does','did','can','will')
# أسئلة مكتوبة بإيد من محتوى الوحدة نفسها (مش من تمرين موجود)
def _oe(x):
    return '<span class="bi-oe" dir="ltr"><span dir="ltr" style="unicode-bidi:isolate">' + x + '</span></span>'

EXTRA_QS = {
    'dk-07': [
        {'i': 900, 'a': 0,
         'q': '<div class="ex-qt">You use it to call someone. It is a \u2026 <span dir="rtl">إيه اللي بتستخدمه عشان تكلم حد؟</span></div>',
         'o': ['phone', 'mirror', 'keys']},
    ],
    'dk-12': [
        {'i': 900, 'a': 0,
         'q': '<div class="ex-qt">12 pm, in the middle of the day, is called \u2026 <span dir="rtl">١٢ الضهر في نص اليوم اسمه إيه؟</span></div>',
         'o': ['noon', 'dusk', 'dawn']},
        {'i': 901, 'a': 0,
         'q': '<div class="ex-qt">It is dark and you are in bed. It is \u2026 <span dir="rtl">وقت الليل وإنت نايم، الوقت ده اسمه؟</span></div>',
         'o': ['night', 'morning', 'afternoon']},
    ],
}

def pic_frame(qtext):
    m = re.search(r'Picture\s*\d+\s*[:：]?\s*', qtext, re.I) or re.search(r'صورة\s*[٠-٩\d]+\s*[:：]?\s*', qtext)
    if not m: return ''
    f = qtext[m.end():].strip()
    f = re.sub(r'صورة\s*[٠-٩\d]+\s*[:：]?\s*', '', f).strip()
    h = len(f) // 2
    if h and f[:h].strip() and f[:h].strip() == f[h:].strip():
        f = f[:h].strip()
    return f

def iso_text(t):
    import html as _h
    out = []
    for part in re.split(r"([A-Za-z0-9][A-Za-z0-9'\u2019.,?!:\-]*(?:\s+[A-Za-z0-9][A-Za-z0-9'\u2019.,?!:\-]*)*)", t):
        if not part: continue
        if re.match(r'^[A-Za-z0-9]', part):
            out.append('<bdi dir="ltr">' + _h.escape(part) + '</bdi>')
        else:
            out.append(_h.escape(part))
    return ''.join(out)

def cloze(qhtml, answer):
    plain = txt(qhtml)
    ans = (answer or '').strip()
    if not ans or len(ans.split()) > 4: return None
    if re.search(r'_{2,}|\u2026|\.\.\.|\(_', plain): return None
    pat = r'(?<![A-Za-z])' + re.escape(ans) + r'(?![A-Za-z])'
    hits = re.findall(pat, plain, flags=re.I)
    if len(hits) != 1: return None
    new = re.sub(pat, '___', plain, flags=re.I)
    if len(new.replace('___', ' ').split()) < 3: return None
    if new.count('___') != 1: return None
    return '<div class="ex-qt">' + iso_text(new) + '</div>'

def subject_before_blank(qtext):
    parts = re.split(r'_{2,}|…|\.\.\.', qtext, maxsplit=1)
    if len(parts) < 2: return ''
    words = [w for w in re.split(r'\s+', parts[0].strip()) if w]
    tail = []
    for w in reversed(words[-3:]):
        clean = w.strip('.,:;')
        if re.match(r"^[A-Z][\w'’-]*$", clean):
            tail.insert(0, clean)
        else:
            break
    return ' '.join(tail)

def needs_subject(opt_text):
    w = opt_text.split()
    return len(w) >= 2 and w[0].lower() in AUX

def slash_option(opt_text):
    return ' / ' in opt_text

AR_DIGITS = '٠١٢٣٤٥٦٧٨٩'
def lat_digits(v):
    return ''.join(str(AR_DIGITS.index(c)) if c in AR_DIGITS else c for c in v)

def sanitize_paths(html):
    """أي مسار ملف بأرقام عربي-هندي يتحوّل لأرقام إنجليزي."""
    if not isinstance(html, str): return html
    html = re.sub(r'(src|href)(\s*=\s*["\'])([^"\']+)(["\'])',
                  lambda m: m.group(1) + m.group(2) + lat_digits(m.group(3)) + m.group(4), html)
    html = re.sub(r'(url\()([^)]+)(\))', lambda m: m.group(1) + lat_digits(m.group(2)) + m.group(3), html)
    return html


def nkey(v):
    """مفتاح مقارنة: حروف صغيرة، من غير مسافات ولا نقط ولا رموز."""
    t = txt(v).lower()
    t = t.replace('\u2019', "'").replace('\u2018', "'")
    return re.sub(r"[^\w']", '', t)


def ar(n): return ''.join(AR[int(c)] if c.isdigit() else c for c in str(n))
def txt(v): return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', v or '')).strip()

def mulberry32(a):
    def f():
        nonlocal a
        a = (a + 0x6D2B79F5) & 0xFFFFFFFF
        t = a
        t = (t ^ (t >> 15)) * (1 | t) & 0xFFFFFFFF
        t = (t + (t ^ (t >> 7)) * (61 | t)) & 0xFFFFFFFF
        t = t ^ (t >> 14)
        return t / 4294967296
    return f

def load_all():
    out, dec = {}, json.JSONDecoder()
    for f in sorted(glob.glob('assets/dk-lessons-u*.js')):
        s = open(f, encoding='utf-8').read()
        for m in re.finditer(r"window\.DK_LESSONS\[['\"](dk-\d+)['\"]\]\s*=\s*", s):
            out[m.group(1)] = dec.raw_decode(s[m.end():])[0]
    return out

def pic_no(qtext):
    m = re.search(r'Picture\s*(\d+)', qtext, re.I) or re.search(r'صورة\s*([٠-٩\d]+)', qtext)
    if not m: return None
    v = m.group(1)
    return int(''.join(str(AR.index(c)) if c in AR else c for c in v))

def candidates(lid, cards, dropped):
    out = []
    for i, c in enumerate(cards):
        if c.get('t') not in ('mc', 'tf'): continue
        opts = c.get('opts') if c.get('t') == 'mc' else (c.get('tfo') or ['صح', 'غلط'])
        if not opts or len(opts) < 2: continue
        a = c.get('ans')
        if not isinstance(a, int) or a < 0 or a >= len(opts):
            dropped.append((lid, i, 'مفتاح غلط')); continue
        ts = [txt(o) for o in opts]
        if not ts[a]:
            dropped.append((lid, i, 'نص الإجابة فاضي')); continue
        if len(set(ts)) < len(ts):
            dropped.append((lid, i, 'خيارين بنفس النص')); continue
        q, img = c.get('q', ''), None
        opts_final = opts[:]
        n = pic_no(txt(q))
        if n is not None:
            p = PIC.get(lid)
            if not p:
                dropped.append((lid, i, 'سؤال صورة بدون صورة')); continue
            img = p['tpl'] % n
            frame = pic_frame(txt(q))
            keep = frame and ts[a].lower() not in frame.lower() and len(frame.split()) <= 8
            body = ('صورة — <span dir="ltr" style="unicode-bidi:isolate">%s</span>' % frame) if keep else p['ask']
            q = '<div class="ex-qt">' + body + '</div>'
        # الخيارات اللي بتبدأ بفعل مساعد ناقص: نكمّل الفاعل من نص السؤال
        subj = subject_before_blank(txt(q))
        if not subj and any(needs_subject(t) for t in ts):
            m2 = re.match(r"^([A-Z][\w'’-]*(?:\s+[A-Z][\w'’-]*)?)\s+(?:is|are|was|were|am|has|have|had|do|does|did|can|will|would)\b", ts[a])
            if m2: subj = m2.group(1)
        fixed = []
        for o, t in zip(opts_final, ts):
            if needs_subject(t):
                if not subj:
                    dropped.append((lid, i, 'خيار جملة ناقصة بدون فاعل')); fixed = None; break
                stem_first = (txt(q).split() or [''])[0].strip('.,:;')
                if stem_first.lower() == subj.lower():
                    fixed.append(o)
                else:
                    fixed.append('<span dir="ltr" style="unicode-bidi:isolate">' + subj + ' ' + txt(o) + '</span>')
            else:
                fixed.append(o)
        if fixed is None: continue
        opts_final = fixed
        ts2 = [txt(o) for o in opts_final]
        if any(slash_option(t) for t in ts2):
            dropped.append((lid, i, 'خيار مشطور بـ«/»')); continue
        if len(set(t.lower() for t in ts2)) < len(ts2):
            dropped.append((lid, i, 'خيارات مكررة بعد الإصلاح')); continue
        # كارت «Example:» معاه opts/ans = سؤال حقيقي، بنشيل كلمة Example بس
        if re.match(r'^\s*(Example|مثال)\b', txt(q), re.I):
            o_ok = isinstance(c.get('opts'), list) and len(c.get('opts')) >= 2
            a_ok = isinstance(c.get('ans'), int) and 0 <= c['ans'] < len(c.get('opts') or [])
            if not (o_ok and a_ok):
                dropped.append((lid, i, 'مثال محلول مش سؤال')); continue
            mEX = re.search(r'(<div[^>]*>)((?:\s*<[^>]+>\s*)*)\s*(?:Example|مثال)\s*[:：]?\s*', q)
            if mEX and q.find('<div') == mEX.start():
                q = q[:mEX.start()] + mEX.group(1) + mEX.group(2) + q[mEX.end():]
            # «are / is» جوه نص السؤال → فراغ، لو الاتنين هما نفس الخيارات
            plain = txt(q)
            slashes = re.findall(r'([^\s/]+)\s*/\s*([^\s/]+)', plain)
            if len(slashes) > 1:
                dropped.append((lid, i, 'تمرين ترتيب كلمات')); continue
            if len(slashes) == 1:
                x, y = slashes[0]
                optset = set(t.lower().strip('.,') for t in ts2)
                if {x.lower().strip('.,'), y.lower().strip('.,')} <= optset:
                    q = re.sub(re.escape(x) + r'\s*/\s*' + re.escape(y), '___', q, count=1)
                    q = re.sub(re.escape(y) + r'\s*/\s*' + re.escape(x), '___', q, count=1)
                else:
                    dropped.append((lid, i, 'خيار مشطور في نص السؤال')); continue
        if ts2[a].lower() in txt(q).lower():
            cz = cloze(q, ts2[a])
            if cz:
                q = cz
            else:
                dropped.append((lid, i, 'الإجابة مكتوبة في نص السؤال')); continue
        ex = c.get('ex')
        q = sanitize_paths(q); img = sanitize_paths(img)
        opts_final = [sanitize_paths(o) for o in opts_final]
        out.append({'l': lid, 'i': i, 'q': q, 'img': img, 'o': opts_final, 'a': a,
                    'x': ex[0] if isinstance(ex, list) and ex else None})
    NUMRE = re.compile(r'^(<div[^>]*>)((?:\s*<[^>]+>\s*)*)\s*(?:\d{1,2}\s*[).\-]\s*|[A-Za-z]\s*[).]\s*)')
    for qq in EXTRA_QS.get(lid, []):
        out.append({'l': lid, 'i': qq['i'], 'q': qq['q'], 'img': None,
                    'o': [_oe(x) for x in qq['o']], 'a': qq['a'], 'x': None})
    _nf = 0
    NUMSEARCH = re.compile(r'(<div[^>]*>)((?:\s*<[^>]+>\s*)*)\s*(?:\d{1,2}\s*[).\-]\s*|[A-Za-z]\s*[).]\s*)')
    for q2 in out:
        m3 = NUMSEARCH.search(q2['q'])
        if m3 and q2['q'].count('<div') and q2['q'].find('<div') == m3.start():
            q2['q'] = q2['q'][:m3.start()] + m3.group(1) + m3.group(2) + q2['q'][m3.end():]
            q2['numfix'] = True; _nf += 1
    pool = []
    for q2 in out:
        for o in q2['o']:
            t = txt(o)
            if 0 < len(t.split()) <= 4: pool.append(t)
    def wordish(t): return len(t.split()) == 1
    kept = []
    if _nf: print('أرقام تمرين اتشالت:', _nf)
    for q2 in out:
        if len(q2['o']) >= 3:
            kept.append(q2); continue
        ans = txt(q2['o'][q2['a']])
        have = set(txt(o).lower() for o in q2['o'])
        stem = txt(q2['q']).lower()
        keys = set(nkey(o) for o in q2['o'])
        low0 = set(txt(o).lower().strip('.').strip() for o in q2['o'])
        if low0 <= {'true', 'false', 'صح', 'غلط', 'yes', 'no', 'نعم', 'لا'}:
            dropped.append((lid, q2['i'], 'سؤال صح/غلط بخيارين'))
            continue
        cand = None
        low = set(o.lower().rstrip('.') for o in have)
        for gset in (['is', 'are', 'am', 'was', 'were'],
                     ['a', 'an', 'some', 'any', 'the'],
                     ['There is', 'There are', "There isn't", "There aren't"]):
            gs = set(x.lower() for x in gset)
            if low <= gs:
                for x in gset:
                    if nkey(x) not in keys:
                        cand = x
                        break
                break
        if not cand:
            for t in pool:
                tl = t.lower()
                if nkey(t) in keys or tl == ans.lower() or tl in stem: continue
                if wordish(ans) != wordish(t): continue
                if re.search(r'[\u0600-\u06FF]', t): continue
                cand = t; break
        if cand:
            q2['o'] = list(q2['o']) + ['<span class="bi-oe" dir="ltr"><span dir="ltr" style="unicode-bidi:isolate">' + cand + '</span></span>']
            q2['syn'] = True
        plain_stem = re.sub(r'[\u2192\u2190_\s\W]+', ' ', txt(q2['q'])).strip()
        if len(plain_stem.split()) < 2:
            dropped.append((lid, q2['i'], 'نص السؤال فاضي بعد التنضيف'))
            continue
        ks = [nkey(o) for o in q2['o']]
        if len(set(ks)) < len(ks):
            dropped.append((lid, q2['i'], 'خيارين بنفس النص'))
            continue
        if len(q2['o']) < 3:
            dropped.append((lid, q2['i'], 'خيارات أقل من ٣'))
            continue
        kept.append(q2)
    return kept

def paper(pool, n, seed):
    r = mulberry32(seed)
    p = pool[:]
    for i in range(len(p) - 1, 0, -1):
        j = int(r() * (i + 1)); p[i], p[j] = p[j], p[i]
    out = []
    for q in p[:n]:
        o = q['o'][:]; idx = list(range(len(o)))
        for i in range(len(idx) - 1, 0, -1):
            j = int(r() * (i + 1)); idx[i], idx[j] = idx[j], idx[i]
        out.append({'q': q['q'], 'img': q['img'], 'o': [o[k] for k in idx],
                    'a': idx.index(q['a']), 'x': q['x'], 'l': q['l'], 'i': q['i']})
    return out

def selftest(papers, final):
    """لكل سؤال: النص الصح موجود، الخيارات مختلفة، والصحيح بيتحسب صح والباقي غلط."""
    rows, ok_all, bad_all = [], 0, 0
    for k in list(papers) + ['final']:
        P = final if k == 'final' else papers[k]
        ok = bad = 0
        for n, q in enumerate(P, 1):
            ts = [txt(o) for o in q['o']]
            errs = []
            if not ts[q['a']]: errs.append('نص الصح فاضي')
            if len(set(ts)) < len(ts): errs.append('خيارات مكررة')
            if not (0 <= q['a'] < len(ts)): errs.append('مفتاح برّه المدى')
            if ts[q['a']] and ts[q['a']].lower() in txt(q['q']).lower():
                errs.append('الإجابة ظاهرة في نص السؤال')
            norm = [nkey(t) for t in ts]
            if len(set(norm)) < len(norm): errs.append('خيارين بنفس النص (بعد التطبيع)')
            if any(slash_option(t) for t in ts): errs.append('خيار مشطور بـ«/»')
            stem_t = txt(q['q'])
            has_subj = bool(re.match(r"^(I|You|He|She|It|We|They|This|That|These|Those|There|[A-Z][\w'’-]+)\b", stem_t))
            if any(needs_subject(t) for t in ts) and not has_subj:
                errs.append('خيار بفعل مساعد ناقص')
            marked = [i == q['a'] for i in range(len(ts))]
            if sum(1 for m in marked if m) != 1: errs.append('أكثر من إجابة صح')
            if errs: bad += 1; rows.append((k, n, '؛ '.join(errs)))
            else: ok += 1
        ok_all += ok; bad_all += bad
        rows.append((k, '-', 'عدّى %d / فشل %d' % (ok, bad)))
    return rows, ok_all, bad_all

def main():
    L = load_all()
    data, dropped, allq = {'papers': {}}, [], []
    for lid in sorted(L):
        pool = candidates(lid, L[lid], dropped)
        allq += pool
        data['papers'][lid] = paper(pool, min(10, len(pool)), seed=int(lid.split('-')[1]) * 7919 + 13)
    data['final'] = paper(allq, 30, seed=20260808)
    open('assets/dk-exams.js', 'w', encoding='utf-8').write(
        'window.DK_EXAMS=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')
    rows, ok, bad = selftest(data['papers'], data['final'])
    lines = ['سيلف-تست أوراق الامتحانات', '']
    lines += ['%-7s %-3s %s' % r for r in rows]
    from collections import Counter
    cnt = Counter(d[2] for d in dropped)
    lines += ['', 'إجمالي: عدّى %d — فشل %d' % (ok, bad), '',
              'أسئلة اتشالت أثناء البناء: %d' % len(dropped)]
    lines += ['  %-38s %d' % (k, v) for k, v in cnt.most_common()]
    lines += ['', 'تفصيل كل سؤال اتشال:']
    lines += ['  %s|%s  %s' % d for d in dropped]
    rep = '\n'.join(lines)
    open('/downloads/exam-selftest.txt', 'w', encoding='utf-8').write(rep + '\n')
    print('papers', len(data['papers']), 'questions', sum(len(v) for v in data['papers'].values()),
          'final', len(data['final']), '| self-test ok', ok, 'bad', bad, '| dropped', len(dropped))
    if bad: print('\n'.join(l for l in lines if 'فشل' in l or '؛' in l))

if __name__ == '__main__':
    main()
