from PIL import Image
import numpy as np, os
def deskew(im):
    best=None
    for ang in np.arange(-3,3.01,0.25):
        r=im.rotate(float(ang),resample=Image.BICUBIC,expand=False,fillcolor=(255,255,255))
        a=np.asarray(r.convert('L')).astype(float)
        sc=np.abs(np.diff(a,axis=0)).mean()
        if best is None or sc>best[0]: best=(sc,ang)
    return best[1]
def trim(im,thr=0.02):
    a=np.asarray(im.convert('L')).astype(int)
    mask=a<245
    rows=mask.mean(axis=1); cols=mask.mean(axis=0)
    ys=np.nonzero(rows>=thr)[0]; xs=np.nonzero(cols>=thr)[0]
    return im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
jobs=[('/tmp/u24-089.jpg',(70,105,930,480),'assets/img/u24-4-pics.jpg',900),
      ('/tmp/u24-091.jpg',(70,350,470,945),'assets/img/u24-11-table.jpg',520)]
for src,box,out,w in jobs:
    im=Image.open(src).convert('RGB')
    c=im.crop(box)
    ang=deskew(c); c=c.rotate(ang,resample=Image.BICUBIC,expand=False,fillcolor=(255,255,255))
    c=trim(c)
    if c.width>w: c=c.resize((w,int(c.height*w/c.width)),Image.LANCZOS)
    c.save(out,quality=86)
    print(out,c.size,os.path.getsize(out)//1024,'KB','angle',round(ang,2))
