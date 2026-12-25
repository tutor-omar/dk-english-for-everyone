import numpy as np
from PIL import Image
import os, glob
from collections import deque

SRC = '/tmp/hi/p40-040.jpg'
BAK = '/tmp/p109bak'
page = Image.open(SRC).convert('RGB')
pg = np.asarray(page.convert('L')).astype(np.float32)

def fft_match(p, t):
    ph, pw = p.shape; th, tw = t.shape
    tt = t - t.mean(); pp = p - p.mean()
    H, W = ph + th, pw + tw
    F = np.fft.rfft2(pp, s=(H, W)) * np.conj(np.fft.rfft2(tt, s=(H, W)))
    corr = np.fft.irfft2(F, s=(H, W))[:ph - th + 1, :pw - tw + 1]
    y, x = np.unravel_index(np.argmax(corr), corr.shape)
    return int(x), int(y)

def biggest_bright_box(g, thr=240):
    bright = g >= thr
    lab = np.zeros(bright.shape, dtype=np.int32); cur = 0
    best = None; bestn = 0
    ys, xs = np.nonzero(bright)
    for yy, xx in zip(ys, xs):
        if lab[yy, xx]: continue
        cur += 1; dq = deque([(yy, xx)]); lab[yy, xx] = cur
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
        if n > bestn:
            bestn = n; best = (minx, miny, maxx, maxy, n)
    return best

for f in sorted(glob.glob('assets/img/u10/p109*.jpg')):
    orig = Image.open(os.path.join(BAK, os.path.basename(f))).convert('RGB')
    W, H = orig.size
    x, y = fft_match(pg, np.asarray(orig.convert('L')).astype(np.float32))
    pad = 110
    x0, y0 = max(0, x - pad), max(0, y - pad)
    x1, y1 = min(page.size[0], x + W + pad), min(page.size[1], y + H + pad)
    win = page.crop((x0, y0, x1, y1))
    best = (0.0, -1, None)
    for ang in np.arange(-12, 12.01, 0.5):
        r = win.rotate(float(ang), resample=Image.BICUBIC, fillcolor=(255, 255, 255), expand=True)
        g = np.asarray(r.convert('L')).astype(np.int16)
        box = biggest_bright_box(g)
        if not box: continue
        bx0, by0, bx1, by1, n = box
        bw, bh = bx1 - bx0, by1 - by0
        if bw < W * 0.55 or bh < H * 0.55: continue
        fill = n / float(max(1, bw * bh))
        if fill > best[1]:
            best = (float(ang), fill, (r, box))
    if best[2] is None:
        print('fail', f); continue
    ang, fill, (r, box) = best
    bx0, by0, bx1, by1, n = box
    inset = 9
    crop = r.crop((bx0 + inset, by0 + inset, bx1 - inset, by1 - inset))
    crop.save(f, quality=90, optimize=True, progressive=True)
    print(os.path.basename(f), 'rot', ang, 'fill', round(fill, 3), '->', crop.size)
