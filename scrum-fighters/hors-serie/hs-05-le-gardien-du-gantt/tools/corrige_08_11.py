"""Image 08 : efface le titre et les mots lisibles du tableau. Image 11 : enlève la cravate de Gérard, rapproche l'homme du bout de table de Valmont."""
import cv2, numpy as np, glob
def poly(shape, P, ox, oy, k):
    m = np.zeros(shape[:2], np.uint8); cv2.fillPoly(m, [np.int32([(ox + x / k, oy + y / k) for x, y in P])], 1); return m
# --- 08
f = glob.glob('images/08_*')[0]; im = cv2.imread(f); k = 730 / 330
m = poly(im.shape, [(270,30),(340,25),(590,275),(585,335),(480,275),(265,125)], 90, 0, k) | poly(im.shape, [(45,55),(128,95),(130,155),(45,112)], 90, 0, k) | poly(im.shape, [(482,345),(662,452),(662,482),(482,378)], 90, 0, k) | poly(im.shape, [(240,185),(405,285),(405,318),(240,225)], 90, 0, k)
g = im.max(2).astype(int); loc = cv2.medianBlur(im.max(2), 31).astype(int)
s = cv2.dilate(((g > loc + 12) & (m > 0)).astype(np.uint8), np.ones((3, 3), np.uint8))
cv2.imwrite(f, cv2.inpaint(im, s, 4, cv2.INPAINT_TELEA))
# --- 11
f = glob.glob('images/11_*')[0]; im = cv2.imread(f); q = lambda x, y: (940 + x / 5, 300 + y / 5)
T = [(252,160),(295,212),(280,235),(294,318),(266,640),(258,945),(330,1066),(406,982),(399,700),(366,318),(384,232),(428,178),(385,155),(342,222),(318,222)]
a = poly(im.shape, T, 940, 300, 5); a = cv2.dilate(a, np.ones((2, 2), np.uint8))
hsv = im.astype(int); red = (hsv[..., 2] - hsv[..., 1] > 14) & (im.max(2) < 170); dark = im.max(2) < 120
t = cv2.dilate((a & (red | dark)).astype(np.uint8), np.ones((3, 3), np.uint8)) & cv2.dilate(a, np.ones((3, 3), np.uint8))
Y, X = np.mgrid[:im.shape[0], :im.shape[1]]; x5 = (X - 940) * 5; y5 = (Y - 300) * 5
taille = 945 + (x5 - 250) * .4
blanc = np.array([222, 224, 224.]); pant = np.median(im[300 + 1035 // 5:300 + 1050 // 5, 940 + 430 // 5:940 + 470 // 5].reshape(-1, 3), 0)
bord = 972 + .262 * x5; table = np.median(im[300 + 1062 // 5:300 + 1075 // 5, 940 + 250 // 5:940 + 275 // 5].reshape(-1, 3), 0); fill_t = y5 > bord
o = im.astype(np.float32); al = cv2.GaussianBlur(t.astype(np.float32), (0, 0), .7)[..., None]
fill = np.where((y5 < taille)[..., None], blanc, pant).astype(np.float32); fill[fill_t] = table; o = o * (1 - al) + fill * al
o = np.ascontiguousarray(o.clip(0, 255).astype(np.uint8)); B = 8; pt = lambda x, y: tuple(int(round(v * 2 ** B)) for v in q(x, y))
def trait(P, c, w=1): cv2.polylines(o, [np.int32([pt(*p) for p in P])], False, c, w, cv2.LINE_AA, B)
trait([(318,226),(300,420),(290,700),(292,955)], (165, 165, 168)); trait([(348,228),(338,420),(334,700),(342,975)], (150, 150, 154))
trait([(256,945),(330,975),(402,1003)], (52, 50, 50)); trait([(270,1043),(330,1059),(400,1077)], (35, 32, 35))
for y in (330, 500, 670, 840): cv2.circle(o, pt(319 - (y - 330) * .015, y), int(1.5 * 2 ** B), (140, 140, 145), -1, cv2.LINE_AA, B)
# homme du bout de table : cheveux blancs, sans lunettes, costume noir, cravate grise
r = o[315:415, 300:400].astype(np.float32); yy, xx = np.mgrid[:100, :100] * 7
peau = np.median(r[31:35, 45:60].reshape(-1, 3), 0)
l = (yy > 160) & (yy < 225) & (xx > 312) & (xx < 440) & (r.max(2) < 185); r[l] = peau
h = (yy > 70) & (yy < 135) & (xx > 285) & (xx < 450) & (r.max(2) > 95) & (r.max(2) - r.min(2) < 32); r[h] = r[h] * .55 + 235 * .45
c = (yy > 310) & (yy < 540) & (xx > 345) & (xx < 415) & (r[..., 2] - r[..., 1] > 8); r[c] = r[c].mean(1, keepdims=True) * 1.9
cs = (yy > 270) & (yy < 600) & (xx > 125) & (xx < 655) & (r[..., 0] - r[..., 2] > 5) & (r.max(2) < 110); r[cs] = r[cs].mean(1, keepdims=True) * .72
o[315:415, 300:400] = r.clip(0, 255).astype(np.uint8)
for x in (355, 408): cv2.line(o, (300 + x // 7 - 1, 315 + 190 // 7), (300 + x // 7 + 1, 315 + 190 // 7), (45, 45, 55), 1)
cv2.imwrite(f, o)
