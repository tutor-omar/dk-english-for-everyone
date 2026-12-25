from PIL import Image
import numpy as np
from scipy import ndimage
import os
S=2012/981.0
def bluemask(arr):
    r,g,bl=arr[:,:,0],arr[:,:,1],arr[:,:,2]
    m=(abs(r-235)<9)&(abs(g-240)<9)&(abs(bl-244)<9)
    return ndimage.binary_opening(m,np.ones((5,5)))
def whiteish(arr):
    return arr.min(2)>=248
def expand(a,x1,x2,y1,y2,maxpad=60,frac=0.8):
    W=a.shape[1]; H=a.shape[0]
    w=whiteish(a)
    def ok_col(x): 
        seg=w[max(0,y1):min(H,y2),x]
        return seg.mean()>=frac if len(seg) else False
    def ok_row(y):
        seg=w[y,max(0,x1):min(W,x2)]
        return seg.mean()>=frac if len(seg) else False
    n=0
    while x1>0 and n<maxpad and ok_col(x1-1): x1-=1; n+=1
    n=0
    while x2<W and n<maxpad and ok_col(x2): x2+=1; n+=1
    n=0
    while y1>0 and n<maxpad and ok_row(y1-1): y1-=1; n+=1
    n=0
    while y2<H and n<maxpad and ok_row(y2): y2+=1; n+=1
    return x1,x2,y1,y2
def crop(page,box,out,pad=0,maxq=86):
    im=Image.open('/tmp/u23-%s.jpg'%page).convert('RGB')
    b=tuple(int(v*S) for v in box)
    sub=im.crop(b); a=np.asarray(sub).astype(int)
    m=bluemask(a)
    lab,n=ndimage.label(m); sizes=ndimage.sum(m,lab,range(1,n+1))
    if n==0: print('NO BLUE',out); return
    keep=np.isin(lab,[i+1 for i,sz in enumerate(sizes) if sz>max(300,sizes.max()*0.25)])
    ys,xs=np.nonzero(keep)
    pts=np.stack([xs,ys],1).astype(float)
    best=None
    for ang in np.arange(-8,8.001,0.1):
        t=np.radians(ang); R=np.array([[np.cos(t),np.sin(t)],[-np.sin(t),np.cos(t)]])
        p=pts@R.T; w=p[:,0].max()-p[:,0].min(); h=p[:,1].max()-p[:,1].min()
        if best is None or w*h<best[0]: best=(w*h,ang)
    ang=best[1]
    rot=sub.rotate(ang,resample=Image.BICUBIC,expand=True,fillcolor=(255,255,255))
    a2=np.asarray(rot).astype(int); m2=bluemask(a2)
    lab2,n2=ndimage.label(m2); sz2=ndimage.sum(m2,lab2,range(1,n2+1))
    keep2=np.isin(lab2,[i+1 for i,sz in enumerate(sz2) if sz>max(300,sz2.max()*0.25)])
    ys,xs=np.nonzero(keep2)
    x1,x2,y1,y2=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    x1,x2,y1,y2=expand(a2,x1,x2,y1,y2)
    cr=rot.crop((max(0,x1-pad),max(0,y1-pad),min(rot.size[0],x2+pad),min(rot.size[1],y2+pad)))
    q=maxq
    cr.save(out,quality=q)
    while os.path.getsize(out)>80000 and q>60:
        q-=6; cr.save(out,quality=q)
    print(out,cr.size,'ang',round(ang,2),os.path.getsize(out)//1024,'KB q',q)
if __name__=='__main__':
    jobs=[
     ('085',(340,105,910,510),'assets/img/u23-5-map.jpg'),
     ('086',(70,565,345,790),'assets/img/u23-7-eg.jpg'),
     ('086',(385,565,620,720),'assets/img/u23-7-1.jpg'),
     ('086',(680,565,950,720),'assets/img/u23-7-2.jpg'),
     ('086',(105,845,350,975),'assets/img/u23-7-3.jpg'),
     ('086',(388,845,625,1000),'assets/img/u23-7-4.jpg'),
     ('086',(660,845,955,1000),'assets/img/u23-7-5.jpg'),
     ('087',(525,495,692,572),'assets/img/u23-11-eg.jpg'),
     ('087',(525,600,692,677),'assets/img/u23-11-1.jpg'),
     ('087',(525,705,692,782),'assets/img/u23-11-2.jpg'),
     ('087',(525,805,692,882),'assets/img/u23-11-3.jpg'),
     ('087',(525,905,692,982),'assets/img/u23-11-4.jpg'),
    ]
    for pg,box,out in jobs: crop(pg,box,out)
