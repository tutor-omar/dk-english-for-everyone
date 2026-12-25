# -*- coding: utf-8 -*-
import json,re,glob
ISOL='<span dir="ltr" style="unicode-bidi:isolate">'
RUN=re.compile(r"[A-Za-z][A-Za-z0-9'’\.\-]*(?:[\s,\.;:!?/]+[A-Za-z][A-Za-z0-9'’\.\-]*)*")
def fixstr(s):
    if not isinstance(s,str): return s
    s=s.replace('<bdi>','').replace('</bdi>','')
    parts=re.split(r'(<[^>]+>)',s); out=[]
    for p in parts:
        if p.startswith('<'): out.append(p); continue
        out.append(RUN.sub(lambda m:ISOL+m.group(0)+'</span>',p))
    return ''.join(out)
def walk(o):
    if isinstance(o,str): return fixstr(o)
    if isinstance(o,list): return [walk(x) for x in o]
    if isinstance(o,dict): return {k:walk(v) for k,v in o.items()}
    return o
tot=0
for f in sorted(glob.glob('assets/dk-lessons-u*.js')):
    s=open(f).read(); head,tail=s.split("']=",1)
    arr=json.loads(tail.strip().rstrip(';'))
    n=sum(1 for _ in re.finditer(ISOL,s))
    arr2=walk(arr)
    open(f,'w').write(head+"']="+json.dumps(arr2,ensure_ascii=False)+";\n")
    tot+=n
    print(f.split('/')[-1],'bdi',n)
print('total bdi replaced',tot)
