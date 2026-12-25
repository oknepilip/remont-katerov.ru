# -*- coding: utf-8 -*-
"""Обложки в одном тоне: ровный белый, тихие жёлтый, зелёный и розовый, одинаковая яркость, тени в синеву сайта.
Ничего не дорисовывает и не стирает: только кадр и цвет. Снимки внутри работ остаются как есть.
Запуск: python3 tools/foto_ton.py  → images/v4/*.webp"""
import cv2, os, numpy as np

def steel(img, sat=.5, target=106, wb=.85, curve=.15, pink=.72, top=None):
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB); L, A, B = cv2.split(lab)
    ch = np.maximum(cv2.absdiff(A, 128), cv2.absdiff(B, 128)); m = ((ch < 30) & (L > 40) & (L < 235)).astype('uint8')
    if m.mean() < .08: m = ((L > 40) & (L < 235)).astype('uint8')
    ma, mb = cv2.mean(A, m)[0] - 128, cv2.mean(B, m)[0] - 128
    lo, hi = np.percentile(L, (.6, 99.4)); hi = top or hi; x = np.arange(256) / 255.
    z = np.clip((np.arange(256) - lo) / max(60, hi - lo), 0, 1)
    g = np.clip(np.log(target / 255) / np.log(max(.05, float(z[L].mean()))), .6, 1.7)
    y = z ** g; y = np.clip(y + curve * (y - .5) * (1 - np.abs(2 * y - 1)) * 1.8, 0, 1) * .97
    i = np.arange(256, dtype=float); da, db = i - 128 - ma * wb, i - 128 - mb * wb
    L2 = cv2.LUT(L, (y * 255).astype('uint8'))
    A2 = cv2.LUT(A, np.clip(128 + np.where(da > 0, da * sat * pink, da * sat), 0, 255).astype('uint8'))   # розовый и пурпурный тише
    B2 = cv2.LUT(B, np.clip(128 + np.where(db > 0, db * sat * .62, db * min(1, sat * 1.55)) - 2, 0, 255).astype('uint8'))
    out = cv2.cvtColor(cv2.merge([L2, A2, B2]), cv2.COLOR_LAB2BGR)
    sh = np.clip(1 - x * 2.6, 0, 1); b, gg, r = cv2.split(out); gray = cv2.cvtColor(out, cv2.COLOR_BGR2GRAY)
    return cv2.merge([cv2.add(b, cv2.LUT(gray, (sh * 20).astype('uint8'))), cv2.add(gg, cv2.LUT(gray, (sh * 5).astype('uint8'))), r])

# имя: (снимок, кадр x0 y0 x1 y1 в долях или None, ширина, стороны, насыщенность, яркость)
SET = {
 'motor':   ('raboty/dizel-to-11.webp', (.1, .14, .9, 1), 900, 4/5, .62, 110),
 'verado':  ('raboty/verado-2.webp', (.02, 0, .93, 1), 900, 4/5, .5, 104),
 'hull':    ('102.jpg', (.02, .09, .98, 1), 900, 4/5, .55, 104),
 'elec':    ('raboty/dizel-generator-10kvt-4.webp', (0, .12, .95, 1), 900, 4/5, .5, 108),
 'kolonka': ('raboty/kolonka-1.webp', (.13, .02, .84, .63), 900, 3/2, .42, 100),
 'golovka': ('raboty/v6-golovki-6.webp', (.045, .04, .885, .76), 1300, 16/9, .4, 104),
 'list':    ('raboty/zamena-obshivki-5.webp', (0, .13, .82, .74), 760, 3/2, .45, 108),
 'filtry':  ('raboty/volvo-penta-d4-3.webp', (.08, .13, .93, .93), 1000, 3/2, .55, 118),
 'tnvd':    ('raboty/tnvd-1.webp', None, 897, 3/2, .6, 108),
 'night':   ('v3/night.webp', (0, 0, .62, 1), 1000, 1, .36, 72),
 'h-storage': ('plenka/plenka-2.webp', (0, .06, .93, 1), 1200, 4/3, .4, 78),
 'h-motor': ('raboty/verado-2.webp', None, 1280, 4/3, .5, 104),
 'h-d6': ('photo_33.jpg', (0, 0, 1, .85), 1200, 4/3, .5, 106),
 'h-hull': ('102.jpg', None, 1016, 4/3, .55, 106),
}
THUMB = {   # работа: (снимок, кадр) — там, где обложка по умолчанию слабая или в кадр лезет лишнее
 'kapremont-povorotno-otkidnoj-kolonki': ('images/raboty/kolonka-1.webp', (.13, .02, .84, .63)),
 'mercury-verado-remni-i-generator': ('images/raboty/verado-2.webp', None),
 'yamaha-300-v6-golovki-bloka': ('images/raboty/v6-golovki-6.webp', (.07, .04, .885, .76)),
 'zamena-uchastkov-obshivki': ('images/raboty/zamena-obshivki-5.webp', (0, .13, .82, .74)),
 'volvo-penta-d4': ('images/raboty/volvo-penta-d4-2.webp', (0, .05, 1, .95)),
 'to-sudovogo-dizelya': ('images/raboty/dizel-to-11.webp', (0, .1, 1, 1)),
 'remont-alyuminievogo-korpusa-i-redanov': ('images/102.jpg', None),
 'stekloplastik-opory-rulevogo-privoda': ('images/raboty/steklo-opory-3.webp', None),
 'dizel-generator-10-kvt': ('images/raboty/dizel-generator-10kvt-3.webp', None),
}
def cover(im, fr, ar):
    h, w = im.shape[:2]
    if fr: x0, y0, x1, y1 = (int(fr[0] * w), int(fr[1] * h), int(fr[2] * w), int(fr[3] * h)); im = im[y0:y1, x0:x1]; h, w = im.shape[:2]
    if w / h > ar: k = int(h * ar); x = (w - k) // 2; return im[:, x:x + k]
    k = int(w / ar); y = (h - k) // 2; return im[y:y + k]
if __name__ == '__main__':
    os.makedirs('images/v4', exist_ok=True)
    for n, (src, fr, W, ar, sat, tg) in SET.items():
        im = cover(cv2.imread('images/' + src), fr, ar); W = min(W, im.shape[1]); im = cv2.resize(im, (W, round(W / ar)), interpolation=cv2.INTER_AREA)
        cv2.imwrite(f'images/v4/{n}.webp', steel(im, sat, tg, **({'top': 262, 'curve': 0} if n == 'h-storage' else {})), [cv2.IMWRITE_WEBP_QUALITY, 82])
    # картинка для ссылок в мессенджерах и соцсетях
    im = cover(cv2.imread('images/raboty/v6-golovki-6.webp'), (.045, .04, .885, .8), 1200/630); cv2.imwrite('images/v4/og.jpg', steel(cv2.resize(im, (1200, 630), interpolation=cv2.INTER_AREA), .4, 104), [cv2.IMWRITE_JPEG_QUALITY, 86])
    # широкие снимки под заголовками услуг
    for n in ('elec', 'diag', 'parts', 'w2', 'weld', 'paint', 'metal'):
        cv2.imwrite(f'images/v4/h-{n}.webp', steel(cv2.imread(f'images/v3/{n}.webp'), .5, 104), [cv2.IMWRITE_WEBP_QUALITY, 82])
    # маленькие обложки для «Наших работ»: t-<адрес работы>.webp
    import json
    P = json.load(open('projects.json', encoding='utf-8')); P = P if isinstance(P, list) else P['projects']
    for p in P:
        src, fr = THUMB.get(p['slug'], (None, None)); src = src or next((x for x in [p['cover']] + [m['dataUrl'] for m in p['media']] if not x.endswith('.mp4')), None)
        if not src: continue
        im = cover(cv2.imread(src), fr, 3/2); W = min(760, im.shape[1]); im = cv2.resize(im, (W, round(W / 1.5)), interpolation=cv2.INTER_AREA)
        cv2.imwrite(f'images/v4/t-{p["slug"]}.webp', steel(im, .48, 106), [cv2.IMWRITE_WEBP_QUALITY, 80])
