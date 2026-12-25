# -*- coding: utf-8 -*-
"""Снимок катера на ходу для блока «Сначала смета, потом ремонт» на главной и для картинки к ссылкам.
Фото: Jordan Cormack, unsplash.com/photos/7bXa8ZYiVNw, лицензия Unsplash (бесплатно, без подписи). Катер чужой: не подписываем как свою работу.
Запуск: python3 tools/foto_hod.py <исходник 2560×1772>  → images/v4/hod.webp, hod-p.webp, og.jpg"""
import cv2, sys, numpy as np

def grade(im):
    """Бирюзу воды уводим в синеву сайта, белое остаётся белым; лёгкое подавление шума на тёмной воде."""
    im = cv2.fastNlMeansDenoisingColored(im, None, 3, 6, 5, 15)
    L, A, B = cv2.split(cv2.cvtColor(im, cv2.COLOR_BGR2LAB)); w = np.clip(1.25 - np.arange(256) / 170., 0, 1)
    A = cv2.add(A, cv2.LUT(L, (w * 7).astype('uint8'))); B = cv2.subtract(B, cv2.LUT(L, (w * 9).astype('uint8')))
    x = np.arange(256) / 255.; L = cv2.LUT(L, np.clip(255 * (x + .035 * np.sin(np.pi * np.clip(x * 1.6, 0, 1))), 0, 255).astype('uint8'))   # тени чуть светлее
    return cv2.cvtColor(cv2.merge([L, A, B]), cv2.COLOR_LAB2BGR)

if __name__ == '__main__':
    im = grade(cv2.imread(sys.argv[1])); W = [cv2.IMWRITE_WEBP_QUALITY, 82]
    cv2.imwrite('images/v4/hod.webp', im[0:1350], W)                      # компьютер и планшет: справа чистая вода под текст
    cv2.imwrite('images/v4/hod-p.webp', im[140:1574, 567:1567], W)        # телефон
    og = im[60:1318, 82:2480]; cv2.imwrite('images/v4/og.jpg', cv2.resize(og, (1200, 630), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 88])
