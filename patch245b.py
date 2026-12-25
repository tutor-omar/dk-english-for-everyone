import re
p = 'build-exams.py'
s = open(p, encoding='utf-8').read()

# 1) شيل «Example:» حتى لو قبلها صورة
old1 = """            q = re.sub(r'^(<div[^>]*>)((?:\\s*<[^>]+>\\s*)*)\\s*(?:Example|مثال)\\s*[:：]?\\s*', r'\\1\\2', q, count=1, flags=re.I)"""
new1 = """            mEX = re.search(r'(<div[^>]*>)((?:\\s*<[^>]+>\\s*)*)\\s*(?:Example|مثال)\\s*[:：]?\\s*', q)
            if mEX and q.find('<div') == mEX.start():
                q = q[:mEX.start()] + mEX.group(1) + mEX.group(2) + q[mEX.end():]"""
assert old1 in s, 'anchor1'
s = s.replace(old1, new1, 1)

# 2) متضيفش فاعل لو نص السؤال أصلاً بيبدأ بنفس الفاعل
old2 = """                fixed.append('<span dir="ltr" style="unicode-bidi:isolate">' + subj + ' ' + txt(o) + '</span>')"""
new2 = """                stem_first = (txt(q).split() or [''])[0].strip('.,:;')
                if stem_first.lower() == subj.lower():
                    fixed.append(o)
                else:
                    fixed.append('<span dir="ltr" style="unicode-bidi:isolate">' + subj + ' ' + txt(o) + '</span>')"""
assert old2 in s, 'anchor2'
s = s.replace(old2, new2, 1)

# 3) أسئلة صح/غلط: مينفعش نضيف خيار تالت — تتشال
old3 = """        keys = set(nkey(o) for o in q2['o'])
        cand = None"""
new3 = """        keys = set(nkey(o) for o in q2['o'])
        low0 = set(txt(o).lower().strip('.').strip() for o in q2['o'])
        if low0 <= {'true', 'false', 'صح', 'غلط', 'yes', 'no', 'نعم', 'لا'}:
            dropped.append((lid, q2['i'], 'سؤال صح/غلط بخيارين'))
            continue
        cand = None"""
assert old3 in s, 'anchor3'
s = s.replace(old3, new3, 1)

open(p, 'w', encoding='utf-8').write(s)
print('patched')
