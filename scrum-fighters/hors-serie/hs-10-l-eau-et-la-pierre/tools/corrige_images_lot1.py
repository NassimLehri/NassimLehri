"""Petites corrections du lot 1 (images 05, 09, 14, 15, 18). À lancer une seule fois, sur les images d'origine."""
import glob, sys
import numpy as np, cv2
def lit(n): return cv2.imread(glob.glob(f'images/{n:02d}_*')[0])
def ecrit(n, a): cv2.imwrite(glob.glob(f'images/{n:02d}_*')[0], a)
def traits(a, pts, col, ep):
    k = 8; g = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
    for p in pts: cv2.polylines(g, [np.int32(np.array(p) * k)], False, col, int(ep * k), cv2.LINE_AA)
    return cv2.resize(g, a.shape[1::-1], interpolation=cv2.INTER_AREA)
corde = lit(5).copy()
# 05 et 18 : un seul chronomètre, celui qu'il tient ; le cordon va du cou à la main
for n in (5, 18):
    a = lit(n); m = np.zeros(a.shape[:2], np.uint8)
    cv2.polylines(m, [np.int32([(893, 352), (897, 376), (902, 402)])], False, 255, 5); cv2.polylines(m, [np.int32([(924, 352), (914, 380), (903, 402)])], False, 255, 5)
    cv2.ellipse(m, (903, 411), (11, 15), 0, 0, 360, 255, -1)
    b = cv2.inpaint(a, m, 4, cv2.INPAINT_TELEA)
    cv2.line(b, (907, 380), (907, 430), (74, 62, 52), 1, cv2.LINE_AA)
    b = traits(b, [[(892, 350), (891, 368), (885, 384), (876, 394)], [(925, 350), (917, 372), (900, 391), (878, 397)]], (38, 32, 30), 1.8)
    ecrit(n, b)
# 09 : fausses lettres du pupitre
a = lit(9); m = np.zeros(a.shape[:2], np.uint8); m[389:411, 549:574] = 255; ecrit(9, cv2.inpaint(a, m, 3, cv2.INPAINT_TELEA))
# 15 : la corde jaune, reprise de l'image 05, derrière Okabe et la pompe
a = lit(15); h = cv2.cvtColor(corde, cv2.COLOR_BGR2HSV)
j = ((h[..., 0] > 14) & (h[..., 0] < 33) & (h[..., 1] > 80)).astype(np.uint8); j[345:] = 0
bande = np.zeros_like(j); cv2.line(bande, (50, 334), (1240, -4), 1, 34); j = cv2.dilate(j & bande, np.ones((3, 3), np.uint8))
dev = np.zeros_like(j)
cv2.fillPoly(dev, [np.int32([(238, 330), (262, 255), (292, 205), (330, 184), (338, 175), (334, 110), (352, 84), (366, 78), (366, 30), (430, 28), (430, 70), (455, 62), (458, 44), (512, 48), (514, 80), (556, 92), (576, 120), (574, 180), (570, 205), (600, 270), (622, 330), (560, 440), (300, 440)])], 1)
al = cv2.GaussianBlur((j & (1 - dev)).astype(np.float32), (0, 0), .7)[..., None]
ecrit(15, (a * (1 - al) + corde * al).astype(np.uint8))
# 14 : la même Madame Ono qu'à l'image 13 (tête et chapeau conique), sur son corps d'origine
a = lit(14); s = lit(13)
P = np.int32([(309, 261), (310, 255), (375, 165), (382, 165), (430, 178), (486, 203), (487, 209), (478, 222), (437, 242), (438, 251), (432, 263), (426, 276), (419, 280), (408, 279), (398, 288), (398, 310), (384, 308), (366, 264), (352, 262), (344, 265), (322, 266)])
m = np.zeros(s.shape[:2], np.uint8); cv2.fillPoly(m, [P], 255, cv2.LINE_AA)
e = .42; M = np.float32([[e, 0, 412 - e * 420], [0, e, 196.5 - e * 279]])
hs = cv2.warpAffine(s, M, a.shape[1::-1], flags=cv2.INTER_AREA); ms = cv2.warpAffine(m, M, a.shape[1::-1]).astype(np.float32)[..., None] / 255
b = a.copy()
for y in range(148, 191): b[y, 370:445] = np.linspace(a[y, 367], a[y, 447], 75)   # ciel
ms[198:] = 0
ecrit(14, (b * (1 - ms) + hs * ms).astype(np.uint8))
