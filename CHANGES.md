# DK — تغييرات جاهزة للرفع

**الأساس:** `5197e7f` (build 259)

**مستثنى صريحًا:** `assets/dk-theme.css` — مرفوع زي ما هو. وكيل الموبايل هو اللي هيغيّره.

| الملف | md5 قبل (259) | md5 بعد | التغيير |
|---|---|---|---|
| `assets/player.js` | 871b6a5771eb | f0b3d2b52735 | __exPick (تغذية راجعة صح)، __dkExMark (عدّاد صح)، تشغيل قائمة مقاطع، رابط exam.html?u= |
| `assets/dk-qfix.js` | 9236b0543f5f | bb7ba4680213 | pass 3 (تكميل الخيارات لأربعة) اتشال |
| `assets/dk-exams.js` | a3d52872673f | 770a4a3f2f10 | مُعاد التوليد: شيل gloss العربي من الاختيارات + ٥ مفاتيح صوت dk-11 |
| `assets/lessonexam.json` | — | f8e250d776cc | جديد — ٣١ مفتاح dk-01..dk-31 |
| `lesson.html` | e4d3e980acb6 | adbac6221bff | لودر الوحدة: ملف الدرس وملف الشرح بتوع الوحدة المفتوحة بس |
| `build-exams.py` | 735f6358810e | 3c778d924d13 | strip_oa + AU_MAP dk-11 + --no-write |
| `assets/dk-lessons-u1.js` | 9ffbfdc05716 | c87888bf6774 | مقاطع ١.٥ و١.٩: قائمة تشغيل (٦ و٩ مقاطع) |
| `assets/dk-lessons-u22.js` | f8acc36256b3 | 5b9b93c5a72c | كارت نهاية الدرس |
| `assets/dk-lessons-u23.js` | 96e7508364a4 | 01c2e5b64a26 | كارت نهاية الدرس |
| `assets/dk-lessons-u24.js` | 5a58e5a37462 | ff84c7a3173e | كارت نهاية الدرس |
| `assets/dk-lessons-u25.js` | 5f29dd71860e | faf143999e33 | كارت نهاية الدرس |
| `assets/dk-lessons-u26.js` | 53ab663eb619 | b353338cff0a | كارت نهاية الدرس |
| `assets/dk-lessons-u27.js` | 74b1ac0f7214 | 35e5a8304c78 | كارت نهاية الدرس |
| `assets/dk-lessons-u28.js` | 52b2f83b189b | d8caa304a686 | كارت نهاية الدرس |
| `assets/dk-lessons-u29.js` | 5d895fb6dff6 | 143631868750 | كارت نهاية الدرس |
| `assets/dk-lessons-u30.js` | 829b9772371c | 9c988365050e | كارت نهاية الدرس |
| `assets/dk-lessons-u31.js` | 676c12f81a88 | df059cc7301a | كارت نهاية الدرس |
| `assets/dk-explain-u1.js` | — | d3b1aa6a3367 | جديد — شرح الوحدة لوحدها |
| `assets/dk-explain-u2.js` | — | 05ed59094fb9 | جديد — شرح الوحدة لوحدها |
| `assets/dk-explain-u3.js` | — | 157bfbdf313f | جديد — شرح الوحدة لوحدها |
| `assets/dk-explain-u4.js` | — | fb6dd63fb3ac | جديد — شرح الوحدة لوحدها |
| `assets/dk-explain-u5.js` | — | c0d8c591b956 | جديد — شرح الوحدة لوحدها |
| `assets/dk-explain-u6.js` | — | ff83912b6080 | جديد — شرح الوحدة لوحدها |
| `assets/dk-explain-u7.js` | — | 7ad7a7b7612c | جديد — شرح الوحدة لوحدها |
| `assets/dk-explain-u8.js` | — | 37592105aed6 | جديد — شرح الوحدة لوحدها |
| `assets/dk-explain-u9.js` | — | 353a8c5f240b | جديد — شرح الوحدة لوحدها |
| `assets/dk-explain-u10.js` | — | beb8bc234793 | جديد — شرح الوحدة لوحدها |
| `assets/dk-explain-u11.js` | — | 73cd0f27b085 | جديد — شرح الوحدة لوحدها |
| `assets/dk-explain-u12.js` | — | 3093d431bc08 | جديد — شرح الوحدة لوحدها |
| `assets/dk-explain-u13.js` | — | a3fe6a7fe988 | جديد — شرح الوحدة لوحدها |
| `assets/dk-explain-u14.js` | — | 48a93d8a7b43 | جديد — شرح الوحدة لوحدها |
| `assets/dk-explain-u15.js` | — | 25789ca72753 | جديد — شرح الوحدة لوحدها |
| `assets/dk-explain-u16.js` | — | 332703f1144d | جديد — شرح الوحدة لوحدها |
| `assets/dk-explain-u17.js` | — | 96142906b1ba | جديد — شرح الوحدة لوحدها |
| `assets/dk-explain-u18.js` | — | 16e7e8fe4d75 | جديد — شرح الوحدة لوحدها |
| `assets/dk-explain-u19.js` | — | 632a16c872eb | جديد — شرح الوحدة لوحدها |
| `assets/dk-explain-u20.js` | — | 947d69c5a8c9 | جديد — شرح الوحدة لوحدها |
| `assets/dk-explain-u21.js` | — | 61c01133f6fb | جديد — شرح الوحدة لوحدها |
| `assets/dk-explain-u22.js` | — | 72228f3960c6 | جديد — شرح الوحدة لوحدها |
| `assets/dk-explain-u23.js` | — | b2b6028daff7 | جديد — شرح الوحدة لوحدها |
| `assets/dk-explain-u24.js` | — | 2f2c9a773989 | جديد — شرح الوحدة لوحدها |
| `assets/dk-explain-u25.js` | — | 29048e5128e9 | جديد — شرح الوحدة لوحدها |
| `assets/dk-explain-u26.js` | — | c41064a9e24f | جديد — شرح الوحدة لوحدها |
| `assets/dk-explain-u27.js` | — | 8060e6198fd9 | جديد — شرح الوحدة لوحدها |
| `assets/dk-explain-u28.js` | — | aa39924a343f | جديد — شرح الوحدة لوحدها |
| `assets/dk-explain-u29.js` | — | 358dff7332ad | جديد — شرح الوحدة لوحدها |
| `assets/dk-explain-u30.js` | — | 1f72927eeb09 | جديد — شرح الوحدة لوحدها |
| `assets/dk-explain-u31.js` | — | 2d6dab74372a | جديد — شرح الوحدة لوحدها |
| `.build-version` | 260 | 261 |  |

**عدد الملفات:** 49
**`.build-version`:** 260 → 261 (تجديد كاش الـservice worker)
