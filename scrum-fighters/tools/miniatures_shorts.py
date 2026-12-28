"""Couvertures verticales 1080x1920 pour les Shorts.
Usage : python3 miniatures_shorts.py <images_dir> <out_dir> <fonts_dir/> <n°épisode>"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
I, OUT, S, EP = sys.argv[1:5]
SAISON = (sys.argv[5] + '-') if len(sys.argv) > 5 and sys.argv[5] != 's1' else ''  # 's2' → préfixe s2-
F = lambda s: ImageFont.truetype(S + 'bangers.ttf', s)
W, H = 1080, 1920
SH = {  # fichier de sortie : (image, centre x dans l'image 1344, échelle, lignes de titre)
 '01': ('18_Hall_marbre_badge_Ren.png', 600, 1.45, ['PREMIER JOUR', 'CHEZ LES', 'DINOSAURES']),
 '02': ('07_Poignee_de_main.png', 640, 1.45, ['LA POIGNÉE', 'DE MAIN LA PLUS', 'TOXIQUE']),
 '03': ('11_Gerard_poster_pyramide.png', 560, 1.3, ['SAFE', 'CONTRE', 'SCRUM']),
 '04': ('14_Ascenseur_Ren_Gerard.png', 700, 1.1, ['IL NE TIENDRA', 'PAS', 'TROIS MOIS']),
}
SH_EP = {'02': {
 '01': ('08_Machine_a_cafe_Gerard_chuchote.png', 560, 1.45, ['COMMENT NAÎT', 'UNE RUMEUR', 'AU BUREAU']),
 '02': ('11_Bureau_de_Gerard_tete_a.png', 672, 1.3, ['TROP JUNIOR', 'POUR ÊTRE', 'PO ?']),
 '03': ('21_Sofia_glaciale_Toi_peut_etre.png', 672, 1.45, ['LE DAILY', 'LE PLUS', 'GLACIAL']),
 '04': ('34_Gerard_rebouche_son_feutre_sourire.png', 672, 1.35, ['ÉPUISER.', 'ISOLER.', 'DÉSTABILISER.']),
},
 '03': {
 '01': ('05_Gerard_entre_a_8h25_tasse.png', 760, 1.3, ['RÉUNION À 8H00.', 'IL ARRIVE', 'À 8H25']),
 '02': ('06_Open_space_Gerard_exige_le.png', 760, 1.25, ['HUMILIÉ', 'DEVANT', "TOUT L'ÉTAGE"]),
 '03': ('19_Gerard_propose_a_Marco_le.png', 672, 1.3, ['UNE PROMOTION', 'POUR', 'TRAHIR']),
 '04': ('30_Jo_apparait_sous_un_auvent.png', 560, 1.35, ['LE FANTÔME', 'DU', 'SOUS-SOL']),
},
 '04': {
 '01': ('07_Gerard_place_Kevin_camera.png', 520, 1.3, ['LA CAMÉRA', 'EST', 'PRÊTE']),
 '02': ('22_Gerard_chuchote_Ren.png', 640, 1.35, ['PERSONNE', 'NE VOUS', 'CROIT']),
 '03': ('26_Ren_frappe_pupitre.png', 720, 1.3, ['IL', 'CRAQUE', 'EN PUBLIC']),
 '04': ('32_Gerard_Kevin_montage.png', 640, 1.3, ['COUPEZ ICI.', 'ET', 'ICI.']),
}, '05': {
 '01': ('09_Dr_Morel_pose_son_stylo.png', 672, 1.3, ['ÇA PORTE', 'UN', 'NOM']),
 '02': ('20_Ren_tend_la_main_et.png', 672, 1.3, ['PAS', 'MAINTENANT.']),
 '03': ('25_Gerard_dicte_ses_priorites_a.png', 760, 1.3, ['MOI,', 'JE', 'DÉCIDE.']),
 '04': ('31_Okabe_a_l_ecran_dans.png', 900, 1.3, ['SOIS', "L'EAU."]),
}, '06': {
 '01': ('19_Goutte_sueur_Gerard.png', 820, 1.3, ['JE NE VOUS', 'AI JAMAIS', 'DEMANDÉ ÇA.']),
 '02': ('21_Ren_sourire_tranquille.png', 560, 1.3, ["C'EST GENTIL", 'DE', "T'INQUIÉTER."]),
 '03': ('29_Ren_excuses.png', 672, 1.3, ['JE VOUS DOIS', 'DES', 'EXCUSES.']),
 '04': ('35_Marco_tend_la_main.png', 640, 1.3, ['PAS DE', 'VENGEANCE.']),
}, '07': {
 '01': ('07_Equipe_entre.png', 672, 1.3, ['PAS', 'CETTE FOIS.']),
 '02': ('14_Ren_accroupi_Yuki.png', 600, 1.3, ['EXPLIQUE-MOI', 'COMME SI', "J'AVAIS 5 ANS"]),
 '03': ('46_Jo_au_pupitre_dans_un.png', 900, 1.25, ["L'INCIDENT", 'A UN NOM', "D'UTILISATEUR"]),
 '04': ('57_Ren_pose_un_verre_d.png', 640, 1.3, ['BUVEZ UN PEU', "D'EAU,", 'GÉRARD.']),
}}
if EP in SH_EP: SH = SH_EP[EP]
def txt(im, xy, t, size, fill, stroke):
    l = Image.new('RGBA', im.size); d = ImageDraw.Draw(l)
    d.text((xy[0] + 8, xy[1] + 10), t, font=F(size), fill=(0, 0, 0, 220), anchor='mm', stroke_width=stroke, stroke_fill=(0, 0, 0, 220))
    im.alpha_composite(l.filter(ImageFilter.GaussianBlur(7)))
    ImageDraw.Draw(im).text(xy, t, font=F(size), fill=fill, anchor='mm', stroke_width=stroke, stroke_fill=(0, 0, 0))
for n, (f, cx, sc, lines) in SH.items():
    src = Image.open(I + '/' + f).convert('RGB')
    bg = src.resize((int(H * 1344 / 756), H)).crop((0, 0, W, H)) if False else src.resize((int(H * 1344 / 756), H))
    bg = bg.crop(((bg.width - W) // 2, 0, (bg.width - W) // 2 + W, H)).filter(ImageFilter.GaussianBlur(28))
    bg = ImageEnhance.Brightness(bg).enhance(.45).convert('RGBA')
    im = src.resize((int(1344 * sc), int(756 * sc)), Image.LANCZOS)
    x0 = max(0, min(im.width - W, int(cx * sc - W / 2))); im = im.crop((x0, 0, x0 + W, im.height))
    y0 = 240 + 125 * len(lines) + 30
    bg.alpha_composite(im.convert('RGBA'), (0, y0))
    d = ImageDraw.Draw(bg); d.line((0, y0, W, y0), fill=(255, 214, 0), width=8); d.line((0, y0 + im.height, W, y0 + im.height), fill=(255, 214, 0), width=8)
    txt(bg, (W // 2, 120), 'SCRUM FIGHTERS', 70, (255, 255, 255), 6)
    top = 240
    for i, l in enumerate(lines): txt(bg, (W // 2, top + 62 + i * 125), l, 130, (255, 214, 0), 10)
    yb = min(H - 80, y0 + im.height + 110)
    d = ImageDraw.Draw(bg); d.rounded_rectangle((W // 2 - 190, yb - 50, W // 2 + 190, yb + 50), 18, fill=(255, 214, 0), outline=(0, 0, 0), width=6)
    d.text((W // 2, yb), 'ÉPISODE ' + EP, font=F(66), fill=(0, 0, 0), anchor='mm')
    bg.convert('RGB').save(f'{OUT}/{SAISON}episode-{EP}-miniature-short-{n}.jpg', quality=92)
