#!/usr/bin/env python3
"""Contrôle du timbre : repère les prises où un personnage n'a plus sa voix (trop aiguë, trop grave, ou simple souffle).

Pour chaque réplique : hauteur médiane, part de voix timbrée et centre de gravité du spectre, comparés aux autres prises
du même personnage (tous épisodes donnés confondus). Usage : python3 tools/controle_timbre.py episode-02 episode-03 …
"""
import json, os, sys, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def mesure(f):
    with wave.open(f) as w:
        r = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(float)
        if w.getnchannels() == 2: x = x[::2]
    n = int(.04 * r); h = np.hanning(n); m = len(x) // (n // 2) - 1
    if m < 2: return 0, 0, 0
    A = np.stack([x[i * (n // 2):i * (n // 2) + n] for i in range(m)]); e = np.sqrt((A ** 2).mean(1)); A = A[e > max(150, .12 * np.percentile(e, 95))]
    A = (A - A.mean(1, keepdims=True)) * h; S = (np.abs(np.fft.rfft(A)) ** 2).sum(0); fr = np.fft.rfftfreq(n, 1 / r)
    C = np.fft.irfft(np.abs(np.fft.rfft(A, 2 * n)) ** 2)[:, :n]; C /= C[:, :1] + 1e-9
    lo, hi = int(r / 400), int(r / 65); k = lo + C[:, lo:hi].argmax(1); v = C[np.arange(len(C)), k]
    ok = v > .45
    return (float(np.median(r / k[ok])) if ok.sum() > 3 else 0), float(ok.mean()), float((S * fr).sum() / S.sum())


if __name__ == '__main__':
    R = []
    for ep in sys.argv[1:]:
        for d in json.load(open(os.path.join(ROOT, ep, 'voix', 'manifest.json'), encoding='utf-8')):
            f = os.path.join(ROOT, ep, 'voix', d['filename'])
            if os.path.exists(f): R.append((d, *mesure(f)))
    for who in sorted({r[0]['character'] for r in R}):
        L = [r for r in R if r[0]['character'] == who]; F = [r[1] for r in L if r[1] and r[2] > .3]
        if len(F) < 4: continue
        ref = np.median(F)
        for d, f0, vo, ce in L:
            ec = 12 * np.log2(f0 / ref) if f0 else 0
            souffle = vo < .22
            if abs(ec) > 5 or souffle:
                print(f"{who:10s} réf {ref:3.0f} | {d['id']} {f0:3.0f} Hz ({ec:+.0f} ½t) timbré {vo:.2f} centre {ce:4.0f}{' SOUFFLE' if souffle else ''} | {d.get('intention', '')[:30]} | {d['text'][:60]}")
