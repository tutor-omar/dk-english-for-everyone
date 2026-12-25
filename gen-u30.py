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
def mc(q_ar,q_en,opts,ans,hint):
    q = '<div class="bi-qe" dir="ltr">%s</div>'%q_en if (not q_ar.strip() or q_ar.strip()==q_en.strip()) else '<div class="bi-qe" dir="ltr">%s</div> <div class="bi-qa" dir="rtl">%s</div>'%(q_en,wrap(q_ar))
    return {"t":"mc","q":q,"opts":['<span class="bi-oe" dir="ltr">%s</span>'%x for x in opts],"ans":ans,"hint":wrap(hint),
            "ex":["صح: <b>%s</b>."%opts[ans],"غلط: الصح <b>%s</b>."%opts[ans],"غلط: الصح <b>%s</b>."%opts[ans]]}
H_DRINK="الحاجات اللي بتتشرب اسمها drinks، واللي بتتاكل اسمها food. بص على الصورة في الكتاب لو مش متأكد."
H_FRUIT="الفاكهة بتنمو على شجرة أو نبتة وبتتاكل حلوة. الخضار بتتحط في الأكل المالح."
H_MEAL="الوجبات تلاتة: الصبح breakfast، والضهر lunch، وبالليل dinner."
H_USUK="الكتاب بيعرض الاسم الأمريكي والاسم البريطاني لنفس الحاجة — الاتنين صح، وكل واحد بيتقال في بلده."
H_SWEET="السكر بيحلّي، والزبدة بتتعمل من اللبن وبتتحط على العيش."
H_CAT="قسّم اللي قدامك: مشروبات / فاكهة / خضار / لحوم / نشويات / منتجات لبن. كل كلمة ليها خانة."
def W(en,ar,note=''):
    n='<div style="font-size:14px;color:#5a7d99;margin-top:6px">%s</div>'%note if note else ''
    return '<div dir="ltr" style="font-size:22px;font-weight:800;color:#0b3a5b">%s</div><div style="font-size:17px;margin-top:6px">%s</div>%s'%(en,ar,n)
P1=[('food','أكل'),('drinks','مشروبات'),('breakfast','فطار','أول وجبة في اليوم.'),('lunch','غدا','وجبة وسط النهار.'),
    ('dinner','عشا','وجبة بالليل.'),('meat','لحمة'),('fish','سمك'),('seafood','أكل بحري','جمبري وكابوريا وأشباههم.'),
    ('fruit','فاكهة'),('vegetables','خضار'),('bread','عيش'),('pasta','مكرونة'),('rice','رز'),
    ('noodles','نودلز (شعرية صينية)'),('potatoes','بطاطس'),('milk','لبن'),('cheese','جبنة'),('butter','زبدة'),
    ('yogurt','زبادي'),('eggs','بيض')]
P2=[('sugar','سكر'),('cookie','بسكويت','cookie في أمريكا، وbiscuit في بريطانيا.'),
    ('chocolate','شوكولاتة'),('cake','كيك / تورتة'),('cereal','كورن فليكس (حبوب الفطار)'),('orange','برتقانة'),
    ('apple','تفاحة'),('banana','موزة'),('strawberry','فراولة'),('mango','مانجة'),('sandwich','ساندوتش'),
    ('burger','برجر'),('fries','بطاطس محمرة','fries في أمريكا، وchips في بريطانيا (خد بالك: chips في أمريكا = شيبسي).'),
    ('spaghetti','سباجيتي'),('salad','سلطة'),('coffee','قهوة'),('tea','شاي'),('juice','عصير'),('water','مية'),
    ('lemonade','ليمونادة')]
USUK={'cookie':'u30-1-cookie-usuk','fries':'u30-1-fries-usuk'}
def key(en):
    e=en.split(' ')[0]
    return USUK.get(e,'u30-1-%s-uk'%e.replace('-',''))
S=[sec("الوحدة ٣٠<br>Vocabulary: food and drink<br><span style='font-size:16px;font-weight:600'>الأكل والشرب</span>",
   "الوحدة دي مفردات بس: ٤٠ كلمة للأكل والشرب، كلها بصوت الكتاب. اسمع كل كلمة، وبعدها بنتمرّن على معناها."),
   learn("<div style='font-size:17px'>الوحدة مقسومة جزءين: صفحة ١١٠ فيها ٢٠ كلمة (الوجبات واللحوم والخضار والنشويات ومنتجات اللبن)، وصفحة ١١١ فيها ٢٠ كلمة (السكر والحلويات والفاكهة والساندوتشات والمشروبات).</div>"),
   sec("30.1 — الجزء الأول<br><span style='font-size:16px;font-weight:600'>Food and drink (صفحة ١١٠) · ٢٠ كلمة</span>",
   "أول ٢٠ كلمة: الوجبات، واللحوم، والفاكهة والخضار، والعيش والنشويات، ومنتجات اللبن.")]
for en,ar in [(a,b) for a,b,*_ in P1]:
    pass
for row in P1:
    en,ar=row[0],row[1]; note=row[2] if len(row)>2 else ''
    S.append(learn(W(en,ar,note),key(en)))
S += [mc("إيه اللي بنشربه؟","",["milk","bread"],0,H_DRINK),
      mc("إيه اللي بيتباع في الفرن وبيتاكل مع كل حاجة؟","",["bread","juice"],0,H_CAT),
      mc("إيه اللي وجبة الصبح؟","",["breakfast","dinner"],0,H_MEAL),
      mc("إيه اللي من منتجات اللبن؟","",["cheese","rice"],0,H_CAT),
      mc("إيه اللي بيتحط في الطبق كخضار؟","",["vegetables","meat"],0,H_CAT),
      sec("30.1 — الجزء التاني<br><span style='font-size:16px;font-weight:600'>Food and drink (صفحة ١١١) · ٢٠ كلمة</span>",
          "تاني ٢٠ كلمة: السكر والحلويات، والفاكهة، والساندوتشات، والمشروبات.")]
for row in P2:
    en,ar=row[0],row[1]; note=row[2] if len(row)>2 else ''
    S.append(learn(W(en,ar,note),key(en)))
S += [mc("في أمريكا fries، وفي بريطانيا:","",["chips","cookie"],0,H_USUK),
      mc("في أمريكا cookie، وفي بريطانيا:","",["biscuit","cake"],0,H_USUK),
      mc("إيه اللي فاكهة؟","",["strawberry","cheese"],0,H_FRUIT),
      mc("إيه اللي بيحلّي الشاي؟","",["sugar","butter"],0,H_SWEET),
      mc("إيه اللي مشروب سخن؟","",["coffee","water"],0,H_DRINK),
      mc("إيه اللي بيتعمل من البطاطس؟","",["fries","salad"],0,H_CAT),
      sec("آخر حاجة<br><span style='font-size:16px;font-weight:600'>Checklist</span>","اتأكد إن الأربعين كلمة كلهم عرفتهم بصوتهم ومعناهم."),
      rule(wrap("<div style='direction:rtl;background:#fff;border-radius:12px;padding:12px;color:#0b3a5b'>الوجبات: <b>breakfast</b> · <b>lunch</b> · <b>dinner</b><br>اللحوم: <b>meat</b> · <b>fish</b> · <b>seafood</b><br>النشويات: <b>bread</b> · <b>pasta</b> · <b>rice</b> · <b>noodles</b> · <b>potatoes</b><br>منتجات اللبن: <b>milk</b> · <b>cheese</b> · <b>butter</b> · <b>yogurt</b><br>الفاكهة: <b>orange</b> · <b>apple</b> · <b>banana</b> · <b>strawberry</b> · <b>mango</b><br>المشروبات: <b>coffee</b> · <b>tea</b> · <b>juice</b> · <b>water</b> · <b>lemonade</b></div>"))]
for _c in S:
    if _c.get('t')=='mc' and _c.get('opts') and all(re.match(r'^<span[^>]*>[A-F]\) ', _o) for _o in _c['opts']): _c['ns']=1
open('assets/dk-lessons-u30.js','w').write("window.DK_LESSONS=window.DK_LESSONS||{};\nwindow.DK_LESSONS['dk-30']="+json.dumps(S,ensure_ascii=False)+";\n")
ent=add_audio(30)
used=set()
def collect(o):
    if isinstance(o,dict):
        for k,v in o.items():
            if k in ('a','au') and isinstance(v,str) and v.startswith('u30-'): used.add(v)
            collect(v)
    elif isinstance(o,list):
        for v in o: collect(v)
collect(S)
print('cards',len(S),'audio entries',len(ent),'used',len(used))
print('missing',[k for k in used if k not in ent])
print('unused',[k for k in ent if k not in used])
