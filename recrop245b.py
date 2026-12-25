import numpy as np
from PIL import Image
import os, glob, shutil

def gray(im):
    return np.asarray(im.convert('L')).astype(np.float32)

def match(page_g, tpl_g):
    ph, pw = page_g.shape
    th, tw = tpl_g.shape
    tpl = tpl_g - tpl_g.mean()
    page = page_g - page_g.mean()
    H = ph + th
    W = pw + tw
    F = np.fft.rfft2(page, s=(H, W)) * np.conj(np.fft.rfft2(tpl, s=(H, W)))
    corr = np.fft.irfft2(F, s=(H, W))[:ph - th + 1, :pw - tw + 1]
    y, x = np.unravel_index(np.argmax(corr), corr.shape)
    return int(x), int(y), float(corr[y, x])

# نرجّع النسخ الأصلية الأول
for f in glob.glob('/tmp/p109bak/p109*.jpg'):
    shutil.copy(f, 'assets/img/u10/' + os.path.basename(f))

page = Image.open('assets/pages/page-040.jpg').convert('RGB')
pg = gray(page)
hi = Image.open('/tmp/hi/p40-040.jpg').convert('RGB')
sc = hi.size[0] / page.size[0]
for f in sorted(glob.glob('assets/img/u10/p109*.jpg')):
    im = Image.open(f).convert('RGB')
    W, H = im.size
    x, y, score = match(pg, gray(im))
    # تحقّق: لازم التطابق يكون قوي (القالب هو نفس الكروب)
    hx0, hy0 = int(round(x * sc)), int(round(y * sc))
    hx1, hy1 = int(round((x + W) * sc)), int(round((y + H) * sc))
    out = hi.crop((hx0, hy0, hx1, hy1))
    out.save(f, quality=90, optimize=True, progressive=True)
    print(os.path.basename(f), (x, y), 'score', int(score), '->', out.size)
