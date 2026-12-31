"""Image 02 (plan 2) : gros plan sur la nouvelle PO, tiré de l'image 01 ; son voisin passe flou à l'arrière-plan.
À relancer si l'image 01 est retouchée : python3 tools/plan2_nouvelle_po.py"""
import os, glob, cv2, numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'images')
im = cv2.imread(glob.glob(D + '/01_*.png')[0]); H, W = im.shape[:2]
k = W / 1376
w = int(500 * k); h = int(w * 9 / 16); x0 = W - w; y0 = int(168 * k)
c = cv2.resize(im[y0:y0 + h, x0:], (1920, 1080), interpolation=cv2.INTER_LANCZOS4)
f = 1920 / 500
# silhouette approximative, affinée par GrabCut
P = [(1190,184),(1130,200),(1092,235),(1068,290),(1080,325),(1085,352),(1097,378),(1120,408),(1160,415),(1186,435),(1160,455),(1376,455),(1376,440),(1290,415),(1316,370),(1304,290),(1265,215)]
P = np.int32([((x - 876) * f, (y - 168) * f) for x, y in P])
s = np.zeros((1080, 1920), np.uint8); cv2.fillPoly(s, [P], 1)
K = lambda n: np.ones((n, n), np.uint8)
m = np.where(cv2.erode(s, K(41)) > 0, 1, np.where(cv2.dilate(s, K(41)) > 0, 3 - s * 0, 0)).astype(np.uint8)
m[(m == 3) & (s == 0)] = 2
cv2.grabCut(cv2.bilateralFilter(c, 7, 30, 7), m, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
a = ((m == 1) | (m == 3)).astype(np.uint8)
n, L, st, _ = cv2.connectedComponentsWithStats(a); a = (L == 1 + st[1:, 4].argmax()).astype(np.uint8)
a = cv2.morphologyEx(cv2.morphologyEx(a, cv2.MORPH_CLOSE, K(15)), cv2.MORPH_OPEN, K(9))
# restes clairs du décor entre les mèches et devant le front
clair = ((c.min(2) > 105) & (c.max(2).astype(int) - c.min(2) < 45)).astype(np.uint8)
z = np.zeros_like(a); z[690:912, 1540:1668] = 1; z = z & clair
cv2.fillPoly(z, [np.int32([(782, 536), (846, 588), (855, 634), (820, 706), (775, 706)])], 1)
a[cv2.dilate(z, K(7)) > 0] = 0
n, L, st, _ = cv2.connectedComponentsWithStats(a); a = (L == 1 + st[1:, 4].argmax()).astype(np.uint8)
a = cv2.GaussianBlur(cv2.dilate(a, K(3)).astype(np.float32), (0, 0), 2.5)[..., None]
# fond : on efface d'abord la silhouette (flou normalisé) pour éviter un halo sombre autour d'elle
b = 1 - cv2.dilate((a[..., 0] > .02).astype(np.float32), K(9)); g = lambda x, r=26: cv2.GaussianBlur(x, (0, 0), r)
bg = g(c.astype(np.float32) * b[..., None]) / (g(b)[..., None] + 1e-3)
fg = c.astype(np.float32); fg = np.clip(fg + .9 * (fg - cv2.GaussianBlur(fg, (0, 0), 3)), 0, 255)
o = fg * a + bg * (1 - a)
cv2.imwrite(D + '/02_Nouvelle_PO.png', np.clip(o, 0, 255).astype(np.uint8))
