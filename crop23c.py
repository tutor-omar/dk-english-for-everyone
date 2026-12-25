from PIL import Image
import numpy as np
from scipy import ndimage
import os
S=2012/981.0
def whitemask(a,t=250):
    return a.min(2)>=t
def crop(page,box,out,pad=0,maxq=86,verbose=True):
    im=Image.open('/tmp/u23-%s.jpg'%page).convert('RGB')
    b=tuple(int(v*S) for v in box)
    sub=im.crop(b); a=np.asarray(sub).astype(int)
    m=ndimage.binary_closing(whitemask(a),np.ones((9,9)))
    m=ndimage.binary_fill_holes(m)
    lab,n=ndimage.label(m); sizes=ndimage.sum(m,lab,range(1,n+1))
    if n==0: print('NONE',out); return
    big=int(np.argmax(sizes))+1
    keep=lab==big
    ys,xs=np.nonzero(keep); pts=np.stack([xs,ys],1).astype(float)
    best=None
    for ang in np.arange(-8,8.001,0.1):
        t=np.radians(ang); R=np.array([[np.cos(t),np.sin(t)],[-np.sin(t),np.cos(t)]])
        p=pts@R.T; w=p[:,0].max()-p[:,0].min(); h=p[:,1].max()-p[:,1].min()
        if best is None or w*h<best[0]: best=(w*h,ang)
    ang=best[1]
    rot=sub.rotate(ang,resample=Image.BICUBIC,expand=True,fillcolor=(243,243,245))
    a2=np.asarray(rot).astype(int)
    m2=ndimage.binary_fill_holes(ndimage.binary_closing(whitemask(a2),np.ones((9,9))))
    lab2,n2=ndimage.label(m2); sz2=ndimage.sum(m2,lab2,range(1,n2+1))
    h2,w2=m2.shape; cy,cx=h2/2,w2/2
    cents=ndimage.center_of_mass(m2,lab2,range(1,n2+1))
    bid=min(range(n2),key=lambda i:(cents[i][0]-cy)**2+(cents[i][1]-cx)**2)
    ys,xs=np.nonzero(lab2==bid+1)
    x1,x2,y1,y2=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    cr=rot.crop((max(0,x1-pad),max(0,y1-pad),min(rot.size[0],x2+pad),min(rot.size[1],y2+pad)))
    q=maxq; cr.save(out,quality=q)
    while os.path.getsize(out)>80000 and q>55:
        q-=6; cr.save(out,quality=q)
    print('%-34s %s ang %5.1f  %3d KB q%d'%(out,cr.size,ang,os.path.getsize(out)//1024,q))
    return (x1,y1,x2,y2)
if __name__=='__main__':
    jobs=[
     ('085',(340,105,910,510),'assets/img/u23-5-map.jpg'),
     ('086',(70,560,350,745),'assets/img/u23-7-eg.jpg'),
     ('086',(385,565,625,700),'assets/img/u23-7-1.jpg'),
     ('086',(680,565,950,700),'assets/img/u23-7-2.jpg'),
     ('086',(105,845,350,970),'assets/img/u23-7-3.jpg'),
     ('086',(388,845,628,1000),'assets/img/u23-7-4.jpg'),
     ('086',(660,845,955,1000),'assets/img/u23-7-5.jpg'),
     ('087',(525,495,695,575),'assets/img/u23-11-eg.jpg'),
     ('087',(525,600,695,680),'assets/img/u23-11-1.jpg'),
     ('087',(525,700,695,785),'assets/img/u23-11-2.jpg'),
     ('087',(525,800,695,885),'assets/img/u23-11-3.jpg'),
     ('087',(525,900,695,985),'assets/img/u23-11-4.jpg'),
    ]
    for pg,box,out in jobs: crop(pg,box,out)
