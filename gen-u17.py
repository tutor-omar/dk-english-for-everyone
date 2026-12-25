# -*- coding: utf-8 -*-
import re, json, os
LAT=r"[A-Za-z][A-Za-z0-9'’\.\-]*"; SEP=r"[\s\u2026/=]+"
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
        m=re.match(r'b1_c_%d_(.+)\.mp3$'%unit,f)
        if not m: print('skip',f); continue
        stem=m.group(1); acc=''
        for a in ('usuk','uk','us'):
            if stem.endswith('_'+a): acc=a; stem=stem[:-len(a)-1]; break
        stem=stem.rstrip('_')
        ent['u%d-%s%s'%(unit,stem.replace('_','-'),('-'+acc) if acc else '')]='u%d/%s'%(unit,f)
    p='assets/dk-audio.js'; s=open(p).read(); i=s.find('{audio:{')+len('{audio:{')
    s=s[:i]+','.join('"%s": "%s"'%(k,v) for k,v in ent.items())+', '+s[i:]
    open(p,'w').write(s); return ent
def sec(h,sub): return {"t":"section","h":wrap(h),"sub":wrap(sub)}
def learn(h,a): return {"t":"learn","h":h,"a":wrap(a)}
def rule(h): return {"t":"rule","h":h}
def mc(q_ar,q_en,opts,ans,hint,au=None):
    d={"t":"mc",
       "q":'<div class="bi-qe" dir="ltr">%s</div> <div class="bi-qa">%s</div>'%(q_en,q_ar) if q_ar.strip()!=q_en.strip() else '<div class="bi-qe" dir="ltr">%s</div>'%q_en,
       "opts":['<span class="bi-oe" dir="ltr">%s</span>'%x for x in opts],"ans":ans,"hint":wrap(hint),
       "ex":["صح: <b>%s</b>."%opts[ans],"غلط: الصح <b>%s</b>."%opts[ans],"غلط: الصح <b>%s</b>."%opts[ans]]}
    if au: d["au"]=au
    return d
S=[sec("الوحدة ١٧<br><span dir='ltr' style='display:inline-block'>Simple questions</span><br><span style='font-size:16px;font-weight:600'>الأسئلة البسيطة</span>",
       "إزاي تسأل سؤال جوابه yes / no: بفعل الكينونة أو بـ do / does."),
   sec("17.1 — سؤال بـ to be<br><span style='font-size:16px;font-weight:600'>Key language: questions with “to be”</span>","بنقدّم الفعل قبل الفاعل."),
   rule("<div><b>You are Canadian.</b> → <b>Are you Canadian?</b></div><div>الفعل بيتقدم أول الجملة، وبعده الفاعل.</div>"),
   learn('<div dir="ltr" style="font-size:20px"><b>You are Canadian.</b><br><b>Are you Canadian?</b></div>','u17-1-uk'),
   mc("___ you Canadian?", "___ you Canadian?", ["Are", "Is", "Do"], 0, "you → are."),
   sec("17.2 — أمثلة<br><span style='font-size:16px;font-weight:600'>Further examples: questions with “to be”</span>","Is he…? · Is she…? · Are they…?"),
   learn('<div dir="ltr"><b>Is Judi an actor?</b><br><b>Is he French?</b><br><b>Are they engineers?</b><br><b>Are you a student?</b></div>','u17-2-uk'),
   mc("___ Judi an actor?", "___ Judi an actor?", ["Is", "Are", "Does"], 0, "Judi = she → is."),
   mc("___ they engineers?", "___ they engineers?", ["Are", "Is", "Do"], 0, "they → are."),
   sec("17.3 — التكوين<br><span style='font-size:16px;font-weight:600'>How to form: questions with “to be”</span>","Am I…? · Are you/we/they…? · Is he/she/it…?"),
   rule("<div><b>Am</b> I Canadian?</div><div><b>Are</b> you / we / they Canadian?</div><div><b>Is</b> he / she / it Canadian?</div>"),
   sec("17.4 — حوّل لسؤال<br><span style='font-size:16px;font-weight:600'>Rewrite the sentences as questions</span>","المثال: She is a gardener. → Is she a gardener?"),
   mc("Brad is a nurse.", "Make a question: Brad is a nurse.", ["Is Brad a nurse?", "Brad is a nurse?", "Does Brad a nurse?"], 0, "is + Brad + a nurse?", au="u17-4-1-us"),
   mc("These are my keys.", "Make a question: These are my keys.", ["Are these my keys?", "These are my keys?", "Is these my keys?"], 0, "are + these + my keys?", au="u17-4-2-us"),
   mc("Ruby and Farid are actors.", "Make a question: Ruby and Farid are actors.", ["Are Ruby and Farid actors?", "Is Ruby and Farid actors?", "Do Ruby and Farid actors?"], 0, "they → are.", au="u17-4-3-us"),
   mc("This is his laptop.", "Make a question: This is his laptop.", ["Is this his laptop?", "Are this his laptop?", "This is his laptop?"], 0, "this → is.", au="u17-4-4-us"),
   mc("Valeria is his sister.", "Make a question: Valeria is his sister.", ["Is Valeria his sister?", "Are Valeria his sister?", "Does Valeria his sister?"], 0, "she → is.", au="u17-4-5"),
   sec("17.5 — اسمع واختار<br><span style='font-size:16px;font-weight:600'>Listen and circle the correct answer to each question</span>","من مفتاح الكتاب: ١ A · ٢ B · ٣ B · ٤ A · ٥ A · ٦ B"),
   mc("Which picture does question 1 describe?", "Question 1 — picture A or B?", ["A", "B"], 0, "مفتاح الكتاب: 1 = A.", au="u17-5-1-usuk"),
   mc("Which picture does question 2 describe?", "Question 2 — picture A or B?", ["B", "A"], 0, "مفتاح الكتاب: 2 = B.", au="u17-5-2-usuk"),
   mc("Which picture does question 3 describe?", "Question 3 — picture A or B?", ["B", "A"], 0, "مفتاح الكتاب: 3 = B.", au="u17-5-3-usuk"),
   mc("Which picture does question 4 describe?", "Question 4 — picture A or B?", ["A", "B"], 0, "مفتاح الكتاب: 4 = A.", au="u17-5-4-usuk"),
   mc("Which picture does question 5 describe?", "Question 5 — picture A or B?", ["A", "B"], 0, "مفتاح الكتاب: 5 = A.", au="u17-5-5-usuk"),
   mc("Which picture does question 6 describe?", "Question 6 — picture A or B?", ["B", "A"], 0, "مفتاح الكتاب: 6 = B.", au="u17-5-6-usuk"),
   sec("17.6 — النغمة<br><span style='font-size:16px;font-weight:600'>Intonation: simple questions</span>","الصوت بيطلع لفوق في آخر السؤال."),
   rule("<div><b>Sue is an actor.</b> — الصوت بينزل في الآخر (جملة خبرية).</div><div><b>Is Sue an actor?</b> — الصوت بيطلع في الآخر (سؤال).</div>"),
   learn('<div dir="ltr"><b>Sue is an actor.</b><br><b>Is Sue an actor?</b></div>','u17-6-uk'),
   sec("17.7 — قول بصوت عالي<br><span style='font-size:16px;font-weight:600'>Say these sentences out loud, filling in the gaps</span>","المثال: Is she a waitress?"),
   mc("___ Holly your mother?", "___ Holly your mother?", ["Is", "Are", "Does"], 0, "Holly = she → is.", au="u17-7-1-us"),
   mc("___ they from Argentina?", "___ they from Argentina?", ["Are", "Is", "Do"], 0, "they → are.", au="u17-7-2-us"),
   mc("___ you a teacher?", "___ you a teacher?", ["Are", "Is", "Am"], 0, "you → are.", au="u17-7-3-us"),
   mc("___ this your dog?", "___ this your dog?", ["Is", "Are", "Do"], 0, "this → is.", au="u17-7-4-us"),
   mc("___ there a post office?", "___ there a post office?", ["Is", "Are", "Does"], 0, "there + is (مفرد).", au="u17-7-5-us"),
   sec("17.8 — سؤال بـ do / does<br><span style='font-size:16px;font-weight:600'>Key language: questions with “do” and “does”</span>","أفعال غير to be: Do you…? / Does she…?"),
   rule("<div><b>You work in an office.</b> → <b>Do you work in an office?</b></div><div><b>She works in a school.</b> → <b>Does she work in a school?</b></div><div style='margin-top:6px'>بعد does الفعل بيرجع لأصله: works → work.</div>"),
   learn('<div dir="ltr" style="font-size:19px"><b>Do you work in an office?</b><br><b>Does she work in a school?</b></div>','u17-8-uk'),
   mc("___ she work in a school?", "___ she work in a school?", ["Does", "Do", "Is"], 0, "she → does، والفعل work."),
   sec("17.9 — أمثلة<br><span style='font-size:16px;font-weight:600'>Further examples: questions with “do” and “does”</span>","نفس القاعدة مع live / get up / finish / start."),
   learn('<div dir="ltr"><b>Do they live in Paris?</b><br><b>Do you finish work at 4pm today?</b><br><b>Does Tom get up at 6am?</b><br><b>Does the party start at 7pm?</b></div>','u17-9-us'),
   mc("___ Tom get up at 6am?", "___ Tom get up at 6am?", ["Does", "Do", "Is"], 0, "Tom = he → does."),
   mc("___ they live in Paris?", "___ they live in Paris?", ["Do", "Does", "Are"], 0, "they → do."),
   sec("17.10 — التكوين<br><span style='font-size:16px;font-weight:600'>How to form: questions with “do” and “does”</span>","Do + I/you/we/they · Does + he/she/it + الفعل الأصلي."),
   rule("<div><b>Do</b> + I / you / we / they + work + in an office?</div><div><b>Does</b> + he / she / it + work + in an office?</div>"),
   sec("17.11 — كمّل بـ do / does<br><span style='font-size:16px;font-weight:600'>Fill in the gaps in the questions using “do” or “does”</span>","المثال: Does she play tennis on Tuesdays?"),
   mc("___ you get up at 7am?", "___ you get up at 7am?", ["Do", "Does", "Are"], 0, "you → do.", au="u17-11-1-us"),
   mc("___ they live at number 59?", "___ they live at number 59?", ["Do", "Does", "Is"], 0, "they → do.", au="u17-11-2-us"),
   mc("___ we finish work at 6pm today?", "___ we finish work at 6pm today?", ["Do", "Does", "Are"], 0, "we → do.", au="u17-11-3-us"),
   mc("___ the parrot talk all day?", "___ the parrot talk all day?", ["Does", "Do", "Is"], 0, "the parrot = it → does.", au="u17-11-4-us"),
   mc("___ you work in a lab?", "___ you work in a lab?", ["Do", "Does", "Are"], 0, "you → do.", au="u17-11-5-us"),
   sec("17.12 — رتّب السؤال<br><span style='font-size:16px;font-weight:600'>Rewrite the questions, putting the words in the correct order</span>","المثال: go swimming / Jin / Does / on Fridays? → Does Jin go swimming on Fridays?"),
   mc("in New York? · live · you · Do", "Put in order: in New York? / live / you / Do", ["Do you live in New York?", "You do live in New York?", "Do live you in New York?"], 0, "Do + you + live …?", au="u17-12-1-uk"),
   mc("on a farm? · Does · work · she", "Put in order: on a farm? / Does / work / she", ["Does she work on a farm?", "She does work on a farm?", "Does work she on a farm?"], 0, "Does + she + work …?", au="u17-12-2-uk"),
   mc("get up · he · Does · at 5am · every day?", "Put in order: get up / he / Does / at 5am / every day?", ["Does he get up at 5am every day?", "Does he gets up at 5am every day?", "He does get up at 5am every day?"], 0, "Does + he + get up …?", au="u17-12-3-uk"),
   mc("come · Peru? · they · Do · from", "Put in order: come / Peru? / they / Do / from", ["Do they come from Peru?", "They do come from Peru?", "Do come they from Peru?"], 0, "Do + they + come from …?", au="u17-12-4-uk"),
   mc("work · Brad · Does · in the post office?", "Put in order: work / Brad / Does / in the post office?", ["Does Brad work in the post office?", "Does Brad works in the post office?", "Brad does work in the post office?"], 0, "Does + Brad + work …?", au="u17-12-5-uk"),
   sec("17.13 — حوّل لسؤال<br><span style='font-size:16px;font-weight:600'>Rewrite the sentences as questions</span>","المثال: Kim goes to work at 8am. → Does Kim go to work at 8am?"),
   mc("They live in New York City.", "Make a question: They live in New York City.", ["Do they live in New York City?", "Does they live in New York City?", "They live in New York City?"], 0, "they → do.", au="u17-13-1-uk"),
   mc("He works in a restaurant.", "Make a question: He works in a restaurant.", ["Does he work in a restaurant?", "Does he works in a restaurant?", "Do he work in a restaurant?"], 0, "does + work.", au="u17-13-2-uk"),
   mc("Lewis goes swimming on Fridays.", "Make a question: Lewis goes swimming on Fridays.", ["Does Lewis go swimming on Fridays?", "Does Lewis goes swimming on Fridays?", "Do Lewis go swimming on Fridays?"], 0, "does + go.", au="u17-13-3-uk"),
   mc("Marisha works with animals.", "Make a question: Marisha works with animals.", ["Does Marisha work with animals?", "Does Marisha works with animals?", "Do Marisha work with animals?"], 0, "does + work.", au="u17-13-4-uk"),
   sec("17.14 — قول بصوت عالي<br><span style='font-size:16px;font-weight:600'>Say the sentences out loud, filling in the gaps</span>","المثال: Do you play soccer on Fridays?"),
   mc("___ she go swimming on Tuesdays?", "___ she go swimming on Tuesdays?", ["Does", "Do", "Is"], 0, "she → does.", au="u17-14-1-us"),
   mc("___ you read the paper on Sundays?", "___ you read the paper on Sundays?", ["Do", "Does", "Are"], 0, "you → do.", au="u17-14-2-us"),
   mc("___ she work with animals?", "___ she work with animals?", ["Does", "Do", "Is"], 0, "she → does.", au="u17-14-3-us"),
   mc("___ they work on a construction site?", "___ they work on a construction site?", ["Do", "Does", "Are"], 0, "they → do.", au="u17-14-4-us"),
   sec("Checklist — الوحدة ١٧<br><span style='font-size:16px;font-weight:600'>Simple questions</span>","اتأكد إنك عرفت: سؤال بـ to be، وسؤال بـ do / does، وإزاي تسأل حد عن شغله وروتينه."),
   {"t":"end","teaser":"<div>خلصت الوحدة ١٧: بتسأل أسئلة بسيطة جوابها yes / no.</div>"},
]
open('assets/dk-lessons-u17.js','w').write("window.DK_LESSONS=window.DK_LESSONS||{};\nwindow.DK_LESSONS['dk-17']="+json.dumps(S,ensure_ascii=False)+";\n")
print('steps',len(S),'audio',len(add_audio(17)))
