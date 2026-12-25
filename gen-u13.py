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
 sec("الوحدة ١٣<br><span dir='ltr' style='display:inline-block'>Describing your day</span><br><span style='font-size:16px;font-weight:600'>احكي يومك</span>",
     "الوحدة دي قلب الكتاب: المضارع البسيط (present simple). بتقول إنت بتعمل إيه كل يوم، وبتفرّق بين I/you/we/they و he/she/it."),
 sec("13.1 — المضارع البسيط<br><span style='font-size:16px;font-weight:600'>Key language: the present simple</span>",
     "الفعل بيرجع لأصله، وبياخد s مع he/she/it بس."),
 rule("<div><b>I eat lunch at noon every day.</b> (فعل زي ما هو)<br><b>She eats lunch at 2pm every day.</b> (زودنا s)</div><div>every day = كل يوم.</div>"),
 learn('<div dir="ltr"><b>I eat lunch at noon every day.</b><br><b>She eats lunch at 2pm every day.</b></div>','u13-1-us'),
 sec("13.2 — أمثلة تانية<br><span style='font-size:16px;font-weight:600'>Further examples</span>","نفس الفكرة على أفعال الروتين."),
 learn('<div dir="ltr"><b>You get up at 7 o’clock.</b> · <b>She gets up at 5:30am.</b><br><b>We start work at 9 o’clock.</b> · <b>He starts work at 11am.</b><br><b>They leave work at 5pm.</b> · <b>Rob leaves work at 7pm.</b></div>','u13-2-uk'),
 mc("She ___ up at 5:30am.", "She ___ up at 5:30am.", ["gets", "get", "getes"], 0, "she → الفعل + s."),
 mc("They ___ work at 5pm.", "They ___ work at 5pm.", ["leave", "leaves", "leaving"], 0, "they → فعل زي ما هو."),
 sec("13.3 — التكوين<br><span style='font-size:16px;font-weight:600'>How to form the present simple</span>","جدول بسيط: الفاعل + الفعل + باقي الجملة."),
 rule("<div><b>I / You / We / They</b> + eat + lunch at 2pm every day.<br><b>He / She / It</b> + eat<b>s</b> + lunch at 2pm every day.</div><div>يعني s بتيجي مع he/she/it بس.</div>"),
 sec("13.4 — اشطب الكلمة الغلط<br><span style='font-size:16px;font-weight:600'>Cross out the incorrect word</span>","اختار الفعل الصح من الاتنين."),
 mc("He <b>wake up / wakes up</b> at 7 o’clock.", "He wake up / wakes up at 7 o’clock.", ["wakes up", "wake up"], 0, "he → wakes.", au="u13-4-1-us"),
 mc("You <b>leave / leaves</b> home at 8:30am.", "You leave / leaves home at 8:30am.", ["leave", "leaves"], 0, "you → leave.", au="u13-4-2-us"),
 mc("I <b>start / starts</b> work at 10am.", "I start / starts work at 10am.", ["start", "starts"], 0, "I → start.", au="u13-4-3-us"),
 mc("Ellen <b>get / gets</b> up at 5 o’clock.", "Ellen get / gets up at 5 o’clock.", ["gets", "get"], 0, "Ellen = she → gets.", au="u13-4-4-us"),
 mc("My wife <b>take / takes</b> a shower in the evening.", "My wife take / takes a shower in the evening.", ["takes", "take"], 0, "my wife = she → takes.", au="u13-4-5-us"),
 mc("My parents <b>eat / eats</b> lunch at 2pm.", "My parents eat / eats lunch at 2pm.", ["eat", "eats"], 0, "my parents = they → eat.", au="u13-4-7-us"),
 mc("My brother <b>work / works</b> with animals.", "My brother work / works with animals.", ["works", "work"], 0, "my brother = he → works.", au="u13-4-9-us"),
 sec("13.5 — املا الفراغ<br><span style='font-size:16px;font-weight:600'>Fill in the gaps using the words in the panel</span>","الكلمات: gets · get · starts · leaves · eat · eats · leave"),
 mc("I ___ work at 5:30pm.", "I ___ work at 5:30pm.", ["leave", "leaves", "leaving"], 0, "I → leave.", au="u13-5-1-uk"),
 mc("Phil ___ lunch at 12:30pm.", "Phil ___ lunch at 12:30pm.", ["eats", "eat", "eates"], 0, "Phil = he → eats.", au="u13-5-2-uk"),
 mc("We ___ up at 8am.", "We ___ up at 8am.", ["get", "gets", "getting"], 0, "we → get.", au="u13-5-3-uk"),
 mc("His son ___ work at 5am.", "His son ___ work at 5am.", ["starts", "start", "startes"], 0, "his son = he → starts.", au="u13-5-4-uk"),
 mc("My sister ___ work at 7pm.", "My sister ___ work at 7pm.", ["leaves", "leave", "leaving"], 0, "my sister = she → leaves.", au="u13-5-5-uk"),
 mc("They ___ dinner at 10pm.", "They ___ dinner at 10pm.", ["eat", "eats", "eated"], 0, "they → eat.", au="u13-5-6-uk"),
 sec("13.6 — قول بصوت عالي<br><span style='font-size:16px;font-weight:600'>Say the sentences out loud</span>","الفعل اللي بين القوسين حوّله للشكل الصح."),
 mc("My son ___ (wake) up at 5am.", "My son ___ (wake) up at 5am.", ["wakes", "wake", "wake up"], 0, "my son = he → wakes.", au="u13-6-1-uk"),
 mc("I ___ (leave) work at 6:30pm.", "I ___ (leave) work at 6:30pm.", ["leave", "leaves", "left"], 0, "I → leave.", au="u13-6-2-uk"),
 mc("We ___ (eat) breakfast at 8am.", "We ___ (eat) breakfast at 8am.", ["eat", "eats", "eating"], 0, "we → eat.", au="u13-6-3-uk"),
 mc("Paula ___ (work) outside.", "Paula ___ (work) outside.", ["works", "work", "workes"], 0, "Paula = she → works.", au="u13-6-4-uk"),
 mc("My wife ___ (start) work at 7am.", "My wife ___ (start) work at 7am.", ["starts", "start", "starting"], 0, "my wife = she → starts.", au="u13-6-5-uk"),
 mc("He ___ (eat) lunch at noon.", "He ___ (eat) lunch at noon.", ["eats", "eat", "eatting"], 0, "he → eats.", au="u13-6-6-uk"),
 sec("13.7 — إضافة s و es<br><span style='font-size:16px;font-weight:600'>Key language: “s” and “es” endings</span>","مش كل الأفعال بتاخد s بس."),
 rule("<div><b>أغلب الأفعال: + s</b> → eat → eat<b>s</b></div><div><b>اللي بتخلص بـ sh / ch / o / ss / x / z: + es</b> → finish → finish<b>es</b> · watch → watch<b>es</b> · go → go<b>es</b></div>"),
 learn('<div dir="ltr"><b>She eats lunch.</b><br><b>He finishes work.</b><br><b>She watches TV.</b></div>','u13-7-us'),
 mc("She ___ TV.", "She ___ TV.", ["watches", "watchs", "watch"], 0, "watch + es."),
 mc("He ___ work.", "He ___ work.", ["finishes", "finishs", "finish"], 0, "finish + es."),
 sec("13.8 — النطق<br><span style='font-size:16px;font-weight:600'>Pronunciation: saying “s” and “es”</span>","نفس الحرف بيتنطق ٣ طرق."),
 rule("<div><b>s</b> زي /s/ في <b>eats</b> · <b>z</b> زي /z/ في <b>leaves</b> · <b>es</b> زي /iz/ في <b>watches</b></div><div>اسمع الفرق من الكتاب.</div>"),
 learn('<div dir="ltr"><b>eats</b> · <b>leaves</b> · <b>watches</b></div><div>اسمع الفرق في النطق.</div>','u13-8-uk'),
 sec("13.9 — قول الكلمات<br><span style='font-size:16px;font-weight:600'>Say the words out loud</span>","washes · watches · wakes · goes · finishes · leaves"),
 learn('<div dir="ltr"><b>washes · watches · wakes</b></div>','u13-9-1-us'),
 learn('<div dir="ltr"><b>goes · finishes · leaves</b></div>','u13-9-3-us'),
 mc("أنهي واحدة بتنطق /iz/ في الآخر؟", "Which one ends with the /iz/ sound?", ["watches", "leaves", "wakes"], 0, "watches بتنطق es واضحة."),
 sec("13.10 — حط الفعل في الشكل الصح<br><span style='font-size:16px;font-weight:600'>Fill in the gaps with the correct form</span>","المثال: He finishes work at 5 o’clock."),
 mc("Lucia ___ (wake) up at 7am.", "Lucia ___ (wake) up at 7am.", ["wakes", "wake", "waking"], 0, "Lucia = she → wakes.", au="u13-10-1-uk"),
 mc("I ___ (get) up at 7:30am.", "I ___ (get) up at 7:30am.", ["get", "gets", "getting"], 0, "I → get.", au="u13-10-2-uk"),
 mc("Ethan ___ (go) to work at 5am.", "Ethan ___ (go) to work at 5am.", ["goes", "gos", "go"], 0, "go + es = goes.", au="u13-10-3-uk"),
 mc("You ___ (leave) work at 5pm.", "You ___ (leave) work at 5pm.", ["leave", "leaves", "left"], 0, "you → leave.", au="u13-10-4-uk"),
 mc("Shona ___ (watch) TV in the evening.", "Shona ___ (watch) TV in the evening.", ["watches", "watchs", "watch"], 0, "watch + es.", au="u13-10-5-uk"),
 sec("13.11 — صلّح الجملة<br><span style='font-size:16px;font-weight:600'>Rewrite the sentences, correcting the errors</span>","المثال: Our children eats breakfast → Our children eat breakfast at 8am."),
 mc("My mother <b>watchs</b> TV in the morning.", "My mother watchs TV in the morning.", ["My mother watches TV in the morning.", "My mother watch TV in the morning.", "My mother is watch TV in the morning."], 0, "watch + es.", au="u13-11-1-us"),
 mc("We <b>goes</b> to bed at midnight.", "We goes to bed at midnight.", ["We go to bed at midnight.", "We go to bed at midnight every.", "We goes to bed at midnight."], 0, "we → go.", au="u13-11-2-us"),
 mc("My husband <b>finish</b> work at 6:30pm.", "My husband finish work at 6:30pm.", ["My husband finishes work at 6:30pm.", "My husband finish work at 6:30pm.", "My husband finishing work at 6:30pm."], 0, "he → finishes.", au="u13-11-3-us"),
 mc("Rob <b>go</b> to work at 8:30am.", "Rob go to work at 8:30am.", ["Rob goes to work at 8:30am.", "Rob go to work at 8:30am.", "Rob going to work at 8:30am."], 0, "Rob = he → goes.", au="u13-11-4-us"),
 mc("I <b>takes</b> a shower in the morning.", "I takes a shower in the morning.", ["I take a shower in the morning.", "I takes a shower in the morning.", "I taking a shower in the morning."], 0, "I → take.", au="u13-11-5-us"),
 mc("I <b>leaves</b> work at 6 o’clock in the evening.", "I leaves work at 6 o’clock in the evening.", ["I leave work at 6 o’clock in the evening.", "I leaves work at 6 o’clock in the evening.", "I am leave work at 6 o’clock."], 0, "I → leave.", au="u13-11-6-us"),
 sec("13.12 — اسمع وجاوب<br><span style='font-size:16px;font-weight:600'>Listen to the audio and answer the questions</span>","Joan بتحكي روتينها. من مفتاح الكتاب ص١٧٤: ١ True · ٢ True · ٣ False · ٤ False · ٥ True · ٦ True"),
 learn('<div>اسمع Joan وهي بتحكي يومها.</div>','u13-12-uk'),
 mc("She finishes work at 12pm.", "She finishes work at 12pm.", ["True", "False"], 0, "مفتاح الكتاب: True."),
 mc("She has dinner at 7:30pm.", "She has dinner at 7:30pm.", ["False", "True"], 0, "مفتاح الكتاب: False."),
 mc("She goes to bed at 8:30pm.", "She goes to bed at 8:30pm.", ["True", "False"], 0, "مفتاح الكتاب: True."),
 sec("13.13 — كوّن ١٢ جملة<br><span style='font-size:16px;font-weight:600'>Make 12 correct sentences</span>","اختار: I / My brother / They + start·starts·finish·finishes + work + وقت."),
 learn('<div>اسمع نموذج الـ١٢ جملة من الكتاب.</div>','u13-13-us'),
 rule("<div><b>الـ١٢ جملة من مفتاح الكتاب:</b></div><div>1 I start work at noon. · 2 I finish work at noon. · 3 My brother starts work at noon. · 4 My brother finishes work at noon. · 5 They start work at noon. · 6 They finish work at noon.<br>7 I start work at 2:30pm. · 8 I finish work at 2:30pm. · 9 My brother starts work at 2:30pm. · 10 My brother finishes work at 2:30pm. · 11 They start work at 2:30pm. · 12 They finish work at 2:30pm.</div>"),
 sec("Checklist — الوحدة ١٣<br><span style='font-size:16px;font-weight:600'>The present simple</span>",
     "اتأكد إنك عرفت: الفعل + s مع he/she/it، وإضافة es، ونطقها."),
 {"t":"end","teaser":"<div>خلصت الوحدة ١٣: تحكي يومك بالمضارع البسيط من غير أخطاء.</div>"},
]
open('assets/dk-lessons-u13.js','w').write("window.DK_LESSONS=window.DK_LESSONS||{};\nwindow.DK_LESSONS['dk-13']="+json.dumps(S,ensure_ascii=False)+";\n")
print('steps',len(S),'audio',len(add_audio(13)))
