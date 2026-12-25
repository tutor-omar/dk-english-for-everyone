import numpy as np
from PIL import Image
import os
from collections import deque

SC = 3686.0 / 2012.0
page = Image.open('/tmp/hi/p40-040.jpg').convert('RGB')

WIN = {
    'a': (38, 788, 252, 1022),
    'b': (143, 998, 407, 1207),
    'c': (313, 768, 547, 1017),
    'd': (523, 988, 747, 1207),
    'e': (623, 768, 867, 1007),
    'f': (763, 978, 967, 1187),
}

def largest_bright(g, thr=238):
    bright = g >= thr
    lab = np.zeros(bright.shape, np.int32); cur = 0
    best = None; bestn = 0
    ys, xs = np.nonzero(bright)
    for yy, xx in zip(ys, xs):
        if lab[yy, xx]:
            continue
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
        edge = (minx <= 1 or miny <= 1 or maxx >= bright.shape[1] - 2 or maxy >= bright.shape[0] - 2)
        if n > bestn and not edge:
            bestn = n; best = (minx, miny, maxx, maxy, n, (lab == cur))
    return best

for k, (x0, y0, x1, y1) in WIN.items():
    win = page.crop((int(x0 * SC), int(y0 * SC), int(x1 * SC), int(y1 * SC)))
    g = np.asarray(win.convert('L')).astype(np.int16)
    box = largest_bright(g)
    if not box:
        print(k, 'no frame'); continue
    bx0, by0, bx1, by1, n, mask = box
    ys, xs = np.nonzero(mask)
    xs = xs.astype(np.float64); ys = ys.astype(np.float64)
    xs -= xs.mean(); ys -= ys.mean()
    cov = np.cov(np.vstack([xs, ys]))
    evals, evecs = np.linalg.eigh(cov)
    v = evecs[:, np.argmax(evals)]
    ang = float(np.degrees(np.arctan2(v[1], v[0])))
    if ang > 90: ang -= 180
    if ang < -90: ang += 180
    r = win.rotate(-ang, resample=Image.BICUBIC, fillcolor=(255, 255, 255), expand=True)
    g2 = np.asarray(r.convert('L')).astype(np.int16)
    box2 = largest_bright(g2)
    if not box2:
        print(k, 'no frame after rotate'); continue
    cx0, cy0, cx1, cy1, n2, _ = box2
    inset = 10
    crop = r.crop((cx0 + inset, cy0 + inset, cx1 - inset, cy1 - inset))
    out = 'assets/img/u10/p109%s.jpg' % k
    crop.save(out, quality=91, optimize=True, progressive=True)
    print(k, 'angle', round(ang, 2), '->', crop.size)
