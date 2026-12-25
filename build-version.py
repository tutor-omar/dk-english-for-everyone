#!/usr/bin/env python3
"""Stamps every local JS/CSS reference in every page with ?v=<build number>.
Run once per build:  python3 build-version.py
The counter lives in .build-version and goes up by one each run, so a browser
never keeps an old copy of dk-data.js / dk-audio.js / dk-ui.js after a deploy."""
import re, glob, os, sys
P = '.build-version'
n = int(open(P).read().strip() or 1) if os.path.exists(P) else 1
if len(sys.argv) > 1 and sys.argv[1].isdigit():
    n = int(sys.argv[1])
pat = re.compile(r'(assets/[A-Za-z0-9._\-]+\.(?:js|css))(?:\?v=\d+)?')
pat_img = re.compile(r'(assets/(?:img|pages)/[A-Za-z0-9._\-/]+\.(?:jpg|jpeg|png|webp|svg))(?:\?v=\d+)?')
pages = sorted(glob.glob('*.html'))
total = 0
for f in pages:
    s = open(f, encoding='utf-8').read()
    s2, k = pat.subn(lambda m: '%s?v=%d' % (m.group(1), n), s)
    s2, k2 = pat_img.subn(lambda m: '%s?v=%d' % (m.group(1), n), s2)
    k += k2
    if k:
        open(f, 'w', encoding='utf-8').write(s2)
    total += k
    print('%-14s %d refs' % (f, k))
# stamp image paths inside JS files too, and the dynamic book-page URL
js_total = 0
for f in sorted(glob.glob('assets/*.js')):
    s = open(f, encoding='utf-8').read()
    s2, k = pat_img.subn(lambda m: '%s?v=%d' % (m.group(1), n), s)
    s2 = s2.replace("page-'+pad(n)+'.jpg'", "page-'+pad(n)+'.jpg?v=%d'" % n)
    if s2 != s:
        open(f, 'w', encoding='utf-8').write(s2)
        js_total += k
        print('%-24s %d img refs' % (f, k))
print('images stamped: %d js refs + html' % js_total)
open(P, 'w').write(str(n + 1))
print('build %d applied to %d references across %d pages' % (n, total, len(pages)))
