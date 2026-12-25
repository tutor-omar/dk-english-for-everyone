from PIL import Image
import numpy as np
from scipy import ndimage
import os
S=2012/981.0
def bm(a):
    r,g,b=a[:,:,0],a[:,:,1],a[:,:,2]
    return ndimage.binary_opening((abs(r-236)<7)&(abs(g-240)<7)&(abs(b-243)<7),np.ones((5,5)))
def pick(m):
    lab,n=ndimage.label(m)
    if n==0: return None
    sz=ndimage.sum(m,lab,range(1,n+1))
    big=int(np.argmax(sz))+1
    sl=ndimage.find_objects(lab==big)[0]
    y0,y1,x0,x1=sl[0].start,sl[0].stop,sl[1].start,sl[1].stop
    cents=ndimage.center_of_mass(m,lab,range(1,n+1))
    keepids=[i+1 for i,(cy,cx) in enumerate(cents) if y0-4<=cy<y1+4 and x0-4<=cx<x1+4 and sz[i]>200]
    return np.isin(lab,keepids)
def crop(page,box,out,maxq=88):
    im=Image.open('/tmp/u23-%s.jpg'%page).convert('RGB')
    b=tuple(int(v*S) for v in box)
    sub=im.crop(b); a=np.asarray(sub).astype(int)
    k=pick(bm(a))
    if k is None: print('NOBLUE',out); return
    ys,xs=np.nonzero(k); pts=np.stack([xs,ys],1).astype(float)
    best=None
    for ang in np.arange(-8,8.001,0.05):
        t=np.radians(ang); R=np.array([[np.cos(t),np.sin(t)],[-np.sin(t),np.cos(t)]])
        p=pts@R.T; w=p[:,0].max()-p[:,0].min(); h=p[:,1].max()-p[:,1].min()
        if best is None or w*h<best[0]: best=(w*h,ang)
    ang=best[1]
    rot=sub.rotate(ang,resample=Image.BICUBIC,expand=True,fillcolor=(255,255,255)) if abs(ang)>0.4 else sub
    k2=pick(bm(np.asarray(rot).astype(int)))
    ys,xs=np.nonzero(k2)
    cr=rot.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
    q=maxq; cr.save(out,quality=q)
    while os.path.getsize(out)>80000 and q>55:
        q-=6; cr.save(out,quality=q)
    print('%-32s %-12s ang %5.2f  %3d KB q%d'%(out,str(cr.size),ang,os.path.getsize(out)//1024,q))
if __name__=='__main__':
    jobs=[
     ('085',(355,108,930,512),'assets/img/u23-5-map.jpg'),
     ('086',(80,565,340,720),'assets/img/u23-7-eg.jpg'),
     ('086',(380,565,610,710),'assets/img/u23-7-1.jpg'),
     ('086',(660,565,895,710),'assets/img/u23-7-2.jpg'),
     ('086',(100,845,335,980),'assets/img/u23-7-3.jpg'),
     ('086',(385,840,615,985),'assets/img/u23-7-4.jpg'),
     ('086',(655,835,895,985),'assets/img/u23-7-5.jpg'),
     ('087',(525,495,700,580),'assets/img/u23-11-eg.jpg'),
     ('087',(525,595,700,685),'assets/img/u23-11-1.jpg'),
     ('087',(525,695,700,790),'assets/img/u23-11-2.jpg'),
     ('087',(525,795,700,890),'assets/img/u23-11-3.jpg'),
     ('087',(525,895,700,990),'assets/img/u23-11-4.jpg'),
    ]
    for pg,box,out in jobs: crop(pg,box,out)
