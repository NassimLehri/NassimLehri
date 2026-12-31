"""24 : l'homme assis à droite ressemblait trop à Gérard (cheveux grisonnants, cravate bleu gris). 25 : barres du planning encadré aux mêmes couleurs que sur la 24. À lancer une seule fois après installation."""
import glob, cv2, numpy as np
def teinte(a, m, bgr, k=1., s=.8):
    m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), s)[..., None]; L = a.mean(2, keepdims=True); return a * (1 - m) + (L * np.array(bgr) * k).clip(0, 255) * m
poly = lambda a, p: cv2.fillPoly(np.zeros(a.shape[:2], np.uint8), [np.array(p)], 1) > 0
f = glob.glob('images/24_*')[0]; a = cv2.imread(f).astype(np.float32); b, g, r = a[..., 0], a[..., 1], a[..., 2]
z = poly(a, [[1135, 488], [1178, 480], [1186, 520], [1165, 576], [1140, 572]]); a = teinte(a, z & (r > g * 1.35), [1.18, 1.0, .88], 1.1)
z = poly(a, [[1141, 402], [1149, 383], [1165, 375], [1186, 375], [1202, 385], [1213, 400], [1214, 416], [1208, 436], [1201, 428], [1197, 413], [1192, 398], [1169, 392], [1150, 398]]); lum = a.mean(2)
q = z & (lum < 125) & (r - b < 45); q = cv2.GaussianBlur(q.astype(np.float32), (0, 0), .8)[..., None]; L = a.mean(2, keepdims=True); k = np.clip((L - 28) / 30, 0, 1)
a = a * (1 - q) + (L * (1 - k) + (L * 1.25 + 52) * np.array([1.03, 1.0, .98]) * k) * q
cv2.imwrite(f, a.clip(0, 255).astype(np.uint8))
f = glob.glob('images/25_*')[0]; a = cv2.imread(f).astype(np.float32); bl, ja, ve, ro = [1.22, .98, .74], [.66, 1.06, 1.2], [.96, 1.1, .86], [.9, .86, 1.2]
B = [([984, 218], [1025, 230], ja), ([1004, 230], [1076, 252], ve), ([1031, 249], [1110, 270], ro), ([1085, 310], [1149, 327], ro), ([1119, 334], [1168, 349], ja), ([1141, 358], [1197, 374], bl)]
for (x0, y0), (x1, y1), c in B:
    m = np.zeros(a.shape[:2], bool); m[y0:y1, x0:x1] = True; lum = a.mean(2); bar = (m & (lum < 165)).astype(np.uint8); bar = cv2.morphologyEx(bar, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)) > 0
    a = teinte(a, bar, c, .97)
cv2.imwrite(f, a.clip(0, 255).astype(np.uint8))
