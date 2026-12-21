"""Visuels de la chaîne : bannière 2560x1440 et avatar 800x800.
Usage : python3 chaine_visuels.py <episode-01/images> <dossier_sortie> <fonts_dir/>"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
I, OUT, S = sys.argv[1], sys.argv[2], sys.argv[3]
F = lambda s: ImageFont.truetype(S + 'bangers.ttf', s)
def key(p, crop, olive=False):
    a = np.asarray(Image.open(p).convert('RGB').crop(crop)).astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = np.clip((g - np.maximum(r, b) - 25) / 50, 0, 1)
    if olive: m = np.maximum(m, np.clip((g - (r + b) / 2 - 35) / 40, 0, 1))
    a[..., 1] = np.where(m < 1, np.minimum(g, np.maximum(r, b)), g)
    out = Image.fromarray(np.dstack([a, (1 - m) * 255]).astype(np.uint8), 'RGBA')
    out.putalpha(out.getchannel('A').filter(ImageFilter.GaussianBlur(1))); return out
def txt(im, xy, t, size, fill, stroke=10, anchor='mm'):
    W, H = im.size; l = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(l)
    d.text((xy[0] + 8, xy[1] + 10), t, font=F(size), fill=(0, 0, 0, 210), anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0, 210))
    im.alpha_composite(l.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(im).text(xy, t, font=F(size), fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))

# ---- bannière 2560x1440, zone sûre centrale 1546x423 (x 507-2053, y 508-931)
W, H = 2560, 1440
bg = Image.open(I + '/01_Gratte_ciel_orage.png').convert('RGB').resize((W, int(W * 756 / 1344)))
bg = bg.crop((0, (bg.height - H) // 2, W, (bg.height - H) // 2 + H)) if bg.height >= H else bg.resize((W, H))
bg = ImageEnhance.Brightness(bg).enhance(.42).filter(ImageFilter.GaussianBlur(2))
b = np.asarray(bg).astype(float); x = np.linspace(0, 1, W)[None, :, None]
tint = np.array([30, 90, 255.]) * (1 - x) + np.array([255, 40, 40.]) * x
bg = Image.fromarray(np.clip(b * .6 + tint * .3, 0, 255).astype(np.uint8)).convert('RGBA')
ren = key(I + '/13a_Ren_combat_fond_vert.png', (330, 0, 900, 756))
ger = key(I + '/13b_Gerard_aura_rouge_fond_vert.png', (330, 0, 960, 756), olive=True)
def bust(im, h):  # haut du corps, fondu en bas
    im = im.crop((0, 0, im.width, int(im.height * .62))); im = im.resize((int(im.width * h / im.height), h))
    a = np.asarray(im.getchannel('A')).astype(float); f = np.clip((h - np.arange(h)) / (h * .25), 0, 1)[:, None]
    im.putalpha(Image.fromarray((a * f).astype(np.uint8))); return im
ren, ger = bust(ren, 500), bust(ger, 500)
bg.alpha_composite(ren, (470, 470)); bg.alpha_composite(ger, (2090 - ger.width, 470))
txt(bg, (W // 2, 640), 'SCRUM FIGHTERS', 140, (255, 214, 0), stroke=11)
txt(bg, (W // 2, 770), "L'AGILITÉ EST UN COMBAT", 70, (255, 255, 255), stroke=7)
txt(bg, (W // 2, 860), 'NOUVEL ÉPISODE CHAQUE SEMAINE', 48, (140, 200, 255), stroke=6)
bg.convert('RGB').save(OUT + '/banniere-2560x1440.jpg', quality=92)
# aperçu avec zones (non publié)
pv = bg.copy(); d = ImageDraw.Draw(pv)
d.rectangle((507, 508, 2053, 931), outline=(0, 255, 0), width=6)
pv.convert('RGB').resize((1280, 720)).save(OUT + '/apercu-zones-banniere.jpg', quality=85)

# ---- avatar 800x800 (affiché en rond)
av = Image.open(I + '/03_Ren_aura_bleue.png').convert('RGB').crop((420, 40, 940, 560)).resize((800, 800), Image.LANCZOS)
av = ImageEnhance.Contrast(av).enhance(1.08).convert('RGBA')
l = Image.new('RGBA', (800, 800)); ImageDraw.Draw(l).rectangle((0, 610, 800, 800), fill=(0, 0, 0, 150))
av.alpha_composite(l.filter(ImageFilter.GaussianBlur(30)))
txt(av, (400, 690), 'SCRUM FIGHTERS', 92, (255, 214, 0), stroke=7)
av.convert('RGB').save(OUT + '/avatar-800x800.png')
