"""01 : gilet sans manches (manches de chemise blanches), comme dans tout l'épisode. 10 : crayon jaune, comme sur les autres images. À lancer une seule fois."""
import glob, cv2, numpy as np
flou = lambda m, s: cv2.GaussianBlur(m.astype(np.float32), (0, 0), s)
def poly(a, *P):
    m = np.zeros(a.shape[:2], np.uint8)
    for p in P: cv2.fillPoly(m, [np.array(p)], 1)
    return m
def teinte(n, P, lo, hi, ombre, clair, sat, lmax):
    f = glob.glob(f'images/{n}_*')[0]; a = cv2.imread(f).astype(np.float32); s = flou(a[..., 1] - a[..., 2], 1.2) * 3 if n == '01' else a.max(2) - a.min(2); L = cv2.bilateralFilter(a.mean(2), 7, 30, 3); m = cv2.morphologyEx((poly(a, *P) * (s < sat) * (L < lmax)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) * 1.; m = m * np.clip((L - lo + 25) / 25, 0, 1)
    q = np.clip((L - lo) / (hi - lo), 0, 1)[..., None]; k = flou(m, .5)[..., None]; cv2.imwrite(f, (a * (1 - k) + (np.array(ombre, float) * (1 - q) + np.array(clair, float) * q) * k).clip(0, 255).astype(np.uint8))
if __name__ == '__main__':
    teinte('01', [[(1007, 243), (1009, 262), (1010, 322), (993, 336), (948, 322), (934, 292), (947, 273), (984, 295), (992, 272), (1001, 250)], [(1101, 246), (1118, 236), (1137, 272), (1142, 340), (1129, 380), (1120, 402), (1117, 414), (1097, 411), (1099, 330), (1097, 285), (1098, 262)]], 78, 138, (178, 180, 182), (226, 234, 238), 22, 200)
    teinte('10', [[(1182, 48), (1192, 76), (1205, 78), (936, 275), (888, 268)], [(797, 340), (853, 300), (856, 312), (868, 326), (818, 366)]], 38, 120, (34, 112, 178), (120, 206, 246), 45, 190)
