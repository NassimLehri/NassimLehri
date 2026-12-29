"""Prépare les illustrations : manifeste des images par numéro de plan et
détourage des images sur fond vert (fichiers contenant « fond_vert »).
Usage : python3 prepare_images.py <dossier_episode>
"""
import glob, json, os, re, sys
import numpy as np
from PIL import Image

ep = sys.argv[1]
img_dir = os.path.join(ep, 'images')
cut_dir = os.path.join(img_dir, 'cut')
os.makedirs(cut_dir, exist_ok=True)
images, cuts = {}, {}
for f in sorted(glob.glob(os.path.join(img_dir, '*.png')) + glob.glob(os.path.join(img_dir, '*.jpg'))):
    name = os.path.basename(f)
    pid = re.sub(r'^s\d+e\d+-', '', name, flags=re.I).split('_')[0].split('.')[0]
    images[pid] = name
    if 'fond_vert' in name.lower():
        out = os.path.join(cut_dir, pid + '.png')
        if True:
            a = np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
            r, g, b = a[..., 0], a[..., 1], a[..., 2]
            greenness = g - np.maximum(r, b)
            alpha = np.clip(1 - (greenness - 40) / 60, 0, 1)
            # suppression du débordement vert (despill)
            a[..., 1] = np.minimum(g, np.maximum(r, b))
            rgba = np.dstack([a, alpha * 255]).astype(np.uint8)
            Image.fromarray(rgba, 'RGBA').save(out)
        cuts[pid] = 'cut/' + pid + '.png'
with open(os.path.join(img_dir, 'manifest.js'), 'w') as fh:
    fh.write('window.IMAGES = ' + json.dumps(images, ensure_ascii=False) + ';\n')
    fh.write('window.CUTS = ' + json.dumps(cuts, ensure_ascii=False) + ';\n')
print(f'{len(images)} images, {len(cuts)} détourées')
