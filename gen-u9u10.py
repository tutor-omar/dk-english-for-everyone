# -*- coding: utf-8 -*-
import re, json, os

def add_audio(unit):
    d = 'audio/u%d' % unit
    ent = {}
    for f in sorted(os.listdir(d)):
        m = re.match(r'b1_c_%d_(.+)_(usuk|uk|us)\.mp3$' % unit, f)
        if not m: print('skip', f); continue
        ent['u%d-%s-%s' % (unit, m.group(1).replace('_', '-'), m.group(2))] = 'u%d/%s' % (unit, f)
    p = 'assets/dk-audio.js'; s = open(p).read()
    i = s.find('{audio:{') + len('{audio:{')
    s = s[:i] + ','.join('"%s": "%s"' % (k, v) for k, v in ent.items()) + ', ' + s[i:]
    open(p, 'w').write(s)
    return ent

def bdi(h):
    if '<' in h: return h
    return re.sub(r"[A-Za-z][A-Za-z0-9'\.\-]*(?: [A-Za-z0-9'\.\-]+)*", lambda m: '<bdi>%s</bdi>' % m.group(0).strip(), h)

def sec(h, sub): return {"t": "section", "h": h, "sub": sub}
def learn(h, a): return {"t": "learn", "h": h, "a": a}
def rule(h): return {"t": "rule", "h": h}
def mc(q_ar, q_en, opts, ans, hint, au=None):
    d = {"t": "mc",
         "q": '<div class="bi-qe" dir="ltr">%s</div> <div class="bi-qa">%s</div>' % (q_en, q_ar) if q_ar.strip() != q_en.strip() else '<div class="bi-qe" dir="ltr">%s</div>' % q_en,
         "opts": ['<span class="bi-oe" dir="ltr">%s</span>' % x for x in opts], "ans": ans,
         "hint": bdi(hint),
         "ex": ["صح: <b>%s</b>." % opts[ans], "غلط: الصح <b>%s</b>." % opts[ans], "غلط: الصح <b>%s</b>." % opts[ans]]}
    if au: d["au"] = au
    return d

def write(uid, S):
    open('assets/dk-lessons-%s.js' % uid.replace('dk-', 'u'), 'w').write(
        "window.DK_LESSONS=window.DK_LESSONS||{};\nwindow.DK_LESSONS['%s']=" % uid + json.dumps(S, ensure_ascii=False) + ";\n")
    print(uid, 'steps', len(S))

JOBS = [
    ("cleaner", "عامل/عاملة نظافة"), ("driver", "سواق"), ("sales assistant", "مساعد مبيعات"),
    ("hairdresser", "كوافير"), ("chef", "شيف"), ("gardener", "بستاني"), ("vet", "دكتور بيطري"),
    ("actor", "ممثل"), ("doctor", "دكتور"), ("nurse", "ممرض/ممرضة"), ("dentist", "دكتور أسنان"),
    ("police officer", "ضابط شرطة"), ("fire fighter", "رجل إطفاء"), ("farmer", "فلاح"),
    ("construction worker (US)<br>builder (UK)", "عامل بناء"), ("artist", "فنان"),
    ("receptionist", "موظف استقبال"), ("mechanic", "ميكانيكي"), ("engineer", "مهندس"),
    ("scientist", "عالم"), ("teacher", "مدرس"), ("businesswoman", "سيدة أعمال"),
    ("businessman", "رجل أعمال"), ("waiter", "ويتر"), ("waitress", "ويترة"),
    ("electrician", "كهربائي"), ("pilot", "طيار"), ("judge", "قاضي"),
]
S = [sec("الوحدة ٩<br><span dir='ltr' style='display:inline-block'>Jobs</span><br><span style='font-size:16px;font-weight:600'>الوظائف</span>",
         "الوحدة دي كلها كلمات: ٣٠ وظيفة، وبعدها إزاي تعمل الجمع بتاعها. اسمع كل كلمة من الكتاب نفسه."),
     sec("9.1 — الوظائف<br><span style='font-size:16px;font-weight:600'>Jobs</span>",
         "٣٠ وظيفة. كارت لكل واحدة، والصوت من الكتاب.")]
for w, ar in JOBS:
    key = re.sub(r'\s*\(US\).*', '', w).strip().lower().replace(' ', '')
    S.append(learn('<div dir="ltr" style="font-size:22px"><b>%s</b></div><div style="font-size:17px;margin-top:6px">%s</div>' % (w, ar), 'u9-1-%s-uk' % key))

S += [
    sec("أسئلة على الوظائف<br><span style='font-size:16px;font-weight:600'>Check yourself</span>", "٦ أسئلة سريعة، كلها من نفس الكلمات."),
    mc("اللي بيصلّح العربيات اسمه؟", "The person who repairs cars is a…", ["mechanic", "electrician", "engineer"], 0, "mechanic = ميكانيكي."),
    mc("اللي بيشتغل في الطيارة ويطيّرها؟", "The person who flies a plane is a…", ["pilot", "driver", "judge"], 0, "pilot = طيار."),
    mc("اللي بيحكم في المحكمة؟", "The person who decides in court is a…", ["judge", "police officer", "lawyer"], 0, "judge = قاضي."),
    mc("اللي بيقص الشعر ويظبطه؟", "The person who cuts and styles hair is a…", ["hairdresser", "artist", "dentist"], 0, "hairdresser = كوافير."),
    mc("اللي بيبني الحيطان في الموقع؟", "The person who builds walls on a site is a…", ["construction worker", "gardener", "farmer"], 0, "construction worker / builder."),
    mc("اللي بيبيع في المحل ويوقف قدام الكاشير؟", "The person who sells things in a shop is a…", ["sales assistant", "receptionist", "waiter"], 0, "sales assistant = مساعد مبيعات."),
    sec("9.2 — جمع الوظائف<br><span style='font-size:16px;font-weight:600'>Plurals</span>", "نفس قواعد الجمع اللي خدتها، بس على أسماء الناس والوظائف."),
    rule("<div><b>القواعد</b></div><div>أغلب الوظائف: + <b>s</b> → driver → <b>drivers</b><br>اللي بتخلص بـ s / ch / sh / x: + <b>es</b> → waitress → <b>waitresses</b><br><b>man → men</b> و<b>woman → women</b><br>businessman → <b>businessmen</b> · businesswoman → <b>businesswomen</b><br>لو الكلمة من كلمتين، الجمع على الكلمة التانية: police officer → <b>police officers</b></div>"),
    learn('<div dir="ltr"><b>driver → drivers</b><br><b>waitress → waitresses</b></div><div style="margin-top:6px">سواق/سواقين · ويترة/ويترات</div>', 'u9-2-driver-uk'),
    learn('<div dir="ltr"><b>man → men</b><br><b>woman → women</b></div><div style="margin-top:6px">راجل/رجالة · ست/ستات</div>', 'u9-2-man-uk'),
    learn('<div dir="ltr"><b>businessman → businessmen</b><br><b>businesswoman → businesswomen</b></div>', 'u9-2-businessman-uk'),
    learn('<div dir="ltr"><b>police officer → police officers</b></div><div style="margin-top:6px">الجمع على الكلمة التانية</div>', 'u9-2-policeofficer-uk'),
    mc("جمع <b>waitress</b>؟", "Plural of “waitress”?", ["waitresses", "waitresss", "waitressies"], 0, "بتخلص بـ ss → + es."),
    mc("جمع <b>woman</b>؟", "Plural of “woman”?", ["women", "womans", "womens"], 0, "woman → women."),
    mc("جمع <b>businesswoman</b>؟", "Plural of “businesswoman”?", ["businesswomen", "businesswomans", "businesswomens"], 0, "businesswoman → businesswomen."),
    mc("جمع <b>police officer</b>؟", "Plural of “police officer”?", ["police officers", "polices officer", "police officeres"], 0, "الجمع على الكلمة التانية."),
    sec("Checklist — الوحدة ٩<br><span style='font-size:16px;font-weight:600'>Jobs and plurals</span>",
        "اتأكد إنك عرفت ٣٠ وظيفة، وجمعهم صح."),
    {"t": "end", "teaser": "<div>خلصت الوحدة ٩: ٣٠ وظيفة بالإنجليزي، وجمعهم صح.</div>"},
]
write('dk-09', S)

# ---------------- unit 10 ----------------
W = [("farm", "مزرعة"), ("office", "مكتب"), ("theater (US)<br>theatre (UK)", "مسرح"),
     ("school", "مدرسة"), ("laboratory", "معمل"), ("restaurant", "مطعم"),
     ("construction site", "موقع بناء"), ("hospital", "مستشفى")]
WW = [("animals", "حيوانات"), ("children", "أطفال"), ("patients", "مرضى"),
      ("plants", "نباتات"), ("food", "أكل"), ("people", "ناس")]

T = [sec("الوحدة ١٠<br><span dir='ltr' style='display:inline-block'>Talking about your job</span><br><span style='font-size:16px;font-weight:600'>الكلام عن شغلك</span>",
         "الوحدة دي بتحوّل الوظائف لجُمل: أنا دكتور، هو مهندس، هي شغالة في مستشفى، وبشتغل مع إيه."),
     sec("10.1 — قول وظيفتك<br><span style='font-size:16px;font-weight:600'>Key language: your job</span>",
         "فعل be + a/an قبل الوظيفة."),
     rule("<div><b>القاعدة</b></div><div><b>I am a police officer.</b> / <b>I'm a police officer.</b><br><b>He is an engineer.</b> (an قبل حرف متحرك)<br><b>They are scientists.</b> (مفيش a/an مع الجمع)</div>"),
     learn('<div dir="ltr"><b>I am a police officer.</b><br><b>He is an engineer.</b><br><b>They are scientists.</b></div>', 'u10-1-uk'),
     sec("10.2 — املا الفراغ بالفعل والأداة<br><span style='font-size:16px;font-weight:600'>Fill in the gaps</span>", "المثال: I am an engineer."),
     mc("You ___ doctor.", "You ___ doctor.", ["are a", "is a", "am a"], 0, "You + are + a.", au="u10-2-1-us"),
     mc("She ___ farmer.", "She ___ farmer.", ["is a", "are a", "is an"], 0, "She + is + a.", au="u10-2-2-us"),
     mc("They ___ teachers.", "They ___ teachers.", ["are", "is", "are a"], 0, "جمع → are من غير a.", au="u10-2-3-us"),
     mc("We ___ nurses.", "We ___ nurses.", ["are", "is", "am"], 0, "We + are.", au="u10-2-4-us"),
     mc("I ___ actor.", "I ___ actor.", ["am an", "am a", "is an"], 0, "actor تبدأ بحرف متحرك → an.", au="u10-2-5-us"),
     mc("She ___ chef.", "She ___ chef.", ["is a", "are a", "am a"], 0, "She + is + a.", au="u10-2-6-us"),
     sec("10.3 — اشطب الكلمة الغلط<br><span style='font-size:16px;font-weight:600'>Cross out the incorrect word</span>", "اختار is ولا are ولا am."),
     mc("You <b>are / is</b> a driver.", "You are / is a driver.", ["are", "is"], 0, "You + are.", au="u10-3-1-uk"),
     mc("I <b>am / is</b> a mechanic.", "I am / is a mechanic.", ["am", "is"], 0, "I + am.", au="u10-3-2-uk"),
     mc("He <b>is / are</b> a vet.", "He is / are a vet.", ["is", "are"], 0, "He + is.", au="u10-3-3-uk"),
     mc("We <b>am / are</b> sales assistants.", "We am / are sales assistants.", ["are", "am"], 0, "We + are.", au="u10-3-4-uk"),
     mc("They <b>is / are</b> businesswomen.", "They is / are businesswomen.", ["are", "is"], 0, "They + are.", au="u10-3-5-uk"),
     mc("She <b>is / are</b> a waitress.", "She is / are a waitress.", ["is", "are"], 0, "She + is.", au="u10-3-6-uk"),
     mc("We <b>is / are</b> receptionists.", "We is / are receptionists.", ["are", "is"], 0, "We + are.", au="u10-3-7-uk"),
     mc("She <b>is / are</b> a gardener.", "She is / are a gardener.", ["is", "are"], 0, "She + is.", au="u10-3-8-uk"),
     sec("10.4 — أماكن الشغل<br><span style='font-size:16px;font-weight:600'>Vocabulary: workplaces</span>", "٨ أماكن، والصوت من الكتاب."),
]
for w, ar in W:
    key = re.sub(r'\s*\(US\).*', '', w).strip().lower().replace(' ', '')
    T.append(learn('<div dir="ltr" style="font-size:22px"><b>%s</b></div><div style="font-size:17px;margin-top:6px">%s</div>' % (w, ar), 'u10-4-%s-us' % key))

T += [
    sec("10.5 — وصّل الوظيفة بمكان الشغل<br><span style='font-size:16px;font-weight:600'>Match the jobs to the workplaces</span>", "من مفتاح الكتاب ص١٧٣."),
    mc("الممرض/الممرضة بيشتغل فين؟", "Where does a nurse work?", ["hospital", "farm", "school"], 0, "nurse → hospital.", au="u10-5-1-uk"),
    mc("الفلاح بيشتغل فين؟", "Where does a farmer work?", ["farm", "office", "laboratory"], 0, "farmer → farm.", au="u10-5-2-uk"),
    mc("العالم بيشتغل فين؟", "Where does a scientist work?", ["laboratory", "restaurant", "theater"], 0, "scientist → laboratory.", au="u10-5-3-uk"),
    mc("المدرّس بيشتغل فين؟", "Where does a teacher work?", ["school", "hospital", "office"], 0, "teacher → school.", au="u10-5-5-uk"),
    sec("10.6 — جوّه ولا برّه<br><span style='font-size:16px;font-weight:600'>Key language: inside / outside</span>", "شغل جوه مبنى = inside، شغل في الهوا الطلق = outside."),
    rule("<div><b>inside</b> = جوه (مباني) · <b>outside</b> = برّه (هوا طلق)</div><div><b>A scientist works inside.</b><br><b>A farmer works outside.</b></div>"),
    learn('<div dir="ltr"><b>A scientist works inside.</b><br><b>A farmer works outside.</b></div>', 'u10-6-uk'),
    sec("10.7 — صح ولا غلط<br><span style='font-size:16px;font-weight:600'>Mark the correct answers</span>", "المثال: A hairdresser works outside. → False"),
    mc("A driver works outside.", "A driver works outside.", ["False", "True"], 0, "السواق جوه العربية → False."),
    mc("A chef works outside.", "A chef works outside.", ["False", "True"], 0, "الشيف جوه المطبخ → False."),
    mc("A doctor works inside.", "A doctor works inside.", ["True", "False"], 0, "الدكتور جوه المستشفى → True."),
    mc("A gardener works outside.", "A gardener works outside.", ["True", "False"], 0, "البستاني في الهوا الطلق → True."),
    sec("10.8 — work in ولا work on<br><span style='font-size:16px;font-weight:600'>Key language: work in / work on</span>", "in لأغلب الأماكن، on للمزرعة ومواقع البناء."),
    rule("<div><b>I work in a hospital.</b><br><b>I work on a farm.</b><br><b>I work on construction sites.</b></div><div>on مع farm وconstruction site، وin مع الباقي.</div>"),
    learn('<div dir="ltr"><b>I work in a hospital.</b><br><b>I work on a farm.</b></div>', 'u10-8-us'),
    sec("10.9 — اسمع ورقّم الصور<br><span style='font-size:16px;font-weight:600'>Listen and number the images</span>", "مفتاح الكتاب: ١ C · ٢ A · ٣ D · ٤ B · ٥ F · ٦ E"),
    learn('<div>اسمع التسجيل وحدد الترتيب.</div>', 'u10-9-1-us'),
    mc("الصورة C رقم كام؟", "What number is picture C?", ["1", "3", "5"], 0, "مفتاح الكتاب: C = 1."),
    mc("الصورة E رقم كام؟", "What number is picture E?", ["6", "2", "4"], 0, "مفتاح الكتاب: E = 6."),
    sec("10.10 — جملتين لكل صورة<br><span style='font-size:16px;font-weight:600'>Write two sentences to describe each picture</span>", "المثال: Tom is a farmer. He works on a farm."),
    mc("صورة ١: She ___", "Picture 1: She ___", ["is a builder. She works on a construction site.", "is a builder. She works in a construction site.", "are a builder. She work on a construction site."], 0, "she + is، وon مع construction site."),
    mc("صورة ٢: We ___", "Picture 2: We ___", ["are scientists. We work in a laboratory.", "is scientists. We work on a laboratory.", "are scientists. We works in a laboratory."], 0, "we + are، وin مع laboratory."),
    mc("صورة ٤: He ___", "Picture 4: He ___", ["is a waiter. He works in a restaurant.", "are a waiter. He work in a restaurant.", "is a waiter. He works on a restaurant."], 0, "he + is، وin مع restaurant."),
    mc("صورة ٥: Chloe ___", "Picture 5: Chloe ___", ["is a nurse. She works in a hospital.", "are a nurse. She works on a hospital.", "is a nurse. She work in a hospital."], 0, "Chloe = she + is، وin مع hospital."),
    sec("10.11 — work with<br><span style='font-size:16px;font-weight:600'>Key language: work with</span>", "بتشتغل مع إيه؟ with + الاسم."),
    rule("<div><b>I work with animals.</b> = بشتغل مع حيوانات</div><div>work with + الحاجة اللي بتتعامل معاها في شغلك.</div>"),
    learn('<div dir="ltr"><b>I work with animals.</b></div>', 'u10-11-us'),
    sec("10.12 — كلمات work with<br><span style='font-size:16px;font-weight:600'>Vocabulary: work with</span>", "٦ كلمات، والصوت من الكتاب."),
]
for w, ar in WW:
    T.append(learn('<div dir="ltr" style="font-size:22px"><b>%s</b></div><div style="font-size:17px;margin-top:6px">%s</div>' % (w, ar), 'u10-12-%s-uk' % w))

T += [
    sec("10.13 — اسمع ووصّل الشخص بوظيفته<br><span style='font-size:16px;font-weight:600'>Listen and match</span>", "مفتاح الكتاب: ١ Noah's mother · ٢ Noah's sister · ٣ Noah's father · ٤ Noah's brother"),
    learn('<div>اسمع التسجيل من الكتاب.</div>', 'u10-13-uk'),
    mc("رقم ١ في مفتاح الكتاب؟", "Answer 1 in the key?", ["Noah's mother", "Noah's sister", "Noah's father"], 0, "مفتاح الكتاب: ١ = Noah's mother."),
    mc("رقم ٤ في مفتاح الكتاب؟", "Answer 4 in the key?", ["Noah's brother", "Noah's mother", "Noah's sister"], 0, "مفتاح الكتاب: ٤ = Noah's brother."),
    sec("10.14 — قول الجُمل بصوت عالي<br><span style='font-size:16px;font-weight:600'>Say the sentences out loud</span>", "المثال: Lucy is a gardener. She works with plants."),
    mc("Selma ___ chef. ___ food.", "Selma ___ chef. ___ food.", ["is a / She works with", "are a / She work with", "is an / She works with"], 0, "Selma = she + is a، وwork with.", au="u10-14-1-us"),
    mc("Max ___ nurse. ___ patients.", "Max ___ nurse. ___ patients.", ["is a / He works with", "are a / He works with", "is a / He work with"], 0, "Max = he + is a.", au="u10-14-2-us"),
    mc("Mat ___ mechanic. ___ cars.", "Mat ___ mechanic. ___ cars.", ["is a / He works with", "is an / He works with", "is a / He works in"], 0, "mechanic تبدأ بحرف ساكن → a.", au="u10-14-3-us"),
    mc("Ana ___ vet. ___ animals.", "Ana ___ vet. ___ animals.", ["is a / She works with", "is an / She works with", "are a / She works with"], 0, "Ana = she + is a.", au="u10-14-4-us"),
    mc("Jazmin ___ judge. ___ people.", "Jazmin ___ judge. ___ people.", ["is a / She works with", "is an / She works with", "is a / She work with"], 0, "Jazmin = she + is a.", au="u10-14-5-us"),
    sec("Checklist — الوحدة ١٠<br><span style='font-size:16px;font-weight:600'>Talking about your job</span>",
        "اتأكد إنك عرفت: I am a…، in/on، and work with."),
    {"t": "end", "teaser": "<div>خلصت الوحدة ١٠: تتكلم عن شغلك، ومكان شغلك، وبتشتغل مع إيه.</div>"},
]
write('dk-10', T)
print('audio u9', len(add_audio(9)), 'u10', len(add_audio(10)))
