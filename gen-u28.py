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
H_HAVE="شوف اللي قبله: لو الفاعل I / you / we / they يبقى have، ولو he / she / it يبقى has. الفاعل هو اللي بيحدد، مش الكلمة اللي بعدها."
H_HAVE2="حط الفاعل في الخانة الأول، وبعدها اسأل: هو ولا هي ولا هم؟ الجمع والـI والـyou بياخدوا have، والمفرد الغايب بياخد has."
H_NEG="في النفي بنستخدم do/does + not + have. مش بنحط not جنب have على طول: لو الفاعل he/she/it بنستخدم doesn't، وغير كده don't. وبعدها الفعل يفضل have زي ما هو."
H_OTHER="الجملة اللي فيها don't تبقى do not، واللي فيها doesn't تبقى does not — والعكس. ركّز على الفاعل عشان تعرف do ولا does، وبعدها شيل الفعل زي ما هو."
H_GOT="«have got» نفس معنى «have». الفرق إن في got زيادة بعد الفعل. في النفي: haven't got / hasn't got. في الاختصار: I've got / he's got — بس متختصرش «I have» لوحدها من غير got."
H_TF="اقرا الإعلان اللي السؤال بيتكلم عنه بس، ودوّر على المعلومة اللي السؤال بيقولها. لو مكتوبة صح يبقى True، ولو الكتاب بيقول حاجة تانية يبقى False."
H_LIST="اسمع الجزء اللي بيتكلم عن الغرض ده. كل واحد بيقول هو عنده إيه في البيت — طابق الغرض مع صاحبه."
H_CHART="ابدأ بالفاعل، وبعدها اختار have ولا has، وبعدها a ولا some، وبعدها الاسم. «a» مع المفرد، و«some» مع الجمع."
S=[
sec("الوحدة ٢٨<br>The things I have<br><span style='font-size:16px;font-weight:600'>إزاي تقول «عندي» بـ have</span>",
    "الوحدة دي بتعلّمك تتكلم عن الحاجات اللي بتملكها: عندك بيت، عندك عربية، عندك كلب. الفعل هو «have»، والنفي بتاعه بـ don't / doesn't، وفي الآخر هتتعلم الشكل التاني «have got» اللي الإنجليز بيستخدموه كتير."),
sec("28.1 — الفعل have<br><span style='font-size:16px;font-weight:600'>Key language: using “have” (صفحة ١٠٢)</span>",
    "«have» معناها «عندي / بتملك». لو اللي بيتكلم حد تاني (he/she) بنقول «has»."),
rule(wrap("<div dir='ltr' style='text-align:center;font-size:19px'><b>I have a garage.</b><br><b>She has a yard.</b></div><div style='margin-top:8px'>«I have» = عندي. «She has» = عندها. نفس المعنى، الفرق إن he/she/it بياخدوا <b>has</b>.</div>")),
learn('<div dir="ltr" style="font-size:18px;line-height:1.9"><b>I have a garage.</b><br><b>She has a yard.</b></div>','u28-1-us'),
mc("اختار الفعل الصح:","I ___ a garage.",["have","has"],0,H_HAVE),
mc("اختار الفعل الصح:","She ___ a yard.",["has","have"],0,H_HAVE),
sec("28.2 — تكوين الجملة<br><span style='font-size:16px;font-weight:600'>How to form statements using “have” (صفحة ١٠٢)</span>",
    "الضمير الأول، وبعدها have أو has، وبعدها الحاجة اللي بتملكها."),
rule(wrap("<div style='direction:rtl;background:#fff;border-radius:12px;padding:12px;color:#0b3a5b'><b>I / You / We / They → have</b><br><b>He / She / It → has</b></div><div style='margin-top:8px'>وبعد الفعل بتحط الحاجة: a garage · a car · a daughter · a door.</div>")),
mc("اختار الفعل الصح:","They ___ a car.",["have","has"],0,H_HAVE2),
mc("اختار الفعل الصح:","He ___ a dog.",["has","have"],0,H_HAVE2),
mc("اختار الفعل الصح:","It ___ a door.",["has","have"],0,H_HAVE2),
sec("28.3 — كمّل بـ have أو has<br><span style='font-size:16px;font-weight:600'>Fill in the gaps using “have” or “has” (صفحة ١٠٢)</span>",
    "ست جمل. كل واحدة ناقصة الفعل. اسمع الجملة الصح بعد ما تجاوب."),
mc("","Example: I ___ a house.",["have","has"],0,H_HAVE,"u28-3-eg-uk"),
mc("١)","They ___ a car.",["have","has"],0,H_HAVE,"u28-3-1-uk"),
mc("٢)","You ___ a chair.",["have","has"],0,H_HAVE,"u28-3-2-uk"),
mc("٣)","He ___ a dog.",["has","have"],0,H_HAVE,"u28-3-3-uk"),
mc("٤)","We ___ a daughter.",["have","has"],0,H_HAVE,"u28-3-4-uk"),
mc("٥)","It ___ a door.",["has","have"],0,H_HAVE,"u28-3-5-uk"),
sec("28.4 — اسمع: مين صاحب الحاجة؟<br><span style='font-size:16px;font-weight:600'>Listen and mark who owns which object (صفحة ١٠٣)</span>",
    "مايا وبن بيتكلموا عن بيوتهم. اسمع وحدّد كل حاجة لمين."),
rule(wrap("<div>مايا ساكنة في شقة، وبن ساكن في بيت مع أخوه وأخته. كل واحد بيقول عنده إيه في أوضه.</div><div style='margin-top:6px'>اسمع مرة الأول من غير ما تجاوب، وبعدها اسمع تاني وجاوب.</div>")),
mc("","Example: the table and chairs belong to…",["Maya","Ben"],0,H_LIST,"u28-4-usuk"),
mc("١)","The couch belongs to…",["Maya","Ben"],0,H_LIST),
mc("٢)","The television belongs to…",["Ben","Maya"],0,H_LIST),
mc("٣)","The desk belongs to…",["Ben","Maya"],0,H_LIST),
mc("٤)","The bathtub belongs to…",["Ben","Maya"],0,H_LIST),
sec("28.5 — اقرا الإعلانات<br><span style='font-size:16px;font-weight:600'>Read the advertisements and answer the questions (صفحة ١٠٣)</span>",
    "تلات إعلانات شقق وبيوت للإيجار. اقرا كل إعلان كويس، وبعدها قول True ولا False."),
rule(wrap("<div dir='ltr' style='text-align:left;background:#fff;border-radius:12px;padding:12px;color:#0b3a5b;font-size:14px;line-height:1.6'><b>Riverside Apartment — $800/month</b><br>This old apartment is on the first floor of Riverside House. It has three bedrooms and two bathrooms. There’s a beautiful park next door.<br><br><b>Lake View — $900/month</b><br>This house is on a quiet street next to a lake. It has two bedrooms and a big kitchen in the basement. It also has a beautiful yard, but there is no garage.<br><br><b>Stone Hill — $1,500/month</b><br>This house is in the old part of Bridgewater. It has four bedrooms and a bathroom with a bathtub and a shower. It also has a big kitchen. All the furniture is new and stylish.</div>")),
mc("","Example: Riverside Apartment has four bedrooms.",["True","False"],1,H_TF),
mc("١)","Riverside Apartment is on the first floor.",["True","False"],0,H_TF),
mc("٢)","Riverside Apartment has one bathroom.",["True","False"],1,H_TF),
mc("٣)","Lake View has a yard.",["True","False"],0,H_TF),
mc("٤)","Lake View has a garage.",["True","False"],1,H_TF),
mc("٥)","Stone Hill has five bedrooms.",["True","False"],1,H_TF),
mc("٦)","Stone Hill has a shower.",["True","False"],0,H_TF),
mc("٧)","Stone Hill has a kitchen.",["True","False"],0,H_TF),
sec("28.6 — نفي have<br><span style='font-size:16px;font-weight:600'>Key language: “have” negatives (صفحة ١٠٤)</span>",
    "عشان تقول «معنديش» مش بتحط not بعد have على طول. بتستخدم do not أو does not قبلها."),
rule(wrap("<div dir='ltr' style='text-align:center;font-size:17px;line-height:1.9'><b>I have a bathtub.</b> → <b>I do not have a bathtub.</b> → <b>I don’t have a bathtub.</b><br><b>Jim has a bathtub.</b> → <b>Jim does not have a bathtub.</b> → <b>Jim doesn’t have a bathtub.</b></div><div style='margin-top:8px'>لاحظ: بعد don’t / doesn’t الفعل بيرجع <b>have</b> مش has.</div>")),
learn('<div dir="ltr" style="font-size:17px;line-height:1.9"><b>I don’t have a bathtub.</b><br><b>Jim doesn’t have a bathtub.</b></div>','u28-6-uk'),
mc("اختار النفي الصح:","She ___ a car.",["doesn’t have","don’t have"],0,H_NEG),
mc("اختار النفي الصح:","They ___ a yard.",["don’t have","doesn’t have"],0,H_NEG),
sec("28.7 — اكتب النفي التاني<br><span style='font-size:16px;font-weight:600'>Write each sentence in its other negative form (صفحة ١٠٤)</span>",
    "الجملة اللي فيها اختصار تحوّلها للشكل الكامل، واللي فيها الشكل الكامل تحوّلها للاختصار. المعنى ما بيتغيرش."),
rule(wrap("<div style='direction:rtl;background:#fff;border-radius:12px;padding:12px;color:#0b3a5b'>do not ⇄ don’t · does not ⇄ doesn’t</div><div style='margin-top:8px'>مثال: <b>I do not have a car.</b> → <b>I don’t have a car.</b></div>")),
mc("","Example: I do not have a car.",["I don’t have a car.","I doesn’t have a car."],0,H_OTHER,"u28-7-eg-uk"),
mc("١)","Kaleb doesn’t have a dog.",["Kaleb does not have a dog.","Kaleb do not have a dog."],0,H_OTHER,"u28-7-1-uk"),
mc("٢)","You do not have a microwave.",["You don’t have a microwave.","You doesn’t have a microwave."],0,H_OTHER,"u28-7-2-uk"),
mc("٣)","Greendale doesn’t have a church.",["Greendale does not have a church.","Greendale do not have a church."],0,H_OTHER,"u28-7-3-uk"),
mc("٤)","Alyssa and Logan do not have a garage.",["Alyssa and Logan don’t have a garage.","Alyssa and Logan doesn’t have a garage."],0,H_OTHER,"u28-7-4-uk"),
mc("٥)","We don’t have a yard.",["We do not have a yard.","We does not have a yard."],0,H_OTHER,"u28-7-5-uk"),
sec("28.8 — كوّن جمل من الجدول<br><span style='font-size:16px;font-weight:600'>Use the chart to create 11 correct sentences (صفحة ١٠٤)</span>",
    "الجدول فيه أربع خانات: الضمير، الفعل، a/some، والاسم. اختار من كل خانة حاجة والجملة تطلع صح."),
rule(wrap("<div dir='ltr' style='text-align:center;background:#fff;border-radius:12px;padding:12px;color:#0b3a5b'><b>I · We · She</b> &nbsp;|&nbsp; <b>have · has · doesn’t have</b> &nbsp;|&nbsp; <b>a · some</b> &nbsp;|&nbsp; <b>couch · chairs · dining room</b></div><div style='margin-top:8px'>«a» قبل المفرد (a couch)، و«some» قبل الجمع (some chairs).</div>")),
learn('<div dir="ltr" style="font-size:17px;line-height:1.9"><b>I have a couch.</b><br><b>She has some chairs.</b><br><b>We don’t have a dining room.</b></div>','u28-8-us'),
mc("اختار الجملة الصح:","مع «She» وأنت بتقول عندها:",["She has a couch.","She have a couch."],0,H_CHART),
mc("اختار الجملة الصح:","مع الجمع chairs:",["We have some chairs.","We have a chairs."],0,H_CHART),
mc("اختار الجملة الصح:","مع النفي و«We»:",["We don’t have a dining room.","We doesn’t have a dining room."],0,H_CHART),
sec("28.9 — طريقة تانية: have got<br><span style='font-size:16px;font-weight:600'>Another way to say “have” (صفحة ١٠٥)</span>",
    "الإنجليز — وبالأخص في بريطانيا — بيقولوا «have got» بدل «have». نفس المعنى بالظبط، بس مع got."),
learn('<div dir="ltr" style="font-size:18px;line-height:1.9"><b>We have a dog.</b><br><b>We have got a dog.</b></div>','u28-9-uk'),
mc("اختار المعنى الصح:","“We have got a dog.” =",["We have a dog.","We don’t have a dog."],0,"«got» مش بتغيّر المعنى. لو الجملة فيها have got يبقى هي هي have."),
sec("28.10 — تكوين have got<br><span style='font-size:16px;font-weight:600'>How to form “have got” (صفحة ١٠٥)</span>",
    "الموجب: have got / has got. النفي: haven’t got / hasn’t got. والاختصار في الموجب: I’ve got · he’s got."),
rule(wrap("<div dir='ltr' style='text-align:center;font-size:17px;line-height:1.9'><b>I have got a dog.</b> → <b>I’ve got a dog.</b><br><b>He has not got a dog.</b> → <b>He hasn’t got a dog.</b></div><div style='margin-top:8px'>الاختصار «I’ve» بيشتغل بس مع got. مينفعش تقول I’ve a dog.</div>")),
learn('<div dir="ltr" style="font-size:17px;line-height:1.9"><b>I’ve got a dog.</b><br><b>He hasn’t got a dog.</b></div>','u28-10-uk'),
mc("اختار الصح:","النفي بتاع have got مع he:",["He hasn’t got a dog.","He don’t have got a dog."],0,H_GOT),
mc("اختار الصح:","الاختصار بتاع I have got:",["I’ve got a dog.","I’ve a dog."],0,H_GOT),
sec("28.11 — اكتب الصيغتين التانيتين<br><span style='font-size:16px;font-weight:600'>Write each sentence in its other two forms (صفحة ١٠٥)</span>",
    "كل جملة ليه تلات صيغ: have، وhave got، والاختصار بتاعها. اكتب التانيتين الناقصين."),
rule(wrap("<div dir='ltr' style='text-align:center;background:#fff;border-radius:12px;padding:12px;color:#0b3a5b'><b>She has a computer.</b> → <b>She has got a computer.</b> → <b>She’s got a computer.</b></div><div style='margin-top:8px'>في النفي: <b>They don’t have a couch.</b> → <b>They haven’t got a couch.</b></div>")),
mc("","Example: She has a computer.",["She has got a computer. / She’s got a computer.","She have got a computer. / She’ve got a computer."],0,H_GOT),
mc("١)","He has three sisters.",["He has got three sisters. / He’s got three sisters.","He have got three sisters. / He’ve got three sisters."],0,H_GOT),
mc("٢)","We have a microwave.",["We have got a microwave. / We’ve got a microwave.","We has got a microwave. / We’s got a microwave."],0,H_GOT),
mc("٣)","It has a bathtub.",["It has got a bathtub. / It’s got a bathtub.","It have got a bathtub. / It’ve got a bathtub."],0,H_GOT),
mc("٤)","They have a cat.",["They have got a cat. / They’ve got a cat.","They has got a cat. / They’s got a cat."],0,H_GOT),
mc("٥)","They don’t have a couch.",["They haven’t got a couch.","They don’t have got a couch."],0,H_GOT),
mc("٦)","You don’t have a bike.",["You haven’t got a bike.","You doesn’t have got a bike."],0,H_GOT),
sec("آخر حاجة<br><span style='font-size:16px;font-weight:600'>Checklist</span>","اتأكد إن الأربعة دول واضحين قبل ما تقفل الوحدة."),
rule(wrap("<div style='direction:rtl;background:#fff;border-radius:12px;padding:12px;color:#0b3a5b'>١) I/you/we/they → <b>have</b> · he/she/it → <b>has</b><br>٢) النفي: <b>don’t have</b> / <b>doesn’t have</b> (وبعدها have مش has)<br>٣) <b>have got</b> = <b>have</b> بالظبط، وزيادة got<br>٤) الاختصار: <b>I’ve got</b> · <b>he’s got</b> · <b>haven’t got</b> · <b>hasn’t got</b></div>")),
]
for _c in S:
    if _c.get('t')=='mc' and _c.get('opts') and all(re.match(r'^<span[^>]*>[A-F]\) ', _o) for _o in _c['opts']): _c['ns']=1
open('assets/dk-lessons-u28.js','w').write("window.DK_LESSONS=window.DK_LESSONS||{};\nwindow.DK_LESSONS['dk-28']="+json.dumps(S,ensure_ascii=False)+";\n")
ent=add_audio(28)
used=set()
def collect(o):
    if isinstance(o,dict):
        for k,v in o.items():
            if k in ('a','au') and isinstance(v,str) and v.startswith('u28-'): used.add(v)
            collect(v)
    elif isinstance(o,list):
        for v in o: collect(v)
collect(S)
print('cards',len(S),'audio entries',len(ent),'used',len(used))
print('missing',[k for k in used if k not in ent])
print('unused',[k for k in ent if k not in used])
