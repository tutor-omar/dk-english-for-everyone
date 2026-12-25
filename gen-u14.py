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
DAYS=[("Monday","الاتنين","monday"),("Tuesday","التلات","tuesday"),("Wednesday","الأربع","wednesday"),
      ("Thursday","الخميس","thursday"),("Friday","الجمعة","friday"),("Saturday","السبت","saturday"),
      ("Sunday","الحد","sunday"),("weekend","الويك إند (السبت والحد)","weekend")]
ACT=[("go to the gym","أروح الجيم","gotothegym"),("go swimming","أروح أعوم","goswimming"),
     ("play tennis","ألعب تنس","playtennis"),("play soccer","ألعب كورة","playsoccer"),
     ("read the newspaper","أقرا الجرنان","readthenewspaper"),("take a bath","أعمل حمام ماية","takeabath")]
FREQ=[("once a week","مرة في الأسبوع","onceaweek"),("twice a week","مرتين في الأسبوع","twiceaweek"),
      ("three times a week","٣ مرات في الأسبوع","threetimesaweek"),("every day","كل يوم","everyday")]
S=[sec("الوحدة ١٤<br><span dir='ltr' style='display:inline-block'>Describing your week</span><br><span style='font-size:16px;font-weight:600'>احكي أسبوعك</span>",
       "أيام الأسبوع، وحروف الجر اللي قبلها، وإزاي تقول بتعمل الحاجة كام مرة."),
   sec("14.1 — أيام الأسبوع<br><span style='font-size:16px;font-weight:600'>Vocabulary: days of the week</span>","٧ أيام + الويك إند، والصوت من الكتاب.")]
for en,ar,key in DAYS:
    S.append(learn('<div dir="ltr" style="font-size:22px"><b>%s</b></div><div style="font-size:17px;margin-top:6px">%s</div>'%(en,ar),'u14-1-%s-uk'%key))

S += [
 sec("14.2 — on و from … to<br><span style='font-size:16px;font-weight:600'>Prepositions and days of the week</span>","قبل اليوم بنحط on."),
 rule("<div><b>I go to work on Mondays.</b> (كل يوم تنين)</div><div><b>I work from Monday to Friday.</b> (من التنين للجمعة)</div><div><b>I watch TV on the weekend.</b> (أمريكي) · <b>at the weekend</b> (بريطاني)</div><div style='margin-top:6px'>on + اليوم · from … to … = من … لـ …</div>"),
 learn('<div dir="ltr"><b>I go to work on Mondays.</b><br><b>I work from Monday to Friday.</b><br><b>I watch TV on the weekend.</b></div>','u14-2-usuk'),
 mc("I work ___ Monday to Friday.", "I work ___ Monday to Friday.", ["from", "on", "at"], 0, "من … لـ … = from … to …"),
 mc("I go to work ___ Mondays.", "I go to work ___ Mondays.", ["on", "in", "at"], 0, "on + اليوم."),
 mc("She watches TV ___ the weekend.", "She watches TV ___ the weekend.", ["on", "from", "to"], 0, "on the weekend (أمريكي) / at the weekend (بريطاني)."),
 sec("14.3 — كمّل الجملة<br><span style='font-size:16px;font-weight:600'>Fill in the gaps to complete the sentences</span>","المثال: Sharon wakes up at 5am on Mondays."),
 mc("We eat lunch at 3pm ___ the weekend.", "We eat lunch at 3pm ___ the weekend.", ["on", "from", "to"], 0, "on + the weekend.", au="u14-3-1-usuk"),
 mc("She goes to bed at 1am ___ the weekend.", "She goes to bed at 1am ___ the weekend.", ["on", "at", "from"], 0, "on the weekend.", au="u14-3-2-usuk"),
 mc("I go to work ___ Monday ___ Wednesday.", "I go to work ___ Monday ___ Wednesday.", ["from / to", "on / to", "from / on"], 0, "from Monday to Wednesday.", au="u14-3-3-uk"),
 mc("They eat dinner at 9pm ___ the weekend.", "They eat dinner at 9pm ___ the weekend.", ["on", "in", "from"], 0, "on the weekend.", au="u14-3-4-usuk"),
 mc("We finish work at 3pm ___ Fridays.", "We finish work at 3pm ___ Fridays.", ["on", "from", "at"], 0, "on Fridays.", au="u14-3-5-uk"),
 mc("I eat breakfast at work ___ Mondays.", "I eat breakfast at work ___ Mondays.", ["on", "to", "at"], 0, "on Mondays.", au="u14-3-6-uk"),
 sec("14.4 — أنشطة<br><span style='font-size:16px;font-weight:600'>Vocabulary: activities</span>","٦ أنشطة، والصوت من الكتاب."),
]
for en,ar,key in ACT:
    S.append(learn('<div dir="ltr" style="font-size:21px"><b>%s</b></div><div style="font-size:17px;margin-top:6px">%s</div>'%(en,ar),'u14-4-%s-us'%key))

S += [
 sec("14.5 — كمّل بالفعل والنشاط<br><span style='font-size:16px;font-weight:600'>Fill in the gaps to complete the sentences</span>","المثال: She plays tennis on Mondays."),
 mc("He ___ on Tuesdays and Fridays.", "He ___ on Tuesdays and Fridays.", ["goes to the gym", "go to the gym", "goes the gym"], 0, "he → goes to the gym.", au="u14-5-1-uk"),
 mc("They ___ on Thursdays.", "They ___ on Thursdays.", ["go swimming", "goes swimming", "go to swimming"], 0, "they → go swimming.", au="u14-5-2-uk"),
 mc("He ___ on Wednesdays.", "He ___ on Wednesdays.", ["plays soccer", "play soccer", "plays the soccer"], 0, "he → plays soccer.", au="u14-5-3-uk"),
 mc("I ___ on the weekend.", "I ___ on the weekend.", ["take a bath", "takes a bath", "take bath"], 0, "I → take a bath.", au="u14-5-4-uk"),
 mc("You ___ on Saturdays.", "You ___ on Saturdays.", ["read the newspaper", "reads the newspaper", "read newspaper"], 0, "you → read.", au="u14-5-5-uk"),
 sec("14.6 — قول بصوت عالي<br><span style='font-size:16px;font-weight:600'>Say the sentences out loud, filling in the gaps</span>","المثال: I play tennis on Wednesdays."),
 mc("I watch TV ___ Sundays.", "I watch TV ___ Sundays.", ["on", "at", "from"], 0, "on + اليوم.", au="u14-6-1-us"),
 mc("I take a bath ___ 7pm every day.", "I take a bath ___ 7pm every day.", ["at", "on", "in"], 0, "at + الساعة.", au="u14-6-2-us"),
 mc("I go to bed ___ 10 o’clock ___ Sundays.", "I go to bed ___ 10 o’clock ___ Sundays.", ["at / on", "on / at", "at / in"], 0, "at للساعة، on لليوم.", au="u14-6-3-us"),
 mc("I get up ___ 8am ___ Monday to Friday.", "I get up ___ 8am ___ Monday to Friday.", ["at / from", "on / from", "at / on"], 0, "at للساعة، from … to … للأيام.", au="u14-6-4-us"),
 sec("14.7 — كام مرة؟<br><span style='font-size:16px;font-weight:600'>Vocabulary: frequency phrases</span>","عبارات التكرار، والصوت من الكتاب."),
]
for en,ar,key in FREQ:
    S.append(learn('<div dir="ltr" style="font-size:21px"><b>%s</b></div><div style="font-size:17px;margin-top:6px">%s</div>'%(en,ar),'u14-7-%s-us'%key))

S += [
 sec("14.8 — مكان عبارة التكرار<br><span style='font-size:16px;font-weight:600'>How to form</span>","في آخر الجملة."),
 rule("<div><b>I go to the gym twice a week.</b></div><div>الجملة الأول، وبعدها عبارة التكرار في الآخر.</div>"),
 sec("14.9 — أمثلة<br><span style='font-size:16px;font-weight:600'>Further examples</span>","نفس الفكرة بأرقام مختلفة."),
 learn('<div dir="ltr"><b>He goes to work three times a week.</b><br><b>She goes swimming four times a week.</b><br><b>We eat dinner at 7:30pm every day.</b><br><b>They watch TV five times a week.</b></div>','u14-9-uk'),
 mc("She goes swimming ___ a week.", "She goes swimming ___ a week.", ["four times", "four time", "four"], 0, "أربع مرات = four times."),
 mc("They watch TV ___ a week.", "They watch TV ___ a week.", ["five times", "five time", "fives times"], 0, "خمس مرات = five times."),
 sec("14.10 — اسمع وجاوب<br><span style='font-size:16px;font-weight:600'>Listen to the audio and answer the questions</span>","من مفتاح الكتاب ص١٧٤: ١ True · ٢ False · ٣ True · ٤ False · ٥ True"),
 mc("Fred works from 8am to 6pm five times a week.", "Fred works from 8am to 6pm five times a week.", ["True", "False"], 0, "مفتاح الكتاب: True.", au="u14-10-1-uk"),
 mc("Scott has dinner at 6am.", "Scott has dinner at 6am.", ["False", "True"], 0, "مفتاح الكتاب: False.", au="u14-10-2-uk"),
 mc("Linda has a shower every morning.", "Linda has a shower every morning.", ["True", "False"], 0, "مفتاح الكتاب: True.", au="u14-10-3-uk"),
 mc("Jennifer watches TV on the weekend.", "Jennifer watches TV on the weekend.", ["False", "True"], 0, "مفتاح الكتاب: False.", au="u14-10-4-uk"),
 mc("Tim’s daughter goes to bed at 7:30pm on Sundays.", "Tim’s daughter goes to bed at 7:30pm on Sundays.", ["True", "False"], 0, "مفتاح الكتاب: True.", au="u14-10-5-uk"),
 sec("14.11 — رتّب الكلمات<br><span style='font-size:16px;font-weight:600'>Put the words in order</span>","المثال: every day / a shower / has / He → He has a shower every day."),
 mc("get up · five days · I · at 6am · a week", "Put in order: get up / five days / I / at 6am / a week", ["I get up at 6am five days a week.", "I get up five days at 6am a week.", "I at 6am get up five days a week."], 0, "I + get up + at 6am + five days a week.", au="u14-11-1-us"),
 mc("every · day. · They · at 11pm · go to bed", "Put in order: every / day / They / at 11pm / go to bed", ["They go to bed at 11pm every day.", "They go to bed every day at 11pm.", "They at 11pm go to bed every day."], 0, "They + go to bed + at 11pm + every day.", au="u14-11-2-us"),
 mc("plays · soccer · Sarah · twice a week", "Put in order: plays / soccer / Sarah / twice a week", ["Sarah plays soccer twice a week.", "Sarah plays twice a week soccer.", "Sarah soccer plays twice a week."], 0, "Sarah + plays soccer + twice a week.", au="u14-11-3-us"),
 mc("once · his clothes · a week · washes · Jamie", "Put in order: once / his clothes / a week / washes / Jamie", ["Jamie washes his clothes once a week.", "Jamie washes once a week his clothes.", "Jamie once a week washes his clothes."], 0, "Jamie + washes his clothes + once a week.", au="u14-11-4-us"),
 sec("14.12 — قول بصوت عالي<br><span style='font-size:16px;font-weight:600'>Say the sentences out loud, filling in the gaps</span>","المثال: Tom reads the newspaper on Sundays."),
 mc("We get up ___ 7am five times a week.", "We get up ___ 7am five times a week.", ["at", "on", "from"], 0, "at + الساعة.", au="u14-12-1-uk"),
 mc("They go to work ___ Monday to Friday.", "They go to work ___ Monday to Friday.", ["from", "on", "at"], 0, "from … to …", au="u14-12-2-uk"),
 mc("Linda washes her face ___ day.", "Linda washes her face ___ day.", ["every", "all", "each of"], 0, "every day.", au="u14-12-3-uk"),
 mc("Colin sleeps ___ 11pm ___ 6am.", "Colin sleeps ___ 11pm ___ 6am.", ["from / to", "at / to", "from / at"], 0, "from 11pm to 6am.", au="u14-12-4-uk"),
 sec("Checklist — الوحدة ١٤<br><span style='font-size:16px;font-weight:600'>Describing your week</span>",
     "اتأكد إنك عرفت: أيام الأسبوع، on / from … to، وعبارات التكرار."),
 {"t":"end","teaser":"<div>خلصت الوحدة ١٤: تحكي أسبوعك وتقول بتعمل كل حاجة كام مرة.</div>"},
]
open('assets/dk-lessons-u14.js','w').write("window.DK_LESSONS=window.DK_LESSONS||{};\nwindow.DK_LESSONS['dk-14']="+json.dumps(S,ensure_ascii=False)+";\n")
print('steps',len(S),'audio',len(add_audio(14)))
