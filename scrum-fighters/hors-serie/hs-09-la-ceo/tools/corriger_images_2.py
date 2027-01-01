"""Corrections locales des images 31 à 42. À lancer une fois après installation."""
import glob, numpy as np, cv2
from PIL import Image
def op(n): p = glob.glob(f'images/{n}_*.png')[0]; return p, np.array(Image.open(p).convert('RGB'))
def sv(p, a): Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(p)
def dans(a, pts): m = np.zeros(a.shape[:2], np.uint8); cv2.fillPoly(m, [np.array(pts, np.int32)], 255); return m > 0
def doux(k, s=.8): return cv2.GaussianBlur(k.astype(np.float32), (0, 0), s)[..., None]
def hsv(a): return cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_RGB2HSV)
def rideau(H, W):
    x = np.arange(W)[None, :] + 6 * np.sin(np.arange(H)[:, None] / 190); u = x / 74 + .5 * np.sin(x / 210)
    f = (u % 1); v = np.where(f < .18, .55, np.where(f < .5, .8, np.where(f < .78, 1.0, .72)))
    b = np.array([122, 34, 36.])[None, None] * v[..., None]
    b[(f < .022)] = (40, 14, 18)
    Y, X = np.mgrid[:H, :W]; g = np.exp(-(((X - 640) / 520) ** 2 + ((Y - 260) / 420) ** 2))[..., None]
    return b * (.62 + .62 * g) + np.array([46, 30, 8]) * g
if __name__ == '__main__':
    p, a = op('31'); m = dans(a, [(806, 541), (812, 536), (818, 541), (812, 552), (804, 552)]).astype(np.uint8)           # logo du portable
    sv(p, cv2.inpaint(a, cv2.dilate(m, np.ones((5, 5))), 4, cv2.INPAINT_TELEA))
    for n, c, v in (('35', [(1040, 490), (1055, 482), (1075, 482), (1096, 500), (1097, 575), (1040, 575)], 0), ('40', [(1040, 490), (1055, 482), (1075, 482), (1096, 500), (1097, 575), (1040, 575)], 0),
                    ('37', [(985, 560), (988, 520), (1030, 482), (1072, 482), (1108, 515), (1100, 545), (1056, 570), (1050, 605), (1055, 690), (1010, 690)], 0),
                    ('39', [(1222, 320), (1240, 302), (1262, 300), (1288, 312), (1300, 365), (1300, 400), (1225, 395)], 0)):   # sosie de Gérard : cravate bleue, veste brune
        p, a = op(n); h = hsv(a); z = dans(a, c)
        t = z & ((h[..., 0] > 165) | (h[..., 0] < 6)) & (h[..., 1] > 85) & (h[..., 2] < 185)
        if n == '37': t &= dans(a, [(1040, 482), (1078, 482), (1075, 560), (1035, 560)]) & ~dans(a, [(1078, 535), (1052, 560), (1100, 560)])
        else: t &= dans(a, {'35': [(1064, 500), (1070, 500), (1074, 520), (1070, 527), (1061, 508)], '39': [(1258, 311), (1265, 311), (1279, 367), (1263, 367), (1258, 330)], '40': [(0, 0), (1, 0), (0, 1)]}[n])
        j = z & (h[..., 2] > 42) & (h[..., 2] < 110) & (((h[..., 0] > 95) & (h[..., 0] < 170)) | (h[..., 1] < 45)) & ~t
        k = doux(t, .6); g = a.mean(2, keepdims=True); b = a * (1 - k) + g * np.array([.55, .9, 1.45]) * k
        k = doux(j, .6); sv(p, b * (1 - k) + g * np.array([1.5, 1.2, .9]) * k)
    p, a = op('38'); h = hsv(a)                                                                                              # le sosie de Kevin : cheveux noirs, chemise crème
    c = dans(a, [(600, 313), (604, 303), (612, 307), (616, 298), (613, 293), (620, 281), (630, 278), (648, 279), (645, 284), (665, 291), (657, 294), (665, 302), (670, 311), (664, 314), (667, 326), (667, 342), (657, 348), (656, 322), (652, 317), (644, 299), (633, 317), (634, 303), (621, 318), (618, 311), (611, 324), (606, 338), (601, 326)]) & (h[..., 2] < 200)
    k = doux(c, .7); g = a.mean(2, keepdims=True); b = a * (1 - k) + g * np.array([.42, .39, .42]) * k
    s = dans(a, [(590, 365), (615, 358), (660, 365), (700, 400), (700, 545), (615, 545), (598, 470)]) & (h[..., 0] > 95) & (h[..., 0] < 130) & (h[..., 2] > 110) & (h[..., 1] > 15)
    k = doux(s, .7); sv(p, b * (1 - k) + g * np.array([1.12, 1.03, .86]) * k)
    for n, c in (('41', [(570, 115), (790, 115), (790, 335), (740, 330), (570, 320)]), ('42', [(490, 40), (945, 40), (945, 460), (480, 460)])):   # auburn, comme sur les autres images
        p, a = op(n); h = hsv(a); r = dans(a, c) & (h[..., 0] < 13) & (h[..., 1] > 130)
        r = cv2.morphologyEx(r.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3))) > 0
        k = doux(r, .8); sv(p, a * (1 - k) + a * np.array([.83, .74, .76]) * k)
    p, a = op('36'); H, W = a.shape[:2]                                                                                      # le fond était la salle : rideau de scène à la place
    G = np.full((H, W), cv2.GC_BGD, np.uint8)
    corps = [(505, 262), (505, 180), (530, 110), (590, 72), (650, 72), (705, 110), (722, 200), (712, 262), (690, 285), (735, 330), (748, 392), (852, 388), (850, 430), (842, 520), (990, 522), (990, 545), (1080, 540), (1080, 575), (1064, 665), (1000, 672), (1000, 756), (465, 756), (450, 690), (448, 340), (470, 305), (545, 280)]
    surs = [(530, 240), (525, 180), (550, 125), (600, 92), (645, 90), (690, 125), (705, 200), (690, 250), (665, 285), (715, 335), (730, 385), (700, 440), (720, 545), (1055, 556), (1045, 655), (985, 665), (985, 756), (485, 756), (468, 680), (466, 350), (490, 322), (570, 285)]
    G[dans(a, corps)] = cv2.GC_PR_FGD; G[dans(a, surs)] = cv2.GC_FGD
    for q in ([(659, 275), (670, 274), (677, 266), (681, 262), (687, 271), (690, 262), (692, 306), (680, 302), (668, 296)], [(704, 244), (710, 250), (701, 257), (693, 257)], [(814, 526), (820, 518), (880, 518), (880, 533), (857, 530), (851, 533), (816, 553), (805, 553), (812, 540)], [(464, 562), (469, 569), (478, 573), (489, 574), (479, 600), (467, 640), (452, 648)]): G[dans(a, q)] = cv2.GC_BGD
    cv2.grabCut(a[..., ::-1].copy(), G, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    m = ((G == 1) | (G == 3)).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3)))
    n_, l, st, _ = cv2.connectedComponentsWithStats(m); m = (l == 1 + st[1:, 4].argmax())
    f = rideau(H, W); sol = dans(a, [(0, 706), (458, 645), (1060, 594), (1344, 578), (1344, 756), (0, 756)])
    f = np.where(sol[..., None], a, f); o = np.zeros((H, W), np.float32); cv2.polylines(o, [np.array([(0, 704), (458, 643), (1060, 592), (1344, 576)], np.int32)], False, 1, 16); o = cv2.GaussianBlur(o, (0, 0), 7)[..., None]
    f = f * (1 - .55 * o); k = doux(m, .9); sv(p, a * k + f * (1 - k))
