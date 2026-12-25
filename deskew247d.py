import numpy as np, json, os
from PIL import Image
from collections import deque

pos = json.load(open('/tmp/p109pos.json'))
page = Image.open('assets/pages/page-040.jpg').convert('RGB')
hi = Image.open('/tmp/hi/p40-040.jpg').convert('RGB')
SC = hi.size[0] / page.size[0]

def comps(mask, minpx=200):
    lab = np.zeros(mask.shape, np.int32); cur = 0; out = []
    ys, xs = np.nonzero(mask)
    for yy, xx in zip(ys, xs):
        if lab[yy, xx]:
            continue
        cur += 1; dq = deque([(yy, xx)]); lab[yy, xx] = cur
        miny = maxy = yy; minx = maxx = xx; n = 0; sx = sy = 0
        while dq:
            cy, cx = dq.popleft(); n += 1; sx += cx; sy += cy
            if cy < miny: miny = cy
            if cy > maxy: maxy = cy
            if cx < minx: minx = cx
            if cx > maxx: maxx = cx
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < mask.shape[0] and 0 <= nx < mask.shape[1] and mask[ny, nx] and not lab[ny, nx]:
                    lab[ny, nx] = cur; dq.append((ny, nx))
        if n >= minpx:
            out.append({'n': n, 'cx': sx / n, 'cy': sy / n, 'box': (minx, miny, maxx, maxy)})
    out.sort(key=lambda d: -d['n'])
    return out

for k, (x, y, W, H) in pos.items():
    P = 90
    wx0, wy0 = max(0, int(x * SC) - P), max(0, int(y * SC) - P)
    wx1, wy1 = min(hi.size[0], int((x + W) * SC) + P), min(hi.size[1], int((y + H) * SC) + P)
    win = hi.crop((wx0, wy0, wx1, wy1))
    a = np.asarray(win).astype(np.int16)
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    mx = a.max(axis=2); mn = a.min(axis=2)
    grey = ((mx - mn) < 26) & (mx > 120) & (mx < 195)
    green = (g > r + 22) & (g > b + 22) & (g > 110)
    cb = comps(grey, 400)
    cc = comps(green, 120)
    if not cb or not cc:
        print(k, 'badge/checkbox not found', len(cb), len(cc)); continue
    badge = cb[0]
    best = min(cc, key=lambda d: (d['cx'] - badge['cx']) ** 2 + (d['cy'] - badge['cy']) ** 2)
    ang = float(np.degrees(np.arctan2(best['cy'] - badge['cy'], best['cx'] - badge['cx'])))
    # الصندوق الأصلي في إحداثيات النافذة
    bx0, by0 = int(x * SC) - wx0, int(y * SC) - wy0
    rot = win.rotate(ang, resample=Image.BICUBIC, center=(badge['cx'], badge['cy']), fillcolor=(255, 255, 255), expand=False)
    # بعد الدوران: نلاقي الشارة تاني ونقصّ بنفس تأطير الأصل
    a2 = np.asarray(rot).astype(np.int16)
    mx2 = a2.max(axis=2); mn2 = a2.min(axis=2)
    grey2 = ((mx2 - mn2) < 26) & (mx2 > 120) & (mx2 < 195)
    cb2 = comps(grey2, 400)
    if not cb2:
        print(k, 'badge lost after rotate'); continue
    b2 = cb2[0]
    ox, oy = int(b2['cx'] - (badge['cx'] - bx0)), int(b2['cy'] - (badge['cy'] - by0))
    ox = max(0, min(rot.size[0] - int(W * SC), ox)); oy = max(0, min(rot.size[1] - int(H * SC), oy))
    crop = rot.crop((ox, oy, ox + int(W * SC), oy + int(H * SC)))
    crop.save('assets/img/u10/p109%s.jpg' % k, quality=91, optimize=True, progressive=True)
    print(k, 'angle', round(ang, 2), '->', crop.size)
