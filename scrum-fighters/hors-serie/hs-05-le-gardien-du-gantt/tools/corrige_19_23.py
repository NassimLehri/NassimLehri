"""19 : second véhicule, point bleu et emblème effacés (une seule ambulance). 23 : gribouillis effacé, la ligne reste vide pour le nom ajouté au montage. À lancer une seule fois après installation."""
import glob, cv2, numpy as np
f = glob.glob('images/19_*')[0]; a = cv2.imread(f)
def colle(a, dst, src, w, h):  # recopie un morceau voisin, bords fondus
    m = np.zeros((h, w), np.float32); m[8:-8, 8:-8] = 1; m = cv2.GaussianBlur(m, (0, 0), 4)[..., None]; x, y = dst; u, v = src
    a[y:y+h, x:x+w] = (a[y:y+h, x:x+w] * (1 - m) + a[v:v+h, u:u+w].copy() * m).astype(np.uint8)
colle(a, (250, 345), (303, 345), 48, 80); colle(a, (566, 340), (632, 345), 44, 42)
m = np.zeros(a.shape[:2], np.uint8); cv2.ellipse(m, (430, 357), (8, 14), 0, 0, 360, 255, -1); a = cv2.inpaint(a, m, 5, cv2.INPAINT_TELEA)
q = np.zeros(a.shape[:2], np.float32); cv2.rectangle(q, (236, 345), (312, 470), 1, -1); cv2.rectangle(q, (560, 335), (608, 385), 1, -1); q = cv2.GaussianBlur(q, (0, 0), 7)[..., None]; d = a.astype(np.float32); t = d.copy()
t[..., 0] = np.minimum(d[..., 0], d[..., 1] * 1.18 + 4); t[..., 2] = np.minimum(d[..., 2], d[..., 1] * .95); a = (d * (1 - q) + t * q).astype(np.uint8); cv2.imwrite(f, a)  # reflets bleus sans source
f = glob.glob('images/23_*')[0]; a = cv2.imread(f); z = np.zeros(a.shape[:2], np.uint8)
cv2.fillPoly(z, [np.array([[362, 538], [500, 490], [640, 436], [719, 416], [721, 434], [640, 462], [500, 512], [385, 557], [362, 556]])], 1)
m = cv2.dilate(((a.max(2) < 165) & (z > 0)).astype(np.uint8) * 255, np.ones((5, 5), np.uint8)); 
a = cv2.inpaint(a, m, 4, cv2.INPAINT_TELEA); 
for p0, p1, e in (((346.7, 558.5), (722, 424.4), 1), ((419.5, 514), (437, 543), 1)):  # lignes du formulaire retracées
    k = np.zeros(a.shape[:2], np.uint8); cv2.line(k, *[tuple(int(round(v * 16)) for v in p) for p in (p0, p1)], 255, e, cv2.LINE_AA, 4); k = (k / 255. * .8)[..., None]; a = (a * (1 - k) + np.array([88, 96, 100]) * k).astype(np.uint8)
cv2.imwrite(f, a)
