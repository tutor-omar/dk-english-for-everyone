# -*- coding: utf-8 -*-
import json, os, re, sys
from collections import deque
from PIL import Image
import numpy as np
FILL=np.array([240,247,253]); TOL=10
def components(path, minarea=0.02):
    im=Image.open(path).convert('RGB'); W,H=im.size
    a=np.asarray(im).astype(np.int16)
    m=(np.abs(a-FILL).sum(axis=2)<=TOL*3)
    lab=np.zeros(m.shape,dtype=np.int32); cur=0; out=[]
    ys,xs=np.nonzero(m)
    for y0,x0 in zip(ys,xs):
        if lab[y0,x0]: continue
        cur+=1; dq=deque([(y0,x0)]); lab[y0,x0]=cur
        miny=maxy=y0; minx=maxx=x0; n=0
        while dq:
            y,x=dq.popleft(); n+=1
            if y<miny:miny=y
            if y>maxy:maxy=y
            if x<minx:minx=x
            if x>maxx:maxx=x
            for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
                ny,nx=y+dy,x+dx
                if 0<=ny<H and 0<=nx<W and m[ny,nx] and not lab[ny,nx]:
                    lab[ny,nx]=cur; dq.append((ny,nx))
        if n>W*H*minarea and (maxx-minx)>W*0.2 and (maxy-miny)>H*0.05:
            out.append((miny,minx,maxy,maxx))
    out=[b for b in out if not (b[2]-b[0]>H*0.85 and b[3]-b[1]>W*0.85)]
    out.sort(key=lambda b:(round(b[0]/110), b[1]))
    return W,H,out
def sections(js):
    txt=open(js,encoding='utf-8').read()
    nums=re.findall(r'"(\d+\.\d+)\s*[—\u2014]',txt)
    seen=[]
    for x in nums:
        if x not in seen: seen.append(x)
    return seen
def main(unit):
    data=open('assets/dk-data.js',encoding='utf-8').read()
    lid='dk-%02d'%unit
    m=re.search(re.escape(lid)+r'"[^}]*?pages:\s*\[([0-9,\s]+)\]',data)
    pages=[int(x) for x in m.group(1).split(',')]
    secs=sections('assets/dk-lessons-u%d.js'%unit)
    outdir='assets/img/u%d'%unit; os.makedirs(outdir,exist_ok=True)
    boxes=[]
    for p in pages:
        W,H,bs=components('assets/pages/page-%03d.jpg'%p)
        for b in bs: boxes.append((p,b,W,H))
    print('unit',unit,'pages',pages,'sections',secs,'boxes',len(boxes))
    mp=[]
    for i,(p,b,W,H) in enumerate(boxes):
        y0,x0,y1,x1=b; e=7
        y0=max(0,y0-e); x0=max(0,x0-e); y1=min(H,y1+e); x1=min(W,x1+e)
        im=Image.open('assets/pages/page-%03d.jpg'%p).convert('RGB').crop((x0,y0,x1,y1))
        name='s%s'%secs[i].replace('.','') if i<len(secs) else 'x%d'%i
        sec=secs[i] if i<len(secs) else '?'
        W2,H2=im.size
        if W2>900:   # عريضة: نقسمها نصين فوق بعض عند أهدأ عمود (أقل حبر) في النص
            import numpy as np
            g=np.asarray(im.convert('L')).astype(np.int16)
            ink=(g<200).sum(axis=0)
            lo,hi=int(W2*0.40),int(W2*0.60)
            cut=min(range(lo,hi), key=lambda c: ink[max(0,c-6):c+6].sum()*1.0 + abs(c-W2/2)*0.6)
            parts=[im.crop((0,0,cut,H2)), im.crop((cut,0,W2,H2))]
            rels=[]
            for k,half in enumerate(parts):
                rel='assets/img/u%d/%s%s.jpg'%(unit,name,chr(97+k))
                half.save(rel,quality=88,optimize=True,progressive=True); rels.append(rel)
            mp.append({'sec':sec,'imgs':rels,'w':[parts[0].size[0],parts[1].size[0]],'h':H2,'page':p})
            print('  ',sec,'split at',cut,[r.split("/")[-1] for r in rels],H2)
        else:
            rel='assets/img/u%d/%s.jpg'%(unit,name)
            im.save(rel,quality=88,optimize=True,progressive=True)
            mp.append({'sec':sec,'imgs':[rel],'w':[W2],'h':H2,'page':p})
            print('  ',sec,rel,im.size,os.path.getsize(rel)//1024,'KB')
    return lid,mp
if __name__=='__main__':
    unit=int(sys.argv[1]); lid,mp=main(unit)
    f='assets/dk-crops.js'; cur={}
    if os.path.exists(f):
        s=open(f,encoding='utf-8').read()
        mm=re.search(r'window\.DK_CROPS\s*=\s*(\{.*\});?\s*$',s,re.S)
        if mm:
            try: cur=json.loads(mm.group(1))
            except Exception: cur={}
    cur[lid]=mp
    open(f,'w',encoding='utf-8').write('window.DK_CROPS='+json.dumps(cur,ensure_ascii=False)+';\n')
    print('wrote',f)
