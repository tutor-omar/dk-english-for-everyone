# -*- coding: utf-8 -*-
import re, json, os
def wrap(s):
    s=s.replace('<bdi>','').replace('</bdi>','')
    s=re.sub(r'«([^«»]{1,40})»', lambda m:'<span dir="ltr" style="unicode-bidi:isolate;display:inline-block">«'+m.group(1)+'»</span>', s)
    out=[]
    for p in re.split(r'(<[^>]+>)',s):
        if p.startswith('<'): out.append(p); continue
        out.append(re.sub(r"[A-Za-z\u201c][A-Za-z0-9'\u2019\u201c\u201d\.\-]*(?:[\s,\.;:!?/]+[A-Za-z\u201c][A-Za-z0-9'\u2019\u201c\u201d\.\-]*)*[\?\.!,:;\u201d]?", lambda m:'<span dir="ltr" style="unicode-bidi:isolate;display:inline-block">'+m.group(0)+'</span>', p))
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
    p='assets/dk-audio.js'; s=open(p).read()
    if '"u%d-'%unit in s: print('audio already present for unit',unit); return ent
    i=s.find('{audio:{')+len('{audio:{')
    s=s[:i]+','.join('"%s": "%s"'%(k,v) for k,v in ent.items())+', '+s[i:]
    open(p,'w').write(s); return ent
def sec(h,sub): return {"t":"section","h":wrap(h),"sub":wrap(sub)}
def learn(h,a): return {"t":"learn","h":wrap(h),"a":a}
def rule(h): return {"t":"rule","h":h}
def img(f,w=320): return '<img loading="lazy" src="assets/img/%s" alt="" style="display:block;width:100%%;max-width:%dpx;margin:0 auto 10px;border-radius:12px">'%(f,w)
def mc(q_ar,q_en,opts,ans,hint,au=None):
    m=re.match(r'^([\u0660-\u0669]+)\)\s*',q_ar)
    if m:
        num=m.group(1).translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789'))
        q_en=num+') '+q_en; q_ar=''
    q = '<div class="bi-qe" dir="ltr">%s</div>'%q_en if (not q_ar.strip() or q_ar.strip()==q_en.strip()) else '<div class="bi-qe" dir="ltr">%s</div> <div class="bi-qa" dir="rtl">%s</div>'%(q_en,wrap(q_ar))
    d={"t":"mc","q":q,"opts":['<span class="bi-oe" dir="ltr">%s</span>'%x for x in opts],"ans":ans,"hint":wrap(hint),
       "ex":["صح: <b>%s</b>."%opts[ans],"غلط: الصح <b>%s</b>."%opts[ans],"غلط: الصح <b>%s</b>."%opts[ans]]}
    if au: d["au"]=au
    return d
H_BECAUSE="«because» بتربط السبب بالنتيجة. حدّد الجزء اللي بيقول «ليه» — ده اللي بياخد because، والجزء التاني هو النتيجة."
H_LISTEN2="اسمع الجملة كلها: الجزء الأول بيقول الحاجة، واللي بعد because بيقول السبب. ركّز على السبب مش على الاسم."
S=[
sec("الوحدة ٢٦<br>Giving reasons<br><span style='font-size:16px;font-weight:600'>إزاي تقول السبب بـ because</span>",
    "«because» معناها «لأن». بتربط الجملة الأساسية بالسبب اللي وراها، وبترد كمان على سؤال «Why?»."),
sec("26.1 — استخدام «because»<br><span style='font-size:16px;font-weight:600'>Key language: using “because” (صفحة ٩٨)</span>","الجملة الأساسية الأول، وبعدها because، وبعدها السبب."),
rule(wrap("<div><b>I live in the countryside because it’s beautiful.</b></div><div style='margin-top:6px'>«I live in the countryside» = الجملة الأساسية. «it’s beautiful» = السبب. because بتقف بينهم.")),
learn('<div dir="ltr" style="font-size:19px;line-height:1.8"><b>I live in the countryside because it’s beautiful.</b></div>','u26-1-us'),
mc("اختار الكلمة الصح:","The nurse is busy ___ there are lots of patients.",["because","but"],0,H_BECAUSE),
mc("اختار الكلمة الصح:","I like this town ___ it’s quiet.",["because","and"],0,H_BECAUSE),
mc("اختار الجملة الصح:","Why do you live here?",["I live here because it’s beautiful.","Because I live here it’s beautiful."],0,H_BECAUSE),
sec("26.2 — أمثلة تانية<br><span style='font-size:16px;font-weight:600'>Further examples using “because” (صفحة ٩٨)</span>","نفس التركيب مع أماكن وأشخاص مختلفين."),
learn('<div dir="ltr" style="font-size:17px;line-height:1.9"><b>It’s a noisy town because there are lots of cars.</b><br><b>My village is quiet because there are only a few families here.</b><br><b>The nurse is busy because there are lots of patients.</b></div>','u26-2-us'),
mc("كمّل بالسبب الصح:","It’s a noisy town because ___.",["there are lots of cars.","there are only a few cars."],0,H_BECAUSE),
mc("كمّل بالسبب الصح:","My village is quiet because ___.",["there are only a few families here.","there are lots of families here."],0,H_BECAUSE),
mc("كمّل بالسبب الصح:","The nurse is busy because ___.",["there are lots of patients.","there aren’t any patients."],0,H_BECAUSE),
sec("26.3 — اسمع وأجب<br><span style='font-size:16px;font-weight:600'>Listen to the audio and answer the questions (صفحة ٩٨)</span>","سبع جمل، كل واحدة فيها سبب. اسمع واختار الإجابة الصح."),
rule(wrap("<div>كل حد بيتكلم بيقول هو ساكن فين أو بيشتغل إيه، وبعدها السبب بـ<b>because</b>.</div><div style='margin-top:6px'>المثال: <b>Ben</b> بيروح المطعم عشان صحبه هو الشيف — <b>his friend is the chef</b>.</div>")),
mc("","Example: Ben goes to the restaurant because…",["his friend is the chef.","it is near home."],0,H_LISTEN2,"u26-3-eg-uk"),
mc("١)","Jacob lives in Newport because his family…",["lives there.","lives far away."],0,H_LISTEN2,"u26-3-1-us"),
mc("٢)","Marina works outside because…",["she’s a farmer.","she’s a gardener."],0,H_LISTEN2,"u26-3-2-uk"),
mc("٣)","Lin gets up at 6 a.m. because she…",["goes swimming.","goes running."],0,H_LISTEN2,"u26-3-3-uk"),
mc("٤)","Ho uses his laptop because…",["it’s new.","it’s old."],0,H_LISTEN2,"u26-3-4-us"),
mc("٥)","Pablo is a doctor because he is good…",["with people.","with children."],0,H_LISTEN2,"u26-3-5-uk"),
mc("٦)","Annie goes to Boston because…",["her aunt lives there.","she’s a chef."],0,H_LISTEN2,"u26-3-6-us"),
mc("٧)","The countryside is quiet because there aren’t…",["lots of people.","lots of animals."],0,H_LISTEN2,"u26-3-7-us"),
sec("26.4 — كمّل الجمَل من اللوحة<br><span style='font-size:16px;font-weight:600'>Fill in the gaps using the phrases in the panel (صفحة ٩٩)</span>","اللوحة فيها تمانية عبارات — كل واحدة بتستخدم مرة واحدة."),
rule(wrap("<div style='direction:rtl;background:#fff;border-radius:12px;padding:12px;color:#0b3a5b'><b>I’m a gardener · we’re teachers · I’m an actor · you’re busy · she’s a farmer · they’re students · it’s quiet · she’s a receptionist</b></div><div style='margin-top:8px'>الجملة قبل because بتقول الحاجة، والعبارة بعدها لازم تشرح السبب. شوف الفاعل: هو ولا هي ولا هم ولا أنت؟ العبارة لازم تطابق الفاعل.</div>")),
mc("","Example: I work in a theater because ___.",["I’m an actor.","she’s a receptionist."],0,H_BECAUSE,"u26-4-eg-uk"),
mc("١)","She lives on a farm because ___.",["she’s a farmer.","she’s a receptionist."],0,H_BECAUSE,"u26-4-1-uk"),
mc("٢)","She works in a hotel because ___.",["she’s a receptionist.","she’s a farmer."],0,H_BECAUSE,"u26-4-2-uk"),
mc("٣)","They get up late because ___.",["they’re students.","we’re teachers."],0,H_BECAUSE,"u26-4-3-uk"),
mc("٤)","We work with children because ___.",["we’re teachers.","they’re students."],0,H_BECAUSE,"u26-4-4-uk"),
mc("٥)","You don’t eat lunch because ___.",["you’re busy.","it’s quiet."],0,H_BECAUSE,"u26-4-5-uk"),
mc("٦)","I work outside because ___.",["I’m a gardener.","I’m an actor."],0,H_BECAUSE,"u26-4-6-uk"),
mc("٧)","My parents go to the countryside because ___.",["it’s quiet.","you’re busy."],0,H_BECAUSE,"u26-4-7-uk"),
sec("مراجعة الوحدات ٢١–٢٦<br><span style='font-size:16px;font-weight:600'>Review the English you have learned in units 21–26 (صفحة ٩٩)</span>","الجدول في آخر الصفحة بيجمع اللي اتعلمته من ٢١ لـ٢٦. جرّب الأسئلة دي."),
mc("اختار الجملة الصح:","___ a hospital. There are three hospitals.",["There is","There are"],0,"«There is» للمفرد، و«There are» للجمع. شوف الاسم اللي بعدها."),
mc("اختار الجملة الصح:","Are there ___ hotels?",["any","some"],0,"في السؤال بنستخدم «any»، وفي الإجابة الموجبة «some»."),
mc("اختار الجملة الصح:","There’s a library ___ a restaurant.",["and","but"],0,"لو الاتنين موجودين بنربط بـand، ولو واحدة موجودة والتانية لأ بنربط بـbut."),
mc("اختار الجملة الصح:","She is a ___ woman.",["busy","busy woman"],0,"الصفة بتيجي قبل الاسم اللي بتوصفه، والاسم بيتكتب مرة واحدة."),
]
for _c in S:
    if _c.get('t')=='mc' and _c.get('opts') and all(re.match(r'^<span[^>]*>[A-F]\) ', _o) for _o in _c['opts']): _c['ns']=1
open('assets/dk-lessons-u26.js','w').write("window.DK_LESSONS=window.DK_LESSONS||{};\nwindow.DK_LESSONS['dk-26']="+json.dumps(S,ensure_ascii=False)+";\n")
ent=add_audio(26)
used=set()
def collect(o):
    if isinstance(o,dict):
        for k,v in o.items():
            if k=='a' and isinstance(v,str) and v.startswith('u26-'): used.add(v)
            if k=='au' and isinstance(v,str): used.add(v)
            collect(v)
    elif isinstance(o,list):
        for v in o: collect(v)
collect(S)
print('cards',len(S),'audio entries',len(ent),'used',len(used))
print('missing',[k for k in used if k not in ent])
print('unused',[k for k in ent if k not in used])
