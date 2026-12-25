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
S=[sec("الوحدة ١٦<br><span dir='ltr' style='display:inline-block'>More negatives</span><br><span style='font-size:16px;font-weight:600'>نفي تاني: don’t و doesn’t</span>",
       "مع باقي الأفعال بننفي بـ do not / does not، والاختصار don’t / doesn’t."),
   sec("16.1 — النفي في المضارع البسيط<br><span style='font-size:16px;font-weight:600'>Key language: present simple negative</span>","I / you / we / they → do not · he / she / it → does not، والفعل بيرجع لأصله."),
   rule("<div><b>I work outside.</b> → <b>I do not work outside.</b></div><div><b>He works inside.</b> → <b>He does not work inside.</b></div><div style='margin-top:6px'>الفعل الأساسي ما بيتغيرش بعد don’t / doesn’t.</div>"),
   learn('<div dir="ltr" style="font-size:20px"><b>I do not work outside. I work inside.</b><br><b>He does not work inside. He works outside.</b></div>','u16-1-uk'),
   mc("He ___ work inside.", "He ___ work inside.", ["does not", "do not", "not does"], 0, "he → does not، والفعل يفضل work."),
   sec("16.2 — أمثلة<br><span style='font-size:16px;font-weight:600'>Further examples</span>","نفس القاعدة مع have / start / live."),
   learn('<div dir="ltr"><b>You do not have a laptop.</b><br><b>He does not live in Los Angeles.</b><br><b>We do not start work at 8am.</b><br><b>The house does not have a backyard.</b></div>','u16-2-us'),
   mc("She ___ in Los Angeles.", "She ___ in Los Angeles.", ["does not live", "do not live", "does not lives"], 0, "does not + الفعل الأصلي."),
   mc("They ___ a laptop.", "They ___ a laptop.", ["do not have", "does not have", "do not has"], 0, "they → do not have."),
   mc("The house ___ a backyard.", "The house ___ a backyard.", ["does not have", "do not have", "does not has"], 0, "the house = it → does not have."),
   sec("16.3 — التكوين<br><span style='font-size:16px;font-weight:600'>How to form</span>","الفاعل + do/does + not + الفعل الأصلي + باقي الجملة."),
   rule("<div>I / You / We / They + <b>do not</b> + work + outside.</div><div>He / She / It + <b>does not</b> + work + outside.</div><div style='margin-top:6px'>بعد do / does الفعل بيرجع لأصله: works → work.</div>"),
   sec("16.4 — كمّل بـ do not / does not<br><span style='font-size:16px;font-weight:600'>Fill in the gaps using “do not” or “does not”</span>","المثال: She does not go to the gym on Thursdays."),
   mc("I ___ read the papers on Saturday.", "I ___ read the papers on Saturday.", ["do not", "does not", "not do"], 0, "I → do not.", au="u16-4-1-uk"),
   mc("The dog ___ eat fish.", "The dog ___ eat fish.", ["does not", "do not", "not does"], 0, "the dog = it → does not.", au="u16-4-2-uk"),
   mc("They ___ go to the theater often.", "They ___ go to the theater often.", ["do not", "does not", "not do"], 0, "they → do not.", au="u16-4-3-uk"),
   mc("Ben and I ___ live on a farm now.", "Ben and I ___ live on a farm now.", ["do not", "does not", "not do"], 0, "Ben and I = we → do not.", au="u16-4-4-uk"),
   mc("Theo ___ cycle to work.", "Theo ___ cycle to work.", ["does not", "do not", "not does"], 0, "Theo = he → does not.", au="u16-4-5-uk"),
   mc("You ___ work at Fabio’s café.", "You ___ work at Fabio’s café.", ["do not", "does not", "not do"], 0, "you → do not.", au="u16-4-6-uk"),
   mc("Claire ___ watch TV in the evening.", "Claire ___ watch TV in the evening.", ["does not", "do not", "not does"], 0, "Claire = she → does not.", au="u16-4-7-uk"),
   mc("We ___ play football at home.", "We ___ play football at home.", ["do not", "does not", "not do"], 0, "we → do not.", au="u16-4-8-uk"),
   mc("Pierre ___ wake up before noon.", "Pierre ___ wake up before noon.", ["does not", "do not", "not does"], 0, "Pierre = he → does not.", au="u16-4-9-uk"),
   sec("16.5 — اسمع Frank وجاوب<br><span style='font-size:16px;font-weight:600'>Listen to the audio and answer the questions</span>","من مفتاح الكتاب: ١ False · ٢ True · ٣ False · ٤ False"),
   mc("Frank gets up at 5am.", "Frank gets up at 5am.", ["False", "True"], 0, "مفتاح الكتاب: False.", au="u16-5-us"),
   mc("Frank has lunch at 1pm every day.", "Frank has lunch at 1pm every day.", ["True", "False"], 0, "مفتاح الكتاب: True."),
   mc("Frank goes swimming on Wednesday evening.", "Frank goes swimming on Wednesday evening.", ["False", "True"], 0, "مفتاح الكتاب: False."),
   mc("Frank watches TV every night before bed.", "Frank watches TV every night before bed.", ["False", "True"], 0, "مفتاح الكتاب: False."),
   sec("16.6 — الاختصار<br><span style='font-size:16px;font-weight:600'>Key language: contracted negatives</span>","do not = don’t · does not = doesn’t."),
   rule("<div><b>I do not work outside.</b> → <b>I don’t work outside.</b></div><div><b>He does not work outside.</b> → <b>He doesn’t work outside.</b></div>"),
   learn('<div dir="ltr" style="font-size:20px"><b>I don’t work outside.</b><br><b>He doesn’t work outside.</b></div>','u16-6-uk'),
   sec("16.7 — أمثلة الاختصار<br><span style='font-size:16px;font-weight:600'>Further examples: short forms</span>","don’t / doesn’t قبل الفعل الأصلي."),
   learn('<div dir="ltr"><b>You don’t play soccer.</b><br><b>We don’t want that cake.</b><br><b>She doesn’t speak English.</b><br><b>He doesn’t live near here.</b></div>','u16-7-us'),
   mc("She ___ speak English.", "She ___ speak English.", ["doesn’t", "don’t", "not"], 0, "she → doesn’t."),
   mc("You ___ play soccer.", "You ___ play soccer.", ["don’t", "doesn’t", "no"], 0, "you → don’t."),
   sec("16.8 — الجملة بثلاث طرق<br><span style='font-size:16px;font-weight:600'>Write each sentence three different ways</span>","موجب · do not · don’t. المثال: I get up at 7am. / I do not get up at 7am. / I don’t get up at 7am."),
   mc("We go to work every day. (negative, long form)", "Make it negative (long form): We go to work every day.", ["We do not go to work every day.", "We does not go to work every day.", "We not go to work every day."], 0, "we → do not.", au="u16-8-1-uk"),
   mc("He watches TV in the evening. (negative, short form)", "Make it negative (short form): He watches TV in the evening.", ["He doesn’t watch TV in the evening.", "He don’t watch TV in the evening.", "He doesn’t watches TV in the evening."], 0, "doesn’t + watch."),
   mc("You work in an office. (negative, short form)", "Make it negative (short form): You work in an office.", ["You don’t work in an office.", "You doesn’t work in an office.", "You don’t works in an office."], 0, "you → don’t."),
   mc("They play tennis. (negative, long form)", "Make it negative (long form): They play tennis.", ["They do not play tennis.", "They does not play tennis.", "They not play tennis."], 0, "they → do not."),
   mc("She works with children. (negative, long form)", "Make it negative (long form): She works with children.", ["She does not work with children.", "She do not work with children.", "She does not works with children."], 0, "does not + work."),
   sec("16.9 — صحّح الغلط<br><span style='font-size:16px;font-weight:600'>Rewrite the sentences, correcting the errors</span>","المثال: He don’t play soccer → He doesn’t play soccer."),
   mc("We doesn’t work with animals.", "Fix it: We doesn’t work with animals.", ["We don’t work with animals.", "We doesn’t works with animals.", "We not work with animals."], 0, "we → don’t.", au="u16-9-1-us"),
   mc("I doesn’t eat chocolate.", "Fix it: I doesn’t eat chocolate.", ["I don’t eat chocolate.", "I doesn’t eats chocolate.", "I not eat chocolate."], 0, "I → don’t.", au="u16-9-2-us"),
   mc("Sandy don’t work in a hairdresser’s.", "Fix it: Sandy don’t work in a hairdresser’s.", ["Sandy doesn’t work in a hairdresser’s.", "Sandy don’t works in a hairdresser’s.", "Sandy not work in a hairdresser’s."], 0, "Sandy = she → doesn’t.", au="u16-9-3-us"),
   mc("Melanie and Cris doesn’t have a car.", "Fix it: Melanie and Cris doesn’t have a car.", ["Melanie and Cris don’t have a car.", "Melanie and Cris doesn’t has a car.", "Melanie and Cris not have a car."], 0, "they → don’t.", au="u16-9-4-us"),
   mc("They doesn’t live in Park Road now.", "Fix it: They doesn’t live in Park Road now.", ["They don’t live in Park Road now.", "They doesn’t lives in Park Road now.", "They not live in Park Road now."], 0, "they → don’t.", au="u16-9-5-us"),
   mc("We doesn’t watch Hollywood movies.", "Fix it: We doesn’t watch Hollywood movies.", ["We don’t watch Hollywood movies.", "We doesn’t watches Hollywood movies.", "We not watch Hollywood movies."], 0, "we → don’t.", au="u16-9-6-us"),
   mc("She don’t drive a taxi.", "Fix it: She don’t drive a taxi.", ["She doesn’t drive a taxi.", "She don’t drives a taxi.", "She not drive a taxi."], 0, "she → doesn’t.", au="u16-9-7-us"),
   sec("16.10 — ١٢ جملة من الجدول<br><span style='font-size:16px;font-weight:600'>Use the chart to create 12 correct sentences and say them out loud</span>","I / You / We + don’t · Meg + doesn’t، وبعدها work outside · have a bicycle · play tennis."),
   rule("<div>I don’t work outside. · I don’t have a bicycle. · I don’t play tennis.</div><div>You don’t … · We don’t … · Meg doesn’t work outside / have a bicycle / play tennis.</div>"),
   mc("Meg / not / work outside", "Make it negative: Meg / work outside", ["Meg doesn’t work outside.", "Meg don’t work outside.", "Meg doesn’t works outside."], 0, "Meg → doesn’t.", au="u16-10-uk"),
   mc("We / not / have a bicycle", "Make it negative: We / have a bicycle", ["We don’t have a bicycle.", "We doesn’t have a bicycle.", "We don’t has a bicycle."], 0, "we → don’t."),
   mc("I / not / play tennis", "Make it negative: I / play tennis", ["I don’t play tennis.", "I doesn’t play tennis.", "I not play tennis."], 0, "I → don’t."),
   sec("16.11 — اقرا المقال وجاوب<br><span style='font-size:16px;font-weight:600'>Read the article and answer the questions</span>","من مفتاح الكتاب: ١ Kim · ٢ Selma · ٣ Chiyo · ٤ Maria · ٥ Selma"),
   mc("Who works outside?", "Who works outside?", ["Kim", "Maria", "Chiyo", "Selma"], 0, "مفتاح الكتاب: Kim."),
   mc("Who doesn’t eat lunch?", "Who doesn’t eat lunch?", ["Selma", "Kim", "Maria", "Chiyo"], 0, "مفتاح الكتاب: Selma."),
   mc("Who doesn’t work on Thursday?", "Who doesn’t work on Thursday?", ["Chiyo", "Kim", "Maria", "Selma"], 0, "مفتاح الكتاب: Chiyo."),
   mc("Who goes to the gym?", "Who goes to the gym?", ["Maria", "Kim", "Chiyo", "Selma"], 0, "مفتاح الكتاب: Maria."),
   mc("Who doesn’t work in the morning?", "Who doesn’t work in the morning?", ["Selma", "Maria", "Kim", "Chiyo"], 0, "مفتاح الكتاب: Selma."),
   sec("Checklist — الوحدة ١٦<br><span style='font-size:16px;font-weight:600'>More negatives</span>","اتأكد إنك عرفت: don’t / doesn’t، والفعل بيرجع لأصله، وإزاي تقول إنت مش بتعمل إيه."),
   {"t":"end","teaser":"<div>خلصت الوحدة ١٦: بتنفي بأي فعل في المضارع البسيط.</div>"},
]
open('assets/dk-lessons-u16.js','w').write("window.DK_LESSONS=window.DK_LESSONS||{};\nwindow.DK_LESSONS['dk-16']="+json.dumps(S,ensure_ascii=False)+";\n")
print('steps',len(S),'audio',len(add_audio(16)))
