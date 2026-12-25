import re
p = 'build-exams.py'
s = open(p, encoding='utf-8').read()

# 1) «Example:» مش سبب لرمي السؤال — الكارت أصلاً فيه opts/ans
old1 = """        if re.match(r'^\\s*(Example|مثال)\\b', txt(q), re.I):
            dropped.append((lid, i, 'مثال محلول مش سؤال')); continue"""
new1 = """        # كارت «Example:» معاه opts/ans = سؤال حقيقي، بنشيل كلمة Example بس
        if re.match(r'^\\s*(Example|مثال)\\b', txt(q), re.I):
            o_ok = isinstance(c.get('opts'), list) and len(c.get('opts')) >= 2
            a_ok = isinstance(c.get('ans'), int) and 0 <= c['ans'] < len(c.get('opts') or [])
            if not (o_ok and a_ok):
                dropped.append((lid, i, 'مثال محلول مش سؤال')); continue
            q = re.sub(r'^(<div[^>]*>)((?:\\s*<[^>]+>\\s*)*)\\s*(?:Example|مثال)\\s*[:：]?\\s*', r'\\1\\2', q, count=1, flags=re.I)
            # «are / is» جوه نص السؤال → فراغ، لو الاتنين هما نفس الخيارات
            plain = txt(q)
            slashes = re.findall(r'([^\\s/]+)\\s*/\\s*([^\\s/]+)', plain)
            if len(slashes) > 1:
                dropped.append((lid, i, 'تمرين ترتيب كلمات')); continue
            if len(slashes) == 1:
                x, y = slashes[0]
                optset = set(t.lower().strip('.,') for t in ts2)
                if {x.lower().strip('.,'), y.lower().strip('.,')} <= optset:
                    q = re.sub(re.escape(x) + r'\\s*/\\s*' + re.escape(y), '___', q, count=1)
                    q = re.sub(re.escape(y) + r'\\s*/\\s*' + re.escape(x), '___', q, count=1)
                else:
                    dropped.append((lid, i, 'خيار مشطور في نص السؤال')); continue"""
assert old1 in s, 'anchor1'
s = s.replace(old1, new1, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched')
