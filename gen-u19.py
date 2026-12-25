# -*- coding: utf-8 -*-
import re, json, os
LAT=r"[A-Za-z][A-Za-z0-9'’\.\-]*"; SEP=r"[\s\u2026/=]+"
def wrap(s):
    s=s.replace('<bdi>','').replace('</bdi>','')
    out=[]
    for p in re.split(r'(<[^>]+>)',s):
        if p.startswith('<'): out.append(p); continue
        out.append(re.sub(r"[A-Za-z][A-Za-z0-9'\u2019\.\-]*(?:[\s,\.;:!?/]+[A-Za-z][A-Za-z0-9'\u2019\.\-]*)*", lambda m:'<span dir="ltr" style="unicode-bidi:isolate">'+m.group(0)+'</span>', p))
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
    m=re.match(r'^([\u0660-\u0669]+)\)\s*',q_ar)
    if m:
        num=m.group(1).translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789'))
        q_en=num+') '+q_en; q_ar=''
    q = '<div class="bi-qe" dir="ltr">%s</div>'%q_en if (not q_ar.strip() or q_ar.strip()==q_en.strip()) else '<div class="bi-qe" dir="ltr">%s</div> <div class="bi-qa" dir="rtl">%s</div>'%(q_en,wrap(q_ar))
    d={"t":"mc","q":q,"opts":['<span class="bi-oe" dir="ltr">%s</span>'%x for x in opts],"ans":ans,"hint":wrap(hint),
       "ex":["صح: <b>%s</b>."%opts[ans],"غلط: الصح <b>%s</b>."%opts[ans],"غلط: الصح <b>%s</b>."%opts[ans]]}
    if au: d["au"]=au
    return d
H_WH="شوف المعلومة اللي بعد الفراغ بتتكلم عن إيه: وقت؟ مكان؟ شخص؟ سبب؟ عدد؟ ولا اختيار من مجموعة؟ وبعدين اختار كلمة السؤال اللي بتسأل عن النوع ده."
H_BE="السؤال بـ to be: كلمة السؤال الأول، وبعدها is ولا are حسب اللي بنسأل عنه — مفرد ولا جمع."
H_DO="مع الأفعال العادية: كلمة السؤال + do / does + الفاعل + الفعل في مصدره، ومفيش is ولا are في النص."
H_LISTEN="اسمع المقطع كامل، وبعدين قارن اللي سمعته بالسؤالين: واحد بس منهم هو اللي اتقال فعلًا."
H_MATCH="اقرا السؤال الأول وشوف بيسأل عن إيه، وبعدين دوّر على الجواب اللي بيرد على نفس النوع مش على أي جواب."
H_ORDER="ابدأ بكلمة السؤال، وبعدها الفعل المساعد، وبعدها الفاعل، وبعدها الفعل الأصلي، وفي الآخر باقي الجملة."
H_FIX="بص على الفاعل: do مع I / you / we / they، وdoes مع he / she / it — ولو الجملة فيها is / are يبقى مفيش do خالص."
H_READ="اقرا الإيميل سطر سطر، وكل إجابة موجودة في نص الإيميل نفسه — دوّر على الجملة اللي فيها الكلمة المطلوبة."
S=[
sec("الوحدة ١٩<br><span dir='ltr' style='display:inline-block'>Asking questions</span><br><span style='font-size:16px;font-weight:600'>إزاي تسأل أسئلة مفتوحة</span>",
    "الأسئلة المفتوحة بتبدأ بكلمة سؤال (What / Where / When / Who / Why / Which / How) وردها مش Yes ولا No."),
sec("19.1 — أسئلة مفتوحة<br><span style='font-size:16px;font-weight:600'>Key language: open questions with “to be”</span>","كلمة السؤال بتيجي الأول، وبعدها الفعل to be."),
rule("<div><b>My name is Sarah.</b> → <b>What is your name?</b></div><div style='margin-top:6px'>كلمة السؤال في الأول خالص، وبعدها <b>is</b> أو <b>are</b>. السؤال ده مفتوح: مش بيترد عليه بـ Yes أو No.</div>"),
learn('<div dir="ltr" style="font-size:19px"><b>My name is Sarah. — What is your name?</b></div>','u19-1-uk'),
mc("الجملة: My name is Sarah. السؤال؟","My name is Sarah. → ?",["What is your name?","What your name is?","Is what your name?"],0,H_BE),
sec("19.2 — أمثلة<br><span style='font-size:16px;font-weight:600'>Further examples: open questions with “to be”</span>","نفس الشكل مع is و are."),
learn('<div dir="ltr"><b>What is Ruby’s job?</b><br><b>What is the time?</b><br><b>What is in the bag?</b><br><b>What are we here for?</b><br><b>What is this thing?</b><br><b>What are Elliot’s sisters called?</b></div>','u19-2-us'),
mc("املأ الفراغ:","What ___ Elliot’s sisters called?",["are","is","am"],0,H_BE),
mc("املأ الفراغ:","What ___ in the bag?",["is","are","am"],0,H_BE),
sec("19.3 — اشطب الكلمة الغلط<br><span style='font-size:16px;font-weight:600'>Cross out the incorrect words in each sentence</span>","كل جملة فيها is / are / am — واحدة بس الصح."),
mc("المثال: What ___ the capital of France?","What ___ the capital of France?",["is","are","am"],0,H_BE,"u19-3-eg-uk"),
mc("١) What ___ their names?","What ___ their names?",["are","is","am"],0,H_BE,"u19-3-1-uk"),
mc("٢) What ___ the time?","What ___ the time?",["is","are","am"],0,H_BE,"u19-3-2-uk"),
mc("٣) What ___ my favorite colors?","What ___ my favorite colors?",["are","is","am"],0,H_BE,"u19-3-3-uk"),
mc("٤) What ___ the hotel next to?","What ___ the hotel next to?",["is","are","am"],0,H_BE,"u19-3-4-uk"),
mc("٥) What ___ they?","What ___ they?",["are","is","am"],0,H_BE,"u19-3-5-uk"),
mc("٦) What ___ your uncle’s name?","What ___ your uncle’s name?",["is","are","am"],0,H_BE,"u19-3-6-uk"),
mc("٧) What ___ my name?","What ___ my name?",["is","are","am"],0,H_BE,"u19-3-7-uk"),
sec("19.4 — كلمات السؤال<br><span style='font-size:16px;font-weight:600'>Vocabulary: question words</span>","ست كلمات، وكل واحدة بتسأل عن حاجة مختلفة."),
learn('<div dir="ltr" style="font-size:19px"><b>Where · Who · When · Which · Why · How</b></div>','u19-4-where-us'),
learn('<div><b>Where</b> = فين (مكان) · <b>Who</b> = مين (شخص)</div><div><b>When</b> = إمتى (وقت) · <b>Which</b> = أنهي (اختيار)</div><div><b>Why</b> = ليه (سبب) · <b>How</b> = إزاي (طريقة / حال)</div>','u19-4-who-us'),
mc("عايز تسأل عن المكان. تبدأ بإيه؟","…? — I live in Cairo.",["Where","When","Who"],0,H_WH,"u19-4-why-us"),
mc("عايز تسأل عن الشخص. تبدأ بإيه؟","…? — That’s my brother.",["Who","Which","Why"],0,H_WH,"u19-4-when-us"),
mc("عايز تسأل عن الوقت. تبدأ بإيه؟","…? — At 7 o’clock.",["When","Where","How"],0,H_WH,"u19-4-which-us"),
mc("عايز تسأل عن السبب. تبدأ بإيه؟","…? — Because I’m tired.",["Why","Which","Who"],0,H_WH,"u19-4-how-us"),
sec("19.5 — أمثلة<br><span style='font-size:16px;font-weight:600'>Further examples: question words</span>","كلمة السؤال + is / are."),
learn('<div dir="ltr"><b>Where is the café?</b><br><b>Who is Jo’s teacher?</b><br><b>When is dinner?</b><br><b>Which is your car?</b><br><b>Why am I here?</b><br><b>How are you?</b></div>','u19-5-uk'),
mc("املأ الفراغ:","___ is Jo’s teacher?",["Who","Where","When"],0,H_WH),
mc("املأ الفراغ:","___ is dinner?",["When","Why","Which"],0,H_WH),
sec("19.6 — وصّل السؤال بالجواب<br><span style='font-size:16px;font-weight:600'>Match the questions to the correct answers</span>","الجواب بيرد على نوع السؤال، مش على أي حاجة."),
mc("المثال: Where is the bank?","Where is the bank?",["It’s over there.","July 23.","I’m 25."],0,H_MATCH,"u19-6-eg-us"),
mc("١) What is the time?","What is the time?",["It’s 5 o’clock.","The red Ferrari.","For a meeting."],0,H_MATCH,"u19-6-1-us"),
mc("٢) When is your birthday?","When is your birthday?",["July 23.","It’s me, Marcus.","I’m 25."],0,H_MATCH,"u19-6-2-us"),
mc("٣) Which is your car?","Which is your car?",["The red Ferrari.","It’s 5 o’clock.","July 23."],0,H_MATCH,"u19-6-3-us"),
mc("٤) Why are you here?","Why are you here?",["For a meeting.","It’s over there.","I’m 25."],0,H_MATCH,"u19-6-4-us"),
mc("٥) How old are you?","How old are you?",["I’m 25.","It’s me, Marcus.","July 23."],0,H_MATCH,"u19-6-5-us"),
mc("٦) Who is there?","Who is there?",["It’s me, Marcus.","The red Ferrari.","For a meeting."],0,H_MATCH,"u19-6-6-us"),
sec("19.7 — املأ الفراغ من البانل<br><span style='font-size:16px;font-weight:600'>Fill in the gaps using the words in the panel</span>","البانل فيه: What · Where · Who · When · Which · Why · How"),
mc("المثال: ___ is your name?","___ is your name?",["What","Who","Which"],0,H_WH,"u19-7-eg-uk"),
mc("١) ___ are your parents from?","___ are your parents from?",["Where","When","Who"],0,H_WH,"u19-7-1-uk"),
mc("٢) ___ old are you?","___ old are you?",["How","Why","Which"],0,H_WH,"u19-7-2-uk"),
mc("٣) ___ is breakfast?","___ is breakfast?",["When","Where","Why"],0,H_WH,"u19-7-3-uk"),
mc("٤) ___ is your friend talking to?","___ is your friend talking to?",["Who","Which","How"],0,H_WH,"u19-7-4-uk"),
mc("٥) ___ is it cold in here?","___ is it cold in here?",["Why","When","Who"],0,H_WH,"u19-7-5-uk"),
mc("٦) ___ person is your teacher?","___ person is your teacher?",["Which","Who","Where"],0,H_WH,"u19-7-6-uk"),
sec("19.8 — أسئلة بـ do و does<br><span style='font-size:16px;font-weight:600'>Key language: open questions using “do” and “does”</span>","مع الأفعال العادية مش بنستخدم is / are، بنستخدم do / does."),
rule("<div><b>When do you eat lunch?</b></div><div style='margin-top:6px'>كلمة السؤال → do / does → الفاعل → الفعل في مصدره. <b>does</b> مع he / she / it، و<b>do</b> مع الباقي.</div>"),
learn('<div dir="ltr" style="font-size:19px"><b>When do you eat lunch?</b></div>','u19-8-uk'),
mc("الجملة الصح:","When ___ you eat lunch?",["do","does","are"],0,H_DO),
mc("الجملة الصح:","When ___ she eat lunch?",["does","do","is"],0,H_DO),
sec("19.9 — تركيب السؤال<br><span style='font-size:16px;font-weight:600'>How to form open questions using “do” and “does”</span>","أربع خانات بالترتيب."),
rule("<div style='display:flex;gap:8px;flex-wrap:wrap;direction:ltr;font-weight:800'><span>QUESTION WORD</span><span>→</span><span>DO / DOES</span><span>→</span><span>SUBJECT</span><span>→</span><span>VERB + OBJECT</span></div><div style='margin-top:8px'><b>When</b> + <b>do</b> + <b>I / you / we / they</b> + <b>eat lunch?</b></div><div><b>When</b> + <b>does</b> + <b>he / she / it</b> + <b>eat lunch?</b></div>"),
mc("مع he / she / it بنستخدم:","When ___ he finish work?",["does","do","is"],0,H_DO),
mc("مع I / you / we / they بنستخدم:","Where ___ you go swimming?",["do","does","are"],0,H_DO),
sec("19.10 — أمثلة<br><span style='font-size:16px;font-weight:600'>Further examples: open questions using “do” and “does”</span>","نفس التركيب مع كلمات سؤال مختلفة."),
learn('<div dir="ltr"><b>Where do you go swimming?</b><br><b>When does he finish work?</b><br><b>What does she do on the weekend?</b><br><b>Which car do you drive to work?</b></div>','u19-10-us'),
mc("املأ الفراغ:","What ___ she do on the weekend?",["does","do","is"],0,H_DO),
mc("املأ الفراغ:","Which car ___ you drive to work?",["do","does","are"],0,H_DO),
sec("19.11 — املأ الفراغات<br><span style='font-size:16px;font-weight:600'>Fill in the gaps to complete the questions</span>","كل فراغ محتاج do أو does."),
mc("المثال: When ___ they start work?","When ___ they start work?",["do","does","is"],0,H_DO,"u19-11-eg-uk"),
mc("١) When ___ she eat lunch?","When ___ she eat lunch?",["does","do","is"],0,H_DO,"u19-11-1-uk"),
mc("٢) Where ___ they live?","Where ___ they live?",["do","does","are"],0,H_DO,"u19-11-2-uk"),
mc("٣) Which bag ___ you want?","Which bag ___ you want?",["do","does","are"],0,H_DO,"u19-11-3-uk"),
mc("٤) Where ___ he come from?","Where ___ he come from?",["does","do","is"],0,H_DO,"u19-11-4-uk"),
mc("٥) When ___ the movie end?","When ___ the movie end?",["does","do","is"],0,H_DO,"u19-11-5-uk"),
sec("19.12 — رتّب الكلمات<br><span style='font-size:16px;font-weight:600'>Rewrite the sentences, putting the words in the correct order</span>","نفس ترتيب السؤال: كلمة سؤال → مساعد → فاعل → فعل."),
mc("المثال: eat / do / When / breakfast? / you","eat / do / When / breakfast? / you",["When do you eat breakfast?","When you do eat breakfast?","Do when you eat breakfast?"],0,H_ORDER,"u19-12-eg-us"),
mc("١) does / play / he / football? / Where","does / play / he / football? / Where",["Where does he play football?","Where he does play football?","Where does he plays football?"],0,H_ORDER,"u19-12-1-us"),
mc("٢) you / When / clean / do / car? / the","you / When / clean / do / car? / the",["When do you clean the car?","When you do clean the car?","When do you cleans the car?"],0,H_ORDER,"u19-12-2-us"),
mc("٣) the / start? / What / party / does / time","the / start? / What / party / does / time",["What time does the party start?","What time the party does start?","What does time the party start?"],0,H_ORDER,"u19-12-3-us"),
mc("٤) tennis? / Which / do / days / play / you","tennis? / Which / do / days / play / you",["Which days do you play tennis?","Which days you do play tennis?","Which do days you play tennis?"],0,H_ORDER,"u19-12-4-us"),
sec("19.13 — اسمع وعلّم<br><span style='font-size:16px;font-weight:600'>Listen to the audio and mark the questions you hear</span>","Ben بيتكلم عن حياته كطالب. في كل زوج سؤال واحد بس هو اللي اتقال."),
mc("المثال:","Which question do you hear?",["Where do you eat dinner?","When do you eat dinner?"],0,H_LISTEN,"u19-13-uk"),
mc("١)","Which question do you hear?",["When do you eat breakfast?","What do you eat for breakfast?"],0,H_LISTEN),
mc("٢)","Which question do you hear?",["What do you study?","How do you study?"],0,H_LISTEN),
mc("٣)","Which question do you hear?",["Where do you work?","When do you work?"],0,H_LISTEN),
mc("٤)","Which question do you hear?",["Who is she?","Where is she?"],0,H_LISTEN),
sec("19.14 — قول الأسئلة بصوت عالي<br><span style='font-size:16px;font-weight:600'>Say the questions out loud, filling in the gaps</span>","البانل فيه: When · How · What · Where · Who"),
mc("المثال: ___ do you do for a living?","___ do you do for a living?",["What","Who","Which"],0,H_WH,"u19-14-eg-uk"),
mc("١) ___ do you work in the city?","___ do you work in the city?",["Where","When","Who"],0,H_WH,"u19-14-1-uk"),
mc("٢) ___ do you start work?","___ do you start work?",["When","Why","Which"],0,H_WH,"u19-14-2-uk"),
mc("٣) ___ time does it open?","___ time does it open?",["What","How","Who"],0,H_WH,"u19-14-3-uk"),
mc("٤) ___ many people do you work with?","___ many people do you work with?",["How","What","Which"],0,H_WH,"u19-14-4-uk"),
mc("٥) ___ do you work with?","___ do you work with?",["Who","Where","When"],0,H_WH,"u19-14-5-uk"),
sec("19.15 — اقرا الإيميل وجاوب<br><span style='font-size:16px;font-weight:600'>Read the email and answer the questions</span>","Bernadette بتكتب لصاحبتها Mary عن أجازتها في إسبانيا."),
learn('<div dir="ltr" style="font-size:15.5px;line-height:1.65"><b>To: Mary Jones — Subject: Vacation in Spain</b><br>Hi Mary,<br>We’re in Spain, in a village called Mijas, near Torremolinos. My sister is at work this week, so I’m here with my brother, John. Our hotel is next to some apartments. It’s in a complex and has two swimming pools and a gym. Breakfast is from 7:30am until 9 every morning, so I get up at 7am and have a swim before I eat. John stays in his room and we meet later for breakfast. The restaurant is by the pool. We have our breakfast there every day. There’s also dancing at night. There’s salsa dancing tonight, and tomorrow it’s flamenco.<br>See you soon,<br>Bernadette</div>',None),
mc("المثال: Which village is Bernadette in?","Which village is Bernadette in?",["Mijas","Torremolinos"],0,H_READ),
mc("١) Who is Bernadette on vacation with?","Who is Bernadette on vacation with?",["Her brother","Her sister"],0,H_READ),
mc("٢) How many swimming pools does the hotel have?","How many swimming pools does the hotel have?",["Two","Three"],0,H_READ),
mc("٣) What time does Bernadette get up?","What time does Bernadette get up?",["At 7am","At 7:30am"],0,H_READ),
mc("٤) What does Bernadette do in the morning?","What does Bernadette do in the morning?",["Goes swimming","Goes to the gym"],0,H_READ),
mc("٥) Where does Bernadette have breakfast?","Where does Bernadette have breakfast?",["By the pool","In her room"],0,H_READ),
mc("٦) When is the flamenco dancing?","When is the flamenco dancing?",["Tomorrow","Tonight"],0,H_READ),
sec("19.16 — كوّن ١٢ جملة<br><span style='font-size:16px;font-weight:600'>Use the chart to create 12 correct sentences and say them out loud</span>","اختار كلمة سؤال، وبعدها does أو do، وبعدها الاسم أو الضمير، وبعدها الفعل."),
{"t":"recall","q":'<div class="bi-qa">كوّن ١٢ جملة من الشارت (Where / When + does / do + Kate / they / you + play golf? / go to the gym?) واكتبهم هنا قبل ما تشوف النموذج.</div>',
 "a":'<div dir="ltr" style="line-height:1.9"><b>Where does Kate play golf? · Where does Kate go to the gym? · Where do they play golf? · Where do they go to the gym? · Where do you play golf? · Where do you go to the gym?</b><br><b>When does Kate play golf? · When does Kate go to the gym? · When do they play golf? · When do they go to the gym? · When do you play golf? · When do you go to the gym?</b></div><div style="margin-top:6px">المثال في الكتاب: Where does Kate play golf?</div>'},
sec("19.17 — صحّح الغلط<br><span style='font-size:16px;font-weight:600'>Rewrite the sentences, correcting the errors</span>","في كل جملة كلمة غلط واحدة."),
mc("المثال: Where are my laptop?","Where are my laptop?",["Where is my laptop?","Where do my laptop?","Where my laptop is?"],0,H_FIX,"u19-17-eg-us"),
mc("١) How often does they play tennis?","How often does they play tennis?",["How often do they play tennis?","How often are they play tennis?","How often they do play tennis?"],0,H_FIX,"u19-17-1-us"),
mc("٢) Which office do he work in?","Which office do he work in?",["Which office does he work in?","Which office is he work in?","Which office he does work in?"],0,H_FIX,"u19-17-2-us"),
mc("٣) Where are the party?","Where are the party?",["Where is the party?","Where does the party?","Where the party is?"],0,H_FIX,"u19-17-3-us"),
mc("٤) What does you do?","What does you do?",["What do you do?","What are you do?","What you do?"],0,H_FIX,"u19-17-4-us"),
sec("19.18 — كوّن السؤال<br><span style='font-size:16px;font-weight:600'>Fill in the gaps to complete the questions</span>","الجواب اللي تحت بيقول لك السؤال بيسأل عن إيه."),
mc("المثال: Russell goes to the gym on Tuesdays. → ___?","Russell goes to the gym on Tuesdays.",["When does Russell go to the gym?","Where does Russell go to the gym?","Who does Russell go to the gym?"],0,H_WH,"u19-18-eg-uk"),
mc("١) اكتب السؤال اللي جوابه:","Her cat is called Ginger. → ___?",["What is her cat called?","Who is her cat called?","When is her cat called?"],0,H_WH,"u19-18-1-uk"),
mc("٢) اكتب السؤال اللي جوابه:","My English teacher is Mrs. Price. → ___?",["Who is your English teacher?","Where is your English teacher?","Which is your English teacher?"],0,H_WH,"u19-18-2-uk"),
mc("٣) اكتب السؤال اللي جوابه:","Ben works in a hospital. → ___?",["Where does Ben work?","When does Ben work?","What does Ben work?"],0,H_WH,"u19-18-3-uk"),
mc("٤) اكتب السؤال اللي جوابه:","My grandmother is fine, thanks. → ___?",["How is your grandmother?","Who is your grandmother?","Where is your grandmother?"],0,H_WH,"u19-18-4-uk"),
sec("Checklist — الوحدة ١٩<br><span style='font-size:16px;font-weight:600'>Asking questions</span>","اتأكد إنك عرفت: الأسئلة المفتوحة بـ to be، وكلمات السؤال الستة، والأسئلة بـ do / does."),
{"t":"end","teaser":"<div>خلصت الوحدة ١٩: بتسأل أسئلة مفتوحة صح.</div>"},
]
open('assets/dk-lessons-u19.js','w').write("window.DK_LESSONS=window.DK_LESSONS||{};\nwindow.DK_LESSONS['dk-19']="+json.dumps(S,ensure_ascii=False)+";\n")
print('steps',len(S),'audio',len(add_audio(19)))
