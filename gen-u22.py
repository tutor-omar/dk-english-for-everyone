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
H_A="لو الكلمة بعد الفراغ بتبدأ بحرف متحرك (a, e, i, o, u) يبقى an، غير كده a — ولو المكان معروف للحضور بذاته يبقى the."
H_ART="اسأل نفسك: بتتكلم عن حاجة عامة ولا حاجة محددة الاتنين عارفينها؟ لو عامة يبقى a أو an، ولو محددة يبقى the."
H_SOME="شوف الاسم اللي بعد الفراغ: لو مفرد يبقى a أو an، ولو جمع يبقى some."
H_ANY="لو بتسأل عن واحد بس يبقى a، ولو بتسأل عن أكتر من واحد يبقى any."
H_SHORT="الإجابة القصيرة بتاخد نفس الفعل اللي في السؤال: لو السؤال بدأ بـ is يبقى is أو isn’t، ولو بدأ بـ are يبقى are أو aren’t. متكررش باقي الجملة."
H_ORDER="ابدأ بالسؤال نفسه: Is/Are، وبعدين there، وبعدين a/any، وبعدين الاسم، وبعدين المكان. علامة الاستفهام في الآخر."
H_FIX="اقرا الجملة واسأل: الاسم مفرد ولا جمع؟ والجملة مثبتة ولا منفية؟ صلّح على الأساس ده."
S=[
sec("الوحدة ٢٢<br><span dir='ltr' style='display:inline-block'>Using “a” and “the”</span><br><span style='font-size:16px;font-weight:600'>a / an / the / some — إمتى تستخدم إيه</span>",
    "«a» و«an» لحاجة واحدة غير محددة، «the» لحاجة محددة معروفة، و«some» لأكتر من حاجة."),
sec("22.1 — a / an / the<br><span style='font-size:16px;font-weight:600'>Key language: “a / an / the” (صفحة ٨٠)</span>","«a» لأي مكتب (عام)، و«the» للمكتب اللي في شارع معين (محدد)."),
rule("<div><b>a</b> + اسم مفرد عام: <b>I work in a library.</b></div><div style='margin-top:6px'><b>the</b> + حاجة محددة: <b>I work in the library on Main Street.</b></div><div style='margin-top:6px'>لو السامع عارف المكان بالظبط يبقى the، ولو أي مكان من النوع ده يبقى a أو an.</div>"),
learn('<div dir="ltr" style="font-size:19px;line-height:1.8"><b>I work in a library.</b><br><b>I work in the library on Main Street.</b></div>','u22-1-us'),
mc("املأ الفراغ:","I work in ___ library.",["a","the"],0,H_ART),
mc("املأ الفراغ:","I work in ___ library on Main Street.",["the","a"],0,H_ART),
sec("22.2 — أمثلة<br><span style='font-size:16px;font-weight:600'>Further examples: “a / an / the”</span>","قبل الوظايف بنستخدم a/an، ولما نتكلم عن دكتور معين بنستخدم the."),
learn('<div dir="ltr" style="font-size:18px;line-height:1.9"><b>Jim is an artist.</b><br><b>The doctor at my hospital is good.</b><br><b>Is there a bank near here?</b><br><b>I go to the bank on Broad Street.</b></div>','u22-2-uk'),
mc("املأ الفراغ:","Jim is ___ artist.",["an","a"],0,H_A),
mc("املأ الفراغ:","___ doctor at my hospital is good.",["The","A"],0,H_ART),
sec("22.3 — اشطب الكلمة الغلط<br><span style='font-size:16px;font-weight:600'>Cross out the incorrect words in each sentence</span>","في كل جملة كلمة واحدة صح والتانية غلط — اختار الصح."),
mc("","Example: Charlotte is ___ actress.",["an","a","the"],0,H_A,"u22-3-eg-uk"),
mc("١)","___ new teacher is called Miss Jones.",["The","A","An"],0,H_ART,"u22-3-1-uk"),
mc("٢)","There is ___ good café in the park.",["a","an","the"],0,H_ART,"u22-3-2-uk"),
mc("٣)","I work at ___ hotel next to the library.",["the","a","an"],0,H_ART,"u22-3-3-uk"),
mc("٤)","There is ___ swimming pool near my office.",["a","an","the"],0,H_ART,"u22-3-4-uk"),
mc("٥)","It is ___ dog’s favorite toy.",["the","a","an"],0,H_ART,"u22-3-5-uk"),
mc("٦)","Janie is ___ artist at the gallery.",["an","a","the"],0,H_A,"u22-3-6-uk"),
mc("٧)","See you at ___ café at the bus station.",["the","a","an"],0,H_ART,"u22-3-7-uk"),
sec("22.4 — a / some<br><span style='font-size:16px;font-weight:600'>Key language: “a / some” (صفحة ٨١)</span>","لو المكان واحد يبقى a، ولو أكتر من واحد يبقى some."),
rule("<div><b>There is a hotel in the town.</b> (مفرد)</div><div style='margin-top:6px'><b>There are some hotels in the town.</b> (جمع)</div><div style='margin-top:6px'>«some» بتتحط مع الجمع بس، ومش مع المفرد.</div>"),
learn('<div dir="ltr" style="font-size:19px;line-height:1.8"><b>There is a hotel in the town.</b><br><b>There are some hotels in the town.</b></div>','u22-4-uk'),
mc("املأ الفراغ:","There is ___ hotel in the town.",["a","some"],0,H_SOME),
mc("املأ الفراغ:","There are ___ hotels in the town.",["some","a"],0,H_SOME),
sec("22.5 — أمثلة<br><span style='font-size:16px;font-weight:600'>Further examples: “a / some”</span>","نفس القاعدة مع بنك وأطفال وغيرهم."),
learn('<div dir="ltr" style="font-size:18px;line-height:1.9"><b>There is a bank on Main Street.</b><br><b>There are some banks on Main Street.</b><br><b>There is a waiter over there.</b><br><b>There are some children in the park.</b></div>','u22-5-uk'),
mc("املأ الفراغ:","There are ___ banks on Main Street.",["some","a"],0,H_SOME),
mc("املأ الفراغ:","There is ___ waiter over there.",["a","some"],0,H_SOME),
sec("22.6 — املأ بـ a أو some<br><span style='font-size:16px;font-weight:600'>Fill in the gaps with “a” or “some”</span>","بص على الاسم بعد الفراغ: مفرد ولا جمع؟"),
mc("","Example: There is ___ restaurant in the park.",["a","some"],0,H_SOME,"u22-6-eg-us"),
mc("١)","There are ___ stores on Broad Street.",["some","a"],0,H_SOME,"u22-6-1-us"),
mc("٢)","There is ___ café next to the castle.",["a","some"],0,H_SOME,"u22-6-2-us"),
mc("٣)","There are ___ cakes on the table.",["some","a"],0,H_SOME,"u22-6-3-us"),
mc("٤)","There is ___ phone here.",["a","some"],0,H_SOME,"u22-6-4-us"),
mc("٥)","There are ___ factories downtown.",["some","a"],0,H_SOME,"u22-6-5-us"),
sec("22.7 — صلّح الجملة<br><span style='font-size:16px;font-weight:600'>Rewrite the sentences, correcting the errors</span>","كل جملة فيها غلطة واحدة: يا في الفعل يا في a/an/some."),
mc("","Example: There are a movie theater on Main Street.",["There is a movie theater on Main Street.","There are some movie theater on Main Street."],0,H_FIX,"u22-7-eg-us"),
mc("١)","There is some supermarkets in town.",["There are some supermarkets in town.","There is a supermarkets in town."],0,H_FIX,"u22-7-1-us"),
mc("٢)","There are an office near the river.",["There is an office near the river.","There are some office near the river."],0,H_FIX,"u22-7-2-us"),
mc("٣)","There is some chocolate bars in my bag.",["There are some chocolate bars in my bag.","There is a chocolate bars in my bag."],0,H_FIX,"u22-7-3-us"),
mc("٤)","There are a hospital near the bus station.",["There is a hospital near the bus station.","There are some hospital near the bus station."],0,H_FIX,"u22-7-4-us"),
sec("22.8 — أسئلة بـ a / any<br><span style='font-size:16px;font-weight:600'>Key language: questions with “a / any” (صفحة ٨٢)</span>","في السؤال: لو بتسأل عن واحد يبقى a، ولو عن أكتر من واحد يبقى any."),
rule("<div><b>Is there a hotel in the town?</b> — نسأل عن واحد.</div><div style='margin-top:6px'><b>Are there any hotels in the town?</b> — نسأل عن أكتر من واحد.</div><div style='margin-top:6px'>«any» بتتحط في السؤال والجمع، مش في المفرد.</div>"),
learn('<div dir="ltr" style="font-size:19px;line-height:1.8"><b>Is there a hotel in the town?</b><br><b>Are there any hotels in the town?</b></div>','u22-8-uk'),
mc("املأ الفراغ:","Is there ___ hotel in the town?",["a","any"],0,H_ANY),
mc("املأ الفراغ:","Are there ___ hotels in the town?",["any","a"],0,H_ANY),
sec("22.9 — أمثلة على الأسئلة<br><span style='font-size:16px;font-weight:600'>Further examples: questions with “a / any”</span>","نفس القاعدة مع مطعم ومصانع."),
learn('<div dir="ltr" style="font-size:18px;line-height:1.9"><b>Is there a restaurant?</b><br><b>Is there a hospital?</b><br><b>Are there any factories?</b><br><b>Are there any theaters?</b></div>','u22-9-uk'),
mc("املأ الفراغ:","Is there ___ restaurant?",["a","any"],0,H_ANY),
mc("املأ الفراغ:","Are there ___ factories?",["any","a"],0,H_ANY),
sec("22.10 — اشطب الغلط في السؤال<br><span style='font-size:16px;font-weight:600'>Cross out the incorrect words in each question</span>","في السؤال، المفرد بياخد a والجمع بياخد any."),
mc("","Example: Is there ___ hospital in the town?",["a","an","any"],0,H_ANY,"u22-10-eg-uk"),
mc("١)","Are there ___ stores on your street?",["any","a","an"],0,H_ANY,"u22-10-1-uk"),
mc("٢)","Is there ___ airport near Littleton?",["a","an","any"],0,H_ANY,"u22-10-2-uk"),
mc("٣)","Are there ___ mosques in the city?",["any","a","an"],0,H_ANY,"u22-10-3-uk"),
mc("٤)","Is there ___ swimming pool downtown?",["a","an","any"],0,H_ANY,"u22-10-4-uk"),
mc("٥)","Are there ___ offices in that building?",["any","a","an"],0,H_ANY,"u22-10-5-uk"),
sec("22.11 — رتّب الكلمات<br><span style='font-size:16px;font-weight:600'>Rewrite the sentences, putting the words in the correct order</span>","رتّب الكلمات عشان تطلع سؤال صح."),
mc("","Example: any / in / town? / Are / your / factories / there",["Are there any factories in your town?","There are any factories in your town?"],0,H_ORDER,"u22-11-eg-uk"),
mc("١)","there / here? / a / Is / supermarket / near",["Is there a supermarket near here?","There is a supermarket near here?"],0,H_ORDER,"u22-11-1-uk"),
mc("٢)","on / there / any / Elm Road? / Are / cafés",["Are there any cafés on Elm Road?","There are any cafés on Elm Road?"],0,H_ORDER,"u22-11-2-uk"),
mc("٣)","Are / your house? / there / any / near / hotels",["Are there any hotels near your house?","There are any hotels near your house?"],0,H_ORDER,"u22-11-3-uk"),
mc("٤)","a / café / office? / there / near / Is / your",["Is there a café near your office?","There is a café near your office?"],0,H_ORDER,"u22-11-4-uk"),
mc("٥)","the / there / a bar / next to / Is / bank?",["Is there a bank next to the bar?","There is a bank next to the bar?"],0,H_ORDER,"u22-11-5-uk"),
sec("22.12 — الإجابات القصيرة<br><span style='font-size:16px;font-weight:600'>Key language: short answers (صفحة ٨٣)</span>","مش لازم تكرر السؤال كله — جاوب بالفعل بس."),
rule("<div><b>Is there a hotel in the town?</b> — <b>Yes, there is.</b> / <b>No, there isn’t.</b></div><div style='margin-top:6px'><b>Are there any hotels in the town?</b> — <b>Yes, there are.</b> / <b>No, there aren’t.</b></div><div style='margin-top:6px'>الإجابة القصيرة = Yes/No + there + نفس الفعل.</div>"),
learn('<div dir="ltr" style="font-size:18px;line-height:1.9"><b>Yes, there is.</b> — <b>No, there isn’t.</b><br><b>Yes, there are.</b> — <b>No, there aren’t.</b></div>','u22-12-usuk'),
mc("إجابة سؤال: Is there a hotel in the town?","Is there a hotel in the town?",["Yes, there is.","Yes, there are."],0,H_SHORT),
mc("إجابة سؤال: Are there any hotels in the town?","Are there any hotels in the town?",["Yes, there are.","Yes, there is."],0,H_SHORT),
sec("22.13 — املأ بالإجابة القصيرة<br><span style='font-size:16px;font-weight:600'>Fill in the gaps with short answers</span>","شوف السؤال بيبدأ بـ is ولا are، ولو No يبقى isn’t / aren’t."),
mc("","Example: Are there any theaters in Littleton? — No, ___.",["there aren’t","there isn’t"],0,H_SHORT,"u22-13-eg-uk"),
mc("١)","Is there a church on Main Street? — Yes, ___.",["there is","there are"],0,H_SHORT,"u22-13-1-uk"),
mc("٢)","Are there any pens in your bag? — Yes, ___.",["there are","there is"],0,H_SHORT,"u22-13-2-uk"),
mc("٣)","Is there a post office near here? — No, ___.",["there isn’t","there aren’t"],0,H_SHORT,"u22-13-3-uk"),
mc("٤)","Are there any supermarkets on Station Road? — Yes, ___.",["there are","there is"],0,H_SHORT,"u22-13-4-uk"),
mc("٥)","Is there a school near your house? — No, ___.",["there isn’t","there aren’t"],0,H_SHORT,"u22-13-5-uk"),
mc("٦)","Are there any dogs in the hotel? — No, ___.",["there aren’t","there isn’t"],0,H_SHORT,"u22-13-6-uk"),
sec("22.14 — الخريطة<br><span style='font-size:16px;font-weight:600'>Look at the map and answer the questions, speaking out loud</span>","بص على الخريطة، وجاوب بصوت عالي بإجابة قصيرة."),
rule("<div><img loading=\"lazy\" src=\"assets/img/u22-14-map.jpg\" alt=\"\" style=\"display:block;width:100%;max-width:360px;margin:0 auto 10px;border-radius:12px\"><div dir='rtl'>بص على الخريطة وجاوب الأربع أسئلة اللي جاية بصوت عالي، بإجابة قصيرة.</div></div>"),
learn('<div dir="ltr" style="font-size:18px;line-height:1.9"><b>Is there a library?</b><br><b>Yes, there is.</b></div>','u22-14-eg-us'),
learn('<div dir="ltr" style="font-size:18px;line-height:1.9"><b>Are there any hotels?</b></div>','u22-14-1-us'),
learn('<div dir="ltr" style="font-size:18px;line-height:1.9"><b>Is there a church?</b></div>','u22-14-2-us'),
learn('<div dir="ltr" style="font-size:18px;line-height:1.9"><b>Are there two cafés?</b></div>','u22-14-3-us'),
learn('<div dir="ltr" style="font-size:18px;line-height:1.9"><b>Is there a supermarket?</b></div>','u22-14-4-us'),
sec("المراجعة<br><span style='font-size:16px;font-weight:600'>Checklist — صفحة ٨٣</span>","Definite and indefinite articles · Places in town · Using articles"),
]
open('assets/dk-lessons-u22.js','w').write("window.DK_LESSONS=window.DK_LESSONS||{};\nwindow.DK_LESSONS['dk-22']="+json.dumps(S,ensure_ascii=False)+";\n")
ent=add_audio(22)
used=set()
def collect(o):
    if isinstance(o,dict):
        for k,v in o.items():
            if k=='a' and isinstance(v,str) and v.startswith('u22-'): used.add(v)
            if k=='au' and isinstance(v,str): used.add(v)
            collect(v)
    elif isinstance(o,list):
        for v in o: collect(v)
collect(S)
print('cards',len(S),'audio entries',len(ent),'used',len(used),'missing',sorted(used-set(ent)))
