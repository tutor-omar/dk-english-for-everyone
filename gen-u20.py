# -*- coding: utf-8 -*-
import re, json, os
def wrap(s):
    s=s.replace('<bdi>','').replace('</bdi>','')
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
    p='assets/dk-audio.js'; s=open(p).read(); i=s.find('{audio:{')+len('{audio:{')
    s=s[:i]+','.join('"%s": "%s"'%(k,v) for k,v in ent.items())+', '+s[i:]
    open(p,'w').write(s); return ent
def sec(h,sub): return {"t":"section","h":wrap(h),"sub":wrap(sub)}
def learn(h,a): return {"t":"learn","h":wrap(h),"a":a}
def rule(h): return {"t":"rule","h":wrap(h)}
def mc(q_ar,q_en,opts,ans,hint,au=None):
    q = '<div class="bi-qe" dir="ltr">%s</div>'%q_en if not q_ar.strip() else '<div class="bi-qe" dir="ltr">%s</div> <div class="bi-qa" dir="rtl">%s</div>'%(q_en,wrap(q_ar))
    d={"t":"mc","q":q,"opts":['<span class="bi-oe" dir="ltr">%s</span>'%x for x in opts],"ans":ans,"hint":wrap(hint),
       "ex":["صح: <b>%s</b>."%opts[ans],"غلط: الصح <b>%s</b>."%opts[ans],"غلط: الصح <b>%s</b>."%opts[ans]]}
    if au: d["au"]=au
    return d
W=[("village","قرية","village"),("town","بلدة (أصغر من مدينة)","town"),("city","مدينة كبيرة","city"),
   ("hospital","مستشفى","hospital"),("police station","قسم شرطة","policestation"),("bus station","محطة أتوبيسات","busstation"),
   ("bus stop","موقف أتوبيس","busstop"),("train station","محطة قطار","trainstation"),("airport","مطار","airport"),
   ("school","مدرسة","school"),("factory","مصنع","factory"),("supermarket","سوبر ماركت","supermarket"),
   ("store (US) / shop (UK)","دكان / محل","store"),("pharmacy","صيدلية","pharmacy"),("bank","بنك","bank"),
   ("post office","مكتب بريد","postoffice"),("library","مكتبة","library"),("museum","متحف","museum"),
   ("town hall","مبنى البلدية","townhall"),("castle","قلعة","castle"),("office building","عمارة مكاتب","officebuilding"),
   ("park","حديقة عامة","park"),("bridge","كوبري","bridge"),("swimming pool","حمام سباحة","swimmingpool"),
   ("restaurant","مطعم","restaurant"),("café","كافيه","cafe"),("bar","بار","bar"),
   ("movie theater (US) / cinema (UK)","سينما","movietheater"),("theater (US) / theatre (UK)","مسرح","theater"),
   ("hotel","فندق","hotel"),("church","كنيسة","church"),("mosque","جامع","mosque"),
   ("synagogue","معبد يهودي","synagogue"),("temple","معبد","temple"),
   ("here","هنا","here"),("there","هناك","there"),("near","قريب","near"),("far","بعيد","far")]
def key(stem,acc='us'):
    if stem in ('movietheater','store'): acc='usuk'
    return 'u20-1-%s-%s'%(stem,acc)
S=[sec("الوحدة ٢٠<br><span dir='ltr' style='display:inline-block'>Vocabulary</span><br><span style='font-size:16px;font-weight:600'>أماكن في البلد</span>",
       "كلمات الأماكن اللي بتشوفها في أي بلد، كل كلمة بصوتها ومعناها."),
   sec("20.1 — Around town<br><span style='font-size:16px;font-weight:600'>أماكن حول البلد (صفحة ٧٤)</span>","كل كارت كلمة واحدة: اسمعها، واربطها بالصورة اللي في صفحة الكتاب."),
   rule("<div>الكلمات دي أسماء أماكن. خد بالك من الفرق بين <b>town</b> (بلدة) و<b>city</b> (مدينة كبيرة)، وبين <b>bus station</b> (محطة الأتوبيسات) و<b>bus stop</b> (موقف واحد).</div>")]
for en,ar,stem in W[:18]:
    S.append(learn('<div dir="ltr" style="font-size:24px;font-weight:800">%s</div><div style="font-size:17px;color:#35566b;margin-top:4px">%s</div>'%(en,ar), key(stem)))
S.append(sec("20.1 — تاني<br><span style='font-size:16px;font-weight:600'>Around town (صفحة ٧٥)</span>","باقي الأماكن، وكمان أربع كلمات بتقول المكان: here / there / near / far."))
for en,ar,stem in W[18:]:
    S.append(learn('<div dir="ltr" style="font-size:24px;font-weight:800">%s</div><div style="font-size:17px;color:#35566b;margin-top:4px">%s</div>'%(en,ar), key(stem)))
S.append(sec("تدرّب على الكلمات<br><span style='font-size:16px;font-weight:600'>Practice</span>","من غير ما تبص على الكروت اللي فاتت."))
H="اقرا الكلمة العربية الأول، وفكّر في الكلمة الإنجليزية وصوتها قبل ما تختار."
S+= [
 mc("فين بنشتري الدوا؟","Where do you buy medicine?",["pharmacy","library","bank"],0,H,"u20-1-pharmacy-us"),
 mc("فين بنستعير كتب؟","Where do you borrow books?",["library","museum","store"],0,H,"u20-1-library-us"),
 mc("فين بنبعت الرسايل؟","Where do you send letters?",["post office","police station","town hall"],0,H,"u20-1-postoffice-us"),
 mc("مبنى إدارة البلد؟","The building for the town’s offices?",["town hall","factory","castle"],0,H,"u20-1-townhall-us"),
 mc("اللي بيعدّي فوق النهر؟","It goes over a river or a road.",["bridge","park","bus stop"],0,H,"u20-1-bridge-us"),
 mc("فين بنعوم في الماية؟","Where do you swim?",["swimming pool","restaurant","hotel"],0,H,"u20-1-swimmingpool-us"),
 mc("مبنى قديم جدا وكان بيت ملوك؟","An old strong building from history.",["castle","school","office building"],0,H,"u20-1-castle-us"),
 mc("فين بنشوف حاجات قديمة وآثار؟","Where do you see old and rare things?",["museum","supermarket","café"],0,H,"u20-1-museum-us"),
 mc("كلمة معناها «هنا»:","Which word means “here”?",["here","there","near"],0,H,"u20-1-here-us"),
 mc("كلمة معناها «بعيد»:","Which word means “far”?",["far","near","there"],0,H,"u20-1-far-us"),
]
S.append(sec("Checklist — الوحدة ٢٠<br><span style='font-size:16px;font-weight:600'>Vocabulary: around town</span>","اتأكد إنك عرفت أسماء الأماكن، والفرق بين here / there وnear / far."))
S.append({"t":"end","teaser":"<div>خلصت الوحدة ٢٠: عندك قاموس صغير لأماكن البلد.</div>"})
open('assets/dk-lessons-u20.js','w').write("window.DK_LESSONS=window.DK_LESSONS||{};\nwindow.DK_LESSONS['dk-20']="+json.dumps(S,ensure_ascii=False)+";\n")
print('steps',len(S),'audio',len(add_audio(20)))
