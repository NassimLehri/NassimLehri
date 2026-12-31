"""Image 08 : chemise de Jo ramenée à l'orange. Image 10 : cadrage resserré pour sortir la manche noire."""
import cv2, numpy as np, glob
f = glob.glob('images/08_*')[0]; im = cv2.imread(f)
h = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(int); r = np.zeros(im.shape[:2], bool); r[190:645, 155:500] = True
m = (r & ((h[..., 0] < 10) | (h[..., 0] > 174)) & (h[..., 1] > 135) & (h[..., 2] > 85)).astype(np.uint8)
m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)); n, L, st, _ = cv2.connectedComponentsWithStats(m)
m = np.isin(L, [i for i in range(1, n) if st[i, 4] > 150]).astype(np.float32); a = cv2.GaussianBlur(m, (0, 0), .7)[..., None]
o = h.copy(); o[..., 0] = (o[..., 0] + 5) % 180; o[..., 2] = (o[..., 2] * 1.08).clip(0, 255)
c = cv2.cvtColor(o.astype(np.uint8), cv2.COLOR_HSV2BGR)
cv2.imwrite(f, (im * (1 - a) + c * a).astype(np.uint8))
f = glob.glob('images/10_*')[0]; im = cv2.imread(f)
cv2.imwrite(f, cv2.resize(im[160:736, 92:1116], (1344, 756), interpolation=cv2.INTER_LANCZOS4))
