/* درس نموذج للشكل فقط — مش محتوى الكتاب. وكيل المحتوى بيشيله أو يستبدله. */
window.DK_LESSONS["dk-demo"] = [
  { t:"section", h:"نموذج شكل الدرس", i:0 },
  { t:"rule", h:"<div>الفرق بين <b>a</b> و<b>the</b> بالعامية: <b>a</b> لحاجة أول مرة تتكلم عنها، و<b>the</b> لحاجة الطالب عارفها. يعني «a book» كتاب من الكتب، و«the book» الكتاب اللي احنا عارفينه.</div>", i:1 },
  { t:"learn", h:"<div class=\"lead\">ده درس نموذج عشان نشوف اللاعب والكروت. النص الحقيقي بييجي من وكيل المحتوى.</div><div>كل خطوة هنا بنفس شكل خطوات عدب: شرح، سؤال اختيار، صح/غلط، وكتابة.</div>", i:1 },
  { t:"mc", hint:"اقرا الجملة الأول وشوف الكلمة اللي قبل الفراغ: لو الحاجة أول مرة تتكلم عنها، يبقى a، ولو عارفها يبقى the.", q:"<div class=\"bi-qe\" dir=\"ltr\">This is a sample question.</div> <div class=\"bi-qa\">ده سؤال نموذج.</div>", nq:1,
    opts:["<span class=\"bi-oe\" dir=\"ltr\">first option</span> <span class=\"bi-oa\">الاختيار الأول</span>","<span class=\"bi-oe\" dir=\"ltr\">second option</span> <span class=\"bi-oa\">الاختيار التاني</span>"],
    ans:0, why:"ده الشرح اللي بيظهر بعد الإجابة.", ex:["صح: ده الاختيار الصح.","غلط: ده الاختيار التاني، ومش المطلوب هنا."], i:2 },
  { t:"tf", q:"<div class=\"bi-qe\" dir=\"ltr\">A sample true or false line.</div> <div class=\"bi-qa\">جملة نموذج صح ولا غلط.</div>", ans:true, why:"الجملة صح في النموذج.", ex:["صح: الجملة صح.","غلط: الجملة صح."], i:3 }
];
