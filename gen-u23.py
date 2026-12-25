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
H_IMP="الأمر بيبدأ بالفعل الأساسي على طول، من غير to ومن غير فاعل مكتوب."
H_NEG="النفي في الأمر بيبقى Don’t أو Do not قبل الفعل على طول، والفعل بيفضل زي ما هو من غير to."
H_DIR="اقرا الاتجاه خطوة خطوة: أول لفة يمين ولا شمال؟ وبعد اللفة المكان بقى على إيدك إيه؟"
H_VOC="بص على العلاقة بين المكانين: جانب بعض؟ قصاد بعض؟ بينهم؟ ولا على ناصية الشارع؟"
H_MATCH="اسمع الأول وحدد كام لفة ونوعها يمين ولا شمال، وبعدين شوف المكان جاي على إيدك إيه في آخر الطريق."
S=[
sec("الوحدة ٢٣<br><span dir='ltr' style='display:inline-block'>Orders and directions</span><br><span style='font-size:16px;font-weight:600'>الأمر والاتجاهات — إزاي تطلب من حد حاجة وإزاي توصله</span>",
    "«الأمر» = الفعل من غير «to»، و«الاتجاهات» = على طول ويمين وشمال."),
sec("23.1 — صيغة الأمر<br><span style='font-size:16px;font-weight:600'>Key language: imperatives (صفحة ٨٤)</span>","الأمر بياخد الفعل الأساسي بس: «to stop» تبقى «Stop!»."),
rule("<div><b>to stop</b> ← <b>Stop!</b></div><div style='margin-top:6px'>شيل <b>to</b> وخلي الفعل زي ما هو، وحط علامة تعجب. مفيش فاعل مكتوب، لأنك بتكلم اللي قدامك على طول.</div>"),
learn('<div dir="ltr" style="font-size:22px;line-height:1.8"><b>Stop!</b></div>','u23-1-uk'),
mc("اختار الأمر الصح:","___",["Stop!","To stop."],0,H_IMP),
mc("اختار الأمر الصح:","___",["Help!","To help."],0,H_IMP),
sec("23.2 — أمثلة على الأمر<br><span style='font-size:16px;font-weight:600'>Further examples: imperatives</span>","أوامر قصيرة في مواقف يومية."),
learn('<div dir="ltr" style="font-size:18px;line-height:1.9"><b>Get up.</b><br><b>Be careful!</b><br><b>Eat your breakfast.</b><br><b>Help!</b><br><b>Give that to me.</b><br><b>Read this book.</b></div>','u23-2-us'),
mc("اختار الأمر الصح:","___",["Be careful!","To be careful."],0,H_IMP),
mc("اختار الأمر الصح:","___",["Give that to me.","To give that to me."],0,H_IMP),
sec("23.3 — حوّل المصدر لأمر<br><span style='font-size:16px;font-weight:600'>Rewrite the infinitives as imperatives</span>","قدامك فعل بالـ to — شيل to وسيبه أمر."),
rule("<div><b>to go</b> ← <b>Go.</b></div><div style='margin-top:6px'>شيل <b>to</b> بس، والفعل مايتغيرش، وفي الآخر نقطة أو علامة تعجب.</div>"),
mc("","Example: to go = ___",["Go.","To go."],0,H_IMP,"u23-3-eg-us"),
mc("١)","to wake up = ___",["Wake up.","Waking up."],0,H_IMP,"u23-3-1-us"),
mc("٢)","to do = ___",["Do.","Does."],0,H_IMP,"u23-3-2-us"),
mc("٣)","to start = ___",["Start.","Starting."],0,H_IMP,"u23-3-3-us"),
mc("٤)","to have = ___",["Have.","Has."],0,H_IMP,"u23-3-4-us"),
mc("٥)","to wait = ___",["Wait.","Waiting."],0,H_IMP,"u23-3-5-us"),
mc("٦)","to stop = ___",["Stop.","Stopped."],0,H_IMP,"u23-3-6-us"),
mc("٧)","to work = ___",["Work.","Working."],0,H_IMP,"u23-3-7-us"),
sec("23.4 — إدّي اتجاهات<br><span style='font-size:16px;font-weight:600'>Key language: giving directions (صفحة ٨٥)</span>","ست تعبيرات بتوصف بيها الطريق."),
rule("<div><b>go straight ahead</b> — على طول</div><div><b>turn left</b> / <b>turn right</b> — شمال / يمين</div><div><b>go past</b> — عدّي جنب الحاجة وكمّل</div><div><b>take the first right</b> / <b>take the second right</b> — خد أول يمين / تاني يمين</div><div style='margin-top:6px'>«first» و«second» بيتحسبوا بالترتيب اللي بتقابله وإنت ماشي.</div>"),
learn('<div dir="ltr" style="font-size:17px;line-height:1.9"><b>go straight ahead</b><br><b>turn left</b><br><b>turn right</b><br><b>go past</b><br><b>take the first right</b><br><b>take the second right</b></div>','u23-4-uk'),
mc("اختار التعبير الصح: تمشي على طول","___",["go straight ahead","turn left"],0,H_DIR),
mc("اختار التعبير الصح: تلف يمين","___",["turn right","turn left"],0,H_DIR),
sec("23.5 — علّم على الاتجاه الصح<br><span style='font-size:16px;font-weight:600'>Mark the directions that lead to the correct places on the map</span>","كل مكان ليه جملتين — واحدة بس توصّله صح. اتتبع الطريق على الخريطة."),
rule(img('u23-5-map.jpg',330)+"<div dir='rtl'>ابدأ من <b>You are here</b> وامشي بالجملة على الخريطة. الجملة الصح هي اللي بتوقف عند المكان المطلوب، والغلط بتوديك مكان تاني أو على الناحية الغلط.</div>"),
mc("","For the Bridge Café:<br>Take the first right. The café is on the left.<br>Take the first left. The café is on the right.",["Take the first right. The café is on the left.","Take the first left. The café is on the right."],0,H_DIR,"u23-5-eg-us"),
mc("١) For the train station","Take the second left. The station is on the right.<br>Take the second right. The station is on the left.",["Take the second right. The station is on the left.","Take the second left. The station is on the right."],0,H_DIR,"u23-5-1-us"),
mc("٢) For the Elm Tree Restaurant","Take the first left, then turn right. The restaurant is on the right.<br>Take the second left, then turn right. The restaurant is on the left.",["Take the first left, then turn right. The restaurant is on the right.","Take the second left, then turn right. The restaurant is on the left."],0,H_DIR,"u23-5-2-us"),
mc("٣) For the hospital","Take the second right, and the hospital is on the left.<br>Take the second left, and the hospital is on the right.",["Take the second left, and the hospital is on the right.","Take the second right, and the hospital is on the left."],0,H_DIR,"u23-5-3-us"),
mc("٤) For the Supreme Hotel","Take the first left, then go straight ahead. The hotel is on the right.<br>Take the first right, then go straight ahead. The hotel is on the left.",["Take the first left, then go straight ahead. The hotel is on the right.","Take the first right, then go straight ahead. The hotel is on the left."],0,H_DIR,"u23-5-4-us"),
mc("٥) For the castle","Take the first left, then turn right. The castle is on the left.<br>Take the first left, then turn left. The castle is on the right.",["Take the first left, then turn left. The castle is on the right.","Take the first left, then turn right. The castle is on the left."],0,H_DIR,"u23-5-5-us"),
sec("23.6 — كلمات الاتجاهات<br><span style='font-size:16px;font-weight:600'>Vocabulary: directions (صفحة ٨٦)</span>","إحداشر كلمة بتوصف مكان الحاجة بالنسبة لحاجة تانية."),
learn('<div dir="ltr" style="font-size:20px">next to</div><div style="font-size:15px">جنب — جانب بعض</div>','u23-6-nextto-uk'),
learn('<div dir="ltr" style="font-size:20px">opposite</div><div style="font-size:15px">قصاد — على الناحية التانية</div>','u23-6-opposite-uk'),
learn('<div dir="ltr" style="font-size:20px">between</div><div style="font-size:15px">بين اتنين</div>','u23-6-between-uk'),
learn('<div dir="ltr" style="font-size:20px">on the corner</div><div style="font-size:15px">على الناصية</div>','u23-6-onthecorner-uk'),
learn('<div dir="ltr" style="font-size:20px">behind</div><div style="font-size:15px">ورا</div>','u23-6-behind-uk'),
learn('<div dir="ltr" style="font-size:20px">in front of</div><div style="font-size:15px">قدام</div>','u23-6-infrontof-uk'),
learn('<div dir="ltr" style="font-size:20px">on the right</div><div style="font-size:15px">على اليمين</div>','u23-6-ontheright-uk'),
learn('<div dir="ltr" style="font-size:20px">on the left</div><div style="font-size:15px">على الشمال</div>','u23-6-ontheleft-uk'),
learn('<div dir="ltr" style="font-size:20px">intersection (US)<br>crossroads (UK)</div><div style="font-size:15px">تقاطع — مكان ما شارعين بيقابلوا بعض</div>','u23-6-intersection-usuk'),
learn('<div dir="ltr" style="font-size:20px">block</div><div style="font-size:15px">البلوك — المسافة بين شارعين</div>','u23-6-block-uk'),
mc("البنك ___ مكتب البريد (جانب بعض).","The bank is ___ the post office.",["next to","opposite"],0,H_VOC),
mc("المتحف ___ البنك (قصاده على الناحية التانية).","The museum is ___ the bank.",["opposite","next to"],0,H_VOC),
mc("المقهى ___ السينما والفندق (بينهم).","The café is ___ the cinema and the hotel.",["between","behind"],0,H_VOC),
mc("الكشك ___ التقاطع (على الناصية).","The kiosk is ___ of the intersection.",["on the corner","in front of"],0,H_VOC),
sec("23.7 — املأ الفراغ بكلمة اتجاه<br><span style='font-size:16px;font-weight:600'>Fill in the gaps using directions</span>","كل صورة بتوريك مكانين — شوف العلاقة بينهم."),
mc("",img('u23-7-eg.jpg',300)+"Example: The Rathbone Theater is ___ the park.",["opposite","next to"],0,H_VOC,"u23-7-eg-uk"),
mc("١)",img('u23-7-1.jpg',300)+"The supermarket is ___ the post office.",["next to","behind"],0,H_VOC,"u23-7-1-uk"),
mc("٢)",img('u23-7-2.jpg',300)+"The museum is ___ the café.",["behind","between"],0,H_VOC,"u23-7-2-uk"),
mc("٣)",img('u23-7-3.jpg',300)+"The station is ___ the church.",["in front of","on the corner"],0,H_VOC,"u23-7-3-uk"),
mc("٤)",img('u23-7-4.jpg',300)+"The cinema is on the ___ of the intersection.",["corner","block"],0,H_VOC,"u23-7-4-uk"),
mc("٥)",img('u23-7-5.jpg',300)+"The post office is ___ the café and the supermarket.",["between","opposite"],0,H_VOC,"u23-7-5-uk"),
sec("23.8 — الأمر المنفي<br><span style='font-size:16px;font-weight:600'>Key language: negative imperative (صفحة ٨٧)</span>","عشان تنهاه: Do not أو Don’t قبل الفعل."),
rule("<div><b>turn right</b> ← <b>Don’t turn right.</b> / <b>Do not turn right.</b></div><div style='margin-top:6px'>Don’t = اختصار Do not. بتيجي قبل الفعل على طول، والفعل بيفضل زي ما هو.</div>"),
learn('<div dir="ltr" style="font-size:20px;line-height:1.8"><b>Do not turn right.</b><br><b>Don’t turn right.</b></div>','u23-8-us'),
mc("اختار النفي الصح:","___",["Don’t turn right.","Not turn right."],0,H_NEG),
mc("اختار النفي الصح:","___",["Don’t go straight ahead.","No go straight ahead."],0,H_NEG),
sec("23.9 — أمثلة على النفي<br><span style='font-size:16px;font-weight:600'>Further examples: negative imperative</span>","نفس الفكرة في مواقف تانية."),
learn('<div dir="ltr" style="font-size:19px;line-height:1.9"><b>Don’t eat that cake.</b><br><b>Don’t sit there.</b></div>','u23-9-uk'),
mc("اختار النفي الصح:","___",["Don’t eat that cake.","Don’t eating that cake."],0,H_NEG),
mc("اختار النفي الصح:","___",["Don’t sit there.","Not sit there."],0,H_NEG),
sec("23.10 — حوّل الجملة لمنفي<br><span style='font-size:16px;font-weight:600'>Rewrite the sentences as negative imperatives</span>","حط Don’t قبل الفعل وسيب باقي الجملة زي ما هي."),
mc("","Example: Take the first left. → ___",["Don’t take the first left.","Don’t took the first left."],0,H_NEG,"u23-10-eg-us"),
mc("١)","Read that book. → ___",["Don’t read that book.","Not read that book."],0,H_NEG,"u23-10-1-us"),
mc("٢)","Go past the hotel. → ___",["Don’t go past the hotel.","Don’t went past the hotel."],0,H_NEG,"u23-10-2-us"),
mc("٣)","Give that to the cat. → ___",["Don’t give that to the cat.","Don’t gave that to the cat."],0,H_NEG,"u23-10-3-us"),
mc("٤)","Have a shower. → ___",["Don’t have a shower.","Don’t has a shower."],0,H_NEG,"u23-10-4-us"),
mc("٥)","Drive to the mall. → ___",["Don’t drive to the mall.","Not drive to the mall."],0,H_NEG,"u23-10-5-us"),
sec("23.11 — اسمع وطابق<br><span style='font-size:16px;font-weight:600'>Listen and match the directions to the places</span>","كل خريطة ليها تسجيل بيوصف الطريق — شوف بيوصّل لأنهي مكان."),
rule("<div dir='rtl'>الخمس خرايط فوق بعض في الكتاب، وكل واحدة ليها تسجيل. اسمع التسجيل، امشي على الخريطة، وبعدين اختار المكان اللي الطريق بيوقف عنده.</div>"),
mc("",img('u23-11-eg.jpg',300)+"Example — where do these directions lead?",["Hotel Bel Air","Movie theater","Swimming pool","Science museum","Library"],0,H_MATCH,"u23-11-eg-usuk"),
mc("",img('u23-11-1.jpg',300)+"1) — where do these directions lead?",["Movie theater","Hotel Bel Air","Swimming pool","Science museum","Library"],0,H_MATCH,"u23-11-1-us"),
mc("",img('u23-11-2.jpg',300)+"2) — where do these directions lead?",["Swimming pool","Movie theater","Hotel Bel Air","Science museum","Library"],0,H_MATCH,"u23-11-2-usuk"),
mc("",img('u23-11-3.jpg',300)+"3) — where do these directions lead?",["Science museum","Swimming pool","Movie theater","Hotel Bel Air","Library"],0,H_MATCH,"u23-11-3-usuk"),
mc("",img('u23-11-4.jpg',300)+"4) — where do these directions lead?",["Library","Science museum","Swimming pool","Movie theater","Hotel Bel Air"],0,H_MATCH,"u23-11-4-usuk"),
sec("المراجعة<br><span style='font-size:16px;font-weight:600'>Checklist — صفحة ٨٧</span>","Imperatives · Directions · Finding your way"),
]
open('assets/dk-lessons-u23.js','w').write("window.DK_LESSONS=window.DK_LESSONS||{};\nwindow.DK_LESSONS['dk-23']="+json.dumps(S,ensure_ascii=False)+";\n")
ent=add_audio(23)
used=set()
def collect(o):
    if isinstance(o,dict):
        for k,v in o.items():
            if k=='a' and isinstance(v,str) and v.startswith('u23-'): used.add(v)
            if k=='au' and isinstance(v,str): used.add(v)
            collect(v)
    elif isinstance(o,list):
        for v in o: collect(v)
collect(S)
print('cards',len(S),'audio entries',len(ent),'used',len(used))
print('missing',sorted(used-set(ent)))
