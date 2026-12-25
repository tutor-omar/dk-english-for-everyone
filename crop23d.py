from PIL import Image
import numpy as np
from scipy import ndimage
import os
S=2012/981.0
CONT=np.array([243,243,245])
def bluemask(a):
    r,g,bl=a[:,:,0],a[:,:,1],a[:,:,2]
    m=(abs(r-236)<7)&(abs(g-240)<7)&(abs(bl-243)<7)
    return ndimage.binary_opening(m,np.ones((5,5)))
def isgrey(px,tol=4): return np.abs(px-CONT).max()<=tol
def expand_grey(a,x1,x2,y1,y2,maxpad=45,frac=0.75):
    H,W=a.shape[:2]
    def col_grey(x): return np.mean([isgrey(p) for p in a[max(0,y1):min(H,y2):4,x]])>=frac
    def row_grey(y): return np.mean([isgrey(p) for p in a[y,max(0,x1):min(W,x2):4]])>=frac
    n=0
    while x1>0 and n<maxpad and not col_grey(x1-1): x1-=1; n+=1
    n=0
    while x2<W-1 and n<maxpad and not col_grey(x2): x2+=1; n+=1
    n=0
    while y1>0 and n<maxpad and not row_grey(y1-1): y1-=1; n+=1
    n=0
    while y2<H-1 and n<maxpad and not row_grey(y2): y2+=1; n+=1
    return x1,x2,y1,y2
def crop(page,box,out,maxq=86,grey=True):
    im=Image.open('/tmp/u23-%s.jpg'%page).convert('RGB')
    b=tuple(int(v*S) for v in box)
    sub=im.crop(b); a=np.asarray(sub).astype(int)
    m=bluemask(a)
    lab,n=ndimage.label(m); sz=ndimage.sum(m,lab,range(1,n+1))
    if n==0: print('NOBLUE',out); return
    keep=np.isin(lab,[i+1 for i,s in enumerate(sz) if s>max(300,sz.max()*0.3)])
    ys,xs=np.nonzero(keep)
    x1,x2,y1,y2=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    if grey:
        x1,x2,y1,y2=expand_grey(a,x1,x2,y1,y2)
    cr=sub.crop((x1,y1,x2,y2))
    q=maxq; cr.save(out,quality=q)
    while os.path.getsize(out)>80000 and q>55:
        q-=6; cr.save(out,quality=q)
    print('%-34s %s  %3d KB q%d'%(out,cr.size,os.path.getsize(out)//1024,q))
if __name__=='__main__':
    jobs=[
     ('085',(340,105,910,510),'assets/img/u23-5-map.jpg',False),
     ('086',(70,560,350,745),'assets/img/u23-7-eg.jpg',True),
     ('086',(385,565,625,700),'assets/img/u23-7-1.jpg',True),
     ('086',(680,565,950,700),'assets/img/u23-7-2.jpg',True),
     ('086',(105,845,350,970),'assets/img/u23-7-3.jpg',True),
     ('086',(388,845,628,1000),'assets/img/u23-7-4.jpg',True),
     ('086',(660,845,955,1000),'assets/img/u23-7-5.jpg',True),
     ('087',(525,495,695,575),'assets/img/u23-11-eg.jpg',True),
     ('087',(525,600,695,680),'assets/img/u23-11-1.jpg',True),
     ('087',(525,700,695,785),'assets/img/u23-11-2.jpg',True),
     ('087',(525,800,695,885),'assets/img/u23-11-3.jpg',True),
     ('087',(525,900,695,985),'assets/img/u23-11-4.jpg',True),
    ]
    for pg,box,out,g in jobs: crop(pg,box,out,grey=g)
