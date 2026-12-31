"""Le même planning partout : celui du cadre (24, 25, 03). 02 : planning dans le cadre vide. 36 et 37 : même planning, barre bleue prolongée au crayon, case vide en bas.
05 : pied nu sous la table → chaussure. À lancer une seule fois, après corrige_36_38.py."""
import glob, cv2, numpy as np
nom = lambda n: glob.glob(f'images/{n}_*')[0]; lis = lambda n: cv2.imread(nom(n)).astype(np.float32); ecris = lambda n, a: cv2.imwrite(nom(n), a.clip(0, 255).astype(np.uint8))
flou = lambda m, s: cv2.GaussianBlur(m.astype(np.float32), (0, 0), s)
W, H, M = 1600, 1000, 200   # grille WxH, marge M autour
def poly(a, *P):
    m = np.zeros(a.shape[:2], np.uint8)
    for p in P: cv2.fillPoly(m, [np.array(p)], 1)
    return m
def planning(e, crayon, case):  # dessin sur blanc, à multiplier ; e = épaisseur des traits
    a = np.full((H + 2 * M, W + 2 * M, 3), 255, np.uint8); q = lambda u, v: (int(M + u * W), int(M + v * H)); t = (118, 122, 126); f = (70, 72, 78)
    cv2.rectangle(a, q(0, 0), q(1, .085), (206, 204, 200), -1); cv2.rectangle(a, q(0, 0), q(.05, 1), (206, 204, 200), -1)
    for i in range(12): cv2.line(a, q(.05 + i * .0792, 0), q(.05 + i * .0792, 1), t, e, cv2.LINE_AA)
    cv2.line(a, q(0, .085), q(1, .085), t, e, cv2.LINE_AA); cv2.rectangle(a, q(0, 0), q(1, 1), f, e + 1, cv2.LINE_AA)
    B, J, V, R = (196, 158, 118), (112, 190, 232), (142, 190, 146), (138, 132, 218)
    for u, w, v, c in ((.07, .35, .17, B), (.15, .34, .29, J), (.255, .547, .40, V), (.38, .667, .52, R), (.533, .889, .69, B), (.622, .827, .81, R), (.74, .97, .92, J)):
        cv2.rectangle(a, q(u, v - .036), q(w, v + .036), c, -1); cv2.rectangle(a, q(u, v - .036), q(w, v + .036), (66, 62, 62), e + 1, cv2.LINE_AA)
    if crayon:
        z = np.zeros(a.shape[:2], np.uint8); cv2.rectangle(z, q(.889, .69 - .036), q(.984, .69 + .036), 255, -1); h = np.full(a.shape, 200, np.uint8); r = np.random.default_rng(5)
        for x in range(int(M + .8 * W), int(M + 1.06 * W), 9): cv2.line(h, (x + int(r.integers(-3, 4)), q(0, .74)[1]), (x + 40 + int(r.integers(-3, 4)), q(0, .64)[1]), (78, 78, 82), 4, cv2.LINE_AA)
        a[z > 0] = h[z > 0]; cv2.rectangle(a, q(.889, .69 - .036), q(.984, .69 + .036), (62, 62, 66), e + 1, cv2.LINE_AA)
    if case: cv2.rectangle(a, q(.07, 1.045), q(.48, 1.125), f, e, cv2.LINE_AA)
    return a
def pose(a, d, coins, force=1.):
    h = cv2.getPerspectiveTransform(np.float32([(M, M), (M + W, M), (M + W, M + H), (M, M + H)]), np.float32(coins)); k = 4; S = np.diag([k, k, 1.]).astype(np.float64)
    w = cv2.warpPerspective(d, S @ h, (a.shape[1] * k, a.shape[0] * k), flags=cv2.INTER_AREA, borderValue=(255, 255, 255)); w = cv2.resize(w, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    return a * (1 - force * (1 - w))
def nettoie(a, z, n):
    p = flou(cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((n, n), np.uint8)), n / 5); k = flou(z, 1.2)[..., None]; return a * (1 - k) + p * k
if __name__ == '__main__':
    a = lis('02'); ecris('02', pose(a, planning(7, False, False), [(516, 660.5), (650, 671.5), (579, 700.5), (441, 686)], .9))
    a = lis('36'); z = poly(a, [(312, 243), (590, 190), (620, 180), (880, 132), (962, 310), (958, 330), (1036, 470), (770, 540), (425, 612)]); a = nettoie(a, z, 27); ecris('36', pose(a, planning(3, True, False), [(322, 247), (877, 142), (1024, 464), (430, 602)], .92))
    a = lis('37'); z = poly(a, [(343, 449), (480, 460), (597, 456), (642, 578), (628, 584), (606, 591), (591, 599), (589, 612), (594, 620), (587, 628), (588, 640), (600, 661), (455, 661), (452, 650), (463, 632), (463, 622), (456, 615), (457, 604), (446, 596), (424, 584), (425, 570), (415, 559), (396, 549), (376, 541)])
    n = nettoie(a, z, 15); o = pose(n, planning(5, True, True), [(348, 454), (592, 462), (662, 641), (430, 627)], .85); k = flou(z, .8)[..., None]; ecris('37', a * (1 - k) + o * k)
    a = lis('05'); m = poly(a, [(500, 655), (512, 655), (540, 657), (538, 672), (526, 685), (522, 735), (516, 735), (500, 676)]) * ((a[..., 2] - a[..., 0] > 6) & (a.mean(2) > 40)); m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)); L = a.mean(2, keepdims=True); k = flou(m, .6)[..., None]; ecris('05', a * (1 - k) + (L * np.array([.36, .34, .36])) * k)
