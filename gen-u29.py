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
def learn(h,a=None):
    d={"t":"learn","h":wrap(h)}
    if a: d["a"]=a
    return d
def rule(h): return {"t":"rule","h":h}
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
def recall(q_ar,q_en,ans,au,hint=None):
    q='<div class="bi-qe" dir="ltr">%s</div> <div class="bi-qa" dir="rtl">%s</div>'%(q_en,wrap(q_ar)) if q_ar.strip() else '<div class="bi-qe" dir="ltr">%s</div>'%q_en
    d={"t":"recall","q":q,"a":ans,"au":au}
    if hint: d["hint"]=wrap(hint)
    return d
H_DO="شوف الفاعل الأول: لو الفاعل I / you / we / they يبقى السؤال يبدأ بـ do، ولو he / she / it يبقى does. والفعل بعد كده يفضل have زي ما هو — الـhas بترجع have في السؤال."
H_SHORT="الإجابة القصيرة بترجّع نفس الفعل المساعد اللي بدأت بيه السؤال: do → do / don’t، وdoes → does / doesn’t، وبعدها الضمير."
H_GOT="«have got» معناها نفس «have» بالظبط. في السؤال بتقدّم have على الفاعل، و«got» بتفضل في مكانها. الإجابة القصيرة: have / haven’t · has / hasn’t."
H_293="السؤال بـ have بيبدأ بـ Do أو Does حسب الفاعل، وبعدها الفاعل، وبعدها have. حوّل has لـ have."
H_2910="«have got» بتتحول لسؤال بتقديم have: Have you got…? ولو الفاعل he/she/it يبقى Has she got…? — وdoes بتختفي خالص من السؤال."
H_2911="خد الفعل المساعد من السؤال نفسه: Has → has / hasn’t، وHave → have / haven’t. وبعدين بص على اللي في الكلام عشان تعرف الإجابة أيوة ولا لأ."
H_297="بص على الصورة كويس: إيه اللي على الرف بالظبط؟ لو الحاجة موجودة يبقى Yes, I do، ولو مش موجودة No, I don’t. ركّز على الحاجة نفسها مش على أسماء تانية."
H_298="بص على أوضة Noah: العفش اللي باين قدامك هو اللي عنده. لو الحاجة مش موجودة في الصورة يبقى No, he doesn’t."
H_LIST="اسمع الحوار مرة كاملة الأول، وبعدين كل واحد بيقول هو عنده إيه. طابق الغرض بصاحبه."
H_CHART="ابدأ بـ Do أو Does، وبعدها الفاعل، وبعدها have، وبعدها الحاجة. مع الجمع استخدم any، ومع المفرد a."
S=[
sec("الوحدة ٢٩<br>What do you have?<br><span style='font-size:16px;font-weight:600'>عندك إيه؟ — السؤال بـ have</span>",
    "الوحدة دي بتعلّمك تسأل حد عن الحاجات اللي عنده: عندك ميكروويف؟ عندك توستة؟ وإزاي تردّ رد قصير، وكمان ١٢ أداة من أدوات البيت."),
learn("<div style='font-size:17px'>السؤال بـ have بيتكوّن بإضافة <b>do</b> أو <b>does</b> في أول الجملة، وباقي الجملة يفضل زي ما هو. وفي آخر الوحدة هتتعلم الشكل البريطاني <b>have got</b> اللي معناه نفس الحاجة.</div>"),
sec("29.1 — كلمات السؤال<br><span style='font-size:16px;font-weight:600'>Key language: asking “have” questions (صفحة ١٠٦)</span>",
    "الجملة العادية بتتحول لسؤال بإضافة do أو does في الأول."),
rule(wrap("<div dir='ltr' style='text-align:center;font-size:18px;line-height:1.9'><b>You have a TV.</b> → <b>Do you have a TV?</b><br><b>She has a TV.</b> → <b>Does she have a TV?</b></div><div style='margin-top:8px'>مع I / you / we / they بنحط <b>do</b>. مع he / she / it بنحط <b>does</b>. وفي الحالتين الفعل يبقى <b>have</b> — يعني «has» بترجع «have» في السؤال.</div>")),
learn('<div dir="ltr" style="font-size:18px;line-height:1.9"><b>Do you have a TV?</b><br><b>Does she have a TV?</b></div>','u29-1-us'),
mc("اختار الصح:","___ you have a microwave?",["Do","Does","Is"],0,H_DO),
mc("اختار الصح:","___ she have a dishwasher?",["Do","Does","Has"],1,H_DO),
mc("اختار الصح:","Does he ___ a kettle?",["have","has","having"],0,H_DO),
mc("اختار الصح:","___ they have a yard?",["Do","Does"],0,H_DO),
sec("29.2 — أدوات البيت<br><span style='font-size:16px;font-weight:600'>Vocabulary: household objects (صفحة ١٠٦)</span>",
    "١٢ أداة من أدوات البيت. اسمع كل واحدة، وبعدها بنتمرّن عليها."),
learn('<div dir="ltr" style="font-size:22px;font-weight:800;color:#0b3a5b">toaster</div><div style="font-size:17px;margin-top:6px">توستة</div><div style="font-size:14px;color:#5a7d99;margin-top:6px">الجهاز الصغير اللي بيحمّص العيش.</div>','u29-2-toaster-uk'),
learn('<div dir="ltr" style="font-size:22px;font-weight:800;color:#0b3a5b">microwave</div><div style="font-size:17px;margin-top:6px">ميكروويف</div>','u29-2-microwave-uk'),
learn('<div dir="ltr" style="font-size:22px;font-weight:800;color:#0b3a5b">washing machine</div><div style="font-size:17px;margin-top:6px">غسالة هدوم</div><div style="font-size:14px;color:#5a7d99;margin-top:6px">دي بتغسل الهدوم.</div>','u29-2-washingmachine-uk'),
learn('<div dir="ltr" style="font-size:22px;font-weight:800;color:#0b3a5b">dishwasher</div><div style="font-size:17px;margin-top:6px">غسالة أطباق</div><div style="font-size:14px;color:#5a7d99;margin-top:6px">دي بتغسل الأطباق والكوبايات — مش الهدوم.</div>','u29-2-dishwasher-uk'),
learn('<div dir="ltr" style="font-size:22px;font-weight:800;color:#0b3a5b">kettle</div><div style="font-size:17px;margin-top:6px">كاتل (غلاية الكهربا)</div>','u29-2-kettle-uk'),
learn('<div dir="ltr" style="font-size:22px;font-weight:800;color:#0b3a5b">plate</div><div style="font-size:17px;margin-top:6px">طبق</div><div style="font-size:14px;color:#5a7d99;margin-top:6px">الطبق المسطّح اللي الأكل بيتحط عليه.</div>','u29-2-plate-uk'),
learn('<div dir="ltr" style="font-size:22px;font-weight:800;color:#0b3a5b">bowl</div><div style="font-size:17px;margin-top:6px">بولة / سلطانية</div><div style="font-size:14px;color:#5a7d99;margin-top:6px">دي غويطة — الشوربة والسلطة بيتحطوا فيها.</div>','u29-2-bowl-uk'),
learn('<div dir="ltr" style="font-size:22px;font-weight:800;color:#0b3a5b">cup</div><div style="font-size:17px;margin-top:6px">كوب / فنجان</div><div style="font-size:14px;color:#5a7d99;margin-top:6px">بتشرب فيها الشاي والقهوة.</div>','u29-2-cup-uk'),
learn('<div dir="ltr" style="font-size:22px;font-weight:800;color:#0b3a5b">silverware</div><div style="font-size:15px;font-weight:700;color:#5a7d99">US</div><div style="font-size:17px;margin-top:6px">الشوك والسكاكين والمعالق (الأمريكي)</div><div style="font-size:14px;color:#5a7d99;margin-top:6px">اسم المجموعة كلها. في بريطانيا بيقولوا عليها cutlery.</div>','u29-2-silverware-usuk'),
learn('<div dir="ltr" style="font-size:22px;font-weight:800;color:#0b3a5b">cutlery</div><div style="font-size:15px;font-weight:700;color:#5a7d99">UK</div><div style="font-size:17px;margin-top:6px">الشوك والسكاكين والمعالق (البريطاني)</div><div style="font-size:14px;color:#5a7d99;margin-top:6px">نفس الحاجة بالظبط — الكتاب بيعرض الاسمين.</div>','u29-2-cutlery-uk'),
learn('<div dir="ltr" style="font-size:22px;font-weight:800;color:#0b3a5b">knife</div><div style="font-size:17px;margin-top:6px">سكينة</div>','u29-2-knife-uk'),
learn('<div dir="ltr" style="font-size:22px;font-weight:800;color:#0b3a5b">fork</div><div style="font-size:17px;margin-top:6px">شوكة</div>','u29-2-fork-uk'),
learn('<div dir="ltr" style="font-size:22px;font-weight:800;color:#0b3a5b">spoon</div><div style="font-size:17px;margin-top:6px">معلقة</div>','u29-2-spoon-uk'),
mc("اختار الكلمة الصح:","الجهاز اللي بيغسل الهدوم:",["washing machine","dishwasher"],0,"فيه جهازين بيغسلوا في المطبخ: واحد للهدوم وواحد للأطباق. بص على الكلمة اللي بعدها: clothes ولا dishes؟"),
mc("اختار الكلمة الصح:","الغلاية اللي بنغلي فيها الماية:",["kettle","cup"],0,"الغلاية ليها يد وشفة من فوق. الكوب أصغر وبنشرب فيه."),
mc("اختار الكلمة الصح:","الشوكة:",["fork","knife"],0,"السكينة بتقطع، والشوكة ليها أسنان بتشيل الأكل."),
mc("اختار الكلمة الصح:","في أمريكا يقولوا silverware، وفي بريطانيا:",["cutlery","plate"],0,"الاتنين اسم واحد للمجموعة: الشوك والسكاكين والمعالق."),
sec("29.3 — حوّل الجملة لسؤال<br><span style='font-size:16px;font-weight:600'>Rewrite the sentences as questions (صفحة ١٠٧)</span>",
    "سبع جمل. حوّل كل واحدة لسؤال بـ do أو does."),
learn('<div dir="ltr" style="font-size:17px;line-height:1.9"><b>She has an oven.</b> → <b>Does she have an oven?</b></div>','u29-3-eg-us'),
recall("١) حوّلها لسؤال.","They have a toaster.","<b>Do they have a toaster?</b>","u29-3-1-us",H_293),
recall("٢) حوّلها لسؤال.","You have a new couch.","<b>Do you have a new couch?</b>","u29-3-2-us",H_293),
recall("٣) حوّلها لسؤال.","Ben has a washing machine.","<b>Does Ben have a washing machine?</b>","u29-3-3-us",H_293),
recall("٤) حوّلها لسؤال.","We have an old armchair.","<b>Do we have an old armchair?</b>","u29-3-4-us",H_293),
recall("٥) حوّلها لسؤال.","Karen has a large TV.","<b>Does Karen have a large TV?</b>","u29-3-5-us",H_293),
recall("٦) حوّلها لسؤال.","The kitchen has a sink.","<b>Does the kitchen have a sink?</b>","u29-3-6-us",H_293),
recall("٧) حوّلها لسؤال.","The house has a yard.","<b>Does the house have a yard?</b>","u29-3-7-us",H_293),
sec("29.4 — اسمع وحدّد مين صاحب الحاجة<br><span style='font-size:16px;font-weight:600'>Listen and mark who owns which objects (صفحة ١٠٧)</span>",
    "Tim وLucy بيتكلموا عن الحاجات اللي عندهم في الشقة الجديدة. اسمع الحوار، وبعدها حدّد كل حاجة لمين."),
learn('<div style="font-size:17px">الحوار كله في تسجيل واحد. اسمعه مرة كاملة الأول، وبعدها هنسألك صورة صورة. المثال اللي في الكتاب: <b>washing machine</b> لـ Tim.</div>','u29-4-us'),
recall("① كوبايات وبولات — مين صاحبهم؟ اكتب Tim أو Lucy.","cups and bowls","<b>Lucy</b>","u29-4-us",H_LIST),
recall("② الكنبة القديمة — لمين؟ اكتب Tim أو Lucy.","couch","<b>Lucy</b>","u29-4-us",H_LIST),
recall("③ التلاجة الجديدة — لمين؟ اكتب Tim أو Lucy.","refrigerator","<b>Tim</b>","u29-4-us",H_LIST),
recall("④ الأطباق البيضا الجديدة — لمين؟ اكتب Tim أو Lucy.","plates","<b>Lucy</b>","u29-4-us",H_LIST),
recall("⑤ التليفزيون — لمين؟ اكتب Tim أو Lucy.","TV","<b>Tim</b>","u29-4-us",H_LIST),
sec("29.5 — كوّن جمل من الجدول<br><span style='font-size:16px;font-weight:600'>Use the chart to create nine correct sentences (صفحة ١٠٧)</span>",
    "الجدول فيه أربع خانات: Do/Does · you/they/he · have · الحاجة. اختار من كل خانة حاجة والجملة تطلع صح."),
rule(wrap("<div dir='ltr' style='text-align:center;background:#fff;border-radius:12px;padding:12px;color:#0b3a5b;font-size:17px'><b>Do · Does</b> &nbsp;|&nbsp; <b>you · they · he</b> &nbsp;|&nbsp; <b>have</b> &nbsp;|&nbsp; <b>any chairs? · a kettle? · any plates?</b></div><div style='margin-top:8px'>«a» مع المفرد (a kettle)، و«any» مع الجمع (any chairs · any plates).</div>")),
learn('<div dir="ltr" style="font-size:17px;line-height:1.9"><b>Do you have any chairs?</b><br><b>Does he have a kettle?</b><br><b>Do they have any plates?</b></div>','u29-5-uk'),
mc("اختار الجملة الصح:","مع «he»:",["Does he have a kettle?","Do he have a kettle?"],0,H_CHART),
mc("اختار الجملة الصح:","مع الجمع chairs:",["Do you have any chairs?","Do you have a chairs?"],0,H_CHART),
mc("اختار الجملة الصح:","مع «they» والجمع plates:",["Do they have any plates?","Does they have any plates?"],0,H_CHART),
sec("29.6 — الإجابة القصيرة<br><span style='font-size:16px;font-weight:600'>Key language: short answers to “have” questions (صفحة ١٠٨)</span>",
    "مش لازم تعيد الجملة كلها. إجابة قصيرة بفعل مساعد كفاية."),
rule(wrap("<div dir='ltr' style='text-align:center;font-size:18px;line-height:1.9'><b>Do you have a microwave?</b><br><b>Yes, I do.</b> &nbsp;/&nbsp; <b>No, I don’t.</b></div><div style='margin-top:8px'>الإجابة القصيرة بترجّع نفس الفعل المساعد اللي بدأت بيه السؤال: سؤال بـ do يتردّ عليه بـ do / don’t، وسؤال بـ does يتردّ عليه بـ does / doesn’t.</div>")),
learn('<div dir="ltr" style="font-size:17px;line-height:1.9"><b>Do you have a microwave?</b><br><b>Yes, I do.</b><br><b>No, I don’t.</b></div>','u29-6-us'),
mc("اختار الإجابة الصح:","Do you have a fork?",["Yes, I do.","Yes, I have.","Yes, I am."],0,H_SHORT),
mc("اختار الإجابة الصح:","Does she have a toaster?",["Yes, she does.","Yes, she do.","Yes, she has."],0,H_SHORT),
mc("اختار الإجابة الصح:","Do they have a yard?",["No, they don’t.","No, they doesn’t.","No, they aren’t."],0,H_SHORT),
sec("29.7 — من الصورة: إجابات قصيرة<br><span style='font-size:16px;font-weight:600'>Look at the picture and write short answers (صفحة ١٠٨)</span>",
    "الصورة فيها رف مطبخ. بص على اللي عليه بالظبط، وبعدها ردّ على كل سؤال برد قصير."),
learn('<div style="font-size:17px">الرف فيه طبق واقف، وبرطمان فيه معلقة وسكينة، وبولة حمرا، وكوب أزرق، وتوستة خضرا، وكاتل أزرق، وقماشة مطبقة. <b>بص على الصورة بنفسك في تبويب «صفحة الكتاب»</b> قبل ما تجاوب: اللي موجود في الصورة بس هو اللي إجابته Yes.</div>','u29-7-eg-uk'),
recall("١) من الصورة:","Do you have a fork?","<b>No, I don’t.</b>","u29-7-1-uk",H_297),
recall("٢) من الصورة:","Do you have a spoon?","<b>Yes, I do.</b>","u29-7-2-uk",H_297),
recall("٣) من الصورة:","Do you have a toaster?","<b>Yes, I do.</b>","u29-7-3-uk",H_297),
recall("٤) من الصورة:","Do you have a microwave?","<b>No, I don’t.</b>","u29-7-4-uk",H_297),
rule(wrap("<div><b>ليه إجابتين No؟</b> عشان الصورة فيها معلقة وسكينة بس — مفيش شوكة، ومفيش ميكروويف على الرف. التمرين ده إجابته من الصورة، مش من اللي عندك في البيت.</div>")),
sec("29.8 — من صورة Noah<br><span style='font-size:16px;font-weight:600'>Look at the picture, then answer out loud (صفحة ١٠٨)</span>",
    "Noah قاعد في أوضته. بص على الأوضة، وبعدها ردّ على الأسئلة."),
learn('<div style="font-size:17px">في الأوضة: كنبة عليها كياس وكتب، وكلب قاعد على الأرض، وعجلة، ونبات، وشباك، ورف صغير على الحيطة فيه براويز صور. <b>شوف الصورة بنفسك في تبويب «صفحة الكتاب»</b> — مفيش تليفزيون ولا مكتبة كتب.</div>','u29-8-eg-us'),
recall("١) من الصورة:","Does he have a TV?","<b>No, he doesn’t.</b>","u29-8-1-us",H_298),
recall("٢) من الصورة:","Does he have a bookcase?","<b>No, he doesn’t.</b>","u29-8-2-us",H_298),
recall("٣) من الصورة:","Does he have a couch?","<b>Yes, he does.</b>","u29-8-3-us",H_298),
sec("29.9 — طريقة تانية: have got<br><span style='font-size:16px;font-weight:600'>Key language: “have got” questions and answers (صفحة ١٠٩)</span>",
    "في الإنجليزي البريطاني بيسألوا بـ have got بدل have. نفس المعنى، بس مع got."),
rule(wrap("<div dir='ltr' style='text-align:center;font-size:18px;line-height:1.9'><b>Have you got a microwave?</b><br><b>Yes, I have.</b> &nbsp;/&nbsp; <b>No, I haven’t.</b></div><div style='margin-top:8px'>في السؤال بنقدّم <b>have</b> على الفاعل، و<b>got</b> بتفضل في مكانها مش بتتحرك. وفي الإجابة القصيرة بنستخدم have / haven’t · has / hasn’t — مش do.</div>")),
learn('<div dir="ltr" style="font-size:17px;line-height:1.9"><b>Have you got a microwave?</b><br><b>Yes, I have.</b><br><b>No, I haven’t.</b></div>','u29-9-usuk'),
mc("اختار الصح:","___ you got a kettle?",["Have","Has","Do"],0,H_GOT),
mc("اختار الإجابة الصح:","Has she got a toaster?",["Yes, she has.","Yes, she does."],0,H_GOT),
mc("اختار الصح:","They ___ got a new refrigerator.",["have","has"],0,H_GOT),
sec("29.10 — حوّل لـ have got<br><span style='font-size:16px;font-weight:600'>Rewrite each “have” question using “have got” (صفحة ١٠٩)</span>",
    "ست جمل. حوّل كل سؤال لشكل have got."),
learn('<div dir="ltr" style="font-size:17px;line-height:1.9"><b>Do you have a cat?</b> → <b>Have you got a cat?</b></div>','u29-10-eg-uk'),
recall("١) حوّلها لـ have got.","Does this town have a theater?","<b>Has this town got a theater?</b>","u29-10-1-uk",H_2910),
recall("٢) حوّلها لـ have got.","Does your house have an attic?","<b>Has your house got an attic?</b>","u29-10-2-uk",H_2910),
recall("٣) حوّلها لـ have got.","Do they have laptops?","<b>Have they got laptops?</b>","u29-10-3-uk",H_2910),
recall("٤) حوّلها لـ have got.","Does this coffee shop have a bathroom?","<b>Has this coffee shop got a bathroom?</b>","u29-10-4-uk",H_2910),
recall("٥) حوّلها لـ have got.","Do you have a cell phone?","<b>Have you got a cell phone?</b>","u29-10-5-uk",H_2910),
recall("٦) حوّلها لـ have got.","Does the teacher have my book?","<b>Has the teacher got my book?</b>","u29-10-6-uk",H_2910),
sec("29.11 — اسمع وكمّل<br><span style='font-size:16px;font-weight:600'>Say the answers out loud, filling in the gaps (صفحة ١٠٩)</span>",
    "كل سؤال إجابته ناقصة. اسمع، وبعدها اكتب الإجابة كاملة."),
learn('<div dir="ltr" style="font-size:17px;line-height:1.9"><b>Has Milo got a washing machine?</b><br><b>No, he hasn’t.</b></div>','u29-11-eg-uk'),
recall("١) كمّل الإجابة.","Has she got a toaster? — Yes, …","<b>Yes, she has.</b>","u29-11-1-uk",H_2911),
recall("٢) كمّل الإجابة.","Has the house got a dining room? — Yes, …","<b>Yes, it has.</b>","u29-11-2-uk",H_2911),
recall("٣) كمّل الإجابة.","Have they got a new refrigerator? — No, …","<b>No, they haven’t.</b>","u29-11-3-uk",H_2911),
recall("٤) كمّل الإجابة.","Has it got a large kitchen? — No, …","<b>No, it hasn’t.</b>","u29-11-4-uk",H_2911),
sec("آخر حاجة<br><span style='font-size:16px;font-weight:600'>Checklist</span>","اتأكد إن الأربعة دول واضحين قبل ما تقفل الوحدة."),
rule(wrap("<div style='direction:rtl;background:#fff;border-radius:12px;padding:12px;color:#0b3a5b'>١) السؤال: <b>Do/Does + الفاعل + have</b> — و«has» بترجع «have»<br>٢) الإجابة القصيرة: <b>Yes, I do</b> / <b>No, I don’t</b> · <b>Yes, she does</b> / <b>No, she doesn’t</b><br>٣) أدوات البيت: toaster · microwave · washing machine · dishwasher · kettle · plate · bowl · cup · silverware/cutlery · knife · fork · spoon<br>٤) <b>have got</b> = have: <b>Have you got…?</b> · <b>Yes, I have</b> / <b>No, I haven’t</b></div>")),
]
for _c in S:
    if _c.get('t')=='mc' and _c.get('opts') and all(re.match(r'^<span[^>]*>[A-F]\) ', _o) for _o in _c['opts']): _c['ns']=1
open('assets/dk-lessons-u29.js','w').write("window.DK_LESSONS=window.DK_LESSONS||{};\nwindow.DK_LESSONS['dk-29']="+json.dumps(S,ensure_ascii=False)+";\n")
ent=add_audio(29)
used=set()
def collect(o):
    if isinstance(o,dict):
        for k,v in o.items():
            if k in ('a','au') and isinstance(v,str) and v.startswith('u29-'): used.add(v)
            collect(v)
    elif isinstance(o,list):
        for v in o: collect(v)
collect(S)
print('cards',len(S),'audio entries',len(ent),'used',len(used))
print('missing',[k for k in used if k not in ent])
print('unused',[k for k in ent if k not in used])
