# -*- coding: utf-8 -*-
import re, json, os
LAT=r"[A-Za-z][A-Za-z0-9'’\.\-]*"
def wrap(s):
    s=s.replace('<bdi>','').replace('</bdi>','')
    out=[]
    for p in re.split(r'(<[^>]+>)',s):
        if p.startswith('<'): out.append(p); continue
        out.append(re.sub(r"[A-Za-z][A-Za-z0-9'\u2019\.\-]*(?:[\s,\.;:!?/]+[A-Za-z][A-Za-z0-9'\u2019\.\-]*)*", lambda m:'<span dir="ltr" style="unicode-bidi:isolate">'+m.group(0)+'</span>', p))
    return ''.join(out)
def add_audio(unit):
    d='audio/u%d'%unit; ent={}
    for f in sorted(os.listdir(d)):
        m=re.match(r'b1_c_%d_(.+)_(usuk|uk|us)\.mp3$'%unit,f)
        if not m: print('skip',f); continue
        ent['u%d-%s-%s'%(unit,m.group(1).replace('_','-'),m.group(2))]='u%d/%s'%(unit,f)
    p='assets/dk-audio.js'; s=open(p).read(); i=s.find('{audio:{')+len('{audio:{')
    s=s[:i]+','.join('"%s": "%s"'%(k,v) for k,v in ent.items())+', '+s[i:]
    open(p,'w').write(s); return ent
def sec(h,sub): return {"t":"section","h":h,"sub":wrap(sub)}
def learn(h,a): return {"t":"learn","h":h,"a":wrap(a)}
def rule(h): return {"t":"rule","h":h}
def mc(q_ar,q_en,opts,ans,hint,au=None):
    d={"t":"mc",
       "q":'<div class="bi-qe" dir="ltr">%s</div> <div class="bi-qa">%s</div>'%(q_en,q_ar) if q_ar.strip()!=q_en.strip() else '<div class="bi-qe" dir="ltr">%s</div>'%q_en,
       "opts":['<span class="bi-oe" dir="ltr">%s</span>'%x for x in opts],"ans":ans,"hint":wrap(hint),
       "ex":["صح: <b>%s</b>."%opts[ans],"غلط: الصح <b>%s</b>."%opts[ans],"غلط: الصح <b>%s</b>."%opts[ans]]}
    if au: d["au"]=au
    return d
S=[sec("الوحدة ١٥<br><span dir='ltr' style='display:inline-block'>Negatives with “to be”</span><br><span style='font-size:16px;font-weight:600'>النفي بفعل الكينونة</span>",
       "إزاي تقول «أنا مش…» و«هو مش…»: not بعد am / is / are."),
   sec("15.1 — not بعد to be<br><span style='font-size:16px;font-weight:600'>Key language: negatives with “to be”</span>","بتحط not بعد am / is / are."),
   rule("<div><b>I am a farmer. I am not a doctor.</b></div><div>الـ not بتيجي بعد to be على طول.</div>"),
   learn('<div dir="ltr" style="font-size:21px"><b>I am a farmer. I am not a doctor.</b></div>','u15-1-us'),
   mc("I ___ a doctor.", "I ___ a doctor.", ["am not", "not am", "am no"], 0, "not بعد am."),
   sec("15.2 — أمثلة<br><span style='font-size:16px;font-weight:600'>Further examples</span>","نفس القاعدة مع is / are."),
   learn('<div dir="ltr"><b>He is not an adult.</b><br><b>They are not engineers.</b><br><b>We are not actors.</b><br><b>It is not 5 o’clock.</b><br><b>This is not a pig.</b><br><b>That is not my bag.</b></div>','u15-2-uk'),
   mc("They ___ engineers.", "They ___ engineers.", ["are not", "is not", "not are"], 0, "they → are not."),
   mc("It ___ 5 o’clock.", "It ___ 5 o’clock.", ["is not", "are not", "not is"], 0, "it → is not."),
   mc("This ___ a pig.", "This ___ a pig.", ["is not", "are not", "am not"], 0, "this → is not."),
   sec("15.3 — التكوين<br><span style='font-size:16px;font-weight:600'>How to form</span>","نفس الجملة، وبس بنحط not."),
   rule("<div>I <b>am</b> a doctor → I am <b>not</b> a doctor.</div><div>She <b>is</b> a doctor → She is <b>not</b> a doctor.</div><div>We <b>are</b> doctors → We are <b>not</b> doctors.</div><div style='margin-top:6px'>to be زي ما هي، وبنحط not بعدها.</div>"),
   sec("15.4 — رتّب الجملة<br><span style='font-size:16px;font-weight:600'>Rewrite the sentences, putting the words in the correct order</span>","المثال: gardener / Jack / not / is / a → Jack is not a gardener."),
   mc("sister · my · She · not · is", "Put in order: sister / my / She / not / is", ["She is not my sister.", "She not is my sister.", "She is my not sister."], 0, "She + is + not + my sister.", au="u15-4-1-uk"),
   mc("her · not · car · is · That", "Put in order: her / not / car / is / That", ["That is not her car.", "That not is her car.", "That is her not car."], 0, "That + is + not + her car.", au="u15-4-2-uk"),
   mc("years · I · old · not · am · 35", "Put in order: years / I / old / not / am / 35", ["I am not 35 years old.", "I not am 35 years old.", "I am 35 not years old."], 0, "I + am + not + 35 years old.", au="u15-4-3-uk"),
   mc("are · not · Spanish · We", "Put in order: are / not / Spanish / We", ["We are not Spanish.", "We not are Spanish.", "We are Spanish not."], 0, "We + are + not + Spanish.", au="u15-4-4-uk"),
   mc("vet · Chad · a · not · is", "Put in order: vet / Chad / a / not / is", ["Chad is not a vet.", "Chad not is a vet.", "Chad is a not vet."], 0, "Chad + is + not + a vet.", au="u15-4-5-uk"),
   sec("15.5 — كمّل بالنفي<br><span style='font-size:16px;font-weight:600'>Fill in the gaps to make negative sentences</span>","المثال: It is not 11 o’clock."),
   mc("He ___ in the office.", "He ___ in the office.", ["is not", "are not", "am not"], 0, "he → is not.", au="u15-5-1-us"),
   mc("She ___ a businesswoman.", "She ___ a businesswoman.", ["is not", "are not", "am not"], 0, "she → is not.", au="u15-5-2-us"),
   mc("I ___ 18 years old.", "I ___ 18 years old.", ["am not", "is not", "are not"], 0, "I → am not.", au="u15-5-3-us"),
   mc("This ___ a snake.", "This ___ a snake.", ["is not", "are not", "am not"], 0, "this → is not.", au="u15-5-4-us"),
   mc("We ___ artists.", "We ___ artists.", ["are not", "is not", "am not"], 0, "we → are not.", au="u15-5-5-us"),
   mc("You ___ at work.", "You ___ at work.", ["are not", "is not", "am not"], 0, "you → are not.", au="u15-5-6-us"),
   mc("Dexter ___ a cat.", "Dexter ___ a cat.", ["is not", "are not", "am not"], 0, "Dexter = he → is not.", au="u15-5-7-us"),
   sec("15.6 — اسمع ورقّم الصور<br><span style='font-size:16px;font-weight:600'>Listen to the audio, then number the images</span>","من مفتاح الكتاب: A = ٣ · B = ١ · C = ٥ · D = ٢ · E = ٤"),
   mc("A — police officer by a car with a Canadian flag", "A: police officer / car / Canadian flag — which number?", ["3", "1", "2"], 0, "مفتاح الكتاب: A = 3.", au="u15-6-1-uk"),
   mc("B — vet with a cat", "B: vet with a cat — which number?", ["1", "2", "5"], 0, "مفتاح الكتاب: B = 1.", au="u15-6-2-us"),
   mc("C — waitress at a table", "C: waitress at a table — which number?", ["5", "3", "4"], 0, "مفتاح الكتاب: C = 5.", au="u15-6-3-us"),
   mc("D — teacher with students", "D: teacher with students — which number?", ["2", "4", "1"], 0, "مفتاح الكتاب: D = 2.", au="u15-6-4-uk"),
   mc("E — farmer with a tractor", "E: farmer with a tractor — which number?", ["4", "5", "3"], 0, "مفتاح الكتاب: E = 4.", au="u15-6-5-us"),
   sec("15.7 — الاختصار<br><span style='font-size:16px;font-weight:600'>Key language: negative short forms</span>","You’re not = You aren’t."),
   rule("<div><b>You are not a doctor.</b></div><div><b>You’re not a doctor.</b> = <b>You aren’t a doctor.</b></div><div style='margin-top:6px'>اختصارين، والمعنى واحد.</div>"),
   learn('<div dir="ltr"><b>You’re not a doctor.</b><br><b>You aren’t a doctor.</b></div>','u15-7-us'),
   sec("15.8 — أمثلة على الاختصار<br><span style='font-size:16px;font-weight:600'>Further examples</span>","I’m not · he isn’t · she isn’t · it isn’t · we aren’t · they aren’t."),
   learn('<div dir="ltr"><b>I am not a teacher.</b> → <b>I’m not a teacher.</b><br><b>He is not a farmer.</b> → <b>He isn’t a farmer.</b><br><b>She is not American.</b> → <b>She isn’t American.</b><br><b>It is not a pencil.</b> → <b>It isn’t a pencil.</b><br><b>We are not waiters.</b> → <b>We aren’t waiters.</b><br><b>They are not British.</b> → <b>They aren’t British.</b></div>','u15-8-uk'),
   mc("I am not a teacher. =", "I am not a teacher. =", ["I’m not a teacher.", "I amn’t a teacher.", "I not’m a teacher."], 0, "I’m not (مفيش I amn’t)."),
   mc("He is not a farmer. =", "He is not a farmer. =", ["He isn’t a farmer.", "He aren’t a farmer.", "He’s not a farmers."], 0, "he → isn’t."),
   mc("They are not British. =", "They are not British. =", ["They aren’t British.", "They isn’t British.", "They’re not British’s."], 0, "they → aren’t."),
   sec("15.9 — صحّح الغلط<br><span style='font-size:16px;font-weight:600'>Rewrite the sentences, correcting the errors</span>","المثال: Louis aren’t Hayley’s uncle → Louis isn’t Hayley’s uncle."),
   mc("It am not 10 o’clock in the morning.", "Fix it: It am not 10 o’clock in the morning.", ["It is not 10 o’clock in the morning.", "It are not 10 o’clock in the morning.", "It amn’t 10 o’clock in the morning."], 0, "it → is not.", au="u15-9-1-us"),
   mc("You isn’t 35 years old.", "Fix it: You isn’t 35 years old.", ["You aren’t 35 years old.", "You amn’t 35 years old.", "You isn’t 35 years olds."], 0, "you → aren’t.", au="u15-9-2-us"),
   mc("I aren’t Australian.", "Fix it: I aren’t Australian.", ["I am not Australian.", "I isn’t Australian.", "I not Australian."], 0, "I → am not.", au="u15-9-3-us"),
   mc("My brother aren’t married.", "Fix it: My brother aren’t married.", ["My brother isn’t married.", "My brother amn’t married.", "My brother aren’t marries."], 0, "brother = he → isn’t.", au="u15-9-4-us"),
   mc("Tom and Angela isn’t construction workers.", "Fix it: Tom and Angela isn’t construction workers.", ["Tom and Angela aren’t construction workers.", "Tom and Angela amn’t construction workers.", "Tom and Angela isn’t construction worker."], 0, "they → aren’t.", au="u15-9-5-us"),
   sec("15.10 — اقرا البوست وجاوب<br><span style='font-size:16px;font-weight:600'>Read the blog and answer the questions</span>","من مفتاح الكتاب: ١ True · ٢ True · ٣ False · ٤ True · ٥ False · ٦ True · ٧ False"),
   mc("Françoise is 33 years old.", "Françoise is 33 years old.", ["False", "True"], 0, "مفتاح الكتاب: False (هي 35)."),
   mc("She isn’t from the USA.", "She isn’t from the USA.", ["True", "False"], 0, "مفتاح الكتاب: True."),
   mc("She speaks French.", "She speaks French.", ["True", "False"], 0, "مفتاح الكتاب: True."),
   mc("She is French.", "She is French.", ["False", "True"], 0, "مفتاح الكتاب: False (هي من Québec)."),
   mc("Her husband speaks English.", "Her husband speaks English.", ["True", "False"], 0, "مفتاح الكتاب: True."),
   mc("Her husband is British.", "Her husband is British.", ["False", "True"], 0, "مفتاح الكتاب: False (هو من New Zealand)."),
   mc("They live in the USA.", "They live in the USA.", ["True", "False"], 0, "مفتاح الكتاب: True (Ohio)."),
   sec("15.11 — ١٢ جملة من الجدول<br><span style='font-size:16px;font-weight:600'>Use the chart to create 12 correct sentences and say them out loud</span>","الضمير + am not / aren’t / isn’t + باقي الجملة."),
   rule("<div>I + am not · You + aren’t · He / She / It + isn’t · We / They + aren’t</div><div>وبعدها: at work · tired · 24 years old.</div><div style='margin-top:6px'>مفتاح الكتاب كتب ٦ جمل: I am not at work. · I am not tired. · I am not 24 years old. · You aren’t at work. · You aren’t tired. · You aren’t 24 years old. — وكمّل بنفس الشكل مع He / She / They.</div>"),
   mc("I / not / at work", "Make it negative: I / at work", ["I am not at work.", "I not am at work.", "I amn’t at work."], 0, "I am not at work.", au="u15-11-uk"),
   mc("You / not / tired", "Make it negative: You / tired", ["You aren’t tired.", "You isn’t tired.", "You not tired."], 0, "You aren’t tired."),
   mc("She / not / 24 years old", "Make it negative: She / 24 years old", ["She isn’t 24 years old.", "She aren’t 24 years old.", "She not is 24 years old."], 0, "She isn’t 24 years old."),
   mc("They / not / at work", "Make it negative: They / at work", ["They aren’t at work.", "They isn’t at work.", "They not at work."], 0, "They aren’t at work."),
   mc("He / not / tired", "Make it negative: He / tired", ["He isn’t tired.", "He aren’t tired.", "He not tired."], 0, "He isn’t tired."),
   mc("We / not / 24 years old", "Make it negative: We / 24 years old", ["We aren’t 24 years old.", "We isn’t 24 years old.", "We not 24 years old."], 0, "We aren’t 24 years old."),
   sec("Checklist — الوحدة ١٥<br><span style='font-size:16px;font-weight:600'>Negatives with “to be”</span>","اتأكد إنك عرفت: not بعد to be، والاختصار isn’t / aren’t / ’m not، وإزاي تقول إن الحاجة مش كذا."),
   {"t":"end","teaser":"<div>خلصت الوحدة ١٥: بتنفي بفعل الكينونة وتختصر صح.</div>"},
]
open('assets/dk-lessons-u15.js','w').write("window.DK_LESSONS=window.DK_LESSONS||{};\nwindow.DK_LESSONS['dk-15']="+json.dumps(S,ensure_ascii=False)+";\n")
print('steps',len(S),'audio',len(add_audio(15)))
