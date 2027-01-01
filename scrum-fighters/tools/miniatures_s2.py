"""Miniatures des épisodes 1 à 7 de la saison 2 (1280x720) : l'accroche complète le titre, badge court.
Conseillée : saison-2/episode-0N/s2-episode-0N-miniature.jpg ; autre version : miniatures-ab/s2-episode-0N-miniature-b.jpg. Usage : python3 tools/miniatures_s2.py"""
from miniatures_ab import *
def rs(ep, n): return ImageEnhance.Color(ImageEnhance.Contrast(Image.open(glob.glob(R + f'saison-2/episode-0{ep}/images/{n}_*.png')[0]).convert('RGB')).enhance(1.12)).enhance(1.2)
def fin(im, ep, v, parts, size=230):
    D = R + f'saison-2/episode-0{ep}/' + ('' if v == 'a' else 'miniatures-ab/'); os.makedirs(D, exist_ok=True)
    fini(im, 0, '', parts, size, f'S2 · ÉP. {ep}', dest=D + f's2-episode-0{ep}-miniature' + ('' if v == 'a' else '-b') + '.jpg')
J, G = JAUNE, ROUGE
REN, DAI = lambda ep, n, x, y, e, px=960, py=270: teinte(pose(rs(ep, n), x, y, e, px, py), BLEU, .08), lambda ep, n, x, y, e, px=320, py=270: teinte(pose(rs(ep, n), x, y, e, px, py), RGE, .12)
# 1 : le retour de Gérard ; Daichi, l'ancien ami
fin(coupe(DAI(1, '13', .50, .25, 2.2), REN(1, '29', .5, .42, 1.1)), 1, 'a', [('IL EST ', J), ('REVENU', G)])
fin(coupe(DAI(1, '28', .345, .17, 2.8), REN(1, '24', .47, .38, 1.35)), 1, 'b', [('SON MEILLEUR ', J), ('AMI', G)])
# 2 : Yuki et l'indice
fin(coupe(pose(rs(2, '29'), .52, .28, 1.7, 320, 270), pose(rs(2, '26'), .5, .25, 1.9, 960, 260)), 2, 'a', [('ELLE A ', J), ('TRICHÉ', G)])
fin(coupe(pose(rs(2, '02'), .5, .45, 1.2, 330, 280), pose(rs(2, '37'), .5, .28, 1.8, 960, 270)), 2, 'b', [('23', G), ('E SUR ', J), ('23', G)], 270)
# 3 : Marco signe
fin(coupe(pose(rs(3, '43'), .42, .5, 1.25, 330, 290), pose(rs(3, '31b'), .72, .25, 2.2, 960, 270)), 3, 'a', [('IL A ', J), ('SIGNÉ', G)], 260)
fin(coupe(DAI(3, '34', .47, .30, 1.7), pose(rs(3, '42'), .335, .415, 2.9, 960, 250)), 3, 'b', [('ACHETÉ', G)], 290)
# 4 : ARGUS
fin(vignette(pose(rs(4, '26'), .5, .36, 1.2, 640, 290), .6), 4, 'a', [('QUI ', J), ('VIRER ?', G)], 270)
fin(pose(rs(4, '02'), .5, .36, 1.1, 640, 270), 4, 'b', [('ILS VOIENT ', J), ('TOUT', G)])
# 5 : Gérard sous la pluie ; Sofia dit non
fin(coupe(pose(rs(5, '24'), .5, .28, 1.9, 320, 270), pose(rs(5, '29'), .47, .38, 1.5, 960, 280)), 5, 'a', [('L’AIDER', J), (' ?', G)], 290)
fin(coupe(DAI(5, '15', .5, .27, 1.8), pose(rs(5, '10'), .48, .27, 2.1, 960, 270)), 5, 'b', [('ELLE DIT ', J), ('NON', G)], 260)
# 6 : la convocation ; l'indice s'effondre
fin(vignette(pose(rs(6, '41'), .5, .4, 1.3, 640, 290), .7), 6, 'a', [('VENEZ ', J), ('SEUL', G)], 270)
fin(coupe(pose(rs(6, '35'), .48, .40, 1.3, 320, 280), pose(rs(6, '32'), .5, .45, 1.2, 950, 280)), 6, 'b', [('TOUT ', J), ('S’EFFONDRE', G)])
# 7 : Monsieur H.
fin(coupe(pose(rs(7, '12b'), .62, .2, 2.4, 320, 260), REN(7, '26', .47, .3, 1.8)), 7, 'a', [('QUI ', J), ('EST-IL ?', G)], 270)
fin(vignette(pose(rs(7, '09'), .5, .42, 1.06, 640, 290), .7), 7, 'b', [('TOUT SE ', J), ('VEND', G)], 260)
