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
H_AND="«and» بتربط حاجتين من نفس النوع أو بتضيف معلومة — الاتنين موجودين مع بعض."
H_BUT="«but» بتحط حاجتين ضد بعض: واحدة موجودة والتانية لأ."
H_COMMA="لما تعدّد تلات حاجات أو أكتر، الفاصلة بتفصل بينهم، و«and» بتيجي قبل الأخيرة بس من غير فاصلة بعدها."
H_MATCH="بص على أول الجملة: موجبة ولا منفية؟ «but» لازم تقلب الاتجاه، فدور على النهاية اللي في الاتجاه المضاد."
H_JOIN="حوّل الجملتين لجملة واحدة: امسح الجزء المكرر، وحط and لو الجملة التانية بتضيف معلومة، أو but لو بتعترض عليها."
H_TABLE="بص على علامات الصف: الصح يعني المكان موجود، والشرطة الحمرا يعني مش موجود. الموجودين يتربطوا بـand، واللي مش موجود يتقال بـbut."
H_LISTEN="اسمع الأماكن اللي اتقالت في الجملة، وبعدين دور على الصورة اللي فيها المكانين دول مع بعض."
S=[
sec("الوحدة ٢٤<br>Joining sentences<br><span style='font-size:16px;font-weight:600'>ضم الجمل — إزاي تربط جملتين بحرف واحد</span>",
    "«and» بتضيف معلومة، و«but» بتحط حاجتين ضد بعض. الاتنين اسمهم conjunctions يعني حروف ربط."),
sec("24.1 — الربط بـ «and»<br><span style='font-size:16px;font-weight:600'>Key language: using “and” to join sentences (صفحة ٨٨)</span>","لما الجملتين ليهم نفس البداية، امسح التكرار وربطهم بـ «and»."),
rule("<div><b>There’s a library. There’s a restaurant.</b></div><div style='margin-top:6px'>← <b>There’s a library and a restaurant.</b></div><div style='margin-top:6px'>الجملة التانية بدأت بنفس «There’s» — فبعد الحذف مفيش داعي تتكرر، و«a restaurant» بتاخد مكانها بعد «and» على طول.</div>"),
learn('<div dir="ltr" style="font-size:20px;line-height:1.8"><b>There’s a library and a restaurant.</b></div>','u24-1-uk'),
mc("اختار الجملة الصح:","There’s a park. There’s a school.",["There’s a park and a school.","There’s a park and there’s a school."],0,H_AND),
mc("اختار الجملة الصح:","There’s a bank. There’s a post office.",["There’s a bank and a post office.","There’s a bank, there’s a post office."],0,H_AND),
sec("24.2 — أمثلة تانية على «and»<br><span style='font-size:16px;font-weight:600'>Further examples: using “and” to join sentences</span>","«and» بتربط أفعال وأشخاص كمان، مش أماكن بس."),
learn('<div dir="ltr" style="font-size:18px;line-height:1.9"><b>Jazmin’s sister lives and works in Paris.</b><br><b>My father and brother are both engineers.</b><br><b>Simon plays video games and watches TV every night.</b></div>','u24-2-us'),
mc("اختار الجملة الصح:","Hana cooks. Hana cleans.",["Hana cooks and cleans.","Hana cooks and she cleans and."],0,H_AND),
mc("اختار الجملة الصح:","My mother and my father are teachers.",["My mother and father are teachers.","My mother and father is teachers."],0,H_AND),
mc("اختار الجملة الصح:","Omar writes books. He reads a lot.",["Omar writes books and reads a lot.","Omar writes books, and reads a lot, and."],0,H_AND),
sec("24.3 — حوّل لجملة واحدة بـ «and»<br><span style='font-size:16px;font-weight:600'>Rewrite these statements as single sentences using “and”</span>","جملتين قصيرين قدامك — اعملي منهم جملة واحدة."),
rule("<div><b>I get up. I have a shower.</b> ← <b>I get up and have a shower.</b></div><div style='margin-top:6px'>شيل «I» المكررة من الجملة التانية، وسيب الفعل وباقي الجملة بعد <b>and</b>.</div>"),
mc("","Example: I get up. I have a shower. → ___",["I get up and have a shower.","I get up and I have a shower."],0,H_JOIN,"u24-3-eg-uk"),
mc("١)","There are two hotels. There are three shops. → ___",["There are two hotels and three shops.","There are two hotels and there are three shops."],0,H_JOIN,"u24-3-1-uk"),
mc("٢)","Hilda works in a school. She works in a theater. → ___",["Hilda works in a school and a theatre.","Hilda works in a school and she works in a theatre."],0,H_JOIN,"u24-3-2-uk"),
mc("٣)","My uncle is a scientist. My aunt is a doctor. → ___",["My uncle is a scientist and my aunt is a doctor.","My uncle is a scientist and a doctor."],0,H_JOIN,"u24-3-3-uk"),
mc("٤)","Sue watches TV. She reads books. → ___",["Sue watches TV and she reads books.","Sue watches TV and reads books and."],0,H_JOIN,"u24-3-4-uk"),
mc("٥)","The store opens at night. Jan starts work. → ___",["The store opens at night and Jan starts work.","The store opens at night, and Jan starts work, and."],0,H_JOIN,"u24-3-5-uk"),
sec("24.4 — اسمع وطابق الأماكن<br><span style='font-size:16px;font-weight:600'>Listen and match the places in each “and” statement (صفحة ٨٩)</span>","كل جملة بتذكر مكانين — دور على الصورة اللي فيها الاتنين."),
rule(img('u24-4-pics.jpg',340)+"<div dir='rtl'>فوق أربع صور مرقّمة (١–٤)، وتحت خمس صور بحروف (A–E). اسمع الجملة، شوف المكانين اللي اتقالوا، وبعدين اختار الحرف اللي صورته فيها المكانين مع بعض. المثال: «swimming pool» مع «gym» → <b>B</b>.</div>"),
mc("",img('u24-4-pics.jpg',340)+"Example — swimming pool and gym → ___",["A) hospital","B) gym","C) clothing store","D) supermarket","E) office"],1,H_LISTEN,"u24-4-eg-uk"),
mc("١) — listen and choose the matching letter","1) → ___",["A) hospital","B) gym","C) clothing store","D) supermarket","E) office"],2,H_LISTEN,"u24-4-1-us"),
mc("٢) — listen and choose the matching letter","2) → ___",["A) hospital","B) gym","C) clothing store","D) supermarket","E) office"],4,H_LISTEN,"u24-4-2-us"),
mc("٣) — listen and choose the matching letter","3) → ___",["A) hospital","B) gym","C) clothing store","D) supermarket","E) office"],0,H_LISTEN,"u24-4-3-uk"),
mc("٤) — listen and choose the matching letter","4) → ___",["A) hospital","B) gym","C) clothing store","D) supermarket","E) office"],3,H_LISTEN,"u24-4-4-us"),
sec("24.5 — الفاصلة بدل «and»<br><span style='font-size:16px;font-weight:600'>Key language: using a comma instead of “and”</span>","في القوايم الطويلة الفاصلة بتشيل شغل «and» في النص."),
rule("<div><b>There’s a library, a store, and a café.</b></div><div style='margin-top:6px'>الفاصلة بتفصل بين عناصر القايمة، و<b>and</b> بتيجي قبل آخر عنصر بس — من غير فاصلة بعدها.</div>"),
learn('<div dir="ltr" style="font-size:19px;line-height:1.8"><b>There’s a library, a store, and a café.</b></div>','u24-5-us'),
mc("اختار الجملة الصح:","There’s a park, a school, and a hospital.",["There’s a park, a school, and a hospital.","There’s a park and a school, and, a hospital."],0,H_COMMA),
mc("اختار الجملة الصح:","I like tea, coffee, and juice.",["I like tea, coffee, and juice.","I like tea and coffee, and juice, and."],0,H_COMMA),
sec("24.6 — علّم على الفاصلة الصح<br><span style='font-size:16px;font-weight:600'>Mark the sentences with the correct use of commas</span>","كل جملة ليها نسختين — واحدة الفاصلة فيها في مكانها."),
mc("","Example: There are hotels, bars, and stores.",["There are hotels, bars, and stores.","There are hotels bars, and stores."],0,H_COMMA,"u24-6-eg-us"),
mc("١)","Mark the correct sentence.",["There are hotels, bars, and stores.","There are hotels bars, and stores."],0,H_COMMA,"u24-6-1-us"),
mc("٢)","Mark the correct sentence.",["Sam eats breakfast, lunch, and dinner.","Sam eats breakfast lunch, and dinner."],0,H_COMMA,"u24-6-2-us"),
mc("٣)","Mark the correct sentence.",["I play tennis, soccer, and chess.","I play tennis, soccer and, chess."],0,H_COMMA,"u24-6-3-us"),
mc("٤)","Mark the correct sentence.",["Theo plays with his car, train, and bus.","Theo plays with his, car, train, and bus."],0,H_COMMA,"u24-6-4-us"),
mc("٥)","Mark the correct sentence.",["There is a pencil, a bag, and a cell phone.","There is a pencil a bag, and a cell phone."],0,H_COMMA,"u24-6-5-us"),
mc("٦)","Mark the correct sentence.",["My friends, girlfriend, and aunt are here.","My friends girlfriend, and aunt are here."],0,H_COMMA,"u24-6-6-us"),
mc("٧)","Mark the correct sentence.",["Ling works on Monday, Thursday, and Friday.","Ling works on Monday, Thursday and, Friday."],0,H_COMMA,"u24-6-7-us"),
sec("24.7 — الربط بـ «but»<br><span style='font-size:16px;font-weight:600'>Key language: using “but” to join sentences (صفحة ٩٠)</span>","«but» بتربط جملة موجبة بجملة منفية، أو العكس."),
rule("<div><b>There’s a hotel. There isn’t a store.</b></div><div style='margin-top:6px'>← <b>There’s a hotel, but there isn’t a store.</b></div><div style='margin-top:6px'>هنا مينفعش تمسح التكرار، لأن الجملة التانية منفية — فبتفضل كاملة بعد <b>but</b>.</div>"),
learn('<div dir="ltr" style="font-size:19px;line-height:1.9"><b>There’s a hotel, but there isn’t a store.</b><br><b>There isn’t a store here, but there is a hotel.</b></div>','u24-7-us'),
mc("اختار الجملة الصح:","There’s a bank. There isn’t a park.",["There’s a bank, but there isn’t a park.","There’s a bank and there isn’t a park."],0,H_BUT),
mc("اختار الجملة الصح:","There isn’t a gym. There is a pool.",["There isn’t a gym, but there is a pool.","There isn’t a gym, and there is a pool."],0,H_BUT),
sec("24.8 — طابق أول الجملة بنهايتها<br><span style='font-size:16px;font-weight:600'>Match the beginnings of the sentences to the correct endings</span>","كل بداية ليها نهاية واحدة بس بتكمّلها صح."),
rule("<div><b>There is a mosque, but</b> ← <b>there isn’t a church.</b></div><div style='margin-top:6px'>البداية كلها موجبة ووراها <b>but</b>، فالنهاية لازم تبقى منفية، والعكس.</div>"),
mc("","Example: There is a mosque, but ___",["there isn’t a church.","there is a church."],0,H_MATCH,"u24-8-eg-us"),
mc("١)","This is my car, but ___",["these aren’t my car keys.","these are my car keys."],0,H_MATCH,"u24-8-1-us"),
mc("٢)","We eat a small breakfast, but ___",["we eat a big lunch.","we don’t eat a big lunch."],0,H_MATCH,"u24-8-2-us"),
mc("٣)","I work from Monday to Friday, but ___",["not on the weekend.","on the weekend too."],0,H_MATCH,"u24-8-3-us"),
mc("٤)","The bathroom has a shower, but ___",["it doesn’t have a bathtub.","it has a bathtub too."],0,H_MATCH,"u24-8-4-us"),
sec("24.9 — حوّل كل جوز لجملة واحدة<br><span style='font-size:16px;font-weight:600'>Rewrite each pair of statements as a single sentence</span>","جملتين متضادتين — اربطهم بحرف واحد."),
rule("<div><b>There is a post office. There isn’t a bank.</b></div><div style='margin-top:6px'>← <b>There is a post office, but there isn’t a bank.</b></div><div style='margin-top:6px'>شوف إذا كانت التانية بتضيف ولا بتعترض، وبعدين اربط. لو الجملتين مختلفين في الفاعل، مينفعش تحذف حاجة.</div>"),
mc("","Example: There is a post office. There isn’t a bank. → ___",["There is a post office, but there isn’t a bank.","There is a post office and there isn’t a bank."],0,H_JOIN,"u24-9-eg-uk"),
mc("١)","There isn’t a bathtub. There is a shower. → ___",["There isn’t a bathtub, but there is a shower.","There isn’t a bathtub, and there is a shower."],0,H_JOIN,"u24-9-1-uk"),
mc("٢)","There isn’t a bar. There is a café. → ___",["There isn’t a bar, but there is a café.","There isn’t a bar and there is a café."],0,H_JOIN,"u24-9-2-uk"),
mc("٣)","This bag is Maya’s. That laptop isn’t hers. → ___",["This bag is Maya’s, but that laptop isn’t hers.","This bag is Maya’s, and that laptop isn’t hers."],0,H_JOIN,"u24-9-3-uk"),
mc("٤)","Si doesn’t have any dogs. He has two cats. → ___",["Si doesn’t have any dogs, but he has two cats.","Si doesn’t have any dogs, and he has two cats."],0,H_JOIN,"u24-9-4-uk"),
mc("٥)","Sally reads books. She never watches TV. → ___",["Sally reads books, but she never watches TV.","Sally reads books, and she never watches TV."],0,H_JOIN,"u24-9-5-uk"),
sec("24.10 — اشطب الكلمة الغلط<br><span style='font-size:16px;font-weight:600'>Cross out the incorrect word in each sentence</span>","في كل جملة «and» أو «but» — واحدة بس صح."),
rule("<div style='direction:rtl'>اقرا الجملة للآخر الأول: الجزء التاني بيضيف معلومة شبه الأول ولا بيحط حاجة ضدها؟ ده اللي يحدد <b>and</b> ولا <b>but</b>.</div>"),
mc("","Example: There is a hotel, ___ there isn’t a store.",["but","and"],0,H_BUT,"u24-10-eg-us"),
mc("١)","Lu reads books ___ magazines.",["and","but"],0,H_AND,"u24-10-1-us"),
mc("٢)","I work every weekday, ___ not on weekends.",["but","and"],0,H_BUT,"u24-10-2-us"),
mc("٣)","Jim is a husband ___ a father.",["and","but"],0,H_AND,"u24-10-3-us"),
mc("٤)","There is a cinema, ___ no theater.",["but","and"],0,H_BUT,"u24-10-4-us"),
mc("٥)","There isn’t a gym, ___ there is a pool.",["but","and"],0,H_BUT,"u24-10-5-us"),
sec("24.11 — اقول جمل بـ «and» و«but»<br><span style='font-size:16px;font-weight:600'>Say sentences with “and” and “but” (صفحة ٩١)</span>","الجدول بيقول إيه الموجود وإيه اللي مش موجود في كل صف."),
rule(img('u24-11-table.jpg',300)+"<div dir='rtl'>الصف الأول مثال: فيه علامتين صح وعلامة شرطة. الموجودين يتقالوا في جملة واحدة مربوطة بـ<b>and</b>، واللي مش موجود يتحط في آخر الجملة بعد <b>but</b>.</div>"),
mc("",img('u24-11-table.jpg',300)+"Example: mosque ✓ church ✓ factory ✗ → ___",["There is a mosque and a church, but there isn’t a factory.","There is a mosque and a church and there isn’t a factory."],0,H_TABLE,"u24-11-eg-us"),
mc("١)","cat ✓ rabbit ✓ snake ✗ → ___",["There is a cat and a rabbit, but there isn’t a snake.","There is a cat, but there isn’t a rabbit."],0,H_TABLE,"u24-11-1-us"),
mc("٢)","doctor ✓ builder ✓ chef ✗ → ___",["There is a doctor and a builder, but there isn’t a chef.","There is a doctor, but there isn’t a builder."],0,H_TABLE,"u24-11-2-us"),
mc("٣)","laptop ✓ newspaper ✓ cell phone ✗ → ___",["There is a laptop and a newspaper, but there isn’t a cell phone.","There is a laptop, but there isn’t a newspaper."],0,H_TABLE,"u24-11-3-us"),
mc("٤)","movie theater ✓ restaurant ✓ theater ✗ → ___",["There is a movie theater and a restaurant, but there isn’t a theater.","There is a movie theater, but there isn’t a restaurant."],0,H_TABLE,"u24-11-4-us"),
sec("المراجعة<br><span style='font-size:16px;font-weight:600'>Checklist — صفحة ٩١</span>","Using “and” and “but” · Town, jobs, and family · Joining sentences"),
]
for _c in S:
    if _c.get('t')=='mc' and _c.get('opts') and all(re.match(r'^<span[^>]*>[A-E]\) ', _o) for _o in _c['opts']): _c['ns']=1
open('assets/dk-lessons-u24.js','w').write("window.DK_LESSONS=window.DK_LESSONS||{};\nwindow.DK_LESSONS['dk-24']="+json.dumps(S,ensure_ascii=False)+";\n")
ent=add_audio(24)
used=set()
def collect(o):
    if isinstance(o,dict):
        for k,v in o.items():
            if k=='a' and isinstance(v,str) and v.startswith('u24-'): used.add(v)
            if k=='au' and isinstance(v,str): used.add(v)
            collect(v)
    elif isinstance(o,list):
        for v in o: collect(v)
collect(S)
print('cards',len(S),'audio entries',len(ent),'used',len(used))
print('missing',sorted(used-set(ent)))
print('unused',sorted(set(ent)-used))
