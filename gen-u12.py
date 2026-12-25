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

ROUT=[("wake up","أصحى وأفتح عيني","wakeup"),("get up","أقوم من السرير","getup"),
 ("take a shower (US)<br>have a shower (UK)","أستحم","takeashower"),("take a bath (US)<br>have a bath (UK)","أعمل حمام ماية","takeabath"),
 ("brush your hair","أمشّط شعري","brushyourhair"),("have breakfast / eat breakfast","أفطر","havebreakfast"),
 ("go to work","أروح الشغل","gotowork"),("go to school","أروح المدرسة","gotoschool"),
 ("buy groceries","أشتري طلبات البيت","buygroceries"),("go home","أروح البيت","gohome"),
 ("cook dinner","أطبخ العشا","cookdinner"),("have dinner / eat dinner","أتعشى","havedinner"),
 ("iron a shirt","أكوي قميص","ironashirt"),("get dressed","ألبس هدومي","getdressed"),
 ("brush your teeth","أنظّف سناني","brushyourteeth"),("wash your face","أغسل وشي","washyourface"),
 ("start work","أبدأ الشغل","startwork"),("have lunch / eat lunch","أتغدى","havelunch"),
 ("finish work","أخلّص الشغل","finishwork"),("leave work","أمشي من الشغل","leavework"),
 ("clear the table","أفضّي السفرة","clearthetable"),("do the dishes (US)<br>wash the dishes (UK)","أغسل المواعين","dothedishes"),
 ("walk the dog","أفسّح الكلب","walkthedog"),("go to bed","أروح أنام","gotobed")]
DAY=[("day","نهار","day"),("night","ليل","night"),("dawn","الفجر","dawn"),("morning","الصبح","morning"),
 ("afternoon","بعد الضهر","afternoon"),("dusk","المغرب (وقت الغروب)","dusk"),("evening","المسا","evening"),("late evening","بالليل متأخر","lateevening")]

S=[sec("الوحدة ١٢<br><span dir='ltr' style='display:inline-block'>Vocabulary</span><br><span style='font-size:16px;font-weight:600'>روتين اليوم وأوقات اليوم</span>",
       "الوحدة دي كلمات: ٢٤ حاجة بتعملها كل يوم، و٨ أوقات في اليوم. اسمع كل واحدة من الكتاب."),
   sec("12.1 — روتين اليوم<br><span style='font-size:16px;font-weight:600'>Daily routines</span>","٢٤ عبارة، كارت لكل واحدة.")]
for en, ar, key in ROUT:
    S.append(learn('<div dir="ltr" style="font-size:21px"><b>%s</b></div><div style="font-size:17px;margin-top:6px">%s</div>'%(en,ar),'u12-1-%s-uk'%key))

S += [
 sec("أسئلة على الروتين<br><span style='font-size:16px;font-weight:600'>Check yourself</span>","٦ أسئلة."),
 mc("لما تصحى الصبح وتفتح عينيك تعمل إيه؟","When you open your eyes in the morning, you…",["wake up","get up","go to bed"],0,"wake up = تصحى، get up = تقوم."),
 mc("بعد ما تصحى، بتنزل من السرير و…","After you wake up, you…",["get up","wake up","go home"],0,"get up = تقوم من السرير."),
 mc("قبل ما تخرج الصبح بتعمل إيه في الحمام؟","Before you go out, in the bathroom you…",["brush your teeth","brush your hair","cook dinner"],0,"brush your teeth = تنظّف سنانك."),
 mc("بعد ما تخلص شغل بترجع البيت إزاي؟","After work you…",["go home","go to work","start work"],0,"go home = تروح البيت."),
 mc("بالليل قبل ما تنام بتعمل إيه في المطبخ؟","At night, before bed, in the kitchen you…",["do the dishes","go to bed","wake up"],0,"do the dishes / wash the dishes."),
 mc("قبل ما تنام على طول؟","Just before you sleep you…",["go to bed","get up","leave work"],0,"go to bed = تروح تنام."),
 sec("12.2 — أوقات اليوم<br><span style='font-size:16px;font-weight:600'>Times of the day</span>","٨ أوقات، والصوت من الكتاب."),
]
for en, ar, key in DAY:
    S.append(learn('<div dir="ltr" style="font-size:22px"><b>%s</b></div><div style="font-size:17px;margin-top:6px">%s</div>'%(en,ar),'u12-2-%s-uk'%key))

S += [
 rule("<div><b>ترتيب اليوم</b></div><div>dawn (الفجر) → morning (الصبح) → afternoon (بعد الضهر) → dusk (المغرب) → evening (المسا) → late evening (بالليل متأخر) → night (ليل) → day (نهار)</div>"),
 mc("بعد الضهر اسمه؟","After noon is called…",["afternoon","morning","dusk"],0,"afternoon = بعد الضهر."),
 mc("وقت الغروب؟","The time the sun goes down is…",["dusk","dawn","noon"],0,"dusk = المغرب."),
 mc("قبل طلوع الشمس؟","Before the sun comes up is…",["dawn","dusk","evening"],0,"dawn = الفجر."),
 sec("Checklist — الوحدة ١٢<br><span style='font-size:16px;font-weight:600'>Daily routines and times of day</span>",
     "اتأكد إنك عرفت ٢٤ عبارة روتين و٨ أوقات في اليوم."),
 {"t":"end","teaser":"<div>خلصت الوحدة ١٢: تحكي يومك من الصبح لبالليل بالكلمات الصح.</div>"},
]
open('assets/dk-lessons-u12.js','w').write("window.DK_LESSONS=window.DK_LESSONS||{};\nwindow.DK_LESSONS['dk-12']="+json.dumps(S,ensure_ascii=False)+";\n")
print('steps',len(S),'audio',len(add_audio(12)))
