"""Variantes d'écrans pour le montage (fx.swap) : 11n (tout s'éteint, juste avant l'alerte) et 32r (écrans encore rouges). Usage : python3 tools/ecrans_hs04.py"""
import cv2, numpy as np, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import glob
lis = lambda n: cv2.imread(glob.glob(f'images/{n}_*.png')[0]).astype(np.float32)
flou = lambda m, s=.8: cv2.GaussianBlur(m.astype(np.float32), (0, 0), s)[..., None]
a = lis('11'); b, g, r = a[..., 0], a[..., 1], a[..., 2]; H, W = r.shape; Y, X = np.mgrid[:H, :W]
L = (.2 * b + .45 * g + .35 * np.minimum(r, g * 1.5 + 25))[..., None] / 255   # coupure : pénombre bleutée, écrans noirs
o = L * np.array([115, 88, 70.]); m = flou((r > 180) & (g < 80) & (b < 80) & (X > 715)); o = o * (1 - m) + np.array([16, 11, 9.]) * m
cv2.imwrite('images/11n_Ecrans_eteints.png', o.clip(0, 255).astype(np.uint8))
a = lis('32'); b, g, r = a[..., 0], a[..., 1], a[..., 2]; ver = np.clip((g - np.maximum(r, b)) / 40, 0, 1) * (X > 560) * (Y < 540); m = cv2.GaussianBlur(ver.astype(np.float32), (0, 0), .7)[..., None]
o = a * (1 - m) + np.dstack([g * .15, g * .15, g * 1.0]) * m
cv2.imwrite('images/32r_Ecrans_rouges.png', o.clip(0, 255).astype(np.uint8))
