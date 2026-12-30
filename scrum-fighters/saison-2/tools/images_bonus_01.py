"""Prépare les images du bonus « La veille » : copies nettoyées et souvenirs en sépia. Usage : python3 images_bonus_01.py"""
import os, cv2, numpy as np
S2 = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = S2 + '/episode-07/images-reserve/'; O = S2 + '/bonus-01/images/'
rd = lambda f: cv2.resize(cv2.imread(f), (1344, 756), interpolation=cv2.INTER_AREA)
wr = lambda n, a: cv2.imwrite(O + n, np.clip(a, 0, 255).astype(np.uint8))
def soft(poly, s=1.2):
    m = np.zeros((756 * 4, 1344 * 4), np.uint8); cv2.fillPoly(m, [(np.array(poly) * 4).astype(int)], 255)
    return cv2.GaussianBlur(cv2.resize(m, (1344, 756), interpolation=cv2.INTER_AREA), (0, 0), s).astype(np.float32)[..., None] / 255
def sepia(a, froid=False):
    g = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None] / 255
    t = np.array([1.02, .97, .88] if froid else [.72, .92, 1.08], np.float32) * 255 * (g ** .95)
    o = a * .3 + t * .7; y, x = np.mgrid[0:756, 0:1344]; d = np.hypot((x - 672) / 672, (y - 378) / 378)[..., None]
    return o * (1 - .45 * np.clip(d - .75, 0, 1)) + 6
for n, f in {'01_Plante_coucher_soleil.png': 'Plante_fenetre_coucher_soleil', '02_Groupe_coucher_soleil.png': 'Groupe_coucher_soleil', '03_Groupe_au_revoir.png': 'Nuit_groupe_au_revoir',
             '05_Sofia_reflet.png': 'Nuit_Sofia_reflet', '13_Passerelle_dos.png': 'Nuit_Ren_Sofia_passerelle_dos', '14_Passerelle_face.png': 'Nuit_Ren_Sofia_passerelle_face',
             '15_Balustrade.png': 'Nuit_Ren_Sofia_balustrade_sacs'}.items(): wr(n, rd(R + f + '.jpg'))
# 04 : nuit un peu plus avancée
a = rd(R + 'Nuit_Sofia_Ren_baie_vitree.jpg').astype(np.float32); wr('04_Baie_vitree.png', a * np.array([.92, .82, .8]))
# 06 : pantalon de Sofia assombri (dessiné en jean), pantalon de Ren bleu nuit
a = rd(R + 'Nuit_mains_qui_se_frolent.jpg'); h = cv2.cvtColor(a, cv2.COLOR_BGR2HSV); f = a.astype(np.float32); g = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None]
m = np.zeros((756, 1344), np.float32); m[440:, :206] = ((h[440:, :206, 0] > 85) & (h[440:, :206, 0] < 125) & (h[440:, :206, 1] > 60)); m = cv2.GaussianBlur(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5))), (0, 0), .8)[..., None]
f = f * (1 - m) + g * np.array([.66, .58, .56]) * m
r = soft([(1300, 545), (1344, 545), (1344, 756), (1248, 756)], 1); r = r * (h[..., 1:2] < 60); f = f * (1 - r) + g * np.array([.62, .52, .5]) * r
wr('06_Mains_se_frolent.png', f)
# 07 : enseigne de supérette remplacée par une enseigne neutre
a = rd(R + 'Nuit_Ren_Sofia_rue.jpg').astype(np.float32); top = lambda x: 172 - (x - 1178) * .609; bot = lambda x: 236 - (x - 1178) * .43
y, x = np.mgrid[0:756, 0:1344].astype(np.float32); v = np.clip((y - top(x)) / (bot(x) - top(x)), 0, 1)[..., None]; q = soft([(1179, top(1179)), (1344, top(1344)), (1344, bot(1344)), (1179, bot(1179))], .5)
sign = np.array([190, 228, 246]) * (1 - .16 * np.abs(v - .45) * 2); band = np.exp(-((v - .8) / .085) ** 4); sign = sign * (1 - band) + np.array([70, 105, 190]) * band
a = a * (1 - q) + sign * q
b = np.clip(a, 0, 255).astype(np.uint8)
for X in (1208, 1248, 1299): cv2.line(b, (X, int(top(X)) + 1), (X, int(bot(X)) - 1), (95, 100, 108), 1, cv2.LINE_AA)
wr('07_Rue_lanternes.png', b)
# souvenirs
S1 = os.path.dirname(S2)
wr('08_Souvenir_Sofia_piles.png', sepia(rd(S1 + '/episode-01/images/21_Sofia_debordee_piles_papier.png')))
wr('09_Souvenir_Sofia_glaciale.png', sepia(rd(S1 + '/episode-02/images/21_Sofia_glaciale_Toi_peut_etre.png'), True))
wr('11_Souvenir_Sofia_bureau_Daichi.png', sepia(rd(S2 + '/episode-05/images/16_Sofia_sort_mains_tremblent.png')))
wr('19_Souvenir_toit_saison_1.png', sepia(rd(S1 + '/episode-07/images/70_Toit_au_coucher_du_soleil.png')))
wr('18_Ren_toit_nuit.png', rd(S2 + '/episode-01/images/31d_Ren_toit_nuit.png')); wr('21_Mains_jointes_aube.png', rd(S2 + '/episode-07/images/46b_Sofia_Ren_main_dans_la_main.png'))
# 10 et 16 : bouche fermée de Sofia pour ses aveux (elle sourit sur les images d'origine)
def bouche(src, dst, box, c, hw, tilt):
    a = cv2.imread(O + src); m = np.zeros((756, 1344), np.uint8); x0, y0, x1, y1 = box
    cv2.ellipse(m, ((x0 + x1) // 2, (y0 + y1) // 2), ((x1 - x0) // 2, (y1 - y0) // 2), 0, 0, 360, 255, -1); a = cv2.inpaint(a, m, 5, cv2.INPAINT_TELEA)
    f = cv2.GaussianBlur(a, (0, 0), 3).astype(np.float32); k = cv2.GaussianBlur(m, (0, 0), 1.5)[..., None] / 255.; a = a * (1 - k) + f * k
    K = 8; l = np.zeros((756, 1344), np.float32); X0, Y0 = x0 - 4, y0 - 4; w, h = x1 - x0 + 8, y1 - y0 + 8; big = np.zeros((h * K, w * K), np.uint8)
    p = [((c[0] - X0 + t * hw) * K, (c[1] - Y0 + tilt * t + .9 * t * t - .5) * K) for t in np.linspace(-1, 1, 30)]
    for i in range(29): cv2.line(big, tuple(map(int, p[i])), tuple(map(int, p[i + 1])), 255, max(4, int(K * (1.7 - .7 * abs(i - 14.5) / 14.5))), cv2.LINE_AA)
    l[Y0:Y0 + h, X0:X0 + w] = cv2.resize(big, (w, h), interpolation=cv2.INTER_AREA) / 255.; wr(dst, a * (1 - l[..., None]) + np.array([38, 48, 84]) * l[..., None])
bouche('07_Rue_lanternes.png', '10_Rue_Sofia_grave.png', (526, 268, 564, 289), (546, 279), 9, 1.0)
bouche('15_Balustrade.png', '16_Balustrade_Sofia_grave.png', (470, 320, 522, 346), (498, 331), 12, .3)
# 05 : Sofia ne sourit plus (elle ni son reflet) quand elle pense « Ne lui demande pas de rester »
bouche('05_Sofia_reflet.png', '05_Sofia_reflet.png', (560, 322, 612, 347), (587, 337), 15, 1.2)
bouche('05_Sofia_reflet.png', '05_Sofia_reflet.png', (930, 326, 984, 352), (955, 341), 15, -1.2)
