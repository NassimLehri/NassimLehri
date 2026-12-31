"""Images 16 à 28, à lancer une seule fois après installation :
noir et blanc strict (22 et 23 : seul le vert de l'écran reste), 24 : troisième bras retiré, 26 : tasse brune assombrie, 22 : fausse marque effacée."""
import glob, cv2, numpy as np
P = lambda n: glob.glob(f'images/{n}_*')[0]
poly = lambda sh, p: cv2.fillPoly(np.zeros(sh[:2], np.uint8), [np.array(p, np.int32)], 255)
for n in ('16', '17', '18', '24', '25', '26', '27', '28'):
    a = cv2.imread(P(n)); cv2.imwrite(P(n), cv2.cvtColor(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR))
for n in ('22', '23'):
    a = cv2.imread(P(n)).astype(np.float32); g = cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None]
    v = np.clip((a[..., 1] - np.maximum(a[..., 0], a[..., 2]) - 1) / 5, 0, 1); v = cv2.GaussianBlur(v, (0, 0), 2)[..., None]
    o = (a * v + g * (1 - v)).astype(np.uint8)
    if n == '22': o = cv2.inpaint(o, poly(o.shape, [(292, 438), (324, 433), (324, 442), (293, 448)]), 4, cv2.INPAINT_TELEA)
    cv2.imwrite(P(n), o)

# 24 : le bras droit pend déjà ; on efface la main posée sur le cadre et on redessine ce qu'elle cachait
f = P('24'); a = cv2.imread(f, 0); b = a.astype(np.float32).copy(); rng = np.random.default_rng(3)
b[330:362, 736:762] = np.median(a[318:326, 735:755]); b[362:425, 743:762] = np.median(a[400:408, 748:758])
b[357:366, 738:750] = a[357:366, 736:737]; b[362:364, 748:762] = 150
yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]; r = (slice(364, 424), slice(674, 744))
b[r] = np.interp(xx[r], [674, 700, 738], [135, 118, 100]); b[366:369, 674:744] = 60; b[364:366, 674:744] = 80
b[416:419, 700:739] = 60; b[419:423, 674:743] = 105; b[422:424, 674:744] = 30; b[369:419, 737:739] = 62; b[368:422, 739:742] = 105; b[364:424, 741:744] = 28
b[424:432, 674:702] = np.median(a[425:428, 718:740])
im = b.astype(np.uint8); cv2.fillPoly(im, [np.array([(676, 446), (677, 428), (688, 427), (695, 432), (699, 446)])], 78); cv2.polylines(im, [np.array([(676, 429), (688, 427), (694, 431), (697, 438)])], False, 25, 2, cv2.LINE_AA); b = im.astype(np.float32)
hi, lo = a[306:324, 760:792].mean(0), a[388:415, 760:792].mean(0)
for y in range(322, 390): t = np.clip((y - 322) / 66, 0, 1); b[y, 760:792] = hi * (1 - t) + lo * t
b = cv2.GaussianBlur(b, (0, 0), .7) + cv2.GaussianBlur(rng.normal(0, 5, a.shape).astype(np.float32), (0, 0), .8)
m = poly(a.shape, [(676.5, 387), (675, 384), (685, 384), (700, 384), (722, 375), (732, 368), (738, 357), (745, 338), (760, 325), (772, 334), (780, 330), (786, 334), (786, 345), (775, 354), (768, 368), (763, 385), (754, 395), (742, 398), (722, 410), (697, 428), (694, 434), (687, 438), (680, 440), (680, 414), (677, 403)])
m = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), np.uint8)), (0, 0), .6) / 255.
o = np.clip(a * (1 - m) + b * m, 0, 255).astype(np.uint8)
cv2.polylines(o, [np.array([(674, 383), (675, 395), (676, 403), (680, 413), (679, 425), (679, 441)])], False, 15, 2, cv2.LINE_AA)
cv2.imwrite(f, cv2.cvtColor(o, cv2.COLOR_GRAY2BGR))

# 26 : la tasse d'Okabe est brune (foncée en noir et blanc)
f = P('26'); a = cv2.imread(f).astype(np.float32)
m = poly(a.shape, [(1032, 580), (1040, 573), (1080, 571), (1118, 574), (1125, 582), (1124, 640), (1113, 660), (1106, 670), (1080, 673), (1052, 670), (1046, 661), (1035, 645)])
m = cv2.GaussianBlur(m, (0, 0), 1)[..., None] / 255.
cv2.imwrite(f, (a * (1 - m) + a * .58 * m).astype(np.uint8))
