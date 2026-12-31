"""Image 39 : les collègues d'Inès ne doivent ressembler ni à Jo jeune (chemise orange) ni à Nadia (sweat moutarde)."""
import cv2, numpy as np
f = 'images/39_Ines_douze_ans_apres.png'; im = cv2.imread(f); h = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(int); o = im.astype(np.float32)
def zone(P): m = np.zeros(im.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(P)], 1); return m > 0
def teinte(z, sel, hue, sat, val):
    global o
    m = cv2.morphologyEx((z & sel).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)); n, L, st, _ = cv2.connectedComponentsWithStats(m); m = np.isin(L, [i for i in range(1, n) if st[i, 4] > 25])
    a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), .7)[..., None]
    c = h.copy(); c[..., 0] = hue; c[..., 1] = (c[..., 1] * sat).clip(0, 255); c[..., 2] = (c[..., 2] * val).clip(0, 255)
    o = o * (1 - a) + cv2.cvtColor(c.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32) * a
H, Sa, V = h[..., 0], h[..., 1], h[..., 2]
C = lambda P: [(130 + x / 3.448, 240 + y / 3.448) for x, y in P]
chaud = im[..., 2].astype(int) - im[..., 0] > 22
for P in ([(393,515),(425,398),(540,328),(592,295),(600,370),(622,420),(622,600),(616,945),(598,966),(552,942),(505,860),(465,790),(500,745),(545,690),(552,610),(522,540),(480,522)],
          [(686,325),(755,358),(812,393),(838,480),(868,592),(795,637),(807,780),(822,935),(752,966),(736,900),(720,780),(710,560),(703,420),(686,370)]):
    teinte(zone(C(P)), chaud, 112, .5, .8)
for P in ([(110,1172),(148,960),(186,850),(203,780),(270,748),(300,757),(343,880),(352,905),(350,1080),(405,900),(430,832),(460,795),(497,870),(562,1000),(657,1080),(650,1098),(612,1135),(590,1115),(480,1113),(455,1150),(460,1174),(330,1196),(230,1182)], [(98,1290),(240,1308),(160,1360),(115,1352)]):
    teinte(zone(C(P)), chaud, 172, .55, .98)
teinte(zone(C([(393,505),(480,512),(530,540),(565,610),(560,740),(515,765),(505,700),(520,640),(495,570),(430,528),(393,530)])), chaud & (V > 112) & (Sa > 118), 112, .5, .8)
z = zone([(280,245),(368,245),(368,300),(345,312),(300,312),(280,300)]) & (V < 95)
a = cv2.GaussianBlur(z.astype(np.float32), (0, 0), .7)[..., None]; o = o * (1 - a) + (o * np.array([.75, 1.0, 1.35]) + np.array([12, 26, 46])) * a
cv2.imwrite(f, o.clip(0, 255).astype(np.uint8))
