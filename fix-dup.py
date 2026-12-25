# -*- coding: utf-8 -*-
import json,re,glob
def txt(h): return re.sub(r'<[^>]+>','',h).strip()
ISOL='<span dir="ltr" style="unicode-bidi:isolate;display:inline-block">'
n=0
for f in sorted(glob.glob('assets/dk-lessons-u*.js')):
    s=open(f).read(); head,tail=s.split("']=",1)
    arr=json.loads(tail.strip().rstrip(';'))
    for x in arr:
        if x.get('t')!='mc': continue
        q=x.get('q','')
        if 'bi-qa' not in q: continue
        qe=re.search(r'bi-qe[^>]*>(.*?)</div>',q,re.S); qa=re.search(r'bi-qa[^>]*>(.*?)</div>',q,re.S)
        if not qe or not qa: continue
        a=txt(qa.group(1)); e=txt(qe.group(1))
        if a.replace('المثال:','').strip().strip('?').strip()==e.strip().strip('?'):
            x['q']='<div class="bi-qe" dir="ltr">'+ISOL+'Example:</span> '+qe.group(1).strip()+'</div>'
            n+=1
    open(f,'w').write(head+"']="+json.dumps(arr,ensure_ascii=False)+";\n")
print('fixed',n)
