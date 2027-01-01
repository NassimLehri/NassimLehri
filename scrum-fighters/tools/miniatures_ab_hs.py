"""Nouvelles miniatures des hors-séries 1 à 9 et de « La veille » : accroche qui complète le titre, badge lisible en petit.
Ne remplace pas les miniatures actuelles : écrit <dossier>/miniatures-ab/. Usage : python3 tools/miniatures_ab_hs.py"""
from miniatures_ab import *
def dos(h): return glob.glob(R + (f'hors-serie/hs-{h}-*' if h != 'b' else 'saison-2/bonus-01'))[0] + '/'
def rh(h, n): return ImageEnhance.Color(ImageEnhance.Contrast(Image.open(glob.glob(dos(h) + f'images/{n}_*.png')[0]).convert('RGB')).enhance(1.12)).enhance(1.2)
def fin(im, h, parts, size=220):
    D = dos(h) + 'miniatures-ab/'; os.makedirs(D, exist_ok=True)
    fini(im, 0, '', parts, size, 'HORS-SÉRIE' if h != 'b' else 'LA VEILLE', dest=D + (f'hs-{h}' if h != 'b' else 's2-bonus-01') + '-miniature-b.jpg')
J, G = JAUNE, ROUGE
fin(coupe(pose(rh('01', '25'), .5, .45, 1.25, 320, 290), teinte(pose(rh('01', '23'), .52, .42, 1.25, 950, 290), BLEU, .1)), '01', [('À LA ', J), ('POUBELLE', G)])
fin(coupe(teinte(pose(rh('02', '27'), .58, .22, 1.6, 330, 240), RGE, .1), pose(rh('02', '29'), .5, .42, 1.15, 950, 290)), '02', [('6 MINUTES ', J), ('EFFACÉES', G)])
fin(coupe(pose(rh('03', '17r'), .36, .42, 1.5, 320, 270), pose(rh('03', '20'), .5, .36, 1.5, 950, 280)), '03', [('43 PAIES ', J), ('À ZÉRO', G)])
c = pose(rh('04', '16'), .5, .40, 1.32, 640, 300); m = Image.new('L', (W, H)); ImageDraw.Draw(m).ellipse((370, 20, 910, 900), fill=255)
fin(Image.composite(c, lum(teinte(c, (190, 10, 10), .28), .82), m.filter(ImageFilter.GaussianBlur(90))), '04', [('TOUT ', J), ('EFFACÉ', G)], 260)
fin(coupe(teinte(pose(rh('05', '07'), .70, .29, 1.62, 330, 300), (255, 200, 90), .08), pose(rh('05', '26'), .5, .36, 1.42, 930, 290)), '05', [('30 ANS DE ', J), ('MENSONGE', G)])
fin(coupe(pose(rh('06', '03'), .44, .34, 1.5, 300, 300), pose(rh('06', '25'), .5, .3, 1.42, 880, 300), 640, 530), '06', [('14 CARTES ', J), ('CACHÉES', G)])
fin(coupe(teinte(pose(rh('07', '11'), .30, .30, 1.45, 330, 290), RGE, .22), teinte(pose(rh('07', '13'), .5, .45, 1.75, 950, 300), BLEU, .18), 720, 610), '07', [('TOUS ', J), ('PARTIS', G)], 260)
fin(pose(rh('08', '08'), .45, .42, 1.22, 560, 300), '08', [('98', J), (' / 100', BLANC)], 300)
im = pose(rh('09', '21'), .5, .36, 1.02, 640, 262).convert('RGBA'); txt(im, (272, 290), '!', 300, G, 12); d = ImageDraw.Draw(im)
for w, c in ((56, (0, 0, 0)), (34, BLANC)): d.line([(955, 300), (1005, 360), (1110, 220)], fill=c, width=w, joint='curve')
fin(im, '09', [('ELLE ', J), ('SAVAIT', G)], 260)
fin(coupe(pose(rh('b', '05'), .43, .41, 1.51, 330, 330), pose(rh('b', '15'), .759, .265, 1.89, 980, 340)), 'b', [('DERNIER ', J), ('SOIR ?', G)], 240)
