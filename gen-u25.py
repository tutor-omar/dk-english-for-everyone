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
H_ORD="الجملة الإنجليزية بتبدأ بالفاعل (الشخص أو الشيء)، وبعده الفعل، وبعده باقي الجملة. لو الجملة فيها «There»، فهي بتيجي الأول وبعدها is/are."
H_ADJ="الصفة بتقعد قبل الاسم اللي بتوصفه، أو بعد فعل be مباشرة (is / are). حدّد الاسم فين الأول وبعدين حط الصفة في مكانها."
H_THREE="من الجملة الأصلية: خلّي الاسم ظاهر في الأول والصفة بعده بـis/are، وبعدين استبدل الاسم كله بضمير (He / She / It / They)."
H_MEAN="الكلمة المطلوبة صفة أو مكان — اربط شكل الصورة أو الجملة اللي سمعتها بالمعنى، مش بالحروف."
H_SPELL="الكلمة الغلط اتكتبت زي ما بتتنطق. فكّر في الشكل الصح للحروف: الحاجة اللي بتتكتب في الآخر بتبان في النطق."
H_QTY="عدّ الحاجات في الصورة: عدد صغير = a few، عدد مش معروف = some، عدد كبير = lots of."
H_READ="الصفة كلمة بتوصف اسم. شوف كل كلمة: واقفة قبل اسم؟ وبتقول شكله أو حاله؟"
H_LISTEN="اسمع الكلمات المفتاحية (المكان والحاجات اللي فيه)، وبعدين طابقها مع الصورة."
S=[
sec("الوحدة ٢٥<br>Describing places<br><span style='font-size:16px;font-weight:600'>وصف الأماكن — الصفة مكانها فين</span>",
    "الصفة (adjective) بتوصف اسم: شكل المكان، حاله، حجمه. في الوحدة دي هنتعلم مكانها في الجملة، وكلمات الأماكن، وإزاي نتكلم عن الكميات."),
sec("25.1 — الصفة قبل الاسم<br><span style='font-size:16px;font-weight:600'>Key language: using adjectives (صفحة ٩٢)</span>","الصفة بتتحط قبل الاسم اللي بتوصفه على طول، ومش بتتغير لا للمذكر ولا للمؤن، ولا للمفرد ولا للجمع."),
rule(wrap("<div><b>She is a busy woman.</b> · <b>He is a busy man.</b></div><div style='margin-top:6px'><b>It is a busy town.</b> · <b>These are busy streets.</b></div><div style='margin-top:6px'>الصفة «busy» هي هي في الأربع جمل — مفيش «busys» ولا «busier» هنا. اللي بيتغير هو الاسم اللي بعدها.")),
learn('<div dir="ltr" style="font-size:19px;line-height:1.9"><b>She is a busy woman.</b><br><b>He is a busy man.</b><br><b>It is a busy town.</b><br><b>These are busy streets.</b></div>','u25-1-uk'),
mc("اختار الجملة الصح:","She is a woman busy.",["She is a busy woman.","She is a woman busy."],0,H_ADJ),
mc("اختار الجملة الصح:","These are streets busy.",["These are busy streets.","These are streets busy."],0,H_ADJ),
mc("اختار الجملة الصح:","It is a town busy.",["It is a busy town.","It is a busy town busy."],0,H_ADJ),
sec("25.2 — صفات البيت<br><span style='font-size:16px;font-weight:600'>Vocabulary: adjectives (صفحة ٩٢)</span>","تمانية صفات بتوصف البيوت. اسمع كل كلمة وبص على الصورة."),
learn(img('u25-2-old.jpg',300)+"<div style='text-align:center;font-size:19px'><b>old</b> — قديم</div>",'u25-2-old-uk'),
learn(img('u25-2-new.jpg',300)+"<div style='text-align:center;font-size:19px'><b>new</b> — جديد</div>",'u25-2-new-uk'),
learn(img('u25-2-beautiful.jpg',300)+"<div style='text-align:center;font-size:19px'><b>beautiful</b> — جميل</div>",'u25-2-beautiful-uk'),
learn(img('u25-2-horrible.jpg',300)+"<div style='text-align:center;font-size:19px'><b>horrible</b> — بشع</div>",'u25-2-horrible-uk'),
learn(img('u25-2-busy.jpg',300)+"<div style='text-align:center;font-size:19px'><b>busy</b> — مزدحم / مشغول</div>",'u25-2-busy-uk'),
learn(img('u25-2-quiet.jpg',300)+"<div style='text-align:center;font-size:19px'><b>quiet</b> — هادي</div>",'u25-2-quiet-uk'),
learn(img('u25-2-small.jpg',300)+"<div style='text-align:center;font-size:19px'><b>small</b> — صغير</div>",'u25-2-small-uk'),
learn(img('u25-2-big.jpg',300)+"<div style='text-align:center;font-size:19px'><b>big</b> — كبير</div>",'u25-2-big-uk'),
mc("اختار الصفة اللي توصف الصورة:","The house is ___.",["busy","quiet","old","small"],0,H_MEAN),
mc("اختار الصفة اللي توصف الصورة:","The house is ___.",["quiet","busy","horrible","new"],0,H_MEAN),
mc("اختار الصفة اللي توصف الصورة:","The house is ___.",["horrible","beautiful","new","big"],0,H_MEAN),
mc("اختار الصفة اللي توصف الصورة:","The house is ___.",["beautiful","horrible","old","busy"],0,H_MEAN),
sec("25.3 — رتّب الكلمات صح<br><span style='font-size:16px;font-weight:600'>Rewrite the sentences, putting the words in the correct order (صفحة ٩٣)</span>","الكلمات متلخبطة — رتّبها في جملة سليمة."),
rule(wrap("<div>الكلمات اللي قدامك في كل سؤال هي نفس كلمات الجملة الصح، بس مبعترة.</div><div style='margin-top:6px'>ابدأ بالفاعل: <b>He</b> / <b>They</b> / <b>My uncle</b> / <b>There</b> / <b>These</b> / <b>You</b>، وبعده الفعل، وبعدين الصفة قبل الاسم اللي بتوصفه.</div>")),
mc("","Example: a · This · is · town. · beautiful → ___",["This is a beautiful town.","This is beautiful a town."],0,H_ORD,"u25-3-eg-us"),
mc("١)","horrible · is · He · man. · a → ___",["He is a horrible man.","He is a man horrible."],0,H_ORD,"u25-3-1-us"),
mc("٢)","are · They · small · children. → ___",["They are small children.","They are children small."],0,H_ORD,"u25-3-2-us"),
mc("٣)","uncle · My · man. · is · a · quiet → ___",["My uncle is a quiet man.","My uncle is a man quiet."],0,H_ORD,"u25-3-3-us"),
mc("٤)","large · is · There · a · cake. → ___",["There is a large cake.","There is a cake large."],0,H_ORD,"u25-3-4-us"),
mc("٥)","my · shoes. · are · old · These → ___",["These are my old shoes.","These are old my shoes."],0,H_ORD,"u25-3-5-us"),
mc("٦)","supermarket. · a · new · is · There → ___",["There is a new supermarket.","There is a supermarket new."],0,H_ORD,"u25-3-6-us"),
mc("٧)","in · work · You · museum. · an · old → ___",["You work in an old museum.","You work in an museum old."],0,H_ORD,"u25-3-7-us"),
sec("25.4 — الصفة في مكان تاني<br><span style='font-size:16px;font-weight:600'>Key language: other ways to use adjectives (صفحة ٩٣)</span>","الصفة مش لازم تكون قبل الاسم — ينفع تيجي في آخر الجملة بعد فعل be."),
rule(wrap("<div><b>The town is busy.</b> — الصفة بعد الفعل.</div><div style='margin-top:6px'><b>Southbay is a busy town.</b> — الصفة قبل الاسم.</div><div style='margin-top:6px'><b>It is busy.</b> — الاسم اتحول لضمير، والصفة فضلت في مكانها.</div>")),
learn('<div dir="ltr" style="font-size:19px;line-height:1.9"><b>The town is busy.</b><br><b>Southbay is a busy town.</b><br><b>It is busy.</b></div>','u25-4-us'),
mc("اختار الجملة الصح:","The town is busy.",["The town is busy.","The busy is town."],0,H_ADJ),
mc("اختار الجملة الصح:","It is a quiet village.",["It is a quiet village.","It is a village quiet."],0,H_ADJ),
sec("25.5 — اقرا البطاقة وحدد الصفات<br><span style='font-size:16px;font-weight:600'>Read the passage and circle seven adjectives (صفحة ٩٣)</span>","بطاقة من باولو عن بلدته وشغله."),
rule(wrap("<div dir='ltr' style='font-size:16px;line-height:1.75;background:#fff;border-radius:12px;padding:14px;color:#0b3a5b'><b>Hi! I’m Paolo.</b><br>I live and work in a <u>small</u> town. There are some beautiful old buildings there and lots of hotels, too. I work in a large restaurant near the river. I’m a waiter and my friend is the chef. The restaurant is busy every evening and my job is horrible, but the food is beautiful. I eat there every day.</div><div style='margin-top:8px'>كلمة «small» معمول عليها دايرة كمثال. دور على ستة غيرها بنفس الطريقة.</div>")),
mc("كام صفة في البطاقة (بعد الصفة اللي معمول عليها دايرة)؟","How many more adjectives are there?",["6","4","8"],0,H_READ),
mc("أنهي مجموعة كلها صفات؟","Which group is all adjectives?",["small · beautiful · old · large · busy · horrible","town · restaurant · river · food","live · work · eat · walk"],0,H_READ),
mc("الكلمة «beautiful» في البطاقة جت مرتين. جت واصفة إيه في المرة التانية؟","The second “beautiful” describes ___.",["the food","the buildings","the town"],0,H_READ),
mc("«lots of hotels» — «hotels» هنا اسم ولا صفة؟","“hotels” is ___.",["a noun","an adjective"],0,H_READ),
sec("25.6 — اكتب كل جملة بتلات طرق<br><span style='font-size:16px;font-weight:600'>Fill in the gaps to write each sentence three different ways (صفحة ٩٤)</span>","نفس المعنى بيتقال بتلات أشكال: الصفة قبل الاسم، الصفة بعد الفعل، والاسم كضمير."),
rule(wrap("<div><b>Rome is an old city.</b> ← <b>The city is old.</b> ← <b>It is old.</b></div><div style='margin-top:6px'>الجملة التانية: الاسم ظاهر + is/are + الصفة. الجملة التالتة: الاسم بقى ضمير، والباقي زي ما هو.</div>")),
mc("","Example: Rome is an old city. → ___ / ___",["The city is old. · It is old.","The city old is. · Old it is."],0,H_THREE),
mc("١)","She is a busy nurse. → ___ / ___",["The nurse is busy. · She is busy.","The nurse busy is. · She busy is."],0,H_THREE),
mc("٢)","He is a quiet dog. → ___ / ___",["The dog is quiet. · He is quiet.","The dog quiet is. · He quiet is."],0,H_THREE),
mc("٣)","They are new patients. → ___ / ___",["The patients are new. · They are new.","The patients new are. · They new are."],0,H_THREE),
mc("٤)","It is a horrible town. → ___ / ___",["The town is horrible. · It is horrible.","The town horrible is. · It horrible is."],0,H_THREE),
mc("٥)","It is a beautiful car. → ___ / ___",["The car is beautiful. · It is beautiful.","The car beautiful is. · It beautiful is."],0,H_THREE),
sec("25.7 — كلمات الأماكن والطبيعة<br><span style='font-size:16px;font-weight:600'>Vocabulary: places and scenery (صفحة ٩٤)</span>","اتناشر كلمة للمكان والطبيعة. اسمع كل كلمة وبص على الصورة."),
learn(img('u25-7-beach.jpg',300)+"<div style='text-align:center;font-size:19px'><b>beach</b> — شاطئ</div>",'u25-7-beach-uk'),
learn(img('u25-7-sea.jpg',300)+"<div style='text-align:center;font-size:19px'><b>sea</b> — بحر</div>",'u25-7-sea-uk'),
learn(img('u25-7-sand.jpg',300)+"<div style='text-align:center;font-size:19px'><b>sand</b> — رمل</div>",'u25-7-sand-uk'),
learn(img('u25-7-grass.jpg',300)+"<div style='text-align:center;font-size:19px'><b>grass</b> — عشب</div>",'u25-7-grass-uk'),
learn(img('u25-7-countryside.jpg',300)+"<div style='text-align:center;font-size:19px'><b>countryside</b> — ريف</div>",'u25-7-countryside-uk'),
learn(img('u25-7-tree.jpg',300)+"<div style='text-align:center;font-size:19px'><b>tree</b> — شجرة</div>",'u25-7-tree-uk'),
learn(img('u25-7-hill.jpg',300)+"<div style='text-align:center;font-size:19px'><b>hill</b> — تل</div>",'u25-7-hill-uk'),
learn(img('u25-7-river.jpg',300)+"<div style='text-align:center;font-size:19px'><b>river</b> — نهر</div>",'u25-7-river-uk'),
learn(img('u25-7-mountain.jpg',300)+"<div style='text-align:center;font-size:19px'><b>mountain</b> — جبل</div>",'u25-7-mountain-uk'),
learn(img('u25-7-lake.jpg',300)+"<div style='text-align:center;font-size:19px'><b>lake</b> — بحيرة</div>",'u25-7-lake-uk'),
learn(img('u25-7-sky.jpg',300)+"<div style='text-align:center;font-size:19px'><b>sky</b> — سما</div>",'u25-7-sky-uk'),
learn(img('u25-7-cloud.jpg',300)+"<div style='text-align:center;font-size:19px'><b>cloud</b> — سحابة</div>",'u25-7-cloud-uk'),
mc("اختار الكلمة الصح للصورة:","This is the ___.",["beach","sea","sand","grass"],0,H_MEAN),
mc("اختار الكلمة الصح للصورة:","This is a ___.",["lake","sea","river","sky"],0,H_MEAN),
mc("اختار الكلمة الصح للصورة:","This is a ___.",["hill","mountain","tree","cloud"],0,H_MEAN),
mc("اختار الكلمة الصح للصورة:","This is the ___.",["sky","sea","sand","grass"],0,H_MEAN),
sec("25.8 — صحّح الكلمات الغلط<br><span style='font-size:16px;font-weight:600'>Read the postcard and correct the incorrectly spelled words (صفحة ٩٥)</span>","بطاقة تانية، بس فيها كلمات مكتوبة غلط. كل كلمة معلمة أصفر."),
rule(wrap("<div dir='rtl' style='font-size:16px;line-height:1.9;background:#fffbe8;border-radius:12px;padding:14px;color:#0b3a5b'>Hi Veronica,<br>We’re in the <b>countryrsedi</b> this week on vacation. It’s really <b>baueitful</b>. The <b>leke</b> near the hotel is <b>lerge</b> but the water is cold. We walk in the <b>mountins</b> every day and eat at the <b>restartant</b> every night. Hope the <b>beech</b> is fun. Is it <b>bisy</b> or <b>queit</b>?<br>See you soon, Tamara</div><div style='margin-top:8px'>الكلمة الأولى اتعملت كمثال: <b>countryrsedi</b> ← <b>countryside</b>. فاضل تمانية.</div>")),
mc("","Example: countryrsedi → ___",["countryside","countrysied"],0,H_SPELL),
mc("١)","baueitful → ___",["beautiful","beatiful"],0,H_SPELL),
mc("٢)","leke → ___",["lake","leak"],0,H_SPELL),
mc("٣)","lerge → ___",["large","lerg"],0,H_SPELL),
mc("٤)","mountins → ___",["mountains","mountanes"],0,H_SPELL),
mc("٥)","restartant → ___",["restaurant","restarant"],0,H_SPELL),
mc("٦)","beech → ___",["beach","beech"],0,H_SPELL),
mc("٧)","bisy → ___",["busy","bissy"],0,H_SPELL),
mc("٨)","queit → ___",["quiet","queit"],0,H_SPELL),
sec("25.9 — قول الجمل بصوت عالي<br><span style='font-size:16px;font-weight:600'>Say the sentences out loud, filling in the gaps (صفحة ٩٥)</span>","كل جملة فيها فراغين: الفعل، والحرف اللي بيربط."),
rule(wrap("<div>الجملة فيها اسمين معطوفين: <b>The countryside is quiet and the trees are beautiful.</b></div><div style='margin-top:6px'>كل اسم بياخد فعله: مفرد ← is، جمع ← are. وحرف الربط <b>and</b> بييجي في النص.</div>")),
mc("","Example: The lakes ___ beautiful and the mountain ___ large.",["are · is","is · are"],0,H_ORD,"u25-9-eg-us"),
mc("١)","The countryside ___ quiet and the trees ___ beautiful.",["is · are","are · is"],0,H_ORD,"u25-9-1-us"),
mc("٢)","The city ___ horrible and the people ___ busy.",["is · are","are · is"],0,H_ORD,"u25-9-2-us"),
mc("٣)","The hotel ___ new and the swimming pool ___ large.",["is · is","are · are"],0,H_ORD,"u25-9-3-us"),
mc("٤)","The beach ___ big and the cafes ___ busy.",["is · are","are · is"],0,H_ORD,"u25-9-4-us"),
mc("٥)","The city ___ old and the buildings ___ beautiful.",["is · are","are · is"],0,H_ORD,"u25-9-5-us"),
sec("25.10 — كلمات الكمية<br><span style='font-size:16px;font-weight:600'>Key language: using quantity phrases (صفحة ٩٦)</span>","لما العدد مش معروف بالظبط، بنستخدم some / a few / lots of."),
rule(wrap("<div><b>some</b> = أكتر من واحد والعدد مش معروف.</div><div style='margin-top:6px'><b>a few</b> = عدد صغير.</div><div style='margin-top:6px'><b>lots of</b> = عدد كبير.</div><div style='margin-top:6px'>التلاتة بييجوا قبل الاسم على طول، والاسم بعدهم بيبقى جمع.</div>")),
learn('<div dir="ltr" style="font-size:18px;line-height:1.9"><b>There are some buildings.</b><br><b>There are a few buildings.</b><br><b>There are lots of buildings.</b></div>','u25-10-us'),
mc("اختار الكلمة الصح:","There are ___ buildings. (عدد كبير)",["lots of","a few","some"],0,H_QTY),
mc("اختار الكلمة الصح:","There are ___ buildings. (عدد صغير)",["a few","lots of","some"],0,H_QTY),
mc("اختار الكلمة الصح:","There are ___ buildings. (مش عارفين العدد)",["some","a few","lots of"],0,H_QTY),
sec("25.11 — أمثلة تانية<br><span style='font-size:16px;font-weight:600'>Further examples using quantity phrases (صفحة ٩٦)</span>","نفس الكلمات مع أشياء وحاجات طبيعية."),
learn('<div dir="ltr" style="font-size:18px;line-height:1.9"><b>There are some trees.</b><br><b>There are lots of mountains.</b><br><b>There are lots of people.</b><br><b>There are a few cars.</b></div>','u25-11-uk'),
mc("اختار الكلمة الصح:","There are ___ mountains. (عدد كبير جدًا)",["lots of","a few","some"],0,H_QTY),
mc("اختار الكلمة الصح:","There are ___ cars. (عدد صغير)",["a few","lots of","some"],0,H_QTY),
sec("25.12 — اسمع ورقّم الصور<br><span style='font-size:16px;font-weight:600'>Listen and number the pictures in the order they are described (صفحة ٩٦)</span>","ست وصفات ورا بعض — كل واحدة بتوصف صورة من الست."),
rule(img('u25-12-pics.jpg',420)+wrap("<div style='margin-top:8px'>الصور عليها حروف من A لـ F. اسمع الوصف، شوف الحاجات المذكورة فيه (مدينة كبيرة؟ شاطئ هادي؟ بحيرات وجبال؟)، وبعدين اختار الحرف.</div>")),
mc("١) — اسمع واختار الصورة","→ ___",["A) quiet beach","B) lakes and mountains","C) big city","D) old town","E) countryside with cows","F) quiet village"],2,H_LISTEN,"u25-12-1-us"),
mc("٢) — اسمع واختار الصورة","→ ___",["A) quiet beach","B) lakes and mountains","C) big city","D) old town","E) countryside with cows","F) quiet village"],0,H_LISTEN,"u25-12-2-us"),
mc("٣) — اسمع واختار الصورة","→ ___",["A) quiet beach","B) lakes and mountains","C) big city","D) old town","E) countryside with cows","F) quiet village"],4,H_LISTEN,"u25-12-3-us"),
mc("٤) — اسمع واختار الصورة","→ ___",["A) quiet beach","B) lakes and mountains","C) big city","D) old town","E) countryside with cows","F) quiet village"],3,H_LISTEN,"u25-12-4-us"),
mc("٥) — اسمع واختار الصورة","→ ___",["A) quiet beach","B) lakes and mountains","C) big city","D) old town","E) countryside with cows","F) quiet village"],1,H_LISTEN,"u25-12-5-us"),
mc("٦) — اسمع واختار الصورة","→ ___",["A) quiet beach","B) lakes and mountains","C) big city","D) old town","E) countryside with cows","F) quiet village"],5,H_LISTEN,"u25-12-6-us"),
sec("25.13 — اكتب جمل عن الصورة<br><span style='font-size:16px;font-weight:600'>Write sentences about the image using “a few,” “some,” or “lots of” (صفحة ٩٧)</span>","بص على الخريطة وعدّ كل حاجة قبل ما تختار الكلمة."),
rule(img('u25-13-map.jpg',420)+wrap("<div style='margin-top:8px'>الخريطة فيها ناس وعمارات وعربيات وجناين. عدّ كل نوع لوحده، وبعدين اختار الكلمة اللي تناسب العدد.</div>")),
mc("","Example: There are ___ trees.",["some","a few","lots of"],0,H_QTY,"u25-13-eg-uk"),
mc("١)","There are ___ people.",["lots of","a few","some"],0,H_QTY,"u25-13-1-uk"),
mc("٢)","There are ___ buildings.",["some","a few","lots of"],0,H_QTY,"u25-13-2-uk"),
mc("٣)","There are ___ cars.",["a few","lots of","some"],0,H_QTY,"u25-13-3-uk"),
mc("٤)","There are ___ parks.",["a few","lots of","some"],0,H_QTY,"u25-13-4-uk"),
sec("25.14 — الجدول: قول جمل بصوت عالي<br><span style='font-size:16px;font-weight:600'>Look at the table, then say sentences out loud (صفحة ٩٧)</span>","كل صف فيه كلمة في العمود اللي يناسبها."),
rule(img('u25-14-table.jpg',420)+wrap("<div style='margin-top:8px'>الأعمدة هي a few / some / lots of، والصور تحت كل عمود بتقول الكمية. اقرا الصف: الحاجات اللي في عمود a few تبدأ بـ«There are a few ...»، وهكذا.</div>")),
mc("","Example: In Greenpoint, ___",["there are a few buildings and lots of people.","there are lots of buildings and a few people."],0,H_QTY,"u25-14-eg-uk"),
mc("١)","In the tree, ___",["there are a few birds and some apples.","there are some birds and a few apples."],0,H_QTY,"u25-14-1-uk"),
mc("٢)","In the sea, ___",["there are a few people and lots of fish.","there are lots of people and a few fish."],0,H_QTY,"u25-14-2-uk"),
mc("٣)","In the countryside, ___",["there are some people and lots of trees.","there are lots of people and some trees."],0,H_QTY,"u25-14-3-uk"),
sec("المراجعة<br><span style='font-size:16px;font-weight:600'>Checklist — صفحة ٩٧</span>","Adjectives · Place adjectives and nouns · Describing places"),
]
for _c in S:
    if _c.get('t')=='mc' and _c.get('opts') and all(re.match(r'^<span[^>]*>[A-F]\) ', _o) for _o in _c['opts']): _c['ns']=1
open('assets/dk-lessons-u25.js','w').write("window.DK_LESSONS=window.DK_LESSONS||{};\nwindow.DK_LESSONS['dk-25']="+json.dumps(S,ensure_ascii=False)+";\n")
ent=add_audio(25)
used=set()
def collect(o):
    if isinstance(o,dict):
        for k,v in o.items():
            if k=='a' and isinstance(v,str) and v.startswith('u25-'): used.add(v)
            if k=='au' and isinstance(v,str): used.add(v)
            collect(v)
    elif isinstance(o,list):
        for v in o: collect(v)
collect(S)
print('cards',len(S),'audio entries',len(ent),'used',len(used))
print('missing',[k for k in used if k not in ent])
print('unused',[k for k in ent if k not in used])
