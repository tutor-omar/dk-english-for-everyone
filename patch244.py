import re
p = 'build-exams.py'
s = open(p, encoding='utf-8').read()

old = "    # سؤال بخيارين = تخمين ٥٠٪. نضيف خيار تالت من نفس الدرس بنفس نوع الإجابة."
new = """    NUMRE = re.compile(r'^(<div class="ex-qt"[^>]*>)((?:\\s*<[^>]+>\\s*)*)\\s*(?:\\d{1,2}\\s*[).:\\-]|[A-Za-z]\\s*[).])\\s*')
    for q2 in out:
        m3 = NUMRE.match(q2['q'])
        if m3:
            q2['q'] = m3.group(1) + m3.group(2) + q2['q'][m3.end():]
            q2['numfix'] = True
    # سؤال بخيارين = تخمين ٥٠٪. نضيف خيار تالت من نفس الدرس بنفس نوع الإجابة."""
assert old in s, 'anchor1'
s = s.replace(old, new, 1)

old2 = """        cand = None
        for t in pool:"""
new2 = """        cand = None
        low = set(o.lower().rstrip('.') for o in have)
        for gset in (['is', 'are', 'am', 'was', 'were'],
                     ['a', 'an', 'some', 'any', 'the'],
                     ['There is', 'There are', "There isn't", "There aren't"]):
            gs = set(x.lower() for x in gset)
            if low <= gs:
                for x in gset:
                    if x.lower() not in low:
                        cand = x
                        break
                break
        for t in ([] if cand else pool):"""
assert old2 in s, 'anchor2'
s = s.replace(old2, new2, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched')
