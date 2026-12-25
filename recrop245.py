import numpy as np
from PIL import Image
import os, glob

def gray(im):
    return np.asarray(im.convert('L')).astype(np.float32)

def match(page_g, tpl_g):
    """يرجّع (x,y) لأفضل تطابق عبر ارتباط FFT"""
    ph, pw = page_g.shape
    th, tw = tpl_g.shape
    tpl = tpl_g - tpl_g.mean()
    page = page_g - page_g.mean()
    H = ph + th
    W = pw + tw
    F = np.fft.rfft2(page, s=(H, W)) * np.conj(np.fft.rfft2(tpl, s=(H, W)))
    corr = np.fft.irfft2(F, s=(H, W))
    corr = corr[:ph - th + 1, :pw - tw + 1]
    y, x = np.unravel_index(np.argmax(corr), corr.shape)
    return int(x), int(y), float(corr[y, x])

# 1) 10.9: نلاقي مكان الكروبات في صفحة 40 ونعيد قصّها من رندر 480dpi
page = Image.open('assets/pages/page-040.jpg').convert('RGB')
pg = gray(page)
hi = Image.open('/tmp/hi/p40-040.jpg').convert('RGB')
sc = hi.size[0] / page.size[0]
print('scale', round(sc, 4), 'page', page.size, 'hi', hi.size)
for f in sorted(glob.glob('assets/img/u10/p109*.jpg')):
    im = Image.open(f).convert('RGB')
    t = gray(im)
    # نستخدم جزء من الصورة كقالب لتسريع المطابقة
    tpl = t[:min(t.shape[0], 120), :min(t.shape[1], 120)]
    x, y, score = match(pg, tpl)
    W, H = im.size
    hx0, hy0 = int(x * sc), int(y * sc)
    hx1, hy1 = int((x + W) * sc), int((y + H) * sc)
    hi.crop((hx0, hy0, hx1, hy1)).save(f, quality=90, optimize=True, progressive=True)
    print(os.path.basename(f), 'found at', (x, y), 'score', int(score), '->', (hx1 - hx0, hy1 - hy0))

# 2) 29.7 و29.8: قصّة أضيق جوه الإطار (شيل الهامش الأبيض)
for f in ['assets/img/u29/s297.jpg', 'assets/img/u29/s298.jpg']:
    im = Image.open(f).convert('RGB')
    a = np.asarray(im)
    g = np.asarray(im.convert('L'))
    ink = g < 246
    if ink.sum():
        ys, xs = np.nonzero(ink)
        e = 6
        box = (max(0, xs.min() - e), max(0, ys.min() - e), min(im.size[0], xs.max() + e), min(im.size[1], ys.max() + e))
        im.crop(box).save(f, quality=90, optimize=True, progressive=True)
        print(os.path.basename(f), im.size, '->', Image.open(f).size)
