import re
p = 'build-exams.py'
s = open(p, encoding='utf-8').read()

# 1) دالة مفتاح مطبَّع للمقارنة
anchor = "def ar(n):"
nk = '''def nkey(v):
    """مفتاح مقارنة: حروف صغيرة، من غير مسافات ولا نقط ولا رموز."""
    t = txt(v).lower()
    t = t.replace('\\u2019', "'").replace('\\u2018', "'")
    return re.sub(r"[^a-z0-9']", '', t)


'''
assert anchor in s, 'anchor nkey'
s = s.replace(anchor, nk + anchor, 1)

# 2) شيل رقم التمرين من أول نص السؤال
anchor2 = "    pool = []\n    for q2 in out:"
numfix = '''    NUMRE = re.compile(r'^(<div class="ex-qt"[^>]*>)((?:\\s*<[^>]+>\\s*)*)\\s*(?:\\d{1,2}\\s*[).:\\-]|[A-Za-z]\\s*[).])\\s*')
    for q2 in out:
        m3 = NUMRE.match(q2['q'])
        if m3:
            q2['q'] = m3.group(1) + m3.group(2) + q2['q'][m3.end():]
            q2['numfix'] = True
    pool = []
    for q2 in out:'''
assert anchor2 in s, 'anchor numfix'
s = s.replace(anchor2, numfix, 1)

# 3) الخيار الثالث: مجموعة نحوية أولاً ثم بنك الدرس، مع منع أي تكرار مطبَّع
old3 = """        cand = None
        for t in pool:
            tl = t.lower()
            if tl in have or tl == ans.lower() or tl in stem: continue
            if wordish(ans) != wordish(t): continue
            if re.search(r'[\\u0600-\\u06FF]', t): continue
            cand = t; break
        if cand:
            q2['o'] = list(q2['o']) + ['<span class="bi-oe" dir="ltr"><span dir="ltr" style="unicode-bidi:isolate">' + cand + '</span></span>']
            q2['syn'] = True
            kept.append(q2)
        else:
            dropped.append((lid, q2['i'], 'خيارات أقل من ٣'))
    return kept"""
new3 = """        keys = set(nkey(o) for o in q2['o'])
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
                if re.search(r'[\\u0600-\\u06FF]', t): continue
                cand = t; break
        if cand:
            q2['o'] = list(q2['o']) + ['<span class="bi-oe" dir="ltr"><span dir="ltr" style="unicode-bidi:isolate">' + cand + '</span></span>']
            q2['syn'] = True
        ks = [nkey(o) for o in q2['o']]
        if len(set(ks)) < len(ks):
            dropped.append((lid, q2['i'], 'خيارين بنفس النص'))
            continue
        if len(q2['o']) < 3:
            dropped.append((lid, q2['i'], 'خيارات أقل من ٣'))
            continue
        kept.append(q2)
    return kept"""
assert old3 in s, 'anchor third option'
s = s.replace(old3, new3, 1)

# 4) الفحص: تكرار بعد التطبيع الكامل
old4 = """            norm = [t.lower().strip() for t in ts]
            if len(set(norm)) < len(norm): errs.append('خيارات مكررة (بعد التطبيع)')"""
new4 = """            norm = [nkey(t) for t in ts]
            if len(set(norm)) < len(norm): errs.append('خيارين بنفس النص (بعد التطبيع)')"""
assert old4 in s, 'anchor selftest'
s = s.replace(old4, new4, 1)

open(p, 'w', encoding='utf-8').write(s)
print('build-exams patched')

# 5) شيب «قريب» على الامتحانات يتشال، الملحقات تفضل
u = 'assets/dk-ui.js'
t = open(u, encoding='utf-8').read()
o5 = "if((h==='exams.html'||h==='appendix.html')&&!a.querySelector('.soon')){"
n5 = "if(h==='appendix.html'&&!a.querySelector('.soon')){"
assert o5 in t, 'anchor soon chip'
t = t.replace(o5, n5, 1)
open(u, 'w', encoding='utf-8').write(t)
print('dk-ui patched')

# 6) صندوق الصورة: أبعاد ثابتة عشان مايبقاش فاضي
e = 'exam.html'
x = open(e, encoding='utf-8').read()
o6 = ".ex-imgwrap{background:#fff;border:1px solid #e0ebf4;border-radius:14px;padding:8px;margin:0 0 12px;text-align:center}"
n6 = ".ex-imgwrap{background:#fff;border:1px solid #e0ebf4;border-radius:14px;padding:8px;margin:0 0 12px;text-align:center;min-height:212px;display:flex;align-items:center;justify-content:center}"
assert o6 in x, 'anchor imgwrap'
x = x.replace(o6, n6, 1)
open(e, 'w', encoding='utf-8').write(x)
print('exam.html patched')
