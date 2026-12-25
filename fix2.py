# -*- coding: utf-8 -*-
import json,re,glob
ISOL='<span dir="ltr" style="unicode-bidi:isolate">'
RUN=re.compile(r"[A-Za-z][A-Za-z0-9'’\.\-]*(?:[\s,\.;:!?/]+[A-Za-z][A-Za-z0-9'’\.\-]*)*")
TEXTKEYS={'h','sub','q','hint','teaser','extra'}
LISTKEYS={'opts','ex'}
def fixstr(s):
    if not isinstance(s,str): return s
    s=s.replace('<bdi>','').replace('</bdi>','')
    out=[]
    for p in re.split(r'(<[^>]+>)',s):
        if p.startswith('<'): out.append(p); continue
        out.append(RUN.sub(lambda m:ISOL+m.group(0)+'</span>',p))
    return ''.join(out)
def strip_tags(s): return re.sub(r'<[^>]+>','',s) if isinstance(s,str) else s
def fixstep(o):
    if not isinstance(o,dict): return o
    t=o.get('t')
    out={}
    for k,v in o.items():
        if k in TEXTKEYS: out[k]=fixstr(v)
        elif k in LISTKEYS and isinstance(v,list): out[k]=[fixstr(x) for x in v]
        elif k=='a' and t=='recall': out[k]=fixstr(v)
        elif k=='a' and t=='learn': out[k]=strip_tags(v)
        else: out[k]=v
    return out
for f in sorted(glob.glob('assets/dk-lessons-u*.js')):
    s=open(f).read(); head,tail=s.split("']=",1)
    arr=json.loads(tail.strip().rstrip(';'))
    arr2=[fixstep(x) if isinstance(x,dict) else x for x in arr]
    open(f,'w').write(head+"']="+json.dumps(arr2,ensure_ascii=False)+";\n")
    bad=[x['a'] for x in arr2 if x.get('t')=='learn' and isinstance(x.get('a'),str) and x['a'] and not re.match(r'^u\d+-',x['a'])]
    badt=[x['t'] for x in arr2 if '<' in str(x.get('t',''))]
    print(f.split('/')[-1], 'learn-a-bad',len(bad),'bad-t',len(badt))
