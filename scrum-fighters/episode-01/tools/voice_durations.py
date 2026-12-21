#!/usr/bin/env python3
"""Rogne les silences des voix/*.wav et écrit voix/durees.js (durée de chaque réplique)."""
import glob, json, os, sys, wave
import numpy as np
d = os.path.join(sys.argv[1] if len(sys.argv) > 1 else '.', 'voix'); out = {}
for f in sorted(glob.glob(os.path.join(d, 'E*.wav'))):
    with wave.open(f) as w:
        p = w.getparams(); x = np.frombuffer(w.readframes(p.nframes), np.int16)
    sr = p.framerate; a = np.abs(x.astype(float)); loud = np.where(a > 600)[0]
    if len(loud):
        i0 = max(0, loud[0] - int(.08 * sr)); i1 = min(len(x), loud[-1] + int(.15 * sr))
        if i0 > 0 or i1 < len(x):
            x = x[i0:i1]
            with wave.open(f, 'wb') as w: w.setparams(p); w.writeframes(x.tobytes())
    out[os.path.basename(f)[:-4]] = round(len(x) / sr, 2)
open(os.path.join(d, 'durees.js'), 'w').write('window.VOIX = ' + json.dumps(out, indent=0) + ';\n')
print(len(out), 'voix, total', round(sum(out.values()), 1), 's')
