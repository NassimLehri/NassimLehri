"""Corrections locales des images reçues (téléphone mural sans second combiné, logo, griffonnages, visages flous). À lancer une fois après installation."""
import glob, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
def op(n): p = glob.glob(f'images/{n}_*.png')[0]; return p, Image.open(p).convert('RGB')
def berceau(n, k, ox, oy, mur):  # berceau vide à la place du combiné ; repère : image 07, agrandi k fois
    p, im = op(n); q = 4; W, H = int(60 * k), int(150 * k); x0, y0 = ox - int(8 * k), oy - int(8 * k)
    c = im.crop((x0, y0, x0 + W, y0 + H)).resize((W * q, H * q), 3); d = ImageDraw.Draw(c); z = k * q
    P = lambda x, y: ((8 + x) * z, (8 + y) * z); body = im.getpixel((int(ox + 37 * k), int(oy + 118 * k))); line = (62, 40, 24)
    R = lambda a, b, e, f, r, **o: d.rounded_rectangle((*P(a, b), *P(e, f)), r * z, **o)
    d.rectangle((*P(-5, 6), *P(0, 123)), fill=mur)                      # le combiné dépassait à gauche
    d.rounded_rectangle((*P(0, 3), *P(50, 128)), 5 * z, fill=body); d.rectangle((*P(33.5, 0), *P(60, 150)), fill=None)
    w = max(1, int(1.0 * z)); d.polygon((P(-1, 2), P(6, 2), P(-1, 9)), fill=mur); d.line((P(7, 3.2), P(3, 4.2), P(.8, 7), P(.3, 12), P(.3, 124)), fill=line, width=w, joint='curve')
    dark = tuple(int(v * .84) for v in body); deep = tuple(int(v * .62) for v in body)
    R(5, 9, 29, 121, 6, fill=dark, outline=line, width=max(1, int(.7 * z)))
    for y in (13, 89): R(8, y, 26, y + 28, 7, fill=deep, outline=line, width=max(1, int(.6 * z))); R(11, y + 4, 24, y + 25, 5, fill=tuple(int(v * .5) for v in body))
    R(14, 46, 20, 84, 2, fill=tuple(int(v * .92) for v in body))
    new = c.resize((W, H), Image.LANCZOS); m = Image.new('L', (W, H), 0); e = ImageDraw.Draw(m); e.rectangle((3 * k, 10 * k, (8 + 33) * k, (8 + 122.5) * k), fill=255)
    im.paste(new, (x0, y0), m.filter(ImageFilter.GaussianBlur(.8))); return p, im
if __name__ == '__main__':
    for n in ('07', '11'):
        p, im = berceau(n, 1, 795, 280, None or op(n)[1].getpixel((786, 330))); im.save(p)
    p, im = berceau('08', 2.01, 1062, 258, op('08')[1].getpixel((1046, 360)))
    a = np.array(im); o = a.copy()                                      # fil en boucle → un seul brin, qui sort du cadre
    a[496:523, 1074:1094] = o[498:525, 1128:1148]  # bas du socle, sans l'ancien brin gauche
    m = np.zeros(a.shape[:2], np.float32); m[524:700, 1060:1146] = 1; f = a.astype(np.float32); k = (1 - m)[..., None]; k[:, :1000] = 0; k[:524] = 0
    fond = cv2.GaussianBlur(f * k, (0, 0), 40) / (cv2.GaussianBlur(k[..., 0], (0, 0), 40)[..., None] + 1e-6); g = f[560:740, 1160:1246] - cv2.GaussianBlur(f[560:740, 1160:1246], (0, 0), 6)
    f[524:700, 1060:1146] = fond[524:700, 1060:1146] + g[:176]
    s = cv2.GaussianBlur(m, (0, 0), 2)[..., None]; f = np.where(m[..., None] > 0, f, f)
    brin = o[520:640, 1106:1137].astype(np.float32); ref = np.median(o[540:700, 1150:1180].reshape(-1, 3), 0); al = np.clip((np.abs(brin - ref).sum(2) - 50) / 60, 0, 1)
    al = cv2.morphologyEx(al, cv2.MORPH_CLOSE, np.ones((5, 5))); tor = slice(50, 120)
    cor = [np.abs(brin[50:50 + 120 - 50 - d] - brin[50 + d:120]).mean() + .0 * d for d in range(7, 40)]; per = 7 + int(np.argmin(cor)); n = (70 // per) * per; print('pas du fil', per)
    for y in range(520, 756):
        yy = y - 520 if y < 640 else 120 - n + (y - 640) % n
        f[y, 1106:1137] = f[y, 1106:1137] * (1 - al[yy][:, None]) + brin[yy] * al[yy][:, None]
    Image.fromarray(f.clip(0, 255).astype(np.uint8)).save(p)
    p, im = op('32'); a = np.array(im); m = np.zeros(a.shape[:2], np.uint8); cv2.ellipse(m, (537, 609), (16, 19), 0, 0, 360, 255, -1); Image.fromarray(cv2.inpaint(a, m, 5, cv2.INPAINT_TELEA)).save(p)
    p, im = op('03'); a = np.array(im); m = np.zeros(a.shape[:2], np.uint8); cv2.fillPoly(m, [np.array([(625, 640), (645, 626), (745, 636), (740, 658), (690, 662), (650, 660)])], 255)
    cv2.fillPoly(m, [np.array([(718, 660), (805, 676), (796, 694), (716, 676)])], 255); g = a.min(2); mm = ((m > 0) & (g < 222)).astype(np.uint8) * 255; mm = cv2.dilate(mm, np.ones((3, 3), np.uint8)) & m
    Image.fromarray(cv2.inpaint(a, mm, 3, cv2.INPAINT_TELEA)).save(p)
    p, im = op('23'); ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov); C = (50, 36, 34, 215)
    for x, y, w in ((515, 394, 9), (1033, 400, 11), ):                  # yeux, sourcils, nez, bouche des figurants flous
        for s in (0, 1):
            xx = x + s * w * 1.5; d.ellipse((xx, y, xx + 4, y + 4.5), fill=C); d.line((xx - 2, y - 5, xx + 6, y - 5), fill=C, width=2)
        d.line((x + w * .6, y + 15, x + w * 1.4, y + 15), fill=(120, 66, 60, 200), width=2)
    ov = ov.filter(ImageFilter.GaussianBlur(1.1)); hair = im.crop((534, 330, 560, 470)); im.paste(ov, (0, 0), ov); im.paste(hair, (534, 330)); im.save(p)
