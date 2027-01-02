"""Planches de références de la saison 3 : ref-planche-maitres.jpg (personnages) et s3e01-ref-decors.jpg (décors et objets).
Usage : python3 saison-3/tools/planches_s3.py   (depuis scrum-fighters ; à relancer quand une fiche change)"""
from PIL import Image, ImageDraw, ImageFont
FT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
def planche(out, cells, w=900, h=506, cols=3):
    rows = -(-len(cells) // cols); S = Image.new('RGB', (cols * (w + 20), rows * (h + 62)), 'white'); d = ImageDraw.Draw(S)
    for i, (f, t, *box) in enumerate(cells):
        im = Image.open(f).convert('RGB')
        if box: W, H = im.size; b = box[0]; im = im.crop((int(b[0] * W), int(b[1] * H), int(b[2] * W), int(b[3] * H)))
        im.thumbnail((w, h), 3); x, y = i % cols * (w + 20) + 10, i // cols * (h + 62) + 8
        S.paste(im, (x + (w - im.width) // 2, y)); d.text((x + w / 2, y + h + 26), t, font=FT, fill='black', anchor='mm')
    S.save(out, quality=90); print(out, S.size)
R, G = 'references/', 'references/ref-fiche-00_REF_'
planche(R + 'ref-planche-maitres.jpg', [(G + 'Ren_Takeda.png', 'REN'), (G + 'Sofia.png', 'SOFIA'), (G + 'OKABE.png', 'OKABE'),
    (G + 'AWA.png', 'AWA'), (G + 'KENJI.png', 'KENJI'), (G + 'INGRID.png', 'INGRID'), (G + 'TIAGO.png', 'TIAGO'), (G + 'CLARA.png', 'CLARA'), (G + 'LEO.png', 'LÉO')])
H7, S7 = 'hors-serie/hs-07-vingt-six-ans/images/', 'saison-2/episode-07/images/'
D = R + 'ref-decor-'
planche('saison-3/episode-01/references/s3e01-ref-decors.jpg', [(S7 + '49_Okabe_jardin_tasses.png', "LE JARDIN D'OKABE"), (H7 + '26_Le_portail_sous_la_pluie.png', 'LE PORTAIL DU JARDIN'), (H7 + '24_La_tasse_offerte.png', 'LA TASSE BRUNE'),
    (D + '18_Hall_marbre_badge_Ren.png', 'LE HALL DE LA TOUR'), (D + '02a_Daily.png', "L'OPEN SPACE"), (D + '40_Tableau_Kanban.png', 'LE TABLEAU KANBAN'),
    (S7 + '43_Petit_bureau_Daichi_Ren.png', 'LE BUREAU DES COACHS'), (D + '17_Open_space_regarde_ecran.png', 'LE GRAND ÉCRAN'), (G + 'DAICHI.png', 'DAICHI')])
