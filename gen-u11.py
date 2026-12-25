# -*- coding: utf-8 -*-
import re, json, os
def add_audio(unit):
    d='audio/u%d'%unit; ent={}
    for f in sorted(os.listdir(d)):
        m=re.match(r'b1_c_%d_(.+)_(usuk|uk|us)\.mp3$'%unit,f)
        if not m: print('skip',f); continue
        ent['u%d-%s-%s'%(unit,m.group(1).replace('_','-'),m.group(2))]='u%d/%s'%(unit,f)
    p='assets/dk-audio.js'; s=open(p).read(); i=s.find('{audio:{')+len('{audio:{')
    s=s[:i]+','.join('"%s": "%s"'%(k,v) for k,v in ent.items())+', '+s[i:]
    open(p,'w').write(s); return ent
def bdi(h):
    if '<' in h: return h
    return re.sub(r"[A-Za-z][A-Za-z0-9'\.\-]*(?: [A-Za-z0-9'\.\-]+)*", lambda m:'<bdi>%s</bdi>'%m.group(0).strip(), h)
def sec(h,sub): return {"t":"section","h":h,"sub":sub}
def learn(h,a): return {"t":"learn","h":h,"a":a}
def rule(h): return {"t":"rule","h":h}
def mc(q_ar,q_en,opts,ans,hint,au=None):
    d={"t":"mc",
       "q":'<div class="bi-qe" dir="ltr">%s</div> <div class="bi-qa">%s</div>'%(q_en,q_ar) if q_ar.strip()!=q_en.strip() else '<div class="bi-qe" dir="ltr">%s</div>'%q_en,
       "opts":['<span class="bi-oe" dir="ltr">%s</span>'%x for x in opts],"ans":ans,"hint":bdi(hint),
       "ex":["صح: <b>%s</b>."%opts[ans],"غلط: الصح <b>%s</b>."%opts[ans],"غلط: الصح <b>%s</b>."%opts[ans]]}
    if au: d["au"]=au
    return d
S=[
 sec("الوحدة ١١<br><span dir='ltr' style='display:inline-block'>Telling the time</span><br><span style='font-size:16px;font-weight:600'>قول الساعة</span>",
     "الإنجليزي بيقول الساعة بطريقتين: بالأرقام، أو بالكلمات (ربع / ونص / إلا ربع). الوحدة دي بتعلمك الاتنين."),
 sec("11.1 — الساعة بطريقتين<br><span style='font-size:16px;font-weight:600'>Key language: telling the time</span>",
     "نسأل: What time is it? ونجاوب: It's …"),
 rule("<div><b>الطريقة الأولى: أرقام</b></div><div>It's five. · It's five fifteen. · It's five thirty. · It's five forty-five. · It's six twenty-three.</div><div style='margin-top:8px'><b>الطريقة التانية: كلمات</b></div><div>It's five o'clock. · It's a quarter past five. · It's half past five. · It's a quarter to six.</div><div style='margin-top:8px'>quarter = ربع (١٥ دقيقة) · half past = ونص · to = إلا</div>"),
 learn('<div dir="ltr"><b>What time is it?</b><br><b>It’s five o’clock.</b><br><b>It’s a quarter past five.</b><br><b>It’s half past five.</b><br><b>It’s a quarter to six.</b></div>', 'u11-1-uk'),
 mc("الساعة ٥:١٥ بالكلمات؟", "5:15 in words?", ["It's a quarter past five.", "It's half past five.", "It's a quarter to five."], 0, "١٥ دقيقة بعد الخمسة = quarter past five."),
 mc("الساعة ٥:٣٠ بالكلمات؟", "5:30 in words?", ["It's half past five.", "It's a quarter past five.", "It's half to six."], 0, "نص = half past."),
 mc("الساعة ٥:٤٥ بالكلمات؟", "5:45 in words?", ["It's a quarter to six.", "It's a quarter past six.", "It's half past five."], 0, "١٥ دقيقة قبل الستة = quarter to six."),
 mc("الساعة ٦:٢٣ بالأرقام؟", "6:23 in figures?", ["six twenty-three", "six and twenty-three", "twenty-three six"], 0, "الساعة الأول، وبعدها الدقايق."),
 sec("11.2 — أوقات اليوم<br><span style='font-size:16px;font-weight:600'>Vocabulary: times of day</span>",
     "٤ كلمات بس، والصوت من الكتاب."),
 learn('<div dir="ltr" style="font-size:22px"><b>midnight</b></div><div style="font-size:17px;margin-top:6px">١٢ بالليل (منتصف الليل)</div>', 'u11-2-midnight-us'),
 learn('<div dir="ltr" style="font-size:22px"><b>noon</b></div><div style="font-size:17px;margin-top:6px">١٢ الضهر</div>', 'u11-2-noon-us'),
 learn('<div dir="ltr" style="font-size:22px"><b>3 am</b></div><div style="font-size:17px;margin-top:6px">٣ الفجر</div>', 'u11-2-3am-us'),
 learn('<div dir="ltr" style="font-size:22px"><b>3 pm</b></div><div style="font-size:17px;margin-top:6px">٣ العصر</div>', 'u11-2-3pm-us'),
 mc("am معناها؟", "What does “am” mean?", ["من ١٢ بالليل لـ ١٢ الضهر", "من ١٢ الضهر لـ ١٢ بالليل", "أي وقت في اليوم"], 0, "am = قبل الضهر، pm = بعد الضهر."),
 sec("11.3 — وصّل الساعة بالجملة<br><span style='font-size:16px;font-weight:600'>Match the clocks to the time phrases</span>",
     "من مفتاح الكتاب ص١٧٣. المثال: ساعة ٧ → It's seven o'clock."),
 mc("الساعة ١٢:٠٠؟", "12:00?", ["It's midnight.", "It's noon.", "It's ten thirty."], 0, "١٢ بالليل = midnight.", au="u11-3-1-uk"),
 mc("الساعة ٣:٣٠؟", "3:30?", ["It's half past three.", "It's two thirty.", "It's a quarter past three."], 0, "نص = half past three.", au="u11-3-2-uk"),
 mc("الساعة ١١:٤٥؟", "11:45?", ["It's quarter to twelve.", "It's a quarter past eleven.", "It's ten thirty."], 0, "إلا ربع من الاتناشر.", au="u11-3-3-uk"),
 mc("الساعة ٢:٣٠؟", "2:30?", ["It's two thirty.", "It's half past three.", "It's a quarter to two."], 0, "مفتاح الكتاب: two thirty.", au="u11-3-4-uk"),
 mc("الساعة ٩:١٥؟", "9:15?", ["It's a quarter past nine.", "It's a quarter to nine.", "It's nine thirty."], 0, "ربع بعد التسعة.", au="u11-3-5-uk"),
 mc("الساعة ١٠:٣٠؟", "10:30?", ["It's ten thirty.", "It's half past nine.", "It's a quarter to ten."], 0, "مفتاح الكتاب: ten thirty.", au="u11-3-6-uk"),
 sec("11.4 — اسمع وعلّم على الوقت<br><span style='font-size:16px;font-weight:600'>Listen and mark the times you hear</span>",
     "من مفتاح الكتاب ص١٧٣: ١ 11:30 · ٢ 7:00 · ٣ 4:15 · ٤ 9:30 · ٥ 2:15"),
 mc("رقم ١: الوقت اللي سمعته؟", "Number 1: which time did you hear?", ["11:30", "10:30"], 0, "مفتاح الكتاب: 11:30.", au="u11-4-1-us"),
 mc("رقم ٢: الوقت اللي سمعته؟", "Number 2: which time did you hear?", ["07:00", "07:15"], 0, "مفتاح الكتاب: 7:00.", au="u11-4-2-uk"),
 mc("رقم ٣: الوقت اللي سمعته؟", "Number 3: which time did you hear?", ["04:15", "03:45"], 0, "مفتاح الكتاب: 4:15.", au="u11-4-3-usuk"),
 mc("رقم ٤: الوقت اللي سمعته؟", "Number 4: which time did you hear?", ["09:30", "09:45"], 0, "مفتاح الكتاب: 9:30.", au="u11-4-4-us"),
 mc("رقم ٥: الوقت اللي سمعته؟", "Number 5: which time did you hear?", ["02:15", "01:45"], 0, "مفتاح الكتاب: 2:15.", au="u11-4-5-uk"),
 sec("11.5 — اكتب الوقت بالأرقام<br><span style='font-size:16px;font-weight:600'>Write the times in figures</span>",
     "المثال: It's a quarter to five = 4:45. (التمرين ده مش في مفتاح الكتاب، والإجابات على نفس قاعدة الدرس.)"),
 mc("<b>It's nine o'clock.</b>", "It's nine o'clock.", ["9:00", "10:00", "9:15"], 0, "o'clock = الساعة بالظبط."),
 mc("<b>It's one fifteen.</b>", "It's one fifteen.", ["1:15", "1:50", "12:15"], 0, "أرقام مباشرة: ١:١٥."),
 mc("<b>It's three twenty-five.</b>", "It's three twenty-five.", ["3:25", "3:05", "3:45"], 0, "٣ و٢٥ دقيقة."),
 mc("<b>It's half past two.</b>", "It's half past two.", ["2:30", "2:00", "3:30"], 0, "half past = ونص."),
 mc("<b>It's a quarter past twelve.</b>", "It's a quarter past twelve.", ["12:15", "11:45", "12:45"], 0, "quarter past = وربع."),
 sec("11.6 — اكتب الوقت وقوله بصوت عالي<br><span style='font-size:16px;font-weight:600'>Write down the times, then say them out loud</span>",
     "المثال: 09:15 → It's quarter past nine. (مش في مفتاح الكتاب، على قاعدة الدرس.)"),
 mc("<b>05:30</b>", "05:30", ["It's half past five.", "It's a quarter past five.", "It's five thirty-three."], 0, "half past five أو five thirty.", au="u11-6-1-us"),
 mc("<b>06:45</b>", "06:45", ["It's a quarter to seven.", "It's a quarter past six.", "It's six fifteen."], 0, "quarter to seven.", au="u11-6-2-us"),
 mc("<b>11:35</b>", "11:35", ["It's eleven thirty-five.", "It's eleven forty-five.", "It's half past eleven."], 0, "أرقام: eleven thirty-five.", au="u11-6-3-us"),
 mc("<b>08:15</b>", "08:15", ["It's a quarter past eight.", "It's a quarter to eight.", "It's eight fifty."], 0, "quarter past eight.", au="u11-6-4-us"),
 mc("<b>10:22</b>", "10:22", ["It's ten twenty-two.", "It's ten thirty-two.", "It's twenty-two past ten."], 0, "أرقام: ten twenty-two.", au="u11-6-5-us"),
 sec("Checklist — الوحدة ١١<br><span style='font-size:16px;font-weight:600'>Telling the time</span>",
     "اتأكد إنك عرفت: طريقتين للساعة، أوقات اليوم، والفرق بين past و to."),
 {"t":"end","teaser":"<div>خلصت الوحدة ١١: تقول الساعة بأرقام وبكلمات، وتعرف am وpm.</div>"},
]
open('assets/dk-lessons-u11.js','w').write("window.DK_LESSONS=window.DK_LESSONS||{};\nwindow.DK_LESSONS['dk-11']="+json.dumps(S,ensure_ascii=False)+";\n")
print('steps',len(S),'audio',len(add_audio(11)))
