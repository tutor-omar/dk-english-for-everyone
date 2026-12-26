# -*- coding: utf-8 -*-
"""يولّد assets/dk-exams.js (ورقة لكل وحدة + ورقة شاملة) + سيلف-تست للتصحيح.

قواعد السلامة:
  • سؤال فيه خيارين بنفس النص → يتشال (ممكن يتحسب غلط وإجابته صح).
  • سؤال صورة: لازم يتعرض مع الصورة نفسها، ونص السؤال ما يقولش الإجابة.
    لو مفيش صورة متاحة للدرس ده → السؤال يتشال.
"""
import json, re, glob, sys

AR = '٠١٢٣٤٥٦٧٨٩'
PIC = {
    'dk-08': {'tpl': 'assets/img/u8/p86%d.jpg', 'ask': 'الصورة — اكتب الجمع (plural)'},
    'dk-10': {'tpl': 'assets/img/u10/p1010%d.jpg', 'ask': 'الصورة — إيه الجملتين اللي بيوصفوا الصورة؟'},
}


AUX = ('is','are','was','were','am','has','have','had','do','does','did','can','will')
# أسئلة مكتوبة بإيد من محتوى الوحدة نفسها (مش من تمرين موجود)
# صور أسئلة ملهاش «Picture N» في نصها — مربوطة بكارت الدرس مباشرة (من صفحات الكتاب)
AU_MAP = {
    ('dk-11', 22): {'id': 'u11-4-1-us', 'f': 'u11/b1_c_11_4_1_us.mp3', 's': 0, 'e': 3.49},
    ('dk-11', 23): {'id': 'u11-4-2-uk', 'f': 'u11/b1_c_11_4_2_uk.mp3', 's': 0, 'e': 4.41},
    ('dk-11', 24): {'id': 'u11-4-3-usuk', 'f': 'u11/b1_c_11_4_3_usuk.mp3', 's': 0, 'e': 5.86},
    ('dk-11', 25): {'id': 'u11-4-4-us', 'f': 'u11/b1_c_11_4_4_us.mp3', 's': 0, 'e': 4.63},
    ('dk-11', 26): {'id': 'u11-4-5-uk', 'f': 'u11/b1_c_11_4_5_uk.mp3', 's': 0, 'e': 6.54},
    ('dk-01', 18): {'id': 'u1-5-1-uk', 'f': 'u1/b1_c_1_5_1_uk.mp3', 's': 0, 'e': 4.7},
    ('dk-01', 19): {'id': 'u1-5-2-us', 'f': 'u1/b1_c_1_5_2_us.mp3', 's': 0, 'e': 6.03},
    ('dk-01', 20): {'id': 'u1-5-3-us', 'f': 'u1/b1_c_1_5_3_us.mp3', 's': 0, 'e': 3.21},
    ('dk-01', 21): {'id': 'u1-5-4-uk', 'f': 'u1/b1_c_1_5_4_uk.mp3', 's': 0, 'e': 6.3},
    ('dk-01', 22): {'id': 'u1-5-5-uk', 'f': 'u1/b1_c_1_5_5_uk.mp3', 's': 0, 'e': 5.62},
    ('dk-01', 23): {'id': 'u1-5-6-us', 'f': 'u1/b1_c_1_5_6_us.mp3', 's': 0, 'e': 2.30},
    ('dk-02', 3): {'id': 'u2-1-argentina-us', 'f': 'u2/b1_c_2_1_argentina_us.mp3', 's': 0, 'e': 2.48},
    ('dk-02', 4): {'id': 'u2-1-austria-us', 'f': 'u2/b1_c_2_1_austria_us.mp3', 's': 0, 'e': 1.33},
    ('dk-02', 5): {'id': 'u2-1-canada-us', 'f': 'u2/b1_c_2_1_canada_us.mp3', 's': 0, 'e': 1.93},
    ('dk-02', 6): {'id': 'u2-1-czechrepublic-us', 'f': 'u2/b1_c_2_1_czechrepublic_us.mp3', 's': 0, 'e': 2.38},
    ('dk-02', 7): {'id': 'u2-1-france-us', 'f': 'u2/b1_c_2_1_france_us.mp3', 's': 0, 'e': 2.06},
    ('dk-02', 8): {'id': 'u2-1-greece-us', 'f': 'u2/b1_c_2_1_greece_us.mp3', 's': 0, 'e': 2.12},
    ('dk-02', 9): {'id': 'u2-1-indonesia-us', 'f': 'u2/b1_c_2_1_indonesia_us.mp3', 's': 0, 'e': 2.43},
    ('dk-02', 10): {'id': 'u2-1-mexico-us', 'f': 'u2/b1_c_2_1_mexico_us.mp3', 's': 0, 'e': 2.19},
    ('dk-02', 11): {'id': 'u2-1-netherlands-us', 'f': 'u2/b1_c_2_1_netherlands_us.mp3', 's': 0, 'e': 2.30},
    ('dk-02', 12): {'id': 'u2-1-pakistan-us', 'f': 'u2/b1_c_2_1_pakistan_us.mp3', 's': 0, 'e': 2.38},
    ('dk-02', 13): {'id': 'u2-1-poland-us', 'f': 'u2/b1_c_2_1_poland_us.mp3', 's': 0, 'e': 1.91},
    ('dk-02', 14): {'id': 'u2-1-republicofireland-us', 'f': 'u2/b1_c_2_1_republicofireland_us.mp3', 's': 0, 'e': 3.45},
    ('dk-02', 15): {'id': 'u2-1-singapore-us', 'f': 'u2/b1_c_2_1_singapore_us.mp3', 's': 0, 'e': 2.33},
    ('dk-02', 16): {'id': 'u2-1-southafrica-us', 'f': 'u2/b1_c_2_1_southafrica_us.mp3', 's': 0, 'e': 2.66},
    ('dk-02', 17): {'id': 'u2-1-spain-us', 'f': 'u2/b1_c_2_1_spain_us.mp3', 's': 0, 'e': 2.06},
    ('dk-02', 18): {'id': 'u2-1-thailand-us', 'f': 'u2/b1_c_2_1_thailand_us.mp3', 's': 0, 'e': 2.14},
    ('dk-02', 19): {'id': 'u2-1-unitedarabemirates-us', 'f': 'u2/b1_c_2_1_unitedarabemirates_us.mp3', 's': 0, 'e': 5.9},
    ('dk-02', 20): {'id': 'u2-1-unitedstatesoamerica-us', 'f': 'u2/b1_c_2_1_unitedstatesoamerica_us.mp3', 's': 0, 'e': 5.3},
    ('dk-02', 24): {'id': 'u2-2-american-uk', 'f': 'u2/b1_c_2_2_american_uk.mp3', 's': 0, 'e': 2.14},
    ('dk-02', 25): {'id': 'u2-2-canadian-uk', 'f': 'u2/b1_c_2_2_canadian_uk.mp3', 's': 0, 'e': 2.14},
    ('dk-02', 26): {'id': 'u2-2-mexican-uk', 'f': 'u2/b1_c_2_2_mexican_uk.mp3', 's': 0, 'e': 2.14},
    ('dk-02', 27): {'id': 'u2-2-brazilian-uk', 'f': 'u2/b1_c_2_2_brazilian_uk.mp3', 's': 0, 'e': 2.3},
    ('dk-02', 28): {'id': 'u2-2-argentinian-uk', 'f': 'u2/b1_c_2_2_argentinian_uk.mp3', 's': 0, 'e': 2.56},
    ('dk-02', 29): {'id': 'u2-2-british-uk', 'f': 'u2/b1_c_2_2_british_uk.mp3', 's': 0, 'e': 2.04},
    ('dk-02', 30): {'id': 'u2-2-french-uk', 'f': 'u2/b1_c_2_2_french_uk.mp3', 's': 0, 'e': 2.14},
    ('dk-02', 31): {'id': 'u2-2-russian-uk', 'f': 'u2/b1_c_2_2_russian_uk.mp3', 's': 0, 'e': 1.99},
    ('dk-02', 32): {'id': 'u2-2-spanish-uk', 'f': 'u2/b1_c_2_2_spanish_uk.mp3', 's': 0, 'e': 2.12},
    ('dk-02', 33): {'id': 'u2-2-portuguese-uk', 'f': 'u2/b1_c_2_2_portuguese_uk.mp3', 's': 0, 'e': 2.38},
    ('dk-03', 10): {'id': 'u3-4-one-uk', 'f': 'u3/b1_c_3_4_one_uk.mp3', 's': 0, 'e': 1.78},
    ('dk-03', 11): {'id': 'u3-4-four-uk', 'f': 'u3/b1_c_3_4_four_uk.mp3', 's': 0, 'e': 1.67},
    ('dk-03', 12): {'id': 'u3-4-seven-uk', 'f': 'u3/b1_c_3_4_seven_uk.mp3', 's': 0, 'e': 1.96},
    ('dk-03', 13): {'id': 'u3-4-ten-uk', 'f': 'u3/b1_c_3_4_ten_uk.mp3', 's': 0, 'e': 1.83},
    ('dk-03', 14): {'id': 'u3-4-thirteen-uk', 'f': 'u3/b1_c_3_4_thirteen_uk.mp3', 's': 0, 'e': 2.06},
    ('dk-03', 15): {'id': 'u3-4-sixteen-uk', 'f': 'u3/b1_c_3_4_sixteen_uk.mp3', 's': 0, 'e': 2.14},
    ('dk-03', 16): {'id': 'u3-4-nineteen-uk', 'f': 'u3/b1_c_3_4_nineteen_uk.mp3', 's': 0, 'e': 2.19},
    ('dk-03', 17): {'id': 'u3-4-twentytwo-uk', 'f': 'u3/b1_c_3_4_twentytwo_uk.mp3', 's': 0, 'e': 2.22},
    ('dk-03', 18): {'id': 'u3-4-fifty-uk', 'f': 'u3/b1_c_3_4_fifty_uk.mp3', 's': 0, 'e': 1.96},
    ('dk-03', 19): {'id': 'u3-4-eighty-uk', 'f': 'u3/b1_c_3_4_eighty_uk.mp3', 's': 0, 'e': 1.83},
    ('dk-03', 42): {'id': 'u3-8-1-us', 'f': 'u3/b1_c_3_8_1_us.mp3', 's': 0, 'e': 3.84},
    ('dk-03', 43): {'id': 'u3-8-2-us', 'f': 'u3/b1_c_3_8_2_us.mp3', 's': 0, 'e': 5.15},
    ('dk-03', 44): {'id': 'u3-8-3-uk', 'f': 'u3/b1_c_3_8_3_uk.mp3', 's': 0, 'e': 4.26},
    ('dk-03', 45): {'id': 'u3-8-4-uk', 'f': 'u3/b1_c_3_8_4_uk.mp3', 's': 0, 'e': 5.15},
    ('dk-03', 46): {'id': 'u3-8-5-us', 'f': 'u3/b1_c_3_8_5_us.mp3', 's': 0, 'e': 5.8},
    ('dk-03', 47): {'id': 'u3-8-6-uk', 'f': 'u3/b1_c_3_8_6_uk.mp3', 's': 0, 'e': 6.97},
    ('dk-03', 48): {'id': 'u3-8-7-uk', 'f': 'u3/b1_c_3_8_7_uk.mp3', 's': 0, 'e': 6.64},
    ('dk-21', 59): {'id': 'u21-11-1-uk', 'f': 'u21/b1_c_21_11_1_uk.mp3', 's': 0, 'e': 16.67},
    ('dk-21', 60): {'id': 'u21-11-2-us', 'f': 'u21/b1_c_21_11_2_us.mp3', 's': 0, 'e': 19.17},
    ('dk-21', 61): {'id': 'u21-11-3-us', 'f': 'u21/b1_c_21_11_3_us.mp3', 's': 0, 'e': 22.54},
    ('dk-21', 62): {'id': 'u21-11-4-us', 'f': 'u21/b1_c_21_11_4_us.mp3', 's': 0, 'e': 16.67},
    ('dk-24', 22): {'id': 'u24-4-1-us', 'f': 'u24/b1_c_24_4_1_us.mp3', 's': 0, 'e': 6.74},
    ('dk-24', 23): {'id': 'u24-4-2-us', 'f': 'u24/b1_c_24_4_2_us.mp3', 's': 0, 'e': 13.98},
    ('dk-24', 24): {'id': 'u24-4-3-uk', 'f': 'u24/b1_c_24_4_3_uk.mp3', 's': 0, 'e': 5.07},
    ('dk-24', 25): {'id': 'u24-4-4-us', 'f': 'u24/b1_c_24_4_4_us.mp3', 's': 0, 'e': 8.33},
}

PIC_Q = {
    ('dk-25', 16): 'assets/img/u25/house-busy.jpg',
    ('dk-25', 18): 'assets/img/u25/house-horrible.jpg',
    ('dk-25', 19): 'assets/img/u25/house-beautiful.jpg',
    # ٢٤.٤ — اسمع وطابق الأماكن: الصور المرقّمة (١–٤) والمحروف (A–E) من صفحة ٨٩
    ('dk-24', 22): 'assets/img/u24/match24-4.jpg',
    ('dk-24', 23): 'assets/img/u24/match24-4.jpg',
    ('dk-24', 24): 'assets/img/u24/match24-4.jpg',
    ('dk-24', 25): 'assets/img/u24/match24-4.jpg',
}

# نصوص أسئلة اتصلّحت من الكتاب (كارت الدرس → نص السؤال)
STEM_FIX = {
    # ٢٣ — الأمر من المصدر (صفحة ٨٤: 23.1 / 23.2 / 23.3)
    ('dk-23', 4):  '<div class="ex-qt"><span dir="rtl">حوّل المصدر لأمر:</span> <bdi dir="ltr">to stop</bdi></div>',
    ('dk-23', 5):  '<div class="ex-qt"><span dir="rtl">حوّل المصدر لأمر:</span> <bdi dir="ltr">to help</bdi></div>',
    ('dk-23', 8):  '<div class="ex-qt"><span dir="rtl">حوّل المصدر لأمر:</span> <bdi dir="ltr">to be careful</bdi></div>',
    ('dk-23', 9):  '<div class="ex-qt"><span dir="rtl">حوّل المصدر لأمر:</span> <bdi dir="ltr">to give that to me</bdi></div>',
    # ٢٣ — النفي (صفحة ٨٧: 23.8 / 23.9)
    ('dk-23', 58): '<div class="ex-qt"><span dir="rtl">حوّلها لنفي:</span> <bdi dir="ltr">turn right</bdi></div>',
    ('dk-23', 59): '<div class="ex-qt"><span dir="rtl">حوّلها لنفي:</span> <bdi dir="ltr">go straight ahead</bdi></div>',
    ('dk-23', 62): '<div class="ex-qt"><span dir="rtl">حوّلها لنفي:</span> <bdi dir="ltr">eat that cake</bdi></div>',
    ('dk-23', 63): '<div class="ex-qt"><span dir="rtl">حوّلها لنفي:</span> <bdi dir="ltr">sit there</bdi></div>',
    # ٢٣ — الاتجاهات: النص العربي بيقول المطلوب، والبلانك اللي قدامه مالوش لازمة
    ('dk-23', 23): '<div class="ex-qt"><span dir="rtl">اختار التعبير الصح: تمشي على طول</span></div>',
    ('dk-23', 24): '<div class="ex-qt"><span dir="rtl">اختار التعبير الصح: تلف يمين</span></div>',
    # ٢٤ — طابق المكان اللي اتقال (صفحة ٨٩)
    ('dk-24', 22): '<div class="ex-qt"><span dir="rtl">جملة ١ — اختار المكان اللي اتقال:</span></div>',
    ('dk-24', 23): '<div class="ex-qt"><span dir="rtl">جملة ٢ — اختار المكان اللي اتقال:</span></div>',
    ('dk-24', 24): '<div class="ex-qt"><span dir="rtl">جملة ٣ — اختار المكان اللي اتقال:</span></div>',
    ('dk-24', 25): '<div class="ex-qt"><span dir="rtl">جملة ٤ — اختار المكان اللي اتقال:</span></div>',
    # ٦ — الملكية: المؤشر بقى عربي، فالإنجليزي مبقاش فيه الإجابة
    ('dk-06', 37): '<div class="ex-qt"><bdi dir="ltr">This is ___ house.</bdi> <span dir="rtl">البيت بتاع ولاد خالتها — حطّ الملكية صح:</span></div>',
}

# أسئلة اتشالت: مفيش صورة تصلح ليها أو مش ممكن تتحل زي ما هي
DROP_Q = {
    ('dk-10', 47),   # «What number is picture C?» — محتاج تسجيل 10.9 كامل (٦ مقاطع) مش موجود كمقطع واحد
    # ١٧.٥ — «which picture — A or B?» الكتاب فيه صورتين بس، والخيار التالت كان متكمّل من برّه السؤال
    ('dk-17', 18), ('dk-17', 19), ('dk-17', 20),
    ('dk-17', 21), ('dk-17', 22), ('dk-17', 23),
}

# أسئلة اتصلّحت من الكتاب ولازم تظهر في ورقة وحدتها (مش تسيب مكانها للترتيب الثابت)
PINNED = {('dk-25', 16), ('dk-25', 18), ('dk-25', 19), ('dk-24', 22), ('dk-21', 61)}

def _oe(x):
    return '<span class="bi-oe" dir="ltr"><span dir="ltr" style="unicode-bidi:isolate">' + x + '</span></span>'

EXTRA_QS = {
    'dk-07': [
        {'i': 900, 'a': 0,
         'q': '<div class="ex-qt">You use it to call someone. It is a \u2026 <span dir="rtl">إيه اللي بتستخدمه عشان تكلم حد؟</span></div>',
         'o': ['phone', 'mirror', 'keys']},
    ],
    'dk-12': [
        {'i': 900, 'a': 0,
         'q': '<div class="ex-qt">12 pm, in the middle of the day, is called \u2026 <span dir="rtl">١٢ الضهر في نص اليوم اسمه إيه؟</span></div>',
         'o': ['noon', 'dusk', 'dawn']},
        {'i': 901, 'a': 0,
         'q': '<div class="ex-qt">It is dark and you are in bed. It is \u2026 <span dir="rtl">وقت الليل وإنت نايم، الوقت ده اسمه؟</span></div>',
         'o': ['night', 'morning', 'afternoon']},
    ],
}


# صوت أسئلة الاستماع في الامتحانات (سؤال → مقطع من ملف موجود في الريبو)

# نصوص أسئلة اتصلّحت من الكتاب (كارت الدرس → نص السؤال)
STEM_FIX = {
    # ٢٣ — الأمر من المصدر (صفحة ٨٤: 23.1 / 23.2 / 23.3)
    ('dk-23', 4):  '<div class="ex-qt"><span dir="rtl">حوّل المصدر لأمر:</span> <bdi dir="ltr">to stop</bdi></div>',
    ('dk-23', 5):  '<div class="ex-qt"><span dir="rtl">حوّل المصدر لأمر:</span> <bdi dir="ltr">to help</bdi></div>',
    ('dk-23', 8):  '<div class="ex-qt"><span dir="rtl">حوّل المصدر لأمر:</span> <bdi dir="ltr">to be careful</bdi></div>',
    ('dk-23', 9):  '<div class="ex-qt"><span dir="rtl">حوّل المصدر لأمر:</span> <bdi dir="ltr">to give that to me</bdi></div>',
    # ٢٣ — النفي (صفحة ٨٧: 23.8 / 23.9)
    ('dk-23', 58): '<div class="ex-qt"><span dir="rtl">حوّلها لنفي:</span> <bdi dir="ltr">turn right</bdi></div>',
    ('dk-23', 59): '<div class="ex-qt"><span dir="rtl">حوّلها لنفي:</span> <bdi dir="ltr">go straight ahead</bdi></div>',
    ('dk-23', 62): '<div class="ex-qt"><span dir="rtl">حوّلها لنفي:</span> <bdi dir="ltr">eat that cake</bdi></div>',
    ('dk-23', 63): '<div class="ex-qt"><span dir="rtl">حوّلها لنفي:</span> <bdi dir="ltr">sit there</bdi></div>',
    # ٢٣ — الاتجاهات: النص العربي بيقول المطلوب، والبلانك اللي قدامه مالوش لازمة
    ('dk-23', 23): '<div class="ex-qt"><span dir="rtl">اختار التعبير الصح: تمشي على طول</span></div>',
    ('dk-23', 24): '<div class="ex-qt"><span dir="rtl">اختار التعبير الصح: تلف يمين</span></div>',
    # ٢٤ — طابق المكان اللي اتقال (صفحة ٨٩)
    ('dk-24', 22): '<div class="ex-qt"><span dir="rtl">جملة ١ — اختار المكان اللي اتقال:</span></div>',
    ('dk-24', 23): '<div class="ex-qt"><span dir="rtl">جملة ٢ — اختار المكان اللي اتقال:</span></div>',
    ('dk-24', 24): '<div class="ex-qt"><span dir="rtl">جملة ٣ — اختار المكان اللي اتقال:</span></div>',
    ('dk-24', 25): '<div class="ex-qt"><span dir="rtl">جملة ٤ — اختار المكان اللي اتقال:</span></div>',
    # ٦ — الملكية: المؤشر بقى عربي، فالإنجليزي مبقاش فيه الإجابة
    ('dk-06', 37): '<div class="ex-qt"><bdi dir="ltr">This is ___ house.</bdi> <span dir="rtl">البيت بتاع ولاد خالتها — حطّ الملكية صح:</span></div>',
}

# أسئلة اتشالت: مفيش صورة تصلح ليها أو مش ممكن تتحل زي ما هي
DROP_Q = {
    ('dk-10', 47),   # «What number is picture C?» — محتاج تسجيل 10.9 كامل (٦ مقاطع) مش موجود كمقطع واحد
    # ١٧.٥ — «which picture — A or B?» الكتاب فيه صورتين بس، والخيار التالت كان متكمّل من برّه السؤال
    ('dk-17', 18), ('dk-17', 19), ('dk-17', 20),
    ('dk-17', 21), ('dk-17', 22), ('dk-17', 23),
}

def _oe(x):
    return '<span class="bi-oe" dir="ltr"><span dir="ltr" style="unicode-bidi:isolate">' + x + '</span></span>'

EXTRA_QS = {
    'dk-07': [
        {'i': 900, 'a': 0,
         'q': '<div class="ex-qt">You use it to call someone. It is a \u2026 <span dir="rtl">إيه اللي بتستخدمه عشان تكلم حد؟</span></div>',
         'o': ['phone', 'mirror', 'keys']},
    ],
    'dk-12': [
        {'i': 900, 'a': 0,
         'q': '<div class="ex-qt">12 pm, in the middle of the day, is called \u2026 <span dir="rtl">١٢ الضهر في نص اليوم اسمه إيه؟</span></div>',
         'o': ['noon', 'dusk', 'dawn']},
        {'i': 901, 'a': 0,
         'q': '<div class="ex-qt">It is dark and you are in bed. It is \u2026 <span dir="rtl">وقت الليل وإنت نايم، الوقت ده اسمه؟</span></div>',
         'o': ['night', 'morning', 'afternoon']},
    ],
}


# صوت أسئلة الاستماع في الامتحانات (سؤال → مقطع من ملف موجود في الريبو)

def pic_frame(qtext):
    m = re.search(r'Picture\s*\d+\s*[:：]?\s*', qtext, re.I) or re.search(r'صورة\s*[٠-٩\d]+\s*[:：]?\s*', qtext)
    if not m: return ''
    f = qtext[m.end():].strip()
    f = re.sub(r'صورة\s*[٠-٩\d]+\s*[:：]?\s*', '', f).strip()
    h = len(f) // 2
    if h and f[:h].strip() and f[:h].strip() == f[h:].strip():
        f = f[:h].strip()
    return f

def iso_text(t):
    import html as _h
    out = []
    for part in re.split(r"([A-Za-z0-9][A-Za-z0-9'\u2019.,?!:\-]*(?:\s+[A-Za-z0-9][A-Za-z0-9'\u2019.,?!:\-]*)*)", t):
        if not part: continue
        if re.match(r'^[A-Za-z0-9]', part):
            out.append('<bdi dir="ltr">' + _h.escape(part) + '</bdi>')
        else:
            out.append(_h.escape(part))
    return ''.join(out)

def cloze(qhtml, answer):
    plain = txt(qhtml)
    ans = (answer or '').strip()
    if not ans or len(ans.split()) > 4: return None
    if re.search(r'_{2,}|\u2026|\.\.\.|\(_', plain): return None
    pat = r'(?<![A-Za-z])' + re.escape(ans) + r'(?![A-Za-z])'
    hits = re.findall(pat, plain, flags=re.I)
    if len(hits) != 1: return None
    new = re.sub(pat, '___', plain, flags=re.I)
    if len(new.replace('___', ' ').split()) < 3: return None
    if new.count('___') != 1: return None
    return '<div class="ex-qt">' + iso_text(new) + '</div>'

def subject_before_blank(qtext):
    parts = re.split(r'_{2,}|…|\.\.\.', qtext, maxsplit=1)
    if len(parts) < 2: return ''
    words = [w for w in re.split(r'\s+', parts[0].strip()) if w]
    tail = []
    for w in reversed(words[-3:]):
        clean = w.strip('.,:;')
        if re.match(r"^[A-Z][\w'’-]*$", clean):
            tail.insert(0, clean)
        else:
            break
    return ' '.join(tail)

def needs_subject(opt_text):
    w = opt_text.split()
    return len(w) >= 2 and w[0].lower() in AUX

def slash_option(opt_text):
    return ' / ' in opt_text

AR_DIGITS = '٠١٢٣٤٥٦٧٨٩'
def lat_digits(v):
    return ''.join(str(AR_DIGITS.index(c)) if c in AR_DIGITS else c for c in v)

def sanitize_paths(html):
    """أي مسار ملف بأرقام عربي-هندي يتحوّل لأرقام إنجليزي."""
    if not isinstance(html, str): return html
    html = re.sub(r'(src|href)(\s*=\s*["\'])([^"\']+)(["\'])',
                  lambda m: m.group(1) + m.group(2) + lat_digits(m.group(3)) + m.group(4), html)
    html = re.sub(r'(url\()([^)]+)(\))', lambda m: m.group(1) + lat_digits(m.group(2)) + m.group(3), html)
    return html


def nkey(v):
    """مفتاح مقارنة: حروف صغيرة، من غير مسافات ولا نقط ولا رموز."""
    t = txt(v).lower()
    t = t.replace('\u2019', "'").replace('\u2018', "'")
    return re.sub(r"[^\w']", '', t)


def ar(n): return ''.join(AR[int(c)] if c.isdigit() else c for c in str(n))
def txt(v): return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', v or '')).strip()

def mulberry32(a):
    def f():
        nonlocal a
        a = (a + 0x6D2B79F5) & 0xFFFFFFFF
        t = a
        t = (t ^ (t >> 15)) * (1 | t) & 0xFFFFFFFF
        t = (t + (t ^ (t >> 7)) * (61 | t)) & 0xFFFFFFFF
        t = t ^ (t >> 14)
        return t / 4294967296
    return f

def load_all():
    out, dec = {}, json.JSONDecoder()
    for f in sorted(glob.glob('assets/dk-lessons-u*.js')):
        s = open(f, encoding='utf-8').read()
        for m in re.finditer(r"window\.DK_LESSONS\[['\"](dk-\d+)['\"]\]\s*=\s*", s):
            out[m.group(1)] = dec.raw_decode(s[m.end():])[0]
    return out

def pic_no(qtext):
    m = re.search(r'Picture\s*(\d+)', qtext, re.I) or re.search(r'صورة\s*([٠-٩\d]+)', qtext)
    if not m: return None
    v = m.group(1)
    return int(''.join(str(AR.index(c)) if c in AR else c for c in v))

def candidates(lid, cards, dropped):
    out = []
    for i, c in enumerate(cards):
        if c.get('t') not in ('mc', 'tf'): continue
        if (lid, i) in DROP_Q: continue
        if (lid, i) in STEM_FIX: c = dict(c, q=STEM_FIX[(lid, i)])
        opts = c.get('opts') if c.get('t') == 'mc' else (c.get('tfo') or ['صح', 'غلط'])
        if not opts or len(opts) < 2: continue
        a = c.get('ans')
        if not isinstance(a, int) or a < 0 or a >= len(opts):
            dropped.append((lid, i, 'مفتاح غلط')); continue
        ts = [txt(o) for o in opts]
        if not ts[a]:
            dropped.append((lid, i, 'نص الإجابة فاضي')); continue
        if len(set(ts)) < len(ts):
            dropped.append((lid, i, 'خيارين بنفس النص')); continue
        q, img = c.get('q', ''), None
        def strip_oa(o):
            if not isinstance(o, str): return o
            o2 = re.sub(r'<span class="bi-oa"[^>]*>.*?</span>', '', o, flags=re.S)
            return re.sub(r'\s+', ' ', o2).strip() if o2 != o else o
        opts_final = [strip_oa(o) for o in opts]
        n = pic_no(txt(q))
        if n is not None:
            p = PIC.get(lid)
            if not p:
                dropped.append((lid, i, 'سؤال صورة بدون صورة')); continue
            img = p['tpl'] % n
            frame = pic_frame(txt(q))
            keep = frame and ts[a].lower() not in frame.lower() and len(frame.split()) <= 8
            body = ('صورة — <span dir="ltr" style="unicode-bidi:isolate">%s</span>' % frame) if keep else p['ask']
            q = '<div class="ex-qt">' + body + '</div>'
        if (lid, i) in PIC_Q:
            img = PIC_Q[(lid, i)]
        # الخيارات اللي بتبدأ بفعل مساعد ناقص: نكمّل الفاعل من نص السؤال
        subj = subject_before_blank(txt(q))
        if not subj and any(needs_subject(t) for t in ts):
            m2 = re.match(r"^([A-Z][\w'’-]*(?:\s+[A-Z][\w'’-]*)?)\s+(?:is|are|was|were|am|has|have|had|do|does|did|can|will|would)\b", ts[a])
            if m2: subj = m2.group(1)
        fixed = []
        for o, t in zip(opts_final, ts):
            if needs_subject(t):
                if not subj:
                    dropped.append((lid, i, 'خيار جملة ناقصة بدون فاعل')); fixed = None; break
                stem_first = (txt(q).split() or [''])[0].strip('.,:;')
                if stem_first.lower() == subj.lower():
                    fixed.append(o)
                else:
                    fixed.append('<span dir="ltr" style="unicode-bidi:isolate">' + subj + ' ' + txt(o) + '</span>')
            else:
                fixed.append(o)
        if fixed is None: continue
        opts_final = fixed
        ts2 = [txt(o) for o in opts_final]
        if any(slash_option(t) for t in ts2):
            dropped.append((lid, i, 'خيار مشطور بـ«/»')); continue
        if len(set(t.lower() for t in ts2)) < len(ts2):
            dropped.append((lid, i, 'خيارات مكررة بعد الإصلاح')); continue
        # كارت «Example:» معاه opts/ans = سؤال حقيقي، بنشيل كلمة Example بس
        if re.match(r'^\s*(Example|مثال)\b', txt(q), re.I):
            o_ok = isinstance(c.get('opts'), list) and len(c.get('opts')) >= 2
            a_ok = isinstance(c.get('ans'), int) and 0 <= c['ans'] < len(c.get('opts') or [])
            if not (o_ok and a_ok):
                dropped.append((lid, i, 'مثال محلول مش سؤال')); continue
            mEX = re.search(r'(<div[^>]*>)((?:\s*<[^>]+>\s*)*)\s*(?:Example|مثال)\s*[:：]?\s*', q)
            if mEX and q.find('<div') == mEX.start():
                q = q[:mEX.start()] + mEX.group(1) + mEX.group(2) + q[mEX.end():]
            # «are / is» جوه نص السؤال → فراغ، لو الاتنين هما نفس الخيارات
            plain = txt(q)
            slashes = re.findall(r'([^\s/]+)\s*/\s*([^\s/]+)', plain)
            if len(slashes) > 1:
                dropped.append((lid, i, 'تمرين ترتيب كلمات')); continue
            if len(slashes) == 1:
                x, y = slashes[0]
                optset = set(t.lower().strip('.,') for t in ts2)
                if {x.lower().strip('.,'), y.lower().strip('.,')} <= optset:
                    q = re.sub(re.escape(x) + r'\s*/\s*' + re.escape(y), '___', q, count=1)
                    q = re.sub(re.escape(y) + r'\s*/\s*' + re.escape(x), '___', q, count=1)
                else:
                    dropped.append((lid, i, 'خيار مشطور في نص السؤال')); continue
        if ts2[a].lower() in txt(q).lower():
            cz = cloze(q, ts2[a])
            if cz:
                q = cz
            else:
                dropped.append((lid, i, 'الإجابة مكتوبة في نص السؤال')); continue
        ex = c.get('ex')
        q = sanitize_paths(q); img = sanitize_paths(img)
        au = AU_MAP.get((lid, i))
        opts_final = [sanitize_paths(o) for o in opts_final]
        rec = {'l': lid, 'i': i, 'q': q, 'img': img, 'o': opts_final, 'a': a,
               'x': ex[0] if isinstance(ex, list) and ex else None}
        if au: rec['au'] = au
        out.append(rec)
    NUMRE = re.compile(r'^(<div[^>]*>)((?:\s*<[^>]+>\s*)*)\s*(?:\d{1,2}\s*[).\-]\s*|[A-Za-z]\s*[).]\s*)')
    for qq in EXTRA_QS.get(lid, []):
        out.append({'l': lid, 'i': qq['i'], 'q': qq['q'], 'img': None,
                    'o': [_oe(x) for x in qq['o']], 'a': qq['a'], 'x': None})
    _nf = 0
    NUMINLINE = re.compile(r'\s*رقم\s*[٠-٩0-9]+\s*[—–\-]\s*')
    for q2 in out:
        if NUMINLINE.search(q2['q']):
            q2['q'] = NUMINLINE.sub(' ', q2['q'])
            q2['numfix'] = True; _nf += 1
    NUMSEARCH = re.compile(r'(<div[^>]*>)((?:\s*<[^>]+>\s*)*)\s*(?:\d{1,2}\s*[).\-]\s*|[A-Za-z]\s*[).]\s*)')
    for q2 in out:
        m3 = NUMSEARCH.search(q2['q'])
        if m3 and q2['q'].count('<div') and q2['q'].find('<div') == m3.start():
            q2['q'] = q2['q'][:m3.start()] + m3.group(1) + m3.group(2) + q2['q'][m3.end():]
            q2['numfix'] = True; _nf += 1
    pool = []
    for q2 in out:
        for o in q2['o']:
            t = txt(o)
            if 0 < len(t.split()) <= 4: pool.append(t)
    def wordish(t): return len(t.split()) == 1
    kept = []
    if _nf: print('أرقام تمرين اتشالت:', _nf)
    for q2 in out:
        if len(q2['o']) >= 3:
            kept.append(q2); continue
        ans = txt(q2['o'][q2['a']])
        have = set(txt(o).lower() for o in q2['o'])
        stem = txt(q2['q']).lower()
        keys = set(nkey(o) for o in q2['o'])
        low0 = set(txt(o).lower().strip('.').strip() for o in q2['o'])
        if low0 <= {'true', 'false', 'صح', 'غلط', 'yes', 'no', 'نعم', 'لا'}:
            dropped.append((lid, q2['i'], 'سؤال صح/غلط بخيارين'))
            continue
        cand = None
        low = set(o.lower().rstrip('.') for o in have)
        for gset in (['is', 'are', 'am', 'was', 'were'],
                     ['a', 'an', 'some', 'any', 'the'],
                     ['There is', 'There are', "There isn't", "There aren't"]):
            gs = set(x.lower() for x in gset)
            if low <= gs:
                for x in gset:
                    if nkey(x) not in keys:
                        cand = x
                        break
                break
        if not cand:
            for t in pool:
                tl = t.lower()
                if nkey(t) in keys or tl == ans.lower() or tl in stem: continue
                if wordish(ans) != wordish(t): continue
                if re.search(r'[\u0600-\u06FF]', t): continue
                cand = t; break
        if cand:
            q2['o'] = list(q2['o']) + ['<span class="bi-oe" dir="ltr"><span dir="ltr" style="unicode-bidi:isolate">' + cand + '</span></span>']
            q2['syn'] = True
        plain_stem = re.sub(r'[\u2192\u2190_\s\W]+', ' ', txt(q2['q'])).strip()
        if len(plain_stem.split()) < 2:
            dropped.append((lid, q2['i'], 'نص السؤال فاضي بعد التنضيف'))
            continue
        ks = [nkey(o) for o in q2['o']]
        if len(set(ks)) < len(ks):
            dropped.append((lid, q2['i'], 'خيارين بنفس النص'))
            continue
        if len(q2['o']) < 3:
            dropped.append((lid, q2['i'], 'خيارات أقل من ٣'))
            continue
        kept.append(q2)
    return kept

def fnv(s):
    """هاش ثابت للنص — نفس المفتاح دايمًا، مش بيتأثر بترتيب القايمة."""
    h = 2166136261
    for b in str(s).encode('utf-8'):
        h ^= b
        h = (h * 16777619) & 0xFFFFFFFF
    return h


def qkey(seed, q):
    """مفتاح ثابت لكل سؤال: إصلاح سؤال مش بيغيّر ترتيب الباقي."""
    return fnv('%s|%s|%s' % (seed, q['l'], q['i']))


def paper(pool, n, seed, lid=None):
    """اختيار ثابت: ترتيب بمفتاح لكل سؤال بدل خلط القايمة كلها."""
    keyed = sorted(pool, key=lambda q: qkey(seed, q))
    chosen = keyed[:n]
    if lid:
        pinned = [q for q in keyed if (lid, q['i']) in PINNED]
        rest = [q for q in keyed if (lid, q['i']) not in PINNED]
        chosen = pinned + rest[:max(0, n - len(pinned))]
        chosen.sort(key=lambda q: qkey(seed, q))
    out = []
    for q in chosen:
        r = mulberry32(fnv('%s|opts|%s|%s' % (seed, q['l'], q['i'])))
        o = q['o'][:]
        idx = list(range(len(o)))
        for i in range(len(idx) - 1, 0, -1):
            j = int(r() * (i + 1)); idx[i], idx[j] = idx[j], idx[i]
        rec = {'q': q['q'], 'img': q['img'], 'o': [o[k] for k in idx],
               'a': idx.index(q['a']), 'x': q['x'], 'l': q['l'], 'i': q['i']}
        if q.get('au'): rec['au'] = q['au']
        out.append(rec)
    return out


def final_paper(allq, n, seed):
    """الشامل: سؤال من كل وحدة + سؤالين بصورة + ٣ استماع على الأقل، كله بمفاتيح ثابتة."""
    keyed = sorted(allq, key=lambda q: qkey(seed, q))
    picked = []
    seen = set()

    def take(q):
        k = (q['l'], q['i'])
        if k in seen or len(picked) >= n: return False
        seen.add(k); picked.append(q); return True

    # ١) ضمانات: صورتين + ٣ استماع
    for q in keyed:
        if len([x for x in picked if x.get('img')]) >= 2: break
        if q.get('img'): take(q)
    for q in keyed:
        if len([x for x in picked if x.get('au')]) >= 3: break
        if q.get('au'): take(q)
    # ٢) سؤال واحد من كل وحدة (بترتيب المفتاح الثابت)
    by_unit = {}
    for q in keyed:
        by_unit.setdefault(q['l'], []).append(q)
    for lid in sorted(by_unit, key=lambda l: qkey(seed, by_unit[l][0])):
        if len(picked) >= n: break
        for q in by_unit[lid]:
            if take(q): break
    # ٣) لو لسه فيه مكان، كمّل من الترتيب الثابت
    for q in keyed:
        if len(picked) >= n: break
        take(q)
    order = {id(q): i for i, q in enumerate(keyed)}
    picked.sort(key=lambda q: order.get(id(q), 0))
    out = []
    for q in picked:
        r = mulberry32(fnv('%s|opts|%s|%s' % (seed, q['l'], q['i'])))
        o = q['o'][:]
        idx = list(range(len(o)))
        for i in range(len(idx) - 1, 0, -1):
            j = int(r() * (i + 1)); idx[i], idx[j] = idx[j], idx[i]
        rec = {'q': q['q'], 'img': q['img'], 'o': [o[k] for k in idx],
               'a': idx.index(q['a']), 'x': q['x'], 'l': q['l'], 'i': q['i']}
        if q.get('au'): rec['au'] = q['au']
        out.append(rec)
    return out


def pic_guard(papers, final):
    """شرطين دائمين: سؤال بيذكر صورة لازم يكون معاه صورة، وسؤال بيذكر تسجيل لازم يكون معاه مقطع."""
    bad = []
    for k in list(papers) + ['final']:
        P = final if k == 'final' else papers[k]
        for i, q in enumerate(P, 1):
            stem = txt(q.get('q'))
            has_img = bool(q.get('img')) or '<img' in (q.get('q') or '')
            has_au = bool(q.get('au'))
            if re.search(r'الصورة|picture', stem, re.I) and not has_img:
                bad.append((k, i, 'سؤال صورة من غير صورة'))
            if re.search(r'اسمع|استمع|تسجيل|recording|listen', stem, re.I) and not has_au:
                bad.append((k, i, 'سؤال استماع من غير مقطع'))
    return bad


def selftest(papers, final):
    """لكل سؤال: النص الصح موجود، الخيارات مختلفة، والصحيح بيتحسب صح والباقي غلط."""
    rows, ok_all, bad_all = [], 0, 0
    for k in list(papers) + ['final']:
        P = final if k == 'final' else papers[k]
        ok = bad = 0
        for n, q in enumerate(P, 1):
            ts = [txt(o) for o in q['o']]
            errs = []
            if not ts[q['a']]: errs.append('نص الصح فاضي')
            if len(set(ts)) < len(ts): errs.append('خيارات مكررة')
            if not (0 <= q['a'] < len(ts)): errs.append('مفتاح برّه المدى')
            if ts[q['a']] and ts[q['a']].lower() in txt(q['q']).lower():
                errs.append('الإجابة ظاهرة في نص السؤال')
            norm = [nkey(t) for t in ts]
            if len(set(norm)) < len(norm): errs.append('خيارين بنفس النص (بعد التطبيع)')
            if any(slash_option(t) for t in ts): errs.append('خيار مشطور بـ«/»')
            stem_t = txt(q['q'])
            has_subj = bool(re.match(r"^(I|You|He|She|It|We|They|This|That|These|Those|There|[A-Z][\w'’-]+)\b", stem_t))
            if any(needs_subject(t) for t in ts) and not has_subj:
                errs.append('خيار بفعل مساعد ناقص')
            marked = [i == q['a'] for i in range(len(ts))]
            if sum(1 for m in marked if m) != 1: errs.append('أكثر من إجابة صح')
            if errs: bad += 1; rows.append((k, n, '؛ '.join(errs)))
            else: ok += 1
        ok_all += ok; bad_all += bad
        rows.append((k, '-', 'عدّى %d / فشل %d' % (ok, bad)))
    return rows, ok_all, bad_all

def main():
    L = load_all()
    data, dropped, allq = {'papers': {}}, [], []
    for lid in sorted(L):
        pool = candidates(lid, L[lid], dropped)
        allq += pool
        data['papers'][lid] = paper(pool, min(10, len(pool)), seed=int(lid.split('-')[1]) * 7919 + 13, lid=lid)
    data['final'] = final_paper(allq, 30, seed=20260808)
    payload = 'window.DK_EXAMS=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n'
    if '--no-write' in sys.argv:
        out = None
        for a in sys.argv:
            if a.startswith('--out='): out = a.split('=', 1)[1]
        if out:
            open(out, 'w', encoding='utf-8').write(payload)
    else:
        open('assets/dk-exams.js', 'w', encoding='utf-8').write(payload)
    rows, ok, bad = selftest(data['papers'], data['final'])
    gbad = pic_guard(data['papers'], data['final'])
    lines = ['سيلف-تست أوراق الامتحانات', '']
    lines += ['%-7s %-3s %s' % r for r in rows]
    from collections import Counter
    cnt = Counter(d[2] for d in dropped)
    lines += ['', 'إجمالي: عدّى %d — فشل %d' % (ok, bad), '',
              'أسئلة اتشالت أثناء البناء: %d' % len(dropped)]
    lines += ['  %-38s %d' % (k, v) for k, v in cnt.most_common()]
    lines += ['', 'تفصيل كل سؤال اتشال:']
    lines += ['  %s|%s  %s' % d for d in dropped]
    lines += ['', 'فحص الصورة والتسجيل (شرطين دائمين): %s' % ('نضيف' if not gbad else 'فيه %d مشكلة' % len(gbad))]
    lines += ['  %s|%s  %s' % g for g in gbad]
    rep = '\n'.join(lines)
    open('/downloads/exam-selftest.txt', 'w', encoding='utf-8').write(rep + '\n')
    print('papers', len(data['papers']), 'questions', sum(len(v) for v in data['papers'].values()),
          'final', len(data['final']), '| self-test ok', ok, 'bad', bad, '| dropped', len(dropped))
    if bad: print('\n'.join(l for l in lines if 'فشل' in l or '؛' in l))
    if gbad:
        print('!! فحص الصورة/التسجيل فشل في %d سؤال:' % len(gbad))
        for g in gbad[:10]: print('   %s|%s  %s' % g)

if __name__ == '__main__':
    main()
