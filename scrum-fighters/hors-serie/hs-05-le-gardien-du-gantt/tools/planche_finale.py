"""Planche unique pour les dernières images (02, 03, 05, 06, 07), faite à partir des images déjà validées."""
import glob
from PIL import Image, ImageDraw, ImageFont
g = lambda n: Image.open(glob.glob(f'images/{n}_*')[0]).convert('RGB')
P = [('ÉTUDIANTE', '41', (700, 90, 1100, 756)), ('GÉRARD PROFESSEUR', '42', (170, 20, 640, 756)), ('JEUNE GÉRARD, 26 ANS', '09', (840, 140, 1130, 756)), ('PAUL, 32 ANS', '09', (220, 100, 560, 756)),
     ('DÉCOR : SALLE DE CLASSE', '32', (0, 0, 1344, 756)), ('DÉCOR : PETIT BUREAU', '09', (0, 0, 1344, 756)), ('LE CADRE', '24', (545, 395, 835, 615)), ('LA PLANTE ET SON POT', '38', (480, 90, 880, 620))]
CW, CH = 760, 620; s = Image.new('RGB', (CW * 4, (CH + 70) * 2), 'white'); d = ImageDraw.Draw(s); F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 34)
for i, (t, n, b) in enumerate(P):
    im = g(n); im = im.crop(b) if b else im; k = min((CW - 20) / im.width, CH / im.height); im = im.resize((int(im.width * k), int(im.height * k)), 3)
    x, y = i % 4 * CW, i // 4 * (CH + 70); s.paste(im, (x + (CW - im.width) // 2, y + 6 + (CH - im.height) // 2)); d.text((x + CW / 2, y + CH + 34), t, 'black', F, 'mm')
s.save('references/hs-05-ref-planche-finale.jpg', quality=90)
