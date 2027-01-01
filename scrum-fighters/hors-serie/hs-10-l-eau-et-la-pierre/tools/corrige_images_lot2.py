"""Petites corrections du lot 2 (images 30, 33, 37, 42). À lancer une seule fois, sur les images d'origine."""
import glob
import numpy as np, cv2
def lit(n): return cv2.imread(glob.glob(f'images/{n:02d}_*')[0])
def ecrit(n, a): cv2.imwrite(glob.glob(f'images/{n:02d}_*')[0], a)
def poly(a, *ps):
    m = np.zeros(a.shape[:2], np.uint8)
    for p in ps: cv2.fillPoly(m, [np.int32(p)], 255)
    return m
# 30 : fausses écritures des affiches
a = lit(30)
m = poly(a, [(15, 176), (48, 184), (48, 350), (15, 352)], [(92, 228), (112, 232), (112, 304), (92, 304)], [(643, 270), (656, 270), (656, 322), (643, 322)], [(839, 0), (884, 0), (884, 16), (839, 42)])
for x, y0, y1 in ((669, 76, 138), (679, 72, 132), (689, 66, 126), (700, 64, 120), (712, 64, 114), (734, 64, 106)): m |= poly(a, [(x - 3, y0), (x + 4, y0), (x + 4, y1), (x - 3, y1)])
ecrit(30, cv2.inpaint(a, m, 5, cv2.INPAINT_TELEA))
# 33 : Madame Ono garde ses cheveux noirs (images 13 et 14)
a = lit(33); h = cv2.cvtColor(a, cv2.COLOR_BGR2HSV)
z = poly(a, [(812, 200), (814, 172), (835, 158), (870, 158), (893, 178), (896, 222), (896, 234), (888, 241), (874, 241), (868, 234), (872, 214), (868, 188), (845, 176), (826, 182), (820, 202)])
g = ((z > 0) & (h[..., 1] < 62) & (h[..., 2] > 60)).astype(np.float32); g = cv2.GaussianBlur(g, (0, 0), .7)[..., None]
v = h[..., 2].astype(np.float32)[..., None] / 255; noir = 28 + 62 * np.clip((v - .45) / .5, 0, 1) ** 1.6
ecrit(33, (a * (1 - g) + np.concatenate([noir * 1.06, noir, noir], 2) * g).clip(0, 255).astype(np.uint8))
# 37 et 42 : la corde est du même jaune qu'à l'usine
def jaune(n, *ps):
    a = lit(n); z = cv2.GaussianBlur(poly(a, *ps), (0, 0), 1).astype(np.float32)[..., None] / 255
    h = cv2.cvtColor(a, cv2.COLOR_BGR2HSV).astype(np.float32)
    ok = ((h[..., 0] > 12) & (h[..., 0] < 32) & (h[..., 1] > 70)).astype(np.float32); ok = cv2.GaussianBlur(ok, (0, 0), .6)[..., None] * z
    c = h.copy(); c[..., 0] = 23; c[..., 1] = np.clip(h[..., 1] * 1.35 + 25, 0, 215); c[..., 2] = np.clip(h[..., 2] * 1.16, 0, 240)
    c = cv2.cvtColor(c.astype(np.uint8), cv2.COLOR_HSV2BGR)
    ecrit(n, (a * (1 - ok) + c * ok).astype(np.uint8))
jaune(37, [(536, 318), (545, 240), (565, 222), (590, 226), (610, 240), (590, 262), (582, 318)], [(534, 380), (560, 400), (592, 402), (606, 430), (632, 450), (624, 480), (600, 494), (566, 478), (556, 528), (538, 526)])
jaune(42, [(770, 250), (800, 250), (804, 300), (826, 436), (820, 448), (812, 444), (784, 310), (766, 312)], [(814, 596), (828, 596), (830, 640), (836, 680), (834, 700), (822, 712), (808, 702), (804, 690), (812, 652), (812, 630)])
