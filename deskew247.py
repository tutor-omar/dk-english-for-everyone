import numpy as np
from PIL import Image
import os, glob, shutil

SRC = '/tmp/hi/p40-040.jpg'
BAK = '/tmp/p109bak'

def gray(im):
    return np.asarray(im.convert('L')).astype(np.float32)

# 1) تقدير ميل الصفحة
page = Image.open(SRC).convert('RGB')
small = page.resize((page.size[0] // 4, page.size[1] // 4))
gs = gray(small)
best = (0, -1)
for ang in np.arange(-6, 6.01, 0.25):
    r = small.rotate(float(ang), resample=Image.BILINEAR, fillcolor=(255, 255, 255), expand=False)
    g = gray(r)
    rows = (g < 200).sum(axis=1).astype(np.float32)
    score = float(np.var(np.diff(rows)))
    if score > best[1]:
        best = (float(ang), score)
ang = best[0]
print('deskew angle', ang)
desk = page.rotate(ang, resample=Image.BICUBIC, fillcolor=(255, 255, 255), expand=True)

def fft_match(pg, tpl):
    ph, pw = pg.shape
    th, tw = tpl.shape
    t = tpl - tpl.mean()
    p = pg - pg.mean()
    H, W = ph + th, pw + tw
    F = np.fft.rfft2(p, s=(H, W)) * np.conj(np.fft.rfft2(t, s=(H, W)))
    corr = np.fft.irfft2(F, s=(H, W))[:ph - th + 1, :pw - tw + 1]
    y, x = np.unravel_index(np.argmax(corr), corr.shape)
    return int(x), int(y)

dg = gray(desk)
for f in sorted(glob.glob('assets/img/u10/p109*.jpg')):
    orig = Image.open(os.path.join(BAK, os.path.basename(f))).convert('RGB')
    W, H = orig.size
    x, y = fft_match(dg, gray(orig))
    # نافذة واسعة حوالين المكان، وبعدها نلاقي إطار الورقة الأبيض
    pad = 90
    x0, y0 = max(0, x - pad), max(0, y - pad)
    x1, y1 = min(desk.size[0], x + W + pad), min(desk.size[1], y + H + pad)
    win = desk.crop((x0, y0, x1, y1))
    g = np.asarray(win.convert('L')).astype(np.int16)
    bright = g >= 243
    # أكبر مكوّن أبيض = ورقة الصورة
    from collections import deque
    lab = np.zeros(bright.shape, dtype=np.int32)
    best_box, best_n = None, 0
    cur = 0
    ys, xs = np.nonzero(bright)
    for yy, xx in zip(ys, xs):
        if lab[yy, xx]:
            continue
        cur += 1
        dq = deque([(yy, xx)]); lab[yy, xx] = cur
        miny = maxy = yy; minx = maxx = xx; n = 0
        while dq:
            cy, cx = dq.popleft(); n += 1
            if cy < miny: miny = cy
            if cy > maxy: maxy = cy
            if cx < minx: minx = cx
            if cx > maxx: maxx = cx
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < bright.shape[0] and 0 <= nx < bright.shape[1] and bright[ny, nx] and not lab[ny, nx]:
                    lab[ny, nx] = cur; dq.append((ny, nx))
        if n > best_n and (maxx - minx) > W * 0.5 and (maxy - miny) > H * 0.5:
            best_n = n; best_box = (minx, miny, maxx, maxy)
    if not best_box:
        print('frame not found for', f); continue
    fx0, fy0, fx1, fy1 = best_box
    inset = 10
    crop = win.crop((fx0 + inset, fy0 + inset, fx1 - inset, fy1 - inset))
    crop.save(f, quality=90, optimize=True, progressive=True)
    print(os.path.basename(f), 'angle', ang, '->', crop.size)
