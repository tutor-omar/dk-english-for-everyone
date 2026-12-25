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
def word(en, ar, au, alt=None, note=None):
    h='<div style="text-align:center"><div dir="ltr" style="font-size:22px;font-weight:800;color:#0b3a5b">%s</div>'%en
    if alt: h+='<div dir="ltr" style="font-size:16px;font-weight:700;color:#5a7d99;margin-top:2px">%s</div>'%alt
    h+='<div style="font-size:17px;margin-top:6px">%s</div>'%ar
    if note: h+='<div style="font-size:14px;color:#5a7d99;margin-top:6px">%s</div>'%note
    h+='</div>'
    return {"t":"learn","h":h,"a":au}
def pic(f, cap, w=460):
    w=int(w)
    return {"t":"learn","h":'<img loading="lazy" src="assets/img/%s" alt="" style="display:block;width:100%%;max-width:%dpx;margin:0 auto 10px;border-radius:12px"><div style="text-align:center;font-size:15px;color:#5a7d99">%s</div>'%(f,w,cap),"a":None}
H_ROOM="شوف الغرض اللي بيسألوا عنه، وفكّر هو بيتحط في أنهي أوضة في البيت — المطبخ فيه أكل وحاجات طبخ، والحمام فيه مية، والقعدة فيها الكنب والتليفزيون."
H_USE="اسأل نفسك: إيه الحاجة اللي بتتعمل في المكان ده؟ الفعل هو اللي يقولك المكان."
H_UP="«upstairs» فوق و«downstairs» تحت. «roof» فوق البيت من برّه، و«attic» علّية جوه السقف، و«basement» تحت الأرض."
S=[
sec("الوحدة ٢٧<br>Around the house<br><span style='font-size:16px;font-weight:600'>البيت والحاجات اللي جواه</span>",
    "الوحدة دي مفردات بس: اسم كل حاجة في البيت، الأوض والموبيليا والأدوار. كل كلمة ليها صورتها في اللوحة وصوتها من الكتاب. اللوحة الكبيرة هي الخريطة اللي هترجع لها كل شوية."),
sec("27.1 — لوحة البيت<br><span style='font-size:16px;font-weight:600'>Around the house (صفحة ١٠٠)</span>",
    "اللوحة دي مقطوعة نصين: النص الأول فيه الدور اللي فوق والحمام والقعدة والجراج، والنص التاني فيه أوضة النوم والمطبخ والسفرة والعلّية. اقرا الأسماء اللي جنب كل حاجة — دي هي الكلمات."),
pic('u27-plate1.jpg',"النص الأول: الحمام · القعدة · الجراج · المكتب","560"),
{"t":"section","h":wrap("النص التاني من اللوحة"),"sub":wrap("أوضة النوم · المطبخ · السفرة · العلّية · القبو")},
pic('u27-plate2.jpg',"النص التاني: أوضة النوم · المطبخ · السفرة · العلّية · القبو","560"),
sec("كلمات البيت واحدة واحدة<br><span style='font-size:16px;font-weight:600'>The house: one word at a time (صفحة ١٠٠–١٠١)</span>",
    "٣٤ كلمة. كل كارت فيه الكلمة وصوتها من الكتاب ومعناها بالمصري. الكلمات اللي ليها نسخة أمريكية ونسخة بريطانية مكتوبين الاتنين في نفس الكارت."),
word('apartment block','عمارة سكنية (كلها شقق)','u27-1-apartmentblock-usuk','block of flats','الكتاب بيقول الاتنين: apartment block في أمريكا، وblock of flats في بريطانيا.'),
word('house','بيت','u27-1-house-us'),
word('door','باب','u27-1-door-us'),
word('bookcase','مكتبة رفوف','u27-1-bookcase-us','','الرفوف اللي فيها الكتب، مش المكتب اللي بتقعد عليه.'),
word('desk','مكتب (الترابيزة اللي بتشتغل عليها)','u27-1-desk-us'),
word('bathroom','حمام','u27-1-bathroom-us'),
word('shower','دش','u27-1-shower-us'),
word('toilet','تواليت','u27-1-toilet-us'),
word('bathtub','بانيو','u27-1-bathtub-us'),
word('living room','أوضة القعدة / الأنتريه','u27-1-livingroom-us'),
word('garage','جراج','u27-1-garage-us'),
word('armchair','فوتاي (كرسي بذراعين)','u27-1-armchair-us','','كرسي واحد ووراه ظهر — غير الكنبة اللي بتشيل كذا واحد.'),
word('couch','كنبة','u27-1-couch-usuk','sofa','الكتاب بيقول الاتنين: couch في أمريكا، وsofa في بريطانيا.'),
word('television','تليفزيون','u27-1-television-us'),
word('attic','علّية (المساحة اللي تحت السقف من جوه)','u27-1-attic-us','','جوّه البيت تحت السقف على طول.'),
word('roof','سطح البيت (من برّه)','u27-1-roof-us','','الغطا اللي فوق من برّه — مش العلّية اللي جوّه.'),
word('study','أوضة المكتب','u27-1-study-us','','أوضة صغيرة فيها مكتب وكمبيوتر.'),
word('bedroom','أوضة النوم','u27-1-bedroom-us'),
word('stairs','سلالم','u27-1-stairs-us','','جمع دايماً — السلالم بتوصل الدورين.'),
word('upstairs','فوق (الدور العلوي)','u27-1-upstairs-us'),
word('downstairs','تحت (الدور الأرضي)','u27-1-downstairs-us'),
word('closet','دولاب','u27-1-closet-usuk','wardrobe','الكتاب بيقول الاتنين: closet في أمريكا، وwardrobe في بريطانيا.'),
word('lamp','أباجورة','u27-1-lamp-us'),
word('bed','سرير','u27-1-bed-us'),
word('basement','قبو / بدروم (تحت الأرض)','u27-1-basement-us'),
word('yard','حوش / جنينة البيت','u27-1-yard-usuk','garden','الكتاب بيقول الاتنين: yard في أمريكا، وgarden في بريطانيا.'),
word('kitchen','مطبخ','u27-1-kitchen-us'),
word('dining room','أوضة السفرة','u27-1-diningroom-us'),
word('window','شباك','u27-1-window-us'),
word('chair','كرسي','u27-1-chair-us'),
word('refrigerator','تلاجة','u27-1-refrigerator-usuk','fridge','الاتنين مستخدمين: refrigerator أطول، وfridge اللي الناس بتقوله في الكلام.'),
word('stove','بوتاجاز','u27-1-stove-usuk','cooker','الكتاب بيقول الاتنين: stove في أمريكا، وcooker في بريطانيا.'),
word('sink','حوض / سيلك','u27-1-sink-us','','الحوض اللي بتغسل فيه — في المطبخ أو في الحمام.'),
word('table','ترابيزة','u27-1-table-us'),
sec("تمارين على اللوحة<br><span style='font-size:16px;font-weight:600'>Where is it? (صفحة ١٠٠–١٠١)</span>",
    "رجّع عينك على اللوحة الكبيرة وجاوب. السؤال بيسأل عن المكان مش عن الكلمة نفسها."),
mc("فين السرير؟","The bed is in the…",["bedroom.","kitchen."],0,H_ROOM),
mc("فين البوتاجاز والتلاجة؟","The stove and the refrigerator are in the…",["kitchen.","garage."],0,H_ROOM),
mc("فين البانيو والدش؟","The bathtub and the shower are in the…",["bathroom.","living room."],0,H_ROOM),
mc("فين الكنبة والتليفزيون؟","The couch and the television are in the…",["living room.","study."],0,H_ROOM),
mc("فين العربية؟","The car is in the…",["garage.","basement."],0,H_ROOM),
mc("فين المكتبة والكتب؟","The bookcase is in the…",["study.","toilet."],0,H_ROOM),
mc("اختار الصح:","We cook in the ___.",["kitchen","bedroom"],0,H_USE),
mc("اختار الصح:","We sleep in the ___.",["bedroom","dining room"],0,H_USE),
mc("اختار الصح:","We eat in the ___.",["dining room","bathroom"],0,H_USE),
mc("اختار الصح:","We wash in the ___.",["bathroom","garage"],0,H_USE),
mc("اختار الصح:","The ___ is under the house.",["basement","roof"],0,H_UP),
mc("اختار الصح:","The ___ is over the house.",["roof","attic"],0,H_UP),
mc("اختار الصح:","The bedroom is ___, on the top floor.",["upstairs","downstairs"],0,H_UP),
mc("اختار الصح:","The living room is ___, on the ground floor.",["downstairs","upstairs"],0,H_UP),
sec("آخر حاجة<br><span style='font-size:16px;font-weight:600'>Checklist</span>","اتأكد إنك عرفت الكلمات دي قبل ما تقفل الوحدة."),
rule(wrap("<div style='direction:rtl;background:#fff;border-radius:12px;padding:12px;color:#0b3a5b'>أوض البيت: bathroom · bedroom · kitchen · living room · dining room · study · garage · attic · basement<br>الأدوار: upstairs · downstairs · roof · stairs<br>الموبيليا: bed · couch/sofa · armchair · chair · table · desk · bookcase · closet/wardrobe · lamp · television<br>المطبخ: refrigerator/fridge · stove/cooker · sink<br>برّه البيت: house · apartment block/block of flats · yard/garden · door · window</div>")),
]
for _c in S:
    if _c.get('t')=='mc' and _c.get('opts') and all(re.match(r'^<span[^>]*>[A-F]\) ', _o) for _o in _c['opts']): _c['ns']=1
open('assets/dk-lessons-u27.js','w').write("window.DK_LESSONS=window.DK_LESSONS||{};\nwindow.DK_LESSONS['dk-27']="+json.dumps(S,ensure_ascii=False)+";\n")
ent=add_audio(27)
used=set()
def collect(o):
    if isinstance(o,dict):
        for k,v in o.items():
            if k in ('a','au') and isinstance(v,str) and v.startswith('u27-'): used.add(v)
            collect(v)
    elif isinstance(o,list):
        for v in o: collect(v)
collect(S)
print('cards',len(S),'audio entries',len(ent),'used',len(used))
print('missing',[k for k in used if k not in ent])
print('unused',[k for k in ent if k not in used])
