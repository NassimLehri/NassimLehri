#!/usr/bin/env python3
"""Shorts verticaux 1080x1920 (même présentation que ceux de l'épisode 1) à partir de la vidéo 1080p.

Fond : l'image floutée et assombrie ; au centre : la vidéo en 1080 de large ; en haut : « SCRUM FIGHTERS »
et le titre en jaune. Fondu au début et à la fin.

Accroche (facultative) : "<n>|<début>|<fin>|<nom>|<titre>|<h0>|<h1>" : la réplique entre h0 et h1 (en secondes,
comptées depuis <début>) est jouée en ouverture, avant le Short, pour accrocher dès la première seconde.
Fin : un bandeau « ÉPISODE N COMPLET SUR LA CHAÎNE » s'affiche pendant les 4 dernières secondes.

Usage : python3 tools/shorts.py <video_1080p.mp4> <dossier_sortie> <fonts_dir/> "<n>|<début s>|<fin s>|<nom>|<ligne1>/<ligne2>[|<h0>|<h1>]" ...
"""
import re, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter

src, out, fonts = sys.argv[1:4]
W, H = 1080, 1920
F = lambda s: ImageFont.truetype(os.path.join(fonts, 'bangers.ttf'), s)


def title_png(lines, path):
    im = Image.new('RGBA', (W, H))
    def txt(xy, t, size, fill, stroke):
        l = Image.new('RGBA', im.size); d = ImageDraw.Draw(l)
        d.text((xy[0] + 6, xy[1] + 8), t, font=F(size), fill=(0, 0, 0, 220), anchor='mm', stroke_width=stroke, stroke_fill=(0, 0, 0, 220))
        im.alpha_composite(l.filter(ImageFilter.GaussianBlur(6)))
        ImageDraw.Draw(im).text(xy, t, font=F(size), fill=fill, anchor='mm', stroke_width=stroke, stroke_fill=(0, 0, 0))
    txt((W // 2, 172), 'SCRUM FIGHTERS', 64, (255, 255, 255), 5)
    for i, l in enumerate(lines):
        txt((W // 2, 375 + i * 112), l, 104, (255, 214, 0), 8)
    im.save(path)


def end_png(ep, path):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((90, 1520, W - 90, 1730), 34, fill=(0, 0, 0, 200), outline=(255, 214, 0), width=6)
    d.text((W // 2, 1585), f'{ep} COMPLET', font=F(84 if len(ep) < 12 else 72), fill=(255, 214, 0), anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0))
    d.text((W // 2 - 30, 1675), 'SUR LA CHAÎNE', font=F(64), fill=(255, 255, 255), anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0))
    x = W // 2 + 205; d.polygon([(x, 1650), (x, 1700), (x + 42, 1675)], fill=(255, 214, 0), outline=(0, 0, 0))
    im.save(path)


tmp = tempfile.mkdtemp()
m = re.search(r'(s\d+-)?(episode|bonus|hs)-(\d\d)', os.path.basename(src)); pre = m.group(0) + '-' if m else ''  # saison 2+ : s2-episode-01-
LIBRE = {'hs-09': '« LA CEO »', 'hs-08': '« LE FUSEAU HORAIRE »', 'hs-07': '« VINGT-SIX ANS »', 's2-bonus-01': '« LA VEILLE »', 'hs-01': '« TROP JUNIOR »', 'hs-02': '« PREMIER JOUR »', 'hs-03': '« LE BADGE »', 'hs-04': '« DOUZE ANS DE NUITS »', 'hs-05': '« LE GARDIEN DU GANTT »', 'hs-06': '« L’ANCIENNE ENTREPRISE »'}  # bonus et hors-série : leur titre au lieu du numéro
ep = LIBRE.get(m.group(0)) or f'ÉPISODE {int(m.group(3))}' if m else 'ÉPISODE'
endp = os.path.join(tmp, 'end.png'); end_png(ep, endp)
VERT = ('split[a{i}][b{i}];[a{i}]scale=-2:{H},crop={W}:{H},gblur=sigma=30,eq=brightness=-0.25[bg{i}];'
        '[b{i}]scale={W}:-2[fg{i}];[bg{i}][fg{i}]overlay=0:(H-h)/2')
for spec in sys.argv[4:]:
    f = spec.split('|'); n, t0, t1, name, title = f[:5]
    t0, t1 = float(t0), float(t1); d = t1 - t0
    png = os.path.join(tmp, f'{n}.png'); title_png(title.split('/'), png)
    ins = ['-ss', f'{t0:.2f}', '-t', f'{d:.2f}', '-i', src]
    if len(f) >= 7:  # accroche en ouverture
        h0, h1 = t0 + float(f[5]), t0 + float(f[6]); hd = h1 - h0
        ins += ['-ss', f'{h0:.2f}', '-t', f'{hd:.2f}', '-i', src]
        flt = (f'[1:v]{VERT.format(i=1, W=W, H=H)},fade=t=in:d=0.15,fade=t=out:st={hd-.2:.2f}:d=0.2,setsar=1[hv];'
               f'[1:a]afade=t=in:d=0.08,afade=t=out:st={hd-.2:.2f}:d=0.2[ha];'
               f'[0:v]{VERT.format(i=0, W=W, H=H)},fade=t=in:d=0.25,setsar=1[mv];[0:a]afade=t=in:d=0.2[ma];'
               f'[hv][ha][mv][ma]concat=n=2:v=1:a=1[cv][ca];')
        tot = hd + d; tin, tov = 2, 3
    else:
        flt = f'[0:v]{VERT.format(i=0, W=W, H=H)},fade=t=in:d=0.4[cv];[0:a]afade=t=in:d=0.3[ca];'
        tot = d; tin, tov = 1, 2
    fo = tot - .6
    flt += (f'[cv][{tin}:v]overlay=0:0[t1];[t1][{tov}:v]overlay=0:0:enable=\'gte(t,{tot-4:.2f})\','
            f'fade=t=out:st={fo:.2f}:d=0.6[vo];[ca]afade=t=out:st={fo:.2f}:d=0.6[ao]')
    dst = os.path.join(out, f'{pre}short-{n}-{name}.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-i', png, '-i', endp,
                    '-filter_complex', flt, '-map', '[vo]', '-map', '[ao]', '-r', '30',
                    '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '160k', dst], check=True)
    print(dst, f'{tot:.0f} s')
