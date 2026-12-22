#!/usr/bin/env python3
"""Calques « motion design » : sépare chaque illustration en personnages (premier plan) et décor comblé.

Usage (Python où rembg est installé) : python layers.py <dossier_episode> [--force]
Sortie : images/layers/<id>_fg.png (personnages, transparence), <id>_bg.jpg (décor sans personnages),
         images/layers/manifest.js (window.LAYERS = {id: true}).
Les images sur fond vert, les plans sans personnage (« Gros_plan_sa_main », écrans…) peuvent être exclus
dans shots.js avec flat: true.
"""
import glob, json, os, sys
import numpy as np
from PIL import Image, ImageFilter
from rembg import remove, new_session

ep = sys.argv[1]; force = '--force' in sys.argv
idir = os.path.join(ep, 'images'); ldir = os.path.join(idir, 'layers'); os.makedirs(ldir, exist_ok=True)
ses = new_session('isnet-anime')
done = {}
for f in sorted(glob.glob(os.path.join(idir, '*.png')) + glob.glob(os.path.join(idir, '*.jpg'))):
    name = os.path.basename(f); pid = name.split('_')[0].split('.')[0]
    if 'fond_vert' in name.lower() or pid.startswith('00'):
        continue
    fg_p, bg_p = os.path.join(ldir, pid + '_fg.png'), os.path.join(ldir, pid + '_bg.jpg')
    if not force and os.path.exists(fg_p) and os.path.exists(bg_p) and os.path.getmtime(fg_p) > os.path.getmtime(f):
        done[pid] = True; continue
    im = Image.open(f).convert('RGB')
    cut = remove(im, session=ses)
    a = np.asarray(cut.getchannel('A')).astype(float) / 255
    cover = (a > .5).mean()
    if cover < .02 or cover > .75:  # rien de détouré, ou presque toute l'image : pas de calques
        print(f'{pid} : pas de calques (couverture {cover:.0%})'); continue
    # décor : la zone des personnages (élargie) est comblée par diffusion, du plus grossier au plus fin
    mk = np.asarray(Image.fromarray((a > .1).astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(31))) > 0
    bg = np.asarray(im).astype(float); fill = bg.copy(); known = (~mk).astype(float)
    for r in (64, 32, 16, 8, 4):
        w = np.asarray(Image.fromarray((known * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(float) / 255
        for ch in range(3):
            v = np.asarray(Image.fromarray((bg[..., ch] * known).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(float)
            fill[..., ch] = np.where(mk & ((w > .15) | (r == 64)), v / np.maximum(w, 1e-3), fill[..., ch])
    Image.fromarray(fill.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1)).save(bg_p, quality=90)
    cut.save(fg_p)
    done[pid] = True
    print(f'{pid} : calques ({cover:.0%} de personnages)', flush=True)
open(os.path.join(ldir, 'manifest.js'), 'w').write('window.LAYERS = ' + json.dumps(done) + ';\n')
print(len(done), 'images en calques')
