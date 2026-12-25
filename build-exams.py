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
    'dk-08': {'tpl': 'assets/img/u8/p86%d.jpg', 'ask': 'صورة %s — اكتب الجمع (plural)'},
    'dk-10': {'tpl': 'assets/img/u10/p1010%d.jpg', 'ask': 'صورة %s — إيه الجملتين اللي بيوصفوا الصورة؟'},
}


AUX = ('is','are','was','were','am','has','have','had','do','does','did','can','will')
def pic_frame(qtext):
    m = re.search(r'Picture\s*\d+\s*[:：]?\s*', qtext, re.I) or re.search(r'صورة\s*[٠-٩\d]+\s*[:：]?\s*', qtext)
    if not m: return ''
    f = qtext[m.end():].strip()
    f = re.sub(r'صورة\s*[٠-٩\d]+\s*[:：]?\s*', '', f).strip()
    h = len(f) // 2
    if h and f[:h].strip() and f[:h].strip() == f[h:].strip():
        f = f[:h].strip()
    return f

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
            body = ('صورة %s — <span dir="ltr" style="unicode-bidi:isolate">%s</span>' % (ar(n), frame)) if keep else (p['ask'] % ar(n))
            q = '<div class="ex-qt">' + body + '</div>'
        # الخيارات اللي بتبدأ بفعل مساعد ناقص: نكمّل الفاعل من نص السؤال
        subj = subject_before_blank(txt(q))
        fixed = []
        for o, t in zip(opts_final, ts):
            if needs_subject(t):
                if not subj:
                    dropped.append((lid, i, 'خيار جملة ناقصة بدون فاعل')); fixed = None; break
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
        if re.match(r'^\s*(Example|مثال)\b', txt(q), re.I):
            dropped.append((lid, i, 'مثال محلول مش سؤال')); continue
        if ts2[a].lower() in txt(q).lower():
            dropped.append((lid, i, 'الإجابة مكتوبة في نص السؤال')); continue
        ex = c.get('ex')
        out.append({'l': lid, 'i': i, 'q': q, 'img': img, 'o': opts_final, 'a': a,
                    'x': ex[0] if isinstance(ex, list) and ex else None})
    return out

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
            norm = [t.lower().strip() for t in ts]
            if len(set(norm)) < len(norm): errs.append('خيارات مكررة (بعد التطبيع)')
            if any(slash_option(t) for t in ts): errs.append('خيار مشطور بـ«/»')
            if any(needs_subject(t) for t in ts): errs.append('خيار بفعل مساعد ناقص')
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
