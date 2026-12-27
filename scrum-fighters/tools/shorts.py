#!/usr/bin/env python3
"""Shorts verticaux 1080x1920 (même présentation que ceux de l'épisode 1) à partir de la vidéo 1080p.

Fond : l'image floutée et assombrie ; au centre : la vidéo en 1080 de large ; en haut : « SCRUM FIGHTERS »
et le titre en jaune. Fondu au début et à la fin.

Usage : python3 tools/shorts.py <video_1080p.mp4> <dossier_sortie> <fonts_dir/> "<n>|<début s>|<fin s>|<nom>|<ligne1>/<ligne2>" ...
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


tmp = tempfile.mkdtemp()
for spec in sys.argv[4:]:
    n, t0, t1, name, title = spec.split('|')
    t0, t1 = float(t0), float(t1); d = t1 - t0
    png = os.path.join(tmp, f'{n}.png'); title_png(title.split('/'), png)
    fo = d - .6
    flt = (f'[0:v]split[a][b];[a]scale=-2:{H},crop={W}:{H},gblur=sigma=30,eq=brightness=-0.25[bg];'
           f'[b]scale={W}:-2[fg];[bg][fg]overlay=0:(H-h)/2[v];[v][1:v]overlay=0:0,'
           f'fade=t=in:d=0.4,fade=t=out:st={fo:.2f}:d=0.6[vo];'
           f'[0:a]afade=t=in:d=0.3,afade=t=out:st={fo:.2f}:d=0.6[ao]')
    m = re.search(r'(s\d+-)?episode-(\d\d)', os.path.basename(src)); pre = f'{m.group(1) or ""}episode-{m.group(2)}-' if m else ''  # saison 2+ : s2-episode-01-
    dst = os.path.join(out, f'{pre}short-{n}-{name}.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t0:.2f}', '-t', f'{d:.2f}', '-i', src, '-i', png,
                    '-filter_complex', flt, '-map', '[vo]', '-map', '[ao]', '-r', '30',
                    '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '160k', dst], check=True)
    print(dst, f'{d:.0f} s')
