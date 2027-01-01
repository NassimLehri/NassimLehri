"""Corrections locales des images reçues. À lancer une fois après installation (images 09, 11, 13, 15)."""
import glob, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
Q = 6
def op(n): p = glob.glob(f'images/{n}_*.png')[0]; return p, Image.open(p).convert('RGB')
class Zone:  # dessin lissé dans une petite zone, agrandie Q fois
    def __init__(s, im, b): s.im, s.b = im, b; s.c = im.crop(b).resize(((b[2] - b[0]) * Q, (b[3] - b[1]) * Q), 3); s.o = s.c.copy(); s.d = ImageDraw.Draw(s.c)
    def P(s, pts): return [((x - s.b[0]) * Q, (y - s.b[1]) * Q) for x, y in pts]
    def poly(s, pts, col): s.d.polygon(s.P(pts), fill=col)
    def line(s, pts, col, w): s.d.line(s.P(pts), fill=col, width=int(w * Q), joint='curve')
    def pose(s):  # seuls les pixels dessinés changent
        m = Image.fromarray(((np.abs(np.array(s.c).astype(int) - np.array(s.o)).max(2) > 2) * 255).astype(np.uint8)).resize((s.b[2] - s.b[0], s.b[3] - s.b[1]), Image.LANCZOS)
        s.im.paste(s.c.resize(m.size, Image.LANCZOS), s.b[:2], m)
if __name__ == '__main__':
    p, im = op('13'); z = Zone(im, (790, 490, 910, 550))                 # troisième main sous la pile
    f, m = im.getpixel((850, 533)), im.getpixel((806, 524))
    z.poly([(812, 511.2), (874, 515.8), (874, 524), (862, 529), (820, 529), (815, 523)], f)
    z.poly([(809, 511), (829.5, 512.4), (820, 526), (809, 524)], m); z.line([(829.5, 512.4), (819, 526)], (28, 28, 32), 1.3); z.pose(); im.save(p)
    p, im = op('09'); z = Zone(im, (450, 215, 580, 300))                 # Delorme n'a pas de moustache (image 08)
    peau = im.getpixel((492, 280)); omb = tuple(int(v * k) for v, k in zip(peau, (.9, .84, .8))); tr = (70, 44, 34)
    z.poly([(475.6, 277), (477, 270), (481, 260), (488, 253), (498, 249.5), (507, 249.3), (513, 252.2), (520, 256.5), (528, 258.6), (537, 257.4), (541.5, 253), (545, 255), (549, 263), (550, 280), (546, 282.5), (538, 282.5), (528, 281), (500, 281), (478, 281)], peau)
    z.poly([(514, 253.2), (520, 257), (528, 259.2), (537, 258), (541, 254.5), (538, 262), (530, 265), (521, 262)], omb)
    z.line([(499, 250), (489, 259), (485, 270), (486, 277)], tr, .9); z.line([(547, 258), (549.6, 266), (549, 279)], tr, .9); z.pose(); im.save(p)
    p, im = op('15'); a = np.array(im); m = np.zeros(a.shape[:2], np.uint8)   # faux texte sur la manche
    for q in ([(372, 573), (388, 564.5), (393, 567), (390, 573), (374, 579)], [(380, 584), (397, 579), (399, 583), (383, 590)]): cv2.fillPoly(m, [np.array(q, np.int32)], 255)
    Image.fromarray(cv2.inpaint(a, m, 4, cv2.INPAINT_TELEA)).save(p)
    for n in ('11', '15'):                                                 # le cadre de droite ressemblait à Gérard : barbe blanche, cheveux blancs, cravate bleue
        p, im = op(n); a = np.array(im); h = cv2.cvtColor(a, cv2.COLOR_RGB2HSV); r = np.zeros(a.shape[:2], bool); r[460:700, 1090:1235] = True
        t = r & ((h[..., 0] > 160) | (h[..., 0] < 4)) & (h[..., 1] > 50) & (h[..., 2] < 150); t = r & (cv2.morphologyEx(t.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7))) > 0) & (h[..., 2] < 150) & ((h[..., 0] > 140) | (h[..., 0] < 20)); h[..., 0][t] = 108; h[..., 1][t] = np.clip(h[..., 1][t] * 1.15, 0, 255)
        c = np.zeros(a.shape[:2], bool); c[300:428, 1205:1318] = True; c &= (h[..., 1] < 32) & (h[..., 2] > 95); a2 = cv2.cvtColor(h, cv2.COLOR_HSV2RGB).astype(float)
        a2[c] = a2[c] * .55 + np.array([250, 250, 246]) * .45; im = Image.fromarray(a2.astype(np.uint8)); z = Zone(im, (1180, 380, 1290, 460))
        B, O, T = (218, 219, 217), (182, 186, 189), (52, 48, 48)
        z.poly([(1250, 391), (1257, 396), (1258, 408), (1256, 424), (1252, 434), (1240, 441), (1222, 446.5), (1206, 446), (1198, 440), (1196, 428), (1203, 428), (1211, 424), (1217, 417), (1214, 411), (1222, 413), (1232, 408), (1242, 399)], B)
        z.poly([(1256, 412), (1256, 424), (1252, 434), (1240, 441), (1222, 446.5), (1206, 446), (1216, 441), (1234, 434), (1246, 424)], O)
        z.poly([(1194.5, 413.5), (1201, 407.5), (1209, 407.5), (1217, 414), (1221, 424), (1214, 423), (1207, 418)], B)
        z.line([(1194.5, 413.5), (1201, 407.5), (1209, 407.5), (1217, 414), (1221, 424), (1214, 423), (1207, 418), (1194.5, 413.5)], T, .7)
        z.line([(1196, 428), (1198, 440), (1206, 446), (1222, 446.5), (1240, 441), (1252, 434), (1256.5, 422)], T, 1.2)
        for x, y, dx, dy in ((1204, 432, 2, 7), (1213, 430, 2, 8), (1224, 424, 1, 9), (1235, 418, 0, 9), (1246, 406, 0, 9), (1228, 412, -2, 6), (1240, 430, -3, 6)): z.line([(x, y), (x + dx, y + dy)], (150, 152, 154), .8)
        z.pose(); im.save(p)
    p, im = op('30'); a = np.array(im); h = cv2.cvtColor(a, cv2.COLOR_RGB2HSV); m = np.zeros(a.shape[:2], np.uint8)   # chemise de Marco : bleu clair, comme sur la 29
    cv2.fillPoly(m, [np.array([(1006, 492), (1011, 440), (1021, 386), (1035, 367), (1066, 351), (1092, 348), (1099, 318), (1130, 350), (1190, 303), (1198, 345), (1245, 352), (1290, 372), (1330, 460), (1330, 625), (1235, 625), (1215, 400), (1180, 400), (1115, 472), (1100, 472), (1062, 420), (1050, 510)], np.int32)], 255)
    k = (m > 0) & (h[..., 1] < 45) & (h[..., 2] > 95); k = cv2.GaussianBlur(k.astype(np.float32), (0, 0), .7)[..., None]
    Image.fromarray((a * (1 - k) + a * np.array([.80, .885, .99]) * k).clip(0, 255).astype(np.uint8)).save(p)
