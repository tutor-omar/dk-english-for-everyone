import re
p = 'build-exams.py'
s = open(p, encoding='utf-8').read()

EXTRA = '''
# أسئلة مكتوبة بإيد من محتوى الوحدة نفسها (مش من تمرين موجود)
def _oe(x):
    return '<span class="bi-oe" dir="ltr"><span dir="ltr" style="unicode-bidi:isolate">' + x + '</span></span>'

EXTRA_QS = {
    'dk-07': [
        {'i': 900, 'a': 0,
         'q': '<div class="ex-qt">You use it to call someone. It is a \\u2026 <span dir="rtl">إيه اللي بتستخدمه عشان تكلم حد؟</span></div>',
         'o': ['phone', 'mirror', 'keys']},
    ],
    'dk-12': [
        {'i': 900, 'a': 0,
         'q': '<div class="ex-qt">12 pm, in the middle of the day, is called \\u2026 <span dir="rtl">١٢ الضهر في نص اليوم اسمه إيه؟</span></div>',
         'o': ['noon', 'dusk', 'dawn']},
        {'i': 901, 'a': 0,
         'q': '<div class="ex-qt">It is dark and you are in bed. It is \\u2026 <span dir="rtl">وقت الليل وإنت نايم، الوقت ده اسمه؟</span></div>',
         'o': ['night', 'morning', 'afternoon']},
    ],
}

'''
anchor = "def pic_frame(qtext):"
assert anchor in s, 'anchor extra'
s = s.replace(anchor, EXTRA.strip('\n') + "\n\n" + anchor, 1)

anchor2 = "    _nf = 0\n"
new2 = """    for qq in EXTRA_QS.get(lid, []):
        out.append({'l': lid, 'i': qq['i'], 'q': qq['q'], 'img': None,
                    'o': [_oe(x) for x in qq['o']], 'a': qq['a'], 'x': None})
    _nf = 0
"""
assert anchor2 in s, 'anchor extra merge'
s = s.replace(anchor2, new2, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched')
