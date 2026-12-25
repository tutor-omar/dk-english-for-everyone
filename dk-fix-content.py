#!/usr/bin/env python3
"""
DK English for Everyone — content typography fix.

Works on the decoded JSON, so it is immune to the file's quote-escaping.
Run it from the repo root; it reads assets/dk-lessons-u*.js and writes
patched copies.

R1  ( <span dir="ltr">X</span> )   ->  <span dir="ltr">(X)</span>
R2  « <span dir="ltr">X</span> »   ->  <span dir="ltr">«X»</span>
R3  span text > 6 words, or the span sits in an all-English block
        -> drop display:inline-block   (long English must be able to break)
    otherwise (<= 6 words inside Arabic)
        -> keep inline-block           (a short phrase stays one unit)
R4  strip font-size from inline <span style> only.
    <div> sizes are deliberately left alone: they are the word-card type scale.
R5  Arabic waw glued to a Latin word:  وblock  ->  و block

Usage: python3 fix-content.py <src_dir> <out_dir> [--dry]
"""
import re, sys, os, glob, json, collections

AR = re.compile(r'[\u0600-\u06FF]')
TAG = re.compile(r'<[^>]+>')
SPAN_RE = re.compile(r'<span dir="ltr"(?P<style>[^>]*)>(?P<inner>.*?)</span>', re.S)

stats = collections.Counter()


def plain(s):
    return TAG.sub(' ', s)


def r1_r2(h):
    def f1(m):
        stats['R1_parens'] += 1
        return '<span dir="ltr"%s>(%s)</span>' % (m.group(1), m.group(2))
    h = re.sub(r'\(<span dir="ltr"([^>]*)>(.*?)</span>\)', f1, h, flags=re.S)

    def f2(m):
        stats['R2_guillemets'] += 1
        return '<span dir="ltr"%s>\u00ab%s\u00bb</span>' % (m.group(1), m.group(2))
    h = re.sub(r'\u00ab<span dir="ltr"([^>]*)>(.*?)</span>\u00bb', f2, h, flags=re.S)
    return h


def r3(h):
    def f(m):
        style, inner = m.group('style'), m.group('inner')
        n = len(plain(inner).split())
        ctx = plain(h[max(0, m.start() - 300):m.start()] + h[m.end():m.end() + 300])
        block_english = not AR.search(ctx)
        if n > 6 or block_english:
            stats['R3_break'] += 1
            style = re.sub(r'display\s*:\s*inline-block\s*;?', '', style)
            style = re.sub(r';\s*"', '"', style)
            return '<span dir="ltr"%s>%s</span>' % (style, inner)
        stats['R3_keep'] += 1
        return m.group(0)
    return SPAN_RE.sub(f, h)


def r4(h):
    def f(m):
        st = m.group(1)
        if 'font-size' not in st:
            return m.group(0)
        stats['R4_fontsize'] += 1
        st2 = re.sub(r'font-size\s*:\s*[^;"]+;?', '', st)
        return '<span style="%s">' % st2
    return re.sub(r'<span style="([^"]*)"', f, h)


def r5(h):
    def f(m):
        stats['R5_waw'] += 1
        return 'و '
    return re.sub(r'و(?=[A-Za-z])', f, h)


def walk(o):
    if isinstance(o, str):
        return r5(r4(r3(r1_r2(o))))
    if isinstance(o, list):
        return [walk(x) for x in o]
    if isinstance(o, dict):
        return {k: walk(v) for k, v in o.items()}
    return o


def main():
    src, out = sys.argv[1], sys.argv[2]
    dry = '--dry' in sys.argv
    os.makedirs(out, exist_ok=True)
    for f in sorted(glob.glob(os.path.join(src, 'dk-lessons-u*.js'))):
        raw = open(f, encoding='utf-8').read()
        m = re.search(r"window\.DK_LESSONS\['([^']+)'\]\s*=\s*(\[.*?\]);", raw, re.S)
        if not m:
            print('!! no lesson array in', f)
            continue
        lid, arr = m.group(1), json.loads(m.group(2))
        patched = walk(arr)
        stats['lessons'] += 1
        if not dry:
            body = json.dumps(patched, ensure_ascii=False)
            open(os.path.join(out, os.path.basename(f)), 'w', encoding='utf-8').write(
                "window.DK_LESSONS=window.DK_LESSONS||{};\nwindow.DK_LESSONS['%s']=%s;\n" % (lid, body))
    print('changes:', dict(stats))
    print('dry run - nothing written' if dry else 'written to %s/' % out)


if __name__ == '__main__':
    main()
