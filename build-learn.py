import json,re,glob,os,html
out={}
for f in sorted(glob.glob('assets/dk-lessons-u*.js')):
    src=open(f,encoding='utf-8').read()
    for m in re.finditer(r"window\.DK_LESSONS\['(dk-\d+)'\]\s*=\s*",src):
        lid=m.group(1); i=m.end()
        dec=json.JSONDecoder()
        try: arr,_=dec.raw_decode(src[i:])
        except Exception: continue
        if not arr: continue
        c0=arr[0]
        if c0.get('t')!='section': continue
        sub=c0.get('sub') or ''
        sub=re.sub(r'<[^>]+>',' ',sub); sub=html.unescape(re.sub(r'\s+',' ',sub)).strip()
        n=int(lid.split('-')[1])
        if sub and n not in out: out[n]=sub
js='window.DK_UNIT_LEARN='+json.dumps(out,ensure_ascii=False)+';\n'
open('assets/dk-unit-learn.js','w',encoding='utf-8').write(js)
print('units with learn text:',len(out))
