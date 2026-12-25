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
H_COUNT="الاسم المعدود بنقدر نعدّه واحد واحد (بيضة، تفاحة). غير المعدود مش بنقدر نفصله ونعدّه (رز، لبن)."
H_SOME="some بتنفع للاتنين، لكن مش بنحط a/an ولا رقم قبل الاسم غير المعدود."
H_ANY="في النفي والسؤال بنبدّل some بـ any."
H_BE="شوف الاسم اللي بعد الفراغ: معدود ولا لأ. المعدود بياخد are، وغير المعدود بياخد is."
H_HM="many مع المعدود، much مع غير المعدود. بص على الكلمة اللي بعد الفراغ."
H_CONT="الحاوية بتاخد الجمع، والاسم غير المعدود بيفضل زي ما هو: two bottles of water."
def W(en,ar,note=''):
    n='<div style="font-size:14px;color:#5a7d99;margin-top:6px">%s</div>'%note if note else ''
    return '<div dir="ltr" style="font-size:22px;font-weight:800;color:#0b3a5b">%s</div><div style="font-size:17px;margin-top:6px">%s</div>%s'%(en,ar,n)
S=[sec("الوحدة ٣١<br>Counting<br><span style='font-size:16px;font-weight:600'>العدّ: المعدود وغير المعدود</span>",
 "الوحدة دي قواعد: إزاي تفرّق بين الاسم اللي بنعدّه واللي مش بنعدّه، وإزاي تسأل عن الكمية، وإيه أسماء حاويات الأكل."),
 learn("<div style='font-size:17px'>في الإنجليزي كل اسم يا إما <b>countable</b> (بنعدّه) يا إما <b>uncountable</b> (مش بنعدّه). الوحدة على ٤ صفحات: ١١٢ المعدود وغير المعدود، ١١٣ النفي والسؤال، ١١٤ حاويات الأكل، ١١٥ السؤال بـ how much و how many.</div>")]
# 31.1
S += [sec("31.1 — Key language<br><span style='font-size:16px;font-weight:600'>Countable and uncountable (صفحة ١١٢)</span>",
  "أربع جمل بتوضّح الفرق كله: بيضة واحدة، أربع بيضات، شوية بيض، وشوية رز."),
 learn(W("There is an egg.","فيه بيضة واحدة.","egg معدودة: بنحط قبلها a/an أو رقم."),"u31-1-us"),
 learn(W("There are four eggs.","فيه أربع بيضات.","بنعدّها بالرقم، والفعل بيبقى are.")),
 learn(W("There are some eggs.","فيه شوية بيض.","some لما العدد كبير ومش مستاهل نعدّه.")),
 learn(W("There is some rice.","فيه شوية رز.","rice مش معدودة: مفيش a rice ولا رقم، والفعل مفرد is.")),
 rule(wrap("<div style='direction:rtl;background:#fff;border-radius:12px;padding:12px;color:#0b3a5b'>معدود (countable): <b>a</b> / <b>an</b> / رقم + الاسم → <b>an apple</b> · <b>two apples</b><br>غير معدود (uncountable): <b>some</b> بس → <b>some milk</b><br>الاسم غير المعدود فعله دايماً مفرد: <b>There is some rice.</b></div>"))]
# 31.2
S += [sec("31.2 — Further examples<br><span style='font-size:16px;font-weight:600'>أمثلة زيادة (صفحة ١١٢)</span>",
  "تمانية أمثلة: أربعة معدودة (a/an/رقم) وأربعة غير معدودة (some). اسمع كل واحدة."),
 learn(W("a sandwich","ساندوتش واحد"),"u31-2-uk"),
 learn(W("an apple","تفاحة واحدة","قبل الحرف المتحرك بنحط an مش a.")),
 learn(W("some milk","شوية لبن")),
 learn(W("some water","شوية مية")),
 learn(W("four bananas","أربع موزات")),
 learn(W("two burgers","برجرتين")),
 learn(W("some spaghetti","شوية سباجيتي")),
 learn(W("some sugar","شوية سكر"))]
# 31.3
S += [sec("31.3 — Cross out<br><span style='font-size:16px;font-weight:600'>اشطب الكلمة الغلط (صفحة ١١٢)</span>",
  "كل جملة فيها اختيارين، واحد بس صح. اسأل نفسك الأول: الاسم اللي بعد الفراغ معدود ولا لأ؟"),
 mc("Michael has — milk.","Michael has ___ milk.",["two","some"],1,H_SOME),
 mc("Jake has — apple.","Jake has ___ apple.",["an","some"],0,H_COUNT),
 mc("There is — coffee.","There is ___ coffee.",["a","some"],1,H_SOME),
 mc("Reena eats — spaghetti.","Reena eats ___ spaghetti.",["a","some"],1,H_SOME),
 mc("I've got — bananas.","I've got ___ bananas.",["a","some"],1,H_SOME),
 learn("<div style='font-size:17px'>خد بالك: <b>eggs</b> معدودة، فـ«There are two eggs» و«There are some eggs» الاتنين صح. الكتاب في التمرين ده بيشطب اللي مش ينفع، ولو الاتنين ينفعوا مفيش شطب.</div>")]
# 31.4
S += [sec("31.4 — Key language<br><span style='font-size:16px;font-weight:600'>Negatives and questions (صفحة ١١٣)</span>",
  "نفس الفكرة بس في النفي والسؤال: some بتبدّل any، والفعل بيتغيّر حسب الاسم."),
 learn(W("There are some eggs.","فيه شوية بيض."),"u31-4-uk"),
 learn(W("There aren't any eggs.","مفيش بيض.","نفي المعدود: aren't any.")),
 learn(W("Are there any eggs?","فيه بيض؟","سؤال المعدود: Are there any…؟")),
 learn(W("There is some rice.","فيه شوية رز.")),
 learn(W("There isn't any rice.","مفيش رز.","نفي غير المعدود: isn't any.")),
 learn(W("Is there any rice?","فيه رز؟","سؤال غير المعدود: Is there any…؟")),
 rule(wrap("<div style='direction:rtl;background:#fff;border-radius:12px;padding:12px;color:#0b3a5b'>معدود: <b>There are some…</b> → <b>There aren't any…</b> → <b>Are there any…?</b><br>غير معدود: <b>There is some…</b> → <b>There isn't any…</b> → <b>Is there any…?</b><br>في النفي والسؤال: <b>any</b> مش some.</div>"))]
# 31.5
S += [sec("31.5 — Fill the gaps<br><span style='font-size:16px;font-weight:600'>كمّل الجملة (صفحة ١١٣)</span>",
  "الجُمل دي إما إثبات أو نفي أو سؤال. أول حاجة: علامة الاستفهام في الآخر ولا لأ؟ تاني حاجة: الاسم معدود ولا لأ؟"),
 mc("— any bananas?","___ any bananas?",["Are there","Is there"],0,H_BE),
 mc("— some bananas.","___ some bananas.",["There are","There is"],0,H_BE),
 mc("— any bananas.","___ any bananas.",["There aren't","There isn't"],0,H_BE),
 mc("— any milk?","___ any milk?",["Is there","Are there"],0,H_BE),
 mc("— some chocolate.","___ some chocolate.",["There is","There are"],0,H_BE),
 mc("— any apples.","___ any apples.",["There aren't","There isn't"],0,H_BE)]
# 31.6
S += [sec("31.6 — Answer out loud<br><span style='font-size:16px;font-weight:600'>جاوب بصوت عالي (صفحة ١١٣)</span>",
  "السؤال مسموع، والجواب بيتكمّل بالكلام. اسمع السؤال الأول وبعدين اختار الرد الصح."),
 mc("Are there any burgers? — …","Are there any burgers?",["No, there aren't.","No, there isn't."],0,H_BE),
 mc("Is there any milk? — …","Is there any milk?",["Yes, there is.","Yes, there are."],0,H_BE),
 mc("Is there any spaghetti? — …","Is there any spaghetti?",["Yes, there is.","Yes, there are."],0,H_BE),
 learn(W("No, there isn't.","لأ، مفيش.","الرد على Is there…؟ دايماً there is / there isn't.")),
 learn(W("No, there aren't.","لأ، مفيش.","الرد على Are there…؟ دايماً there are / there aren't."))]
# 31.7
S += [sec("31.7 — Vocabulary<br><span style='font-size:16px;font-weight:600'>Food containers (صفحة ١١٤) · ٨ كلمات</span>",
  "تمان حاويات بنحط فيها الأكل والشرب. اسمع كل واحدة بصوت الكتاب."),
 learn(W("box","علبة (كرتونة مقفولة)","زي علبة الكورن فليكس."),"u31-7-box-us"),
 learn(W("bottle","إزازة"),"u31-7-bottle-us"),
 learn(W("bag","كيس"),"u31-7-bag-us"),
 learn(W("bar","قطعة طويلة (بار)","زي بار الشوكولاتة."),"u31-7-bar-us"),
 learn(W("tube","أنبوبة","زي أنبوبة معجون الأسنان."),"u31-7-tube-us"),
 learn(W("glass","كوباية"),"u31-7-glass-us"),
 learn(W("carton","علبة كرتون (زي علبة اللبن)"),"u31-7-carton-us"),
 learn(W("jar","برطمان"),"u31-7-jar")]
# 31.8
S += [sec("31.8 — Key language<br><span style='font-size:16px;font-weight:600'>Making uncountable countable (صفحة ١١٤)</span>",
  "الحيلة: الاسم اللي مش بنعدّه بنحطّه في حاوية، فالحاوية هي اللي بنعدّها."),
 learn(W("some sugar → a bag of sugar","شوية سكر → كيس سكر"),"u31-8-us"),
 learn(W("some water → three bottles of water","شوية مية → تلات إزازات مية")),
 learn(W("some cereal → a bowl of cereal","شوية كورن فليكس → طبق كورن فليكس")),
 rule(wrap("<div style='direction:rtl;background:#fff;border-radius:12px;padding:12px;color:#0b3a5b'>الشكل: <b>رقم أو a + حاوية + of + الاسم</b><br><b>a bag of sugar</b> · <b>two glasses of juice</b> · <b>three bottles of water</b><br>الحاوية بتاخد الجمع (bags / bottles / glasses)، والاسم اللي بعد of بيفضل زي ما هو من غير s.</div>"))]
# 31.9
S += [sec("31.9 — Fill the gaps<br><span style='font-size:16px;font-weight:600'>حاوية إيه المناسبة؟ (صفحة ١١٤)</span>",
  "فكّر في الحاجة نفسها: السكر بيتحط في إيه؟ والمية بتتشرب من إيه؟"),
 mc("There is a — of coffee.","There is a ___ of coffee.",["jar","bar"],0,H_CONT),
 mc("There is a — of water.","There is a ___ of water.",["bottle","tube"],0,H_CONT),
 mc("There is a — of sugar.","There is a ___ of sugar.",["bag","glass"],0,H_CONT),
 mc("There is a — of chocolate.","There is a ___ of chocolate.",["bar","jar"],0,H_CONT),
 mc("There is a — of milk.","There is a ___ of milk.",["carton","bar"],0,H_CONT),
 mc("There are three — of water.","There are three ___ of water.",["bottles","bottle"],0,H_CONT)]
# 31.10
S += [sec("31.10 — Key language<br><span style='font-size:16px;font-weight:600'>How much / How many (صفحة ١١٥)</span>",
  "سؤالين عن الكمية: واحد للمعدود وواحد لغير المعدود."),
 learn(W("How many eggs are there?","فيه كام بيضة؟","many مع المعدود."),"u31-10-uk"),
 learn(W("How much rice is there?","فيه قد إيه رز؟","much مع غير المعدود.")),
 rule(wrap("<div style='direction:rtl;background:#fff;border-radius:12px;padding:12px;color:#0b3a5b'><b>How many</b> + اسم معدود (بيتعدّ) → How many eggs / apples / potatoes?<br><b>How much</b> + اسم غير معدود (مش بيتعدّ) → How much rice / water / milk?</div>"))]
# 31.11
S += [sec("31.11 — Further examples<br><span style='font-size:16px;font-weight:600'>أمثلة (صفحة ١١٥)</span>",
  "أربع أسئلة، اتنين many واتنين much. اسمعهم وركّز على الاسم اللي بعد الكلمة."),
 learn(W("How many cupcakes are there?","فيه كام كب كيك؟"),"u31-11-us"),
 learn(W("How many apples are there?","فيه كام تفاحة؟")),
 learn(W("How much pasta is there?","فيه قد إيه مكرونة؟")),
 learn(W("How much chocolate is there?","فيه قد إيه شوكولاتة؟"))]
# 31.12
S += [sec("31.12 — Fill the gaps<br><span style='font-size:16px;font-weight:600'>How much ولا How many؟ (صفحة ١١٥)</span>",
  "بص على الاسم اللي بعد الفراغ: لو بيتعدّ يبقى many، لو مش بيتعدّ يبقى much."),
 mc("— pizza is there?","___ pizza is there?",["How much","How many"],0,H_HM),
 mc("— glasses of juice are there?","___ glasses of juice are there?",["How many","How much"],0,H_HM),
 mc("— water is there?","___ water is there?",["How much","How many"],0,H_HM),
 mc("— potatoes are there?","___ potatoes are there?",["How many","How much"],0,H_HM),
 mc("— bars of chocolate are there?","___ bars of chocolate are there?",["How many","How much"],0,H_HM),
 mc("— milk is there?","___ milk is there?",["How much","How many"],0,H_HM),
 learn("<div style='font-size:17px'>خد بالك من <b>glasses</b> و<b>bars</b>: الكلمة اللي بعدها اسم غير معدود، لكن الكلمة نفسها معدودة، فالسؤال بـ <b>How many</b>. الحاوية هي اللي بتتعدّ.</div>")]
# 31.13
S += [sec("31.13 — Listening<br><span style='font-size:16px;font-weight:600'>اسمع وجاوب (صفحة ١١٥)</span>",
  "ميلا وجون بيخططوا مشوار سوبر ماركت. اسمع المقطع مرة كامل، وبعدين اسمع تاني وجاوب على الأسئلة."),
 learn(W("Listen: Mila and Jon plan a shopping trip","اسمع: ميلا وجون بيخططوا مشوار سوبر ماركت.","كل الأسئلة اللي تحت بتتجاوب من المقطع ده."),"u31-13-usuk"),
 learn(W("How much pizza is there?","فيه قد إيه بيتزا؟","جاوب: one / two / three.")),
 learn(W("How many pizzas are there?","فيه كام بيتزا؟")),
 learn(W("How much water is there?","فيه قد إيه مية؟")),
 learn(W("How many glasses of juice are there?","فيه كام كوباية عصير؟")),
 learn(W("How many potatoes are there?","فيه كام بطاطس؟","الاختيارات: two bags / one bag / three bags.")),
 learn(W("How many bars of chocolate are there?","فيه كام بار شوكولاتة؟","الاختيارات: one / three / five.")),
 learn(W("How much flour do they need?","محتاجين قد إيه دقيق؟")),
 learn(W("How many cartons of juice are there?","فيه كام علبة كرتون عصير؟")),
 learn(W("How much coffee is there?","فيه قد إيه قهوة؟","الاختيارات: none / some.")),
 learn(W("They need some…","محتاجين شوية…","الاختيارات: sausages / cheese / burgers.")),
 sec("آخر حاجة<br><span style='font-size:16px;font-weight:600'>Checklist</span>","اتأكد من تلات حاجات: تعرف تفرّق معدود من غير معدود، وتعرف تسأل بـ how much و how many، وتعرف تسمّي الحاويات التمانية."),
 rule(wrap("<div style='direction:rtl;background:#fff;border-radius:12px;padding:12px;color:#0b3a5b'>معدود: a / an / رقم · some · any (نفي وسؤال) · are · How many<br>غير معدود: some · any · is · How much<br>الحاويات: <b>box</b> · <b>bottle</b> · <b>bag</b> · <b>bar</b> · <b>tube</b> · <b>glass</b> · <b>carton</b> · <b>jar</b></div>"))]

_extra=[("31.3","u31-3-eg-uk"),("31.6","u31-6-eg-uk"),("31.9","u31-9-eg-uk")]
for _tag,_k in _extra:
    S.append(learn(W("Listen to the answers","اسمع الإجابات بصوت الكتاب.","اسمع، وبعدين ارجع على التمرين وقارن إجابتك."),_k))

mcs=[c for c in S if c.get('t')=='mc']
for i in range(5):   mcs[i]['au']='u31-3-%d-uk'%(i+1)
for i in range(11,14): mcs[i]['au']='u31-6-%d-uk'%(i-10)
for i in range(14,19): mcs[i]['au']='u31-9-%d-uk'%(i-13)
for i in range(20,26): mcs[i]['au']='u31-12-%d-us'%(i-19)
open('assets/dk-lessons-u31.js','w').write("window.DK_LESSONS=window.DK_LESSONS||{};\nwindow.DK_LESSONS['dk-31']="+json.dumps(S,ensure_ascii=False)+";\n")
ent=add_audio(31)
used=set()
def collect(o):
    if isinstance(o,dict):
        for k,v in o.items():
            if k in ('a','au') and isinstance(v,str) and v.startswith('u31-'): used.add(v)
            collect(v)
    elif isinstance(o,list):
        for v in o: collect(v)
collect(S)
print('cards',len(S),'audio entries',len(ent),'used',len(used))
print('missing',sorted(k for k in used if k not in ent))
print('unused',sorted(k for k in ent if k not in used))
