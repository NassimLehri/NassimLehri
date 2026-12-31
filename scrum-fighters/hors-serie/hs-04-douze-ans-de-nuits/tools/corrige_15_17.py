"""Image 15 : murs en bois, comme sur les images 16 et 17. Image 17 : cravate bordeaux de Gérard."""
import cv2, numpy as np, glob
f = glob.glob('images/15_*')[0]; im = cv2.imread(f); g = cv2.bilateralFilter(im, 7, 25, 5)
H, W = im.shape[:2]; zone = np.zeros((H, W), np.uint8)
cv2.fillPoly(zone, [np.int32([(388,98),(985,98),(990,102),(990,268),(1162,300),(1344,372),(1344,585),(1200,450),(960,340),(388,345)])], 1)
cv2.fillPoly(zone, [np.int32([(1019,152),(1076,143),(1076,282),(1019,275)])], 1)
m = np.zeros((H, W), np.uint8)
for x, y in [(450,150),(450,200),(700,140),(600,200),(560,200),(780,200),(930,150),(930,220),(500,220),(1005,295),(1050,200),(1100,340),(1115,340),(1230,340),(1300,400),(1270,390),(1330,440),(631,312),(714,317),(709,290),(710,300),(712,308),(712,322),(713,328),(449,252)]:
    if not zone[y, x]: continue
    ff = np.zeros((H + 2, W + 2), np.uint8); ff[1:-1, 1:-1] = 1 - zone
    cv2.floodFill(g.copy(), ff, (x, y), 0, (3,)*3, (3,)*3, 4 | cv2.FLOODFILL_MASK_ONLY | (2 << 8)); m |= (ff[1:-1, 1:-1] == 2).astype(np.uint8)
m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
ii = im.astype(int); sat = ii.max(2) - ii.min(2); val = ii.mean(2)
bord = (cv2.dilate(m, np.ones((7, 7), np.uint8)) > 0) & (zone > 0) & (sat < 42) & (val > 88) & (ii[..., 1] < np.maximum(ii[..., 0], ii[..., 2]) + 8)
bord[:112] = False
m0 = m.copy(); m = m | bord.astype(np.uint8)
a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), .5)[..., None]
v = im.mean(2, keepdims=True) / 165.; bois = np.array([66, 98, 136.]) * np.where(m0[..., None] > 0, .45 + .55 * v, v)
rng = np.random.default_rng(3); veine = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), sigmaX=1.2, sigmaY=40); bois *= 1 + .035 * (veine / veine.std())[..., None]
o = im * (1 - a) + bois * a
for x in (450, 603, 694, 785, 930):
    l = np.zeros((H, W), np.float32); cv2.line(l, (x, 112), (x, 345), .55, 1, cv2.LINE_AA); l *= m; o = o * (1 - l[..., None]) + np.array([40, 55, 75.]) * l[..., None]
l = np.zeros((H, W), np.float32); cv2.line(l, (388, 212), (985, 212), .55, 1); l *= m; o = o * (1 - l[..., None]) + np.array([40, 55, 75.]) * l[..., None]
cv2.imwrite(f, o.clip(0, 255).astype(np.uint8))
f = glob.glob('images/17_*')[0]; im = cv2.imread(f); t = np.zeros(im.shape[:2], np.uint8)
cv2.fillPoly(t, [np.int32([(1213,450),(1225,451),(1229,464),(1219,476),(1216,536),(1200,570),(1189,592),(1184,570),(1186,540),(1200,495),(1209,478),(1208,462)])], 1)
i = im.astype(np.float32); t &= ((i[..., 0] - i[..., 2]) > 6).astype(np.uint8); t &= (i.mean(2) < 125).astype(np.uint8); a = cv2.GaussianBlur(t.astype(np.float32), (0, 0), .6)[..., None]
cv2.imwrite(f, (i * (1 - a) + i.mean(2, keepdims=True) * np.array([.68, .5, 1.12]) * a).clip(0, 255).astype(np.uint8))
