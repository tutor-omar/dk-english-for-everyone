# -*- coding: utf-8 -*-
import re, json, os
def wrap(s):
    s=s.replace('<bdi>','').replace('</bdi>','')
    s=re.sub(r'«([^«»]{1,40})»', lambda m:'<span dir="ltr" style="unicode-bidi:isolate;display:inline-block">«'+m.group(1)+'»</span>', s)
    out=[]
    for p in re.split(r'(<[^>]+>)',s):
        if p.startswith('<'): out.append(p); continue
        out.append(re.sub(r"[A-Za-z][A-Za-z0-9'\u2019\.\-]*(?:[\s,\.;:!?/]+[A-Za-z][A-Za-z0-9'\u2019\.\-]*)*[\?\.!,:;]?", lambda m:'<span dir="ltr" style="unicode-bidi:isolate;display:inline-block">'+m.group(0)+'</span>', p))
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
def rule(h): return {"t":"rule","h":wrap(h)}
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
H_NUM="شوف الاسم اللي بعد الفراغ: واحد ولا أكتر من واحد؟ واحد → there is، جمع → there are."
H_NEG="شوف الاسم بعد الفراغ: لو مفرد يبقى isn’t، ولو جمع يبقى aren’t (ومع الجمع في النفي بتيجي any)."
H_NO="«There aren’t any» معناها نفس معنى «There are no» — الاتنين نفي للجمع."
H_LISTEN="اسمع المقطع كامل وخُد بالك من عدد الأماكن وأنواعها، وبعدين قارنها بالصور في صفحة الكتاب."
H_READ="اقرا الإيميل سطر سطر، وكل إجابة موجودة في نص الإيميل نفسه — دوّر على الجملة اللي فيها المكان المطلوب."
H_SAY="بص على الصورة، وقرّر الأول: فيه المكان ده ولا مفيش؟ وبعدين شوف الاسم مفرد ولا جمع."
S=[
sec("الوحدة ٢١<br><span dir='ltr' style='display:inline-block'>Talking about your town</span><br><span style='font-size:16px;font-weight:600'>إزاي تتكلم عن البلد اللي بتسكن فيها</span>",
    "«There is» للمفرد و«There are» للجمع، والنفي بـ isn’t / aren’t / no."),
sec("21.1 — هناك / فيه<br><span style='font-size:16px;font-weight:600'>Key language: “there is” and “there are” (صفحة ٧٦)</span>","حاجة واحدة بـ there is، وأكتر من واحدة بـ there are."),
rule("<div><b>There is</b> + اسم مفرد: <b>There is a hospital in my town.</b></div><div style='margin-top:6px'><b>There are</b> + جمع: <b>There are three hospitals in my town.</b></div><div style='margin-top:6px'>يعني: واحد بس → is، اتنين أو أكتر → are.</div>"),
learn('<div dir="ltr" style="font-size:19px;line-height:1.8"><b>There is a hospital in my town.</b><br><b>There are three hospitals in my town.</b></div>','u21-1-uk'),
mc("املأ الفراغ:","There ___ a hospital in my town.",["is","are"],0,H_NUM),
mc("املأ الفراغ:","There ___ three hospitals in my town.",["are","is"],0,H_NUM),
sec("21.2 — أمثلة<br><span style='font-size:16px;font-weight:600'>Further examples: “there is” and “there are”</span>","نفس الشكل مع أماكن تانية."),
learn('<div dir="ltr" style="font-size:18px;line-height:1.9"><b>There is an airport.</b><br><b>There are two theaters.</b><br><b>There is a hotel.</b><br><b>There are three cafés.</b></div>','u21-2-us'),
mc("املأ الفراغ:","There ___ an airport.",["is","are"],0,H_NUM),
mc("املأ الفراغ:","There ___ three cafés.",["are","is"],0,H_NUM),
sec("21.3 — املأ الفراغ<br><span style='font-size:16px;font-weight:600'>Fill in the gaps using “there is” and “there are”</span>","بص على الصورة في الكتاب، وبعدين اختار there is ولا there are."),
mc("","Example: There ___ a factory.",["is","are"],0,H_NUM,"u21-3-eg-uk"),
mc("١)","There ___ two churches.",["are","is"],0,H_NUM,"u21-3-1-uk"),
mc("٢)","There ___ a swimming pool.",["is","are"],0,H_NUM,"u21-3-2-uk"),
mc("٣)","There ___ a library.",["is","are"],0,H_NUM,"u21-3-3-uk"),
mc("٤)","There ___ two castles.",["are","is"],0,H_NUM,"u21-3-4-uk"),
sec("21.4 — انطق الجمع<br><span style='font-size:16px;font-weight:600'>Say these plurals out loud</span>","اسمع كل كلمة بصوت عالي وراها، وخُد بالك من نهاية الجمع."),
learn('<div dir="ltr" style="font-size:24px;font-weight:800">libraries</div><div style="font-size:16px;color:#35566b;margin-top:4px">مكتبات — المثال</div>','u21-4-eg-us'),
]
for i,(en,ar) in enumerate([("airports","مطارات"),("theaters","مسارح"),("schools","مدارس"),("hospitals","مستشفيات"),("bars","بارات"),("churches","كنائس"),("factories","مصانع"),("offices","مكاتب")],1):
    S.append(learn('<div dir="ltr" style="font-size:24px;font-weight:800">%s</div><div style="font-size:16px;color:#35566b;margin-top:4px">%s</div>'%(en,ar),'u21-4-%d-us'%i))
S+=[
sec("21.5 — بص على الصورة وكمّل<br><span style='font-size:16px;font-weight:600'>Look at the pictures and fill in the gaps (صفحة ٧٧)</span>","كل صورة فيها مكان أو أكتر — اختار الجملة اللي بتوصف الصورة صح."),
mc("مبنى البلدية","Example: There ___ a town hall.",["is","are"],0,H_SAY,"u21-5-eg-a-uk"),
mc("","There ___ two schools.",["is","are"],1,H_SAY,"u21-5-1-a-uk"),
mc("","There ___ two cafés.",["are","is"],0,H_SAY,"u21-5-2-a-uk"),
mc("","There ___ a hospital.",["are","is"],1,H_SAY,"u21-5-3-a-uk"),
mc("","There ___ a restaurant.",["is","are"],0,H_SAY,"u21-5-4-a-uk"),
mc("","There ___ three stores.",["is","are"],1,H_SAY,"u21-5-5-a-uk"),
sec("21.6 — النفي<br><span style='font-size:16px;font-weight:600'>Key language: “there is not” and “there are not any”</span>","نضيف not للمفرد، وnot any للجمع."),
rule("<div><b>There is not a school.</b> → <b>There isn’t a school.</b> (المفرد)</div><div style='margin-top:6px'><b>There are not any schools.</b> → <b>There aren’t any schools.</b> (الجمع)</div><div style='margin-top:6px'>يعني: is not = isn’t، وare not = aren’t، وكلمة <b>any</b> بتيجي مع الجمع في النفي.</div>"),
learn('<div dir="ltr" style="font-size:18px;line-height:1.9"><b>There isn’t a school.</b><br><b>There aren’t any schools.</b></div>','u21-6-uk'),
sec("21.7 — اشطب الكلمة الغلط<br><span style='font-size:16px;font-weight:600'>Cross out the incorrect word in each sentence</span>","كل جملة فيها isn’t وaren’t — واحدة بس الصح."),
mc("","Example: There ___ a castle.",["isn’t","aren’t"],0,H_NEG,"u21-7-eg-a-uk"),
mc("١)","There ___ a theater.",["isn’t","aren’t"],0,H_NEG,"u21-7-1-a-uk"),
mc("٢)","There ___ any factories.",["aren’t","isn’t"],0,H_NEG,"u21-7-2-a-uk"),
mc("٣)","There ___ a bus station.",["isn’t","aren’t"],0,H_NEG,"u21-7-3-a-uk"),
mc("٤)","There ___ any airports.",["aren’t","isn’t"],0,H_NEG,"u21-7-4-a-uk"),
mc("٥)","There ___ any churches.",["aren’t","isn’t"],0,H_NEG,"u21-7-5-a-uk"),
sec("21.8 — طريقة تانية للنفي<br><span style='font-size:16px;font-weight:600'>Another way to say “there aren’t any”</span>","تقدر تقول are no بدل aren’t any — نفس المعنى."),
rule("<div><b>There aren’t any stores.</b> = <b>There are no stores.</b></div><div style='margin-top:6px'>الاتنين معناهم «مفيش محلات». <b>are no</b> أقصر وأسرع في الكلام.</div>"),
learn('<div dir="ltr" style="font-size:19px"><b>There aren’t any stores. → There are no stores.</b></div>','u21-8-us'),
sec("21.9 — أمثلة<br><span style='font-size:16px;font-weight:600'>Further examples: “are no”</span>","نفس الشكل مع أماكن مختلفة."),
learn('<div dir="ltr" style="font-size:18px;line-height:1.9"><b>There are no libraries in Oldtown.</b><br><b>There are no factories in Newport.</b><br><b>There are no schools in our village.</b></div>','u21-9-uk'),
mc("املأ الفراغ:","There are ___ libraries in Oldtown.",["no","any","not"],0,H_NO),
mc("املأ الفراغ:","There are no schools ___ our village.",["in","on","at"],0,"in مع المكان اللي جواه حاجة: in a village / in a town / in a city."),
sec("21.10 — املأ الفراغ<br><span style='font-size:16px;font-weight:600'>Fill in the gaps using “are” and “aren’t” (صفحة ٧٨)</span>","لو الجملة فيها no يبقى are، ولو فيها any يبقى aren’t."),
mc("","Example: There ___ any theaters.",["aren’t","are"],0,H_NEG,"u21-10-eg-us"),
mc("١)","There ___ no castles.",["are","aren’t"],0,H_NEG,"u21-10-1-us"),
mc("٢)","There ___ any factories.",["aren’t","are"],0,H_NEG,"u21-10-2-us"),
mc("٣)","There ___ no hospitals.",["are","aren’t"],0,H_NEG,"u21-10-3-us"),
mc("٤)","There ___ any churches.",["aren’t","are"],0,H_NEG,"u21-10-4-us"),
mc("٥)","There ___ no swimming pools.",["are","aren’t"],0,H_NEG,"u21-10-5-us"),
mc("٦)","There ___ no airports.",["are","aren’t"],0,H_NEG,"u21-10-6-us"),
sec("21.11 — اسمع ورقّم الصور<br><span style='font-size:16px;font-weight:600'>Listen to the audio, then number the pictures in the order they are described</span>","افتح تاب «صفحة الكتاب» على صفحة ٧٨ وشوف الصور A وB وC وD."),
mc("المقطع ١ بيتكلم عن أنهي صورة؟","Recording 1 — which picture?",["A","B","C","D"],1,H_LISTEN,"u21-11-1-uk"),
mc("المقطع ٢ بيتكلم عن أنهي صورة؟","Recording 2 — which picture?",["A","B","C","D"],2,H_LISTEN,"u21-11-2-us"),
mc("المقطع ٣ بيتكلم عن أنهي صورة؟","Recording 3 — which picture?",["A","B","C","D"],0,H_LISTEN,"u21-11-3-us"),
mc("المقطع ٤ بيتكلم عن أنهي صورة؟","Recording 4 — which picture?",["A","B","C","D"],3,H_LISTEN,"u21-11-4-us"),
sec("21.12 — اقرا الإيميل وجاوب<br><span style='font-size:16px;font-weight:600'>Read the email and answer the questions (صفحة ٧٩)</span>","Jamal بيكتب لصاحبه Matt عن البيت الجديد في Littleton."),
learn('<div dir="ltr" style="font-size:14.5px;line-height:1.6"><b>To: Matt — Subject: Our new place</b><br>Hi Matt,<br>We’re in our new house in Littleton and it’s great! There are three schools in the town, so that’s good for the children. There’s also a big swimming pool and Joanne goes there every evening. I work in an office above the supermarket.<br>There are lots of things to do on the weekend. There isn’t a theater, but there are two movie theaters, three restaurants, and a library. There’s also a great museum. We go there every weekend because the children love it!<br>Come and see us soon. It’s easy to get here. There isn’t an airport or a train station, but there’s a bus station.<br>See you soon! Jamal</div>',None),
mc("","Example: There are two schools.",["True","False"],1,H_READ),
mc("١)","There is a supermarket.",["True","False"],0,H_READ),
mc("٢)","There is a theater.",["True","False"],1,H_READ),
mc("٣)","There are four movie theaters.",["True","False"],1,H_READ),
mc("٤)","There are three restaurants.",["True","False"],0,H_READ),
sec("21.13 — اتكلم<br><span style='font-size:16px;font-weight:600'>Look at the picture, then say each sentence out loud, filling in the gaps</span>","نفس فكرة الصور: فيه ولا مفيش، ومفرد ولا جمع."),
mc("","Example: ___ a supermarket.",["There is a supermarket.","There are a supermarket.","There isn’t a supermarket."],0,H_SAY,"u21-13-eg-uk"),
mc("١)","___ a park.",["There is a park.","There isn’t a park.","There are a park."],1,H_SAY,"u21-13-1-uk"),
mc("٢)","___ a hotel.",["There isn’t a hotel.","There is a hotel.","There are a hotel."],1,H_SAY,"u21-13-2-uk"),
mc("٣)","___ no cafés.",["There are no cafés.","There is no cafés.","There aren’t no cafés."],0,H_SAY,"u21-13-3-uk"),
mc("٤)","___ an airport.",["There is an airport.","There isn’t an airport.","There aren’t an airport."],1,H_SAY,"u21-13-4-uk"),
mc("٥)","___ two stores.",["There is two stores.","There are two stores.","There aren’t two stores."],1,H_SAY,"u21-13-5-uk"),
mc("٦)","___ a train station.",["There isn’t a train station.","There is a train station.","There are a train station."],0,H_SAY,"u21-13-6-uk"),
mc("٧)","___ two theaters.",["There is two theaters.","There aren’t two theaters.","There are two theaters."],2,H_SAY,"u21-13-7-uk"),
sec("Checklist — الوحدة ٢١<br><span style='font-size:16px;font-weight:600'>“There is” and “there are” · Towns and buildings · Describing a town</span>","اتأكد إنك عرفت: there is / there are، والنفي isn’t / aren’t any / no، وإنك تقدر توصف بلدك."),
{"t":"end","teaser":"<div>خلصت الوحدة ٢١: بتوصف البلد اللي بتسكن فيها.</div>"},
]
IMG={'u21-5-eg-a-uk':'u21-5-eg','u21-5-1-a-uk':'u21-5-1','u21-5-2-a-uk':'u21-5-2','u21-5-3-a-uk':'u21-5-3',
     'u21-5-4-a-uk':'u21-5-4','u21-5-5-a-uk':'u21-5-5','u21-13-eg-uk':'u21-13','u21-13-1-uk':'u21-13',
     'u21-13-2-uk':'u21-13','u21-13-3-uk':'u21-13','u21-13-4-uk':'u21-13','u21-13-5-uk':'u21-13',
     'u21-13-6-uk':'u21-13','u21-13-7-uk':'u21-13','u21-11-1-uk':'u21-11','u21-11-2-us':'u21-11',
     'u21-11-3-us':'u21-11','u21-11-4-us':'u21-11'}
for c in S:
    if c.get('t')=='mc' and c.get('au') in IMG:
        img=IMG[c['au']]
        c['q']='<img loading="lazy" src="assets/img/%s.jpg" alt="" style="display:block;width:100%%;max-width:340px;margin:0 auto 10px;border-radius:12px">'%img + c['q']
open('assets/dk-lessons-u21.js','w').write("window.DK_LESSONS=window.DK_LESSONS||{};\nwindow.DK_LESSONS['dk-21']="+json.dumps(S,ensure_ascii=False)+";\n")
print('imaged cards', sum(1 for c in S if c.get('t')=='mc' and '<img' in c.get('q','')))
open('assets/dk-lessons-u21.js','w').write("window.DK_LESSONS=window.DK_LESSONS||{};\nwindow.DK_LESSONS['dk-21']="+json.dumps(S,ensure_ascii=False)+";\n")
ent=add_audio(21)
used=set()
def collect(o):
    if isinstance(o,dict):
        for k,v in o.items():
            if k=='a' and isinstance(v,str) and v.startswith('u21-'): used.add(v)
            if k=='au' and isinstance(v,str): used.add(v)
            collect(v)
    elif isinstance(o,list):
        for v in o: collect(v)
collect(S)
print('steps',len(S),'audio entries',len(ent),'used',len(used),'missing',sorted(used-set(ent)))
