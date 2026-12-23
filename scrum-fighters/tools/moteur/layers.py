#!/usr/bin/env python3
"""Calques « motion design » : sépare chaque illustration en personnages (premier plan) et décor comblé.

Usage (Python où rembg est installé) : python layers.py <dossier_episode> [--force]
Sortie : images/layers/<id>_fg.png (personnages, transparence), <id>_bg.jpg (décor sans personnages),
         images/layers/manifest.js (window.LAYERS = {id: true}).
Les images sur fond vert, les plans sans personnage (« Gros_plan_sa_main », écrans…) peuvent être exclus
dans shots.js avec flat: true, ou listées dans images/layers/exclus.txt (détourage raté).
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
    # personnages : détourage net (pas de zones semi-transparentes où l'on verrait le décor flou au travers)
    import cv2
    src = np.asarray(im); h, w = a.shape
    # personnages « pleins » : contour extérieur du détourage, rempli (le détourage rate souvent des morceaux
    # de costume sombre : sans ça, on verrait le décor au travers)
    m = (a > .35).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    solid = np.zeros_like(m); cv2.drawContours(solid, [c for c in cnts if cv2.contourArea(c) > h * w * .002], -1, 1, -1)
    if solid.mean() < .02:
        print(f'{pid} : pas de calques (détourage trop faible)'); continue
    alpha = cv2.GaussianBlur(solid.astype(np.float32), (0, 0), 1.2)
    cut = Image.fromarray(np.dstack([src, (alpha * 255).astype(np.uint8)]), 'RGBA')
    # décor : la zone des personnages (bien élargie) est reconstruite par inpainting, calculé en réduit puis lissé
    mk = cv2.dilate(solid, np.ones((13, 13), np.uint8)) > 0   # juste sous les personnages (+ la marge de leur petit mouvement)
    k = 4
    small = cv2.resize(src, (w // k, h // k), interpolation=cv2.INTER_AREA)
    msmall = cv2.dilate(cv2.resize(mk.astype(np.uint8) * 255, (w // k, h // k), interpolation=cv2.INTER_NEAREST), np.ones((5, 5), np.uint8))
    fill = cv2.inpaint(cv2.cvtColor(small, cv2.COLOR_RGB2BGR), msmall, 12, cv2.INPAINT_TELEA)
    fill = cv2.cvtColor(cv2.resize(fill, (w, h), interpolation=cv2.INTER_CUBIC), cv2.COLOR_BGR2RGB)
    fill = cv2.GaussianBlur(fill, (0, 0), 3)
    soft = cv2.GaussianBlur(mk.astype(np.float32), (0, 0), 1.5)[..., None]
    bg = (src * (1 - soft) + fill * soft).clip(0, 255).astype(np.uint8)
    Image.fromarray(bg).save(bg_p, quality=90)
    cut.save(fg_p)
    done[pid] = True
    print(f'{pid} : calques ({cover:.0%} de personnages)', flush=True)
ex = os.path.join(ldir, 'exclus.txt')  # détourages ratés, repérés à l'œil : image simple pour ceux-là
if os.path.exists(ex):
    for l in open(ex):
        if l.strip() and not l.startswith('#'): done.pop(l.strip(), None)
open(os.path.join(ldir, 'manifest.js'), 'w').write('window.LAYERS = ' + json.dumps(done) + ';\n')
print(len(done), 'images en calques')
