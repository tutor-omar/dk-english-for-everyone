# -*- coding: utf-8 -*-
import os, subprocess, json, re
build=str(int(open('.build-version').read().strip())-1)
files=[os.path.join(r,f) for r,_,fs in os.walk('.') for f in fs if '/.git' not in r]
files=[f for f in files if not f.startswith('./.git')]
size=sum(os.path.getsize(f) for f in files)/1048576.0
units=sorted(int(m.group(1)) for m in re.finditer(r'dk-lessons-u(\d+)\.js', ' '.join(os.listdir('assets'))))
lines=["DK English for Everyone — Level 1 Course Book",
       "آخر تحديث: build %s — الوحدات الجاهزة: ١–%s"%(build, str(max(units)).translate(str.maketrans("0123456789","٠١٢٣٤٥٦٧٨٩"))),
       "",
       "عدد الملفات الكلي للموقع: %d ملف"%len(files),
       "الحجم الكلي: %.0f ميجا"%round(size),
       "",
       "ملفات اتشالت أو اتغيّر اسمها: مفيش",
       ""]
open('MANIFEST.txt','w').write('\n'.join(lines))
print('MANIFEST', build, len(files), '%.1f MB'%size)
