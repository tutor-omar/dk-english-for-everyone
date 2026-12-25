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
H_BE="بص على أول كلمة في السؤال، وابدأ جوابك بنفس نوعها. متغيّرش نوع الكلمة بين السؤال والجواب، ومش بنعيد باقي الجملة."
H_DO="السؤال بيبدأ بفعل مساعد؟ يبقى الجواب كمان بفعل مساعد من نفس النوع، ومش بنعيد الفعل الأساسي."
S=[sec("الوحدة ١٨<br><span dir='ltr' style='display:inline-block'>Answering questions</span><br><span style='font-size:16px;font-weight:600'>الرد على الأسئلة</span>",
       "إزاي ترد رد قصير: Yes, I am. · No, he doesn’t. من غير ما تعيد الجملة كلها."),
   sec("18.1 — ردود قصيرة<br><span style='font-size:16px;font-weight:600'>Key language: short answers</span>","الجواب بياخد نفس الفعل اللي بدأ بيه السؤال."),
   rule("<div><b>Are you a doctor?</b> → <b>Yes, I am.</b> / <b>No, I’m not.</b></div><div><b>Do you work in an office?</b> → <b>Yes, I do.</b> / <b>No, I don’t.</b></div><div style='margin-top:6px'>مش بنعيد باقي الجملة، هو مفهوم ضمنًا.</div>"),
   learn('<div dir="ltr" style="font-size:19px"><b>Are you a doctor? — Yes, I am. / No, I’m not.</b><br><b>Do you work in an office? — Yes, I do. / No, I don’t.</b></div>','u18-1-usuk'),
   mc("Is he a teacher?", "Is he a teacher?", ["Yes, he is.", "Yes, he does.", "Yes, he’s a teacher."], 0, H_BE),
   mc("Do you like coffee?", "Do you like coffee?", ["Yes, I do.", "Yes, I am.", "Yes, I like."], 0, H_DO),
   sec("18.2 — أمثلة<br><span style='font-size:16px;font-weight:600'>Further examples: short answers</span>","نفس القاعدة مع does و are."),
   learn('<div dir="ltr"><b>Does he live here? — Yes, he does. / No, he doesn’t.</b><br><b>Do they live in Delhi? — Yes, they do. / No, they don’t.</b><br><b>Is your name Sophie? — Yes, it is. / No, it isn’t.</b><br><b>Are you Chinese? — Yes, I am. / No, I’m not.</b></div>','u18-2-us'),
   mc("Does she work here?", "Does she work here?", ["Yes, she does.", "Yes, she is.", "Yes, she work."], 0, H_DO),
   mc("Are they students?", "Are they students?", ["Yes, they are.", "Yes, they do.", "Yes, they’re students."], 0, H_BE),
   sec("18.3 — اسمع مقابلة Maria<br><span style='font-size:16px;font-weight:600'>Listen to the audio and answer the questions</span>","Maria بتعمل مقابلة شغل. اسمع مرة كاملة وبعدين قارن كل جملة باللي سمعته."),
   mc("She is a receptionist.", "She is a receptionist.", ["True", "False"], 0, "اسمع المقطع كامل، وبعدين قارن اللي سمعته بالجملة: مطابق → True، مختلف → False.", au="u18-3-uk"),
   mc("She works in an office.", "She works in an office.", ["False", "True"], 0, "اسمع المقطع كامل، وبعدين قارن اللي سمعته بالجملة: مطابق → True، مختلف → False."),
   mc("She doesn’t like her job.", "She doesn’t like her job.", ["False", "True"], 0, "اسمع المقطع كامل، وبعدين قارن اللي سمعته بالجملة: مطابق → True، مختلف → False."),
   mc("She starts work at 9am.", "She starts work at 9am.", ["True", "False"], 0, "اسمع المقطع كامل، وبعدين قارن اللي سمعته بالجملة: مطابق → True، مختلف → False."),
   mc("She works five days a week.", "She works five days a week.", ["False", "True"], 0, "اسمع المقطع كامل، وبعدين قارن اللي سمعته بالجملة: مطابق → True، مختلف → False."),
   sec("18.4 — اختار الرد الصح<br><span style='font-size:16px;font-weight:600'>Mark the correct reply to each question</span>","بص على أول كلمة في السؤال: to be ولا do / does؟"),
   mc("Is your name Maisy?", "Is your name Maisy?", ["No, it isn’t.", "No, it doesn’t."], 0, H_BE, au="u18-4-1-us"),
   mc("Is this your laptop?", "Is this your laptop?", ["Yes, it is.", "Yes, it does."], 0, H_BE, au="u18-4-2-us"),
   mc("Does she work in your office?", "Does she work in your office?", ["Yes, she does.", "Yes, she is."], 0, H_DO, au="u18-4-3-us"),
   mc("Do you eat a big breakfast?", "Do you eat a big breakfast?", ["No, I don’t.", "No, I’m not."], 0, H_DO, au="u18-4-4-us"),
   mc("Is that your cat?", "Is that your cat?", ["No, it isn’t.", "No, it doesn’t."], 0, H_BE, au="u18-4-5-us"),
   sec("18.5 — جاوب بصوت عالي<br><span style='font-size:16px;font-weight:600'>Answer the questions, speaking out loud</span>","المثال: Does Joe watch TV? → Yes, he does. شوف نوع السؤال الأول."),
   mc("Are you a student?", "Are you a student?", ["No, I’m not.", "No, I don’t.", "No, I amn’t."], 0, H_BE, au="u18-5-1-uk"),
   mc("Do they speak English?", "Do they speak English?", ["Yes, they do.", "Yes, they are.", "Yes, they does."], 0, H_DO, au="u18-5-2-usuk"),
   mc("Is that your house?", "Is that your house?", ["No, it isn’t.", "No, it doesn’t.", "No, that isn’t."], 0, H_BE, au="u18-5-3-uk"),
   mc("Does she play tennis?", "Does she play tennis?", ["Yes, she does.", "Yes, she is.", "Yes, she play."], 0, H_DO, au="u18-5-4-usuk"),
   mc("Is Miranda your aunt?", "Is Miranda your aunt?", ["No, she isn’t.", "No, she doesn’t.", "No, she not."], 0, H_BE, au="u18-5-5-uk"),
   mc("Do they work in a hospital?", "Do they work in a hospital?", ["Yes, they do.", "Yes, they are.", "Yes, they work."], 0, H_DO, au="u18-5-6-usuk"),
   mc("Is he your grandfather?", "Is he your grandfather?", ["No, he isn’t.", "No, he doesn’t.", "No, he not."], 0, H_BE, au="u18-5-7-uk"),
   sec("Checklist — الوحدة ١٨<br><span style='font-size:16px;font-weight:600'>Answering questions</span>","اتأكد إنك عرفت: الرد القصير بـ to be، والرد القصير بـ do / does، وإزاي تجاوب من غير ما تعيد الجملة."),
   {"t":"end","teaser":"<div>خلصت الوحدة ١٨: بترد ردود قصيرة صح.</div>"},
]
open('assets/dk-lessons-u18.js','w').write("window.DK_LESSONS=window.DK_LESSONS||{};\nwindow.DK_LESSONS['dk-18']="+json.dumps(S,ensure_ascii=False)+";\n")
print('steps',len(S),'audio',len(add_audio(18)))
