"""40 : crayon jaune, comme sur les 41 à 43. 43 : une feuille retirée ; la plante a trois feuilles, comme sur la 38, plus la petite pousse neuve. À lancer une seule fois après installation."""
import glob, cv2, numpy as np
flou = lambda m, s: cv2.GaussianBlur(m.astype(np.float32), (0, 0), s)
def poly(a, p): return cv2.fillPoly(np.zeros(a.shape[:2], np.uint8), [np.array(p)], 1)
f = glob.glob('images/40_*')[0]; a = cv2.imread(f).astype(np.float32); g = 8; b = cv2.resize(a[355:410, 665:720], None, fx=g, fy=g, interpolation=cv2.INTER_CUBIC); q = lambda P: np.array([((x - 665) * g, (y - 355) * g) for x, y in P]).round().astype(int)
A, B, C, D = np.array([676, 398.5]), np.array([701, 364]), np.array([708.5, 369]), np.array([684.5, 401]); mix = lambda P, Q, t: P * (1 - t) + Q * t
v = b.copy(); cv2.fillPoly(v, [q([A, B, C, D])], (62, 160, 226)); cv2.fillPoly(v, [q([mix(A, D, .12), mix(B, C, .12), mix(B, C, .42), mix(A, D, .42)])], (120, 205, 248)); cv2.fillPoly(v, [q([mix(A, D, .72), mix(B, C, .72), C, D])], (40, 118, 184))
for P, Q in ((A, B), (B, C), (C, D)): cv2.line(v, *[tuple(int(t) for t in x) for x in q([P, Q])], (30, 34, 44), 9, cv2.LINE_AA)
a[355:410, 665:720] = cv2.resize(v, (55, 55), interpolation=cv2.INTER_AREA); cv2.imwrite(f, a.clip(0, 255).astype(np.uint8))
f = glob.glob('images/43_*')[0]; a = cv2.imread(f)
m = poly(a, [(558, 345), (557, 318), (566, 296), (584, 281), (610, 272), (630, 275), (640, 284), (652, 286), (662, 298), (663, 326), (655, 317), (650, 305), (645, 322), (625, 335), (600, 345), (572, 352), (565, 360), (559, 356)])
h = (cv2.inpaint(a, cv2.dilate(poly(a, [(552, 345), (552, 312), (562, 290), (584, 276), (610, 268), (634, 266), (646, 258), (654, 248), (676, 240), (694, 268), (720, 300), (720, 420), (510, 420), (515, 350), (540, 338)]), np.ones((3, 3), np.uint8)) * 255, 5, cv2.INPAINT_TELEA)).astype(np.float32)
n = flou(np.random.default_rng(3).standard_normal(a.shape[:2]), 6); h = np.dstack([flou(h[..., i], 3) for i in range(3)]) + (n / n.std() * 1.6)[..., None]
X = np.arange(a.shape[1]); ext = np.interp(X, [540, 560, 575, 590, 612, 635, 670], [353, 342, 337.5, 334, 330, 327.5, 326.5]); inte = np.interp(X, [540, 548, 560, 575, 590, 612, 635, 670], [370, 360, 352, 347, 343.5, 339.5, 336.5, 335])
Y = np.arange(a.shape[0])[:, None]; o = h; w = np.clip(Y - ext[None] + .5, 0, 1)[..., None]; o = o * (1 - w) + np.array([112, 158, 214.]) * w
w = np.clip(Y - inte[None] + .5, 0, 1)[..., None]; o = o * (1 - w) + np.array([48, 76, 132.]) * w
for l, e, c in ((ext, 1.3, (30, 42, 62)), (inte, .9, (40, 62, 104))): w = np.clip(e + .5 - np.abs(Y - l[None]), 0, 1)[..., None]; o = o * (1 - w) + np.array(c, float) * w
k = flou(m, .8)[..., None]; a = a * (1 - k) + o * k
t = np.zeros(a.shape[:2], np.uint8); cv2.polylines(t, [np.array([(663, 268), (665, 285), (665, 305), (664, 335)]) * 16], False, 255, 2, cv2.LINE_AA, 4); t = (flou(t, .4) / 255 * .85)[..., None]; a = a * (1 - t) + np.array([28, 48, 40]) * t
cv2.imwrite(f, a.clip(0, 255).astype(np.uint8))
