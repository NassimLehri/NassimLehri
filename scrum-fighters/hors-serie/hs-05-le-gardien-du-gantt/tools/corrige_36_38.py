"""36 et 38 : manches de laine grise → manches de chemise blanche (gilet sans manches, comme sur 32 à 34 et 39).
37 : la feuille devient le même planning que sur la 36 (barre prolongée au crayon, case vide en bas). À lancer une seule fois après installation."""
import glob, cv2, numpy as np
lis = lambda n: cv2.imread(glob.glob(f'images/{n}_*')[0])
ecris = lambda n, a: cv2.imwrite(glob.glob(f'images/{n}_*')[0], np.clip(a, 0, 255).astype(np.uint8))
flou = lambda m, s: cv2.GaussianBlur(m.astype(np.float32), (0, 0), s)
def poly(a, *P):
    m = np.zeros(a.shape[:2], np.uint8)
    for p in P: cv2.fillPoly(m, [np.array(p)], 1)
    return m
def chemise(a, P, seuil, clair, ombre, lmax=152):
    p = poly(a, *P); L = a.mean(2); sat = a.max(2).astype(int) - a.min(2)
    m = ((p > 0) & (L < lmax) & (sat < 62)).astype(np.uint8); m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)) & p
    R = cv2.copyMakeBorder(m, 30, 30, 30, 30, cv2.BORDER_REPLICATE); n, lab, st, _ = cv2.connectedComponentsWithStats(R); R = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 4000]); R = (flou(R, 3.5) > .42).astype(np.uint8); m = R[30:-30, 30:-30]  # contour lissé
    q = L.copy(); q[m == 0] = 255; q = cv2.erode(q, np.ones((1, 1))); lisse = cv2.medianBlur(np.where(m > 0, L, seuil + 12).astype(np.uint8), 21); lisse = cv2.medianBlur(lisse, 15)
    t = flou(lisse > seuil, 1.2)[..., None]; out = np.array(clair) * t + np.array(ombre) * (1 - t)
    k = flou(m, .7)[..., None]; a = a * (1 - k) + out * k
    e = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)); tr = flou((cv2.dilate(R, e, iterations=2) - cv2.erode(R, e))[30:-30, 30:-30], .7)[..., None].clip(0, 1); return a * (1 - tr) + np.array([30, 27, 28]) * tr  # trait d'encre
def pli(a, pts, e=2):  # quelques plis de tissu à l'encre
    k = np.zeros(a.shape[:2], np.uint8); t = np.linspace(0, 1, 30)[:, None]; p = [np.array(x, float) for x in pts]; c = (1 - t) ** 2 * p[0] + 2 * t * (1 - t) * p[1] + t ** 2 * p[2]
    cv2.polylines(k, [np.round(c * 16).astype(int)], False, 255, e, cv2.LINE_AA, 4); k = (flou(k, .5) / 255. * .75)[..., None]; return a * (1 - k) + np.array([62, 58, 62]) * k
if __name__ == '__main__':
    o36 = lis('36'); g, d = [(566, 42), (572, 30), (592, 15), (622, 0), (926, 0), (870, 50), (810, 92), (750, 121), (654, 148), (657, 120), (640, 80), (612, 45), (590, 36)], [(1136, 184), (1150, 165), (1195, 140), (1215, 105), (1245, 95), (1275, 62), (1290, 57), (1287, 40), (1305, 25), (1344, 3), (1344, 262), (1300, 290), (1283, 289), (1255, 314), (1235, 327), (1200, 325), (1228, 300), (1232, 250), (1212, 215), (1180, 185), (1155, 177)]
    a = chemise(o36.astype(np.float32), [g, d], 96, (222, 233, 238), (196, 200, 206), 176)
    for p in ([(715, 125), (722, 70), (690, 18)], [(845, 0), (870, 20), (905, 18)], [(1300, 285), (1306, 215), (1268, 140)], [(1290, 100), (1320, 85), (1344, 96)]): a = pli(a, p)
    ecris('36', a)
    b = lis('38').astype(np.float32); m = [(1030, 512), (1050, 494), (1160, 497), (1200, 481), (1245, 492), (1300, 478), (1326, 482), (1344, 490), (1344, 735), (1290, 728), (1210, 726), (1165, 711), (1055, 708), (1040, 685), (1062, 682), (1078, 650), (1085, 600), (1083, 560), (1071, 520), (1055, 508)]
    b = chemise(b, [m], 100, (222, 233, 238), (196, 198, 202))
    for p in ([(1185, 510), (1212, 590), (1180, 700)], [(1255, 510), (1300, 530), (1328, 570)], [(1205, 545), (1222, 575), (1220, 612)]): b = pli(b, p)
    ecris('38', b)
    c = lis('37').astype(np.float32); z = poly(c, [(343, 449), (480, 460), (597, 456), (642, 578), (628, 584), (606, 591), (591, 599), (589, 612), (594, 620), (587, 628), (588, 640), (600, 661), (455, 661), (452, 650), (463, 632), (463, 622), (456, 615), (457, 604), (446, 596), (424, 584), (425, 570), (415, 559), (396, 549), (376, 541)])
    papier = cv2.morphologyEx(c, cv2.MORPH_CLOSE, np.ones((17, 17), np.uint8)); papier = flou(papier, 3); f = o36.astype(np.float32); base = flou(cv2.morphologyEx(f, cv2.MORPH_CLOSE, np.ones((41, 41), np.uint8)), 4)
    H = cv2.getPerspectiveTransform(np.float32([(322, 247), (877, 142), (1024, 464), (430, 602)]), np.float32([(348, 454), (592, 462), (662, 641), (430, 627)]))
    f = cv2.GaussianBlur(f, (0, 0), .9); q = np.clip(f / base, 0, 1); l = q.mean(2, keepdims=True); w = np.clip((.95 - l) / .06, 0, 1); q = 1 - (1 - q) * w
    r = cv2.warpPerspective(q, H, (c.shape[1], c.shape[0]), flags=cv2.INTER_AREA, borderValue=(1, 1, 1)) ** 1.35; k = flou(z, 1.)[..., None]; ecris('37', c * (1 - k) + papier * r * k)
