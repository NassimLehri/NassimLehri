"""Bande-son de la version longue : musique par ambiances (moods) + bruitages + voix (ducking, normalisation).
Usage : python3 audio_long.py timeline.json sortie.wav
timeline.json = {"duration": s, "moods": [[t0, t1, mood], ...], "events": [{t, type, amp}, ...],
                 "voices": [{id, t, k}, ...], "voiceDir": "…/voix"}
"""
import json, sys, wave
import numpy as np

SR = 44100
data = json.load(open(sys.argv[1]))
DUR = data['duration'] + 1.0
N = int(SR * DUR)
rng = np.random.default_rng(11)
music = np.zeros(N); sfx = np.zeros(N)


def ta(d): return np.arange(int(SR * d)) / SR
def env(n, a=.01, r=.3):
    e = np.ones(n); na, nr = int(SR * a), int(SR * r)
    if na: e[:na] = np.linspace(0, 1, na)
    if 0 < nr < n: e[-nr:] *= np.linspace(1, 0, nr)
    return e
def add(buf, t0, sig, g=1.0):
    i = int(t0 * SR)
    if i >= N or i < 0: return
    j = min(N, i + len(sig)); buf[i:j] += sig[:j - i] * g
def smooth(x, k):
    k = max(1, int(k)); return np.convolve(x, np.ones(k) / k, mode='same')
def note(f, d, harm=8, roll=1.0, a=.02, r=.4, vib=0.0):
    t = ta(d); ph = 2 * np.pi * f * t + (vib * np.sin(2 * np.pi * 5 * t) if vib else 0)
    return sum(np.sin(n * ph) / n ** roll for n in range(1, harm + 1)) * env(len(t), a, r) / 2
def pad(fs, d, g=.12):
    return sum(note(f, d, 5, 1.4, d * .3, d * .4) + note(f * 1.003, d, 5, 1.4, d * .3, d * .4) for f in fs) * g / len(fs)
def taiko(g=1.0):
    t = ta(.7); f = 55 + 75 * np.exp(-t * 18)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6) + smooth(rng.standard_normal(len(t)), 30) * np.exp(-t * 30) * .8) * g
def noise(d): return rng.standard_normal(int(SR * d))
def mtof(m): return 440 * 2 ** ((m - 69) / 12)


# ---------- ambiances musicales ----------
CUR = None; CUR_OFF = 0.0
def addm(t0, sig, g=1.0):
    i = int((t0 - CUR_OFF) * SR)
    if i < 0 or i >= len(CUR): return
    j = min(len(CUR), i + len(sig)); CUR[i:j] += sig[:j - i] * g
def seg_pad(t0, t1, chords, g, step=8.0):
    t, i = t0, 0
    while t < t1 - .5:
        d = min(step, t1 - t) + 1.5; addm(t, pad([mtof(m) for m in chords[i % len(chords)]], d, g)); t += step; i += 1
def pulse(t0, t1, ms, period, g=.08):
    t, i = t0, 0
    while t < t1:
        addm(t, note(mtof(ms[i % len(ms)]), period * .75, 6, 1.1, .005, period * .5), g); t += period; i += 1
def drums(t0, t1, period, g=.3, accent=4):
    t, i = t0, 0
    while t < t1:
        addm(t, taiko(g * (1.6 if i % accent == 0 else 1))); t += period; i += 1
def melody(t0, t1, seq, beat, g=.05, harm=3, roll=2.0, vib=0):
    t, i = t0, 0
    while t < t1 - beat:
        m, d = seq[i % len(seq)]
        if m: addm(t, note(mtof(m), d * beat * .95, harm, roll, .03, d * beat * .5, vib), g)
        t += d * beat; i += 1

def mood_fill(t0, t1, m):
    if m == 'dark': seg_pad(t0, t1, [[45, 52, 57], [44, 51, 56]], .16, 6)
    elif m == 'epic':
        seg_pad(t0, t1, [[45, 52, 57]], .1, 8); drums(t0, t1, .5, .35)
        for t in np.arange(t0, t1 - 1, 2.0):
            for f in (45, 52, 57): addm(t, note(mtof(f), 1.9, 10, .9, .02, .4), .055)
    elif m == 'calm': seg_pad(t0, t1, [[48, 55, 60, 64], [45, 52, 57, 60]], .1, 6); melody(t0 + 1, t1, [(72, 2), (71, 1), (67, 3), (69, 2), (64, 4)], .5, .035, 4, 1.5)
    elif m == 'tension': seg_pad(t0, t1, [[45, 48, 52]], .1, 8); pulse(t0, t1, [45, 45, 45, 45, 45, 45, 48, 45], .3, .085)
    elif m == 'hero': seg_pad(t0, t1, [[45, 52, 57, 61], [50, 57, 62, 66]], .12, 4); drums(t0, t1, .5, .25); melody(t0, t1, [(69, 1), (72, 1), (74, 1), (76, 2), (74, 1), (76, 1), (81, 3)], .4, .06, 8, 1.0, .3)
    elif m == 'comedy':
        seg_pad(t0, t1, [[48, 52, 55], [53, 57, 60]], .07, 4)
        t, i = t0, 0
        while t < t1:
            addm(t, note(mtof([60, 64, 67, 64, 62, 65, 69, 65][i % 8]), .12, 3, 2.0, .002, .1), .09); t += .35; i += 1
    elif m == 'analysis':
        seg_pad(t0, t1, [[45, 51]], .1, 8); t = t0
        while t < t1: addm(t, note(mtof(69), .08, 4, 1.0, .002, .05), .1); t += max(.1, .45 - (t - t0) * .04)
    elif m == 'sting': addm(t0, pad([mtof(x) for x in (45, 46, 52, 51)], t1 - t0 + 1, .16)); [addm(t0, note(mtof(f), 2.5, 9, .9, .005, 2.0), .05) for f in (57, 58, 63, 64)]
    elif m == 'doubt': seg_pad(t0, t1, [[45, 48, 52, 55]], .11, 8); melody(t0 + .5, t1, [(64, 3), (62, 3), (60, 6)], .5, .03, 3, 2.0)
    elif m == 'soft': seg_pad(t0, t1, [[53, 57, 60, 64]], .1, 6); melody(t0 + .5, t1, [(76, 1), (72, 1), (69, 1), (72, 1), (74, 2), (0, 2)], .45, .035, 2, 2.5)
    elif m == 'hope': seg_pad(t0, t1, [[53, 57, 60, 64], [48, 55, 60, 64], [50, 57, 62, 65]], .12, 4); melody(t0 + .5, t1, [(65, 1), (69, 1), (72, 1), (76, 2), (74, 1), (72, 2)], .5, .045, 3, 2.0)
    elif m == 'villain':
        seg_pad(t0, t1, [[50, 53, 56]], .1, 8)
        for i, t in enumerate(np.arange(t0, t1, 1.75)): addm(t, note(mtof([38, 44][i % 2]), 1.6, 7, 1.0, .05, .6), .14)
    elif m == 'drama': seg_pad(t0, t1, [[48, 51, 55], [44, 48, 51], [46, 50, 53]], .13, 4); drums(t0, t1, 1.0, .2, 2)
    elif m == 'pompous':
        for i, t in enumerate(np.arange(t0, t1 - .5, 1.2)):
            root = [48, 53, 55, 48][i % 4]
            for k, f in enumerate((root, root + 4, root + 7)): addm(t, note(mtof(f) * (1.012 if (i % 3 == 2 and k == 2) else 1), 1.1, 9, .9, .03, .3), .045)
            addm(t, taiko(.18))
    elif m == 'silence': addm(t0, pad([mtof(33), mtof(34)], t1 - t0 + 1, .15))
    elif m == 'night': seg_pad(t0, t1, [[38, 45, 50], [37, 44, 49]], .12, 6); melody(t0 + 1, t1, [(74, 2), (73, 2), (0, 4)], .5, .025, 2, 2.5)
    elif m == 'teaser':
        seg_pad(t0, t0 + 6, [[45, 51, 56]], .14, 6)
        melody(t0 + 6.5, t1 - 1, [(57, 1), (60, 1), (62, 1), (64, 2), (62, 1), (64, 1), (69, 4)], .4, .08, 8, 1.0, .4)
        addm(t0 + 6.5, pad([mtof(x) for x in (45, 52, 57, 61)], t1 - t0 - 6, .14)); drums(t0 + 6.5, t1 - 1.5, .5, .28)
    else: seg_pad(t0, t1, [[45, 52]], .1, 8)

for t0, t1, m in data['moods']:
    CUR = np.zeros(int((t1 - t0 + 4) * SR)); CUR_OFF = t0
    mood_fill(t0, t1, m)
    n1 = min(len(CUR), int((t1 - t0 + 1.2) * SR)); e = np.zeros(len(CUR)); e[:n1] = 1
    fi, fo = int(.4 * SR), int(1.2 * SR); e[:fi] = np.linspace(0, 1, fi); e[n1 - fo:n1] *= np.linspace(1, 0, fo)
    add(music, t0, CUR * e)

# ---------- bruitages ----------
def s_impact(a):
    t = ta(1.6); boom = np.sin(2 * np.pi * np.cumsum(40 + 80 * np.exp(-t * 10)) / SR) * np.exp(-t * 2.5)
    tk = np.zeros(len(t)); k = taiko(); tk[:len(k)] = k
    return (boom + smooth(noise(1.6), 8) * np.exp(-t * 9) * .7 + tk) * a
def s_whoosh(a): d = .7; t = ta(d); n = noise(d); return (smooth(n, 6) - smooth(n, 60)) * np.sin(np.pi * t / d) ** 2 * .8 * a
def s_beep(a): t = ta(.09); return np.sign(np.sin(2 * np.pi * 1760 * t)) * env(len(t), .002, .02) * .18 * a
def s_alarm(a):
    out = np.zeros(int(SR * 1.5))
    for k in range(3):
        t = ta(.22); s = np.sign(np.sin(2 * np.pi * (880 if k % 2 else 660) * t)) * env(len(t), .005, .03) * .14; i = int(k * .4 * SR); out[i:i + len(s)] += s
    return out * a
def s_thunder(a): d = 3.0; t = ta(d); n = noise(d); return ((n - smooth(n, 4)) * np.exp(-t * 25) * .6 + smooth(n, 220) * 12 * np.exp(-t * 1.2) * (1 + .5 * np.sin(2 * np.pi * 3 * t))) * a
def s_glint(a): t = ta(.5); return np.sin(2 * np.pi * np.cumsum(2500 + 6000 * t) / SR) * np.exp(-t * 7) * .12 * a
def s_crunch(a):
    out = np.zeros(int(SR * .6))
    for k in range(6):
        t = ta(.05); n = noise(.05); s = (n - smooth(n, 3)) * np.exp(-t * 60) * .5; i = int((k * .035 + rng.random() * .02) * SR); out[i:i + len(s)] += s
    return out * a
def s_sting(a): return sum(note(mtof(f), 2.5, 9, .9, .005, 2.0) for f in (57, 58, 63, 64)) * .06 * a
def s_fanfare(a):
    out = np.zeros(int(SR * 1.6))
    for i, m in enumerate((60, 64, 67, 72)):
        s = note(mtof(m), 1.3 - i * .1, 10, .85, .01, .3) * .07; j = int(i * .08 * SR); out[j:j + len(s)] += s
    return out * a
def s_riser(a): d = 2.1; t = ta(d); n = noise(d); return ((n - smooth(n, 10)) * .25 + np.sin(2 * np.pi * np.cumsum(200 + 1800 * (t / d) ** 2) / SR) * .1) * (t / d) ** 2 * a
def s_glass(a):
    d = 1.6; t = ta(d); n = noise(d); s = (n - smooth(n, 3)) * np.exp(-t * 8) * .6
    for k in range(14):
        f = 2500 + rng.random() * 4500; tt = ta(.3); tone = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 18) * .12; i = int(rng.random() * .6 * SR); s[i:i + len(tone)] += tone[:len(s) - i]
    return s * a
def s_clunk(a): t = ta(1.0); return (np.sin(2 * np.pi * 70 * t) * np.exp(-t * 9) + np.sin(2 * np.pi * 210 * t) * np.exp(-t * 14) * .4 + smooth(noise(1.0), 15) * np.exp(-t * 30)) * .8 * a
def s_heartbeat(a):
    out = np.zeros(int(SR * .6))
    for k, g in ((0, 1.0), (.22, .7)):
        t = ta(.25); s = np.sin(2 * np.pi * (55 + 30 * np.exp(-t * 30)) * t) * np.exp(-t * 18) * g; i = int(k * SR); out[i:i + len(s)] += s
    return out * .9 * a
def s_fax(a):
    t = ta(1.8); f = np.where((t * 6).astype(int) % 2 == 0, 1100, 2100) + 300 * np.sin(2 * np.pi * 7 * t)
    return (np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .06 + (noise(1.8) - smooth(noise(1.8), 4)) * .04) * env(len(t), .01, .3) * a
def s_murmur(a):
    d = 2.5; t = ta(d); s = np.zeros(len(t))
    for k in range(6):
        n = noise(d); f0 = 140 + rng.random() * 120
        s += smooth(n, 40) * 6 * (0.5 + 0.5 * np.sin(2 * np.pi * (3 + rng.random() * 3) * t + k)) * np.sin(2 * np.pi * f0 * t) * .3
    return s * env(len(t), .4, .8) * .5 * a

def s_applause(a):
    d = 4.0; t = ta(d); s = np.zeros(len(t))
    for k in range(260):  # mains qui claquent, densité qui monte puis retombe
        t0 = rng.random() * (d - .1); n = int(SR * .025); c = noise(.025) * np.exp(-np.arange(n) / SR * 160)
        i = int(t0 * SR); s[i:i + n] += (c - smooth(c, 3)) * (.4 + rng.random() * .6)
    return s * env(len(t), .5, 1.6) * .5 * a

def bell(f, a, d=2.4):  # lame de carillon frappée : fondamentale longue, partiels inharmoniques brefs, petit choc du marteau
    t = ta(d); s = sum(np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) * g for r, k, g in ((1, 1.9, 1), (1.003, 2.1, .5), (2.0, 3.2, .3), (2.76, 6, .28), (5.4, 13, .12)))
    n = int(SR * .012); s[:n] += noise(1)[:n] * np.linspace(.35, 0, n)
    return s * (1 - np.exp(-t * 900)) * env(len(t), .001, .4) * a
def s_ding(a): return bell(659.26, .62 * a)   # sonnette de porte : mi…
def s_dong(a): return bell(523.25, .7 * a)    # …do
def s_cloche(a):  # petite clochette à vent
    return bell(1568, .28 * a, 1.8) + np.pad(bell(2093, .16 * a, 1.5), (int(SR * .3), 0))[:int(SR * 1.8)]
def s_eau(a):  # un filet d'eau dans une tasse : souffle doux et petites bulles
    d = 4.5; t = ta(d); n = noise(d); s = (smooth(n, 3) - smooth(n, 14)) * .22
    for k in range(70):
        t0 = rng.random() * (d - .15); f = 500 + rng.random() * 900; m = int(SR * .07); u = np.arange(m) / SR; i = int(t0 * SR)
        s[i:i + m] += np.sin(2 * np.pi * (f * u + f * 3 * u * u)) * np.exp(-u * 55) * .16 * rng.random()
    return s * env(len(t), .4, .9) * a
def s_pluie(a):
    d = 9.0; n = noise(d); return (smooth(n, 2) - smooth(n, 9)) * .2 * env(len(n), 1.0, 1.4) * a
def s_grillons(a):
    d = 7.0; t = ta(d); g = np.zeros(len(t))
    for f, r, p in ((4300, 2.1, 0), (4650, 1.7, .4)): g += np.sin(2 * np.pi * f * t) * (np.sin(2 * np.pi * 28 * t) > 0) * (((t + p) * r) % 1 < .45)
    return smooth(g, 3) * .05 * env(len(t), .6, 1.2) * a
def s_ronron(a):
    d = 5.0; t = ta(d); n = smooth(noise(d), 60); return n / np.abs(n).max() * (.5 + .5 * np.sign(np.sin(2 * np.pi * 24 * t))) * (.55 + .45 * np.sin(2 * np.pi * .45 * t)) * .5 * env(len(t), .5, .8) * a
def s_sonnerie(a):  # téléphone à l'ancienne, une sonnerie
    t = ta(1.3); return (np.sin(2 * np.pi * 1180 * t) + np.sin(2 * np.pi * 1480 * t)) * (np.sin(2 * np.pi * 21 * t) > 0) * .12 * env(len(t), .01, .3) * a
def s_vibreur(a): t = ta(.7); return np.sign(np.sin(2 * np.pi * 148 * t)) * (.6 + .4 * np.sin(2 * np.pi * 30 * t)) * .1 * env(len(t), .03, .08) * a
def s_gresil(a):  # ligne téléphonique lointaine
    d = 3.5; n = noise(d); g = (smooth(n, 2) - smooth(n, 7)) * .08 + (rng.random(len(n)) > .9994) * .35; return g * env(len(n), .2, .5) * a
def s_mer(a):
    d = 8.0; t = ta(d); n = noise(d); return (smooth(n, 5) - smooth(n, 60)) * (.35 + .65 * np.sin(np.pi * t / 4) ** 2) * .5 * env(len(t), 1.0, 1.5) * a
def s_mouette(a):
    o = np.zeros(int(SR * 1.5))
    for k, t0 in enumerate((0, .42, .8)):
        t = ta(.34); x = np.sin(2 * np.pi * np.cumsum(1500 + 700 * np.sin(np.pi * t / .34)) / SR); x = (x + .4 * np.sign(x)) * np.sin(np.pi * t / .34) * .1 * (1 - .2 * k); i = int(t0 * SR); o[i:i + len(x)] += x
    return o * a
def s_corne(a): t = ta(3.0); return sum(np.sin(2 * np.pi * 92 * n * t) / n for n in range(1, 9)) * .22 * env(len(t), .25, .8) * a
def s_moteur(a):
    d = 8.0; t = ta(d); n = smooth(noise(d), 40); return (sum(np.sin(2 * np.pi * 31 * k * t + k) / k for k in range(1, 7)) * .14 + n * .8) * (.85 + .15 * np.sin(2 * np.pi * 7.7 * t)) * env(len(t), .8, 1.2) * a
def s_clavier(a):
    d = 3.0; o = np.zeros(int(SR * d)); p = .03
    while p < d - .1:
        m = int(SR * .03); u = np.arange(m) / SR; i = int(p * SR); o[i:i + m] += (rng.standard_normal(m) * .5 + np.sin(2 * np.pi * (1100 + rng.random() * 900) * u)) * np.exp(-u * 190) * (.12 + .1 * rng.random()); p += .07 + .1 * rng.random()
    return o * a
def s_gomme(a):
    t = ta(.9); n = noise(.9); return (smooth(n, 3) - smooth(n, 18)) * np.abs(np.sin(2 * np.pi * 4.4 * t)) * .5 * env(len(t), .02, .1) * a
def s_dechire(a):
    t = ta(.5); n = noise(.5); return (n - smooth(n, 4)) * (.4 + .6 * (rng.random(len(t)) > .5)) * np.exp(-t * 3) * .45 * a
_BRUIT = {}
def brouhaha():  # une foule qui parle : quatorze voix (harmoniques et voyelles), syllabes irrégulières
    if 'x' in _BRUIT: return _BRUIT['x']
    d = 5.0; t = ta(d); s = np.zeros(len(t)); V = ((700, 1200), (450, 1900), (320, 2200), (550, 950), (380, 800))
    for k in range(14):
        f0 = (105 if k % 2 else 200) * (1 + .25 * rng.random()); ph = 2 * np.pi * np.cumsum(f0 * (1 + .05 * np.sin(2 * np.pi * (.7 + rng.random()) * t + k))) / SR; o = np.zeros(len(t)); p = rng.random() * .4
        while p < d - .3:
            m = int(SR * (.1 + .14 * rng.random())); i = int(p * SR); m = min(m, len(t) - i); F1, F2 = V[rng.integers(5)]; e = np.sin(np.pi * np.arange(m) / m) ** .7 * (.5 + .5 * rng.random())
            for h in range(1, int(2800 / f0)): w = np.exp(-((h * f0 - F1) / 160) ** 2) + .5 * np.exp(-((h * f0 - F2) / 260) ** 2) + .12 / h; o[i:i + m] += w * np.sin(h * ph[i:i + m]) * e
            p += m / SR + (.03 if rng.random() < .8 else .5 * rng.random())
        s += o * (.5 + .5 * rng.random())
    _BRUIT['x'] = s / np.sqrt(np.mean(s ** 2)) * .07 * env(len(t), .7, 1.0); return _BRUIT['x']
def s_voix(a): return brouhaha() * a                       # au rez-de-chaussée
def s_voix2(a): x = brouhaha(); return smooth(x, 30) * 1.5 * a   # douzième étage : à travers une cloison
def s_voix3(a): x = brouhaha(); return smooth(smooth(x, 90), 60) * 3.2 * a   # trente-sixième étage : un murmure
def s_tiroir(a):  # un tiroir en bois qui glisse puis bute
    t = ta(.9); n = noise(.9); x = (smooth(n, 12) - smooth(n, 120)) * np.sin(np.pi * np.minimum(t / .62, 1)) ** .6 * (.8 + .2 * np.sin(2 * np.pi * 23 * t)) * .9; i = int(.58 * SR); c = s_clunk(.9)[:len(t) - i]; x[i:i + len(c)] += c; return x * a
def s_ascenseur(a):
    d = 5.0; t = ta(d); f = 52 + 10 * np.sin(np.pi * t / d); ph = 2 * np.pi * np.cumsum(f) / SR; return (sum(np.sin(ph * k) / k for k in range(1, 6)) * .13 + smooth(noise(d), 50) * .7) * env(len(t), .7, .9) * a
def s_crayon(a):
    d = 2.2; t = ta(d); n = noise(d); g = np.interp(t, np.arange(0, d + .1, .09), rng.random(len(np.arange(0, d + .1, .09))) ** 1.5); return (smooth(n, 2) - smooth(n, 9)) * g * .3 * env(len(t), .03, .2) * a
def s_gong(a):
    t = ta(3.0); return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) * g for f, d, g in ((110, 1.1, 1), (164, 1.6, .6), (231, 2.2, .45), (297, 3, .3), (412, 4, .2))) * (1 - np.exp(-t * 300)) * .55 * a

# ---------- bruitages du hors-série 10 ----------
def s_riviere(a):  # une rivière : souffle qui ondule et petites bulles
    d = 8.0; t = ta(d); n = noise(d); s = (smooth(n, 3) - smooth(n, 16)) * .16 * (.8 + .2 * np.sin(2 * np.pi * .37 * t)) + smooth(n, 30) * .5
    for k in range(150):
        m = int(SR * .06); i = int(rng.random() * (d - .1) * SR); f = 380 + rng.random() * 900; u = np.arange(m) / SR; s[i:i + m] += np.sin(2 * np.pi * (f * u + f * 4 * u * u)) * np.exp(-u * 60) * .09 * rng.random()
    return s * env(len(t), 1.0, 1.2) * a
def s_goutte(a):  # une goutte d'eau qui résonne
    o = np.zeros(int(SR * 1.8))
    for t0, f, g in ((0, 620, 1), (.13, 900, .35), (.34, 760, .16)):
        u = ta(.5); x = np.sin(2 * np.pi * np.cumsum(f * (1 + 1.6 * np.exp(-((u - .03) / .03) ** 2 * .5) * (u < .09))) / SR) * np.exp(-u * 13) * g; i = int(t0 * SR); o[i:i + len(x)] += x
    return o * .5 * a
def s_tic(a): u = ta(.12); return (np.sin(2 * np.pi * 3100 * u) * np.exp(-u * 130) * .5 + np.sin(2 * np.pi * 1450 * u) * np.exp(-u * 90) * .5 + noise(.12) * np.exp(-u * 420) * .5) * .6 * a
def s_clic(a):  # le poussoir du chronomètre
    o = np.zeros(int(SR * .25))
    for t0, g in ((0, 1), (.07, .6)):
        x = s_tic(1.3 * g); i = int(t0 * SR); o[i:i + len(x)] += x
    return o * a
def s_machines(a):  # l'usine en rythme : presse, rouleaux, échappement d'air (4 s)
    d = 4.2; t = ta(d); s = smooth(noise(d), 45) * 1.1 + sum(np.sin(2 * np.pi * 49 * k * t) / k for k in (1, 2, 3)) * .05
    for k in range(8):
        i = int((.05 + k * .5) * SR); u = ta(.3); x = np.sin(2 * np.pi * (62 if k % 2 == 0 else 96) * u) * np.exp(-u * 16) * (.7 if k % 2 == 0 else .35) + (noise(.3) - smooth(noise(.3), 4)) * np.exp(-u * 55) * .22; s[i:i + len(x)] += x[:len(s) - i]
        if k % 4 == 3: u = ta(.35); x = (noise(.35) - smooth(noise(.35), 3)) * np.sin(np.pi * u / .35) * .12; i += int(.12 * SR); s[i:i + len(x)] += x[:len(s) - i]
    return s * env(len(t), .15, .25) * .7 * a
def s_craie(a):
    d = 1.5; t = ta(d); n = noise(d); return (smooth(n, 2) - smooth(n, 7)) * (.55 + .45 * np.sin(2 * np.pi * 11 * t)) * .34 * env(len(t), .05, .15) * a + np.sin(2 * np.pi * np.cumsum(2300 + 300 * np.sin(2 * np.pi * 3 * t)) / SR) * .012 * env(len(t), .1, .2) * a
def s_marteau(a):
    u = ta(.4); return (np.sin(2 * np.pi * 185 * u) * np.exp(-u * 32) + np.sin(2 * np.pi * 960 * u) * np.exp(-u * 60) * .4 + noise(.4) * np.exp(-u * 160) * .6) * .8 * a
def s_cigales(a):
    d = 7.0; t = ta(d); n = noise(d); w = .55 + .45 * np.sin(2 * np.pi * .45 * t); return ((n - smooth(n, 2)) * (np.sin(2 * np.pi * 62 * t) > -.2) * .05 + np.sin(2 * np.pi * 4900 * t) * (np.sin(2 * np.pi * 62 * t) > 0) * .014) * w * env(len(t), .8, 1.2) * a
def s_grandecloche(a):  # la cloche de l'atelier, au-dessus de toutes les têtes
    d = 5.5; t = ta(d); s = sum(np.sin(2 * np.pi * 294 * r * t) * np.exp(-t * k) * g for r, k, g in ((.5, .55, .8), (1, .8, 1), (1.19, 1.1, .5), (1.5, 1.5, .4), (2, 1.9, .5), (2.67, 3, .3), (3.9, 6, .2)))
    n = int(SR * .02); s[:n] += noise(.02)[:n] * np.linspace(.8, 0, n); return s * env(len(t), .001, .8) * .42 * a
def s_petitecloche(a):  # la même cloche, toute petite
    d = 3.0; t = ta(d); return sum(np.sin(2 * np.pi * 1176 * r * t) * np.exp(-t * k) * g for r, k, g in ((.5, 1.6, .4), (1, 1.7, 1), (1.19, 2.3, .4), (1.5, 3, .3), (2, 4, .3))) * env(len(t), .001, .5) * .22 * a
def s_oiseaux(a):  # chants d'oiseaux
    o = np.zeros(int(SR * 5.0))
    for k in range(9):
        t0 = rng.random() * 4.2; f = 2600 + rng.random() * 1800
        for j in range(int(2 + rng.integers(4))):
            u = ta(.09); x = np.sin(2 * np.pi * np.cumsum(f * (1 + .18 * np.sin(np.pi * u / .09 * (1 + j % 2)))) / SR) * np.sin(np.pi * u / .09) * .07; i = int((t0 + j * .12) * SR); x = x[:max(0, len(o) - i)]; o[i:i + len(x)] += x
    return o * a
def s_envol(a):  # battements d'ailes
    o = np.zeros(int(SR * 1.8))
    for k in range(26):
        u = ta(.06); n = noise(.06); x = (smooth(n, 4) - smooth(n, 24)) * np.sin(np.pi * u / .06) * (1 - k / 30) * .7; i = int((k * .06 + rng.random() * .02) * SR); o[i:i + len(x)] += x
    return o * a
def s_grince(a):  # une vieille roue
    d = 1.6; t = ta(d); f = 640 + 180 * np.sin(2 * np.pi * .8 * t); x = np.sin(2 * np.pi * np.cumsum(f) / SR); return (np.sign(x) * .3 + x) * (np.sin(2 * np.pi * 1.25 * t) ** 2) * (.7 + .3 * rng.random(len(t))) * .09 * env(len(t), .1, .3) * a
def s_vent(a):
    d = 7.0; t = ta(d); n = noise(d); return (smooth(n, 14) - smooth(n, 120)) * (.5 + .5 * np.sin(2 * np.pi * .21 * t - .9)) * .6 * env(len(t), 1.0, 1.5) * a
def s_cle(a):  # une clé à molette qui tombe et rebondit
    o = np.zeros(int(SR * 1.8))
    for t0, g in ((0, 1), (.26, .6), (.42, .38), (.52, .24), (.59, .14)):
        u = ta(.6); x = sum(np.sin(2 * np.pi * f * u) * np.exp(-u * k) for f, k in ((1870, 11), (2950, 15), (4320, 20))) * .26 * g; i = int(t0 * SR); o[i:i + len(x)] += x
    return o * a
def s_arret(a):  # les machines ralentissent et s'arrêtent
    d = 2.4; t = ta(d); f = 95 * (1 - t / d) ** 1.4 + 14; return (sum(np.sin(2 * np.pi * np.cumsum(f * k) / SR) / k for k in range(1, 7)) * .3 + smooth(noise(d), 20) * .5) * (1 - t / d) * a
def s_porte(a):  # lourde porte d'usine
    x = np.concatenate([s_grince(1.6)[:int(SR * .9)], s_impact(.9)]); return x * a

# ---------- bruitages de la saison 3 ----------
def _pose(d, L):  # additionne des sons à des instants donnés
    o = np.zeros(int(SR * d))
    for t0, x in L:
        i = int(t0 * SR); x = x[:max(0, len(o) - i)]; o[i:i + len(x)] += x
    return o
def s_avion(a):
    d = 7.0; t = ta(d); e = np.exp(-((t - 3) / 1.9) ** 2); n = noise(d); return ((smooth(n, 25) * 1.6 + smooth(n, 110) * 4) * .55 + np.sin(2 * np.pi * np.cumsum(330 - 90 * np.clip((t - 2) / 3, 0, 1)) / SR) * .035) * e * env(len(t), .6, .8) * a
def s_roulettes(a):  # valises sur le carrelage
    d = 3.2; t = ta(d); n = noise(d); return (smooth(n, 9) - smooth(n, 60)) * (.45 + .55 * (np.sin(2 * np.pi * 9 * t) > .55)) * .5 * env(len(t), .3, .6) * a
def s_page(a):
    t = ta(.42); n = noise(.42); return (smooth(n, 2) - smooth(n, 11)) * np.sin(np.pi * t / .42) ** 1.4 * (.7 + .3 * np.sin(2 * np.pi * 31 * t)) * .5 * a
def s_pages(a): return _pose(1.7, [(k * .15 - k * k * .003, s_page(.55 + .06 * k)) for k in range(8)]) * a
def s_frappe(a): u = ta(.14); return (np.sin(2 * np.pi * 150 * u) * np.exp(-u * 42) + noise(.14) * np.exp(-u * 130) * .4) * .6 * a
def s_tampon(a):
    u = ta(.7); return (np.sin(2 * np.pi * np.cumsum(70 + 70 * np.exp(-u * 30)) / SR) * np.exp(-u * 11) + smooth(noise(.7), 4) * np.exp(-u * 45) * .9) * 1.1 * a
def s_disque(a):  # le disque raye
    d = .75; t = ta(d); f = np.where(t < .2, 400 + 5200 * t, np.where(t < .42, 1450 - 5000 * (t - .2), 350 + 1900 * (t - .42))); n = noise(d); x = np.sin(2 * np.pi * np.cumsum(f) / SR); return ((x + .5 * np.sign(x)) * .22 + (smooth(n, 2) - smooth(n, 8)) * .5) * env(len(t), .01, .12) * .8 * a
def s_ampoule(a):  # une ampoule gresille puis claque
    d = 1.0; t = ta(d); b = np.sign(np.sin(2 * np.pi * 100 * t)) * (rng.random(len(t)) > .5) * .12 * (t < .55); return _pose(1.2, [(0, b), (.55, s_glass(.35)[:int(SR * .5)]), (.55, s_frappe(.9))]) * a
def s_gresillement(a): d = 1.4; t = ta(d); return np.sign(np.sin(2 * np.pi * 100 * t)) * np.repeat(rng.random(len(t) // 2205 + 1) > .45, 2205)[:len(t)] * .1 * env(len(t), .02, .2) * a
def _ha(f0, n, pas, k=.5):  # un rire : syllabes « ha » qui descendent
    L = []
    for j in range(n):
        u = ta(.13); f = f0 * (1.12 - .05 * j); ph = 2 * np.pi * np.cumsum(f * (1 + .1 * np.sin(np.pi * u / .13))) / SR
        x = sum(np.sin(h * ph) * (np.exp(-((h * f - 800) / 320) ** 2) + .6 * np.exp(-((h * f - 1300) / 350) ** 2) + .1 / h) for h in range(1, max(2, int(3200 / f)))) * np.sin(np.pi * u / .13) ** .7; L.append((j * pas, (x + smooth(noise(.13), 3) * .35 * np.sin(np.pi * u / .13)) * k * (1 - .07 * j)))
    return _pose(n * pas + .2, L)
def s_rires(a): return _pose(3.2, [(rng.random() * 1.1 + .12 * k, _ha(f, 5 + k % 3, .16 + .02 * (k % 3), .16)) for k, f in enumerate((135, 240, 265, 150, 120, 255, 285, 140))]) * a
def s_enfants(a):  # une cour de recreation, au loin
    x = _pose(4.0, [(rng.random() * 2.8, _ha(390 + 150 * rng.random(), 4 + k % 3, .14, .12)) for k in range(13)]); return smooth(x, 3) * env(len(x), .4, .8) * a
def s_aura(a):  # le souffle dore de la legende
    d = 3.6; t = ta(d); n = noise(d); return ((smooth(n, 5) - smooth(n, 50)) * (.5 + .5 * smooth(np.repeat(rng.random(int(d * 18) + 1), SR // 18)[:len(t)], 900)) * .42 + sum(np.sin(2 * np.pi * f * t + k) for k, f in enumerate((440, 554.4, 659.3, 880))) * .018 * (1 + .3 * np.sin(2 * np.pi * 5 * t))) * env(len(t), .5, 1.0) * a
def s_gare(a):  # carillon d'annonce
    return _pose(3.4, [(0, bell(523.25, .3, 1.6)), (.34, bell(659.26, .3, 1.6)), (.68, bell(783.99, .3, 1.6)), (1.02, bell(1046.5, .32, 2.2))]) * a
def s_tambour(a): return taiko(.85 * a)
def s_entree(a): return _pose(1.7, [(0, taiko(.7)), (.16, taiko(.55)), (.32, taiko(1.0)), (.34, s_gong(.35)[:int(SR * 1.3)])]) * a
def s_roulement(a):
    d = 2.6; return _pose(d + .3, [(k * .062, s_frappe(.14 + .5 * (k * .062 / d) ** 2)) for k in range(int(d / .062))]) * a
def s_photo(a): return _pose(.35, [(0, s_tic(.8)), (.06, s_page(.35)[:int(SR * .2)]), (.13, s_tic(.6))]) * a
def s_verre(a):  # un verre pose sur une table
    u = ta(.9); return (sum(np.sin(2 * np.pi * f * u) * np.exp(-u * k) * g for f, k, g in ((2210, 9, 1), (3480, 13, .6), (5150, 19, .35))) * .2 + np.sin(2 * np.pi * 190 * u) * np.exp(-u * 45) * .4) * a
def s_gorgee(a): return _pose(.8, [(k * .26, np.sin(2 * np.pi * np.cumsum(170 + 260 * np.sin(np.pi * ta(.13) / .13)) / SR) * np.sin(np.pi * ta(.13) / .13) * .35) for k in range(3)]) * a
def s_feuilles(a):
    d = 3.4; t = ta(d); n = noise(d); g = np.interp(t, np.linspace(0, d, 40), rng.random(40)); return (smooth(n, 3) - smooth(n, 12)) * g * .3 * env(len(t), .7, 1.0) * a
def s_pas(a): u = ta(.22); return (np.sin(2 * np.pi * 105 * u) * np.exp(-u * 34) + (smooth(noise(.22), 4)) * np.exp(-u * 60) * .5) * .55 * a
def s_talon(a): u = ta(.9); x = (np.sin(2 * np.pi * 420 * u) * np.exp(-u * 70) + noise(.9) * np.exp(-u * 190) * .5) * .5; return (x + np.pad(smooth(x, 6) * .35, (int(SR * .09), 0))[:len(x)] + np.pad(smooth(x, 12) * .22, (int(SR * .19), 0))[:len(x)]) * a   # pas dans un hall de marbre
def s_coulisse(a):  # porte coulissante en bois
    t = ta(1.0); n = noise(1.0); x = (smooth(n, 8) - smooth(n, 70)) * np.sin(np.pi * np.minimum(t / .75, 1)) ** .7 * .6; return _pose(1.3, [(0, x), (.74, s_clunk(.5)[:int(SR * .5)])]) * a
def s_scotch(a): t = ta(.9); n = noise(.9); return (n - smooth(n, 3)) * (np.sin(2 * np.pi * 70 * t) > -.1) * np.sin(np.pi * t / .9) ** .5 * .22 * a
def s_bloque(a):  # l'ascenseur qui se bloque
    return _pose(2.6, [(0, s_ascenseur(.9)[:int(SR * .9)]), (.85, s_clunk(1.2)), (.9, s_grince(.9)), (1.5, s_clunk(.5))]) * a
def s_erreur(a): return _pose(.55, [(0, np.sign(np.sin(2 * np.pi * 220 * ta(.18))) * .12 * env(int(SR * .18), .005, .04)), (.22, np.sign(np.sin(2 * np.pi * 165 * ta(.28))) * .12 * env(int(SR * .28), .005, .08))]) * a
S3 = {k[2:]: v for k, v in list(globals().items()) if k.startswith('s_')}
SFX = dict(riviere=s_riviere, goutte=s_goutte, tic=s_tic, clic=s_clic, machines=s_machines, craie=s_craie, marteau=s_marteau, cigales=s_cigales, grandecloche=s_grandecloche, petitecloche=s_petitecloche, oiseaux=s_oiseaux, envol=s_envol, grince=s_grince, vent=s_vent, cle=s_cle, arret=s_arret, porte=s_porte, impact=s_impact, bam=lambda a: s_impact(1.3 * a), whoosh=s_whoosh, beep=s_beep, alarm=s_alarm, thunder=s_thunder, glint=s_glint, gong=s_gong,
           crunch=s_crunch, sting=s_sting, fanfare=s_fanfare, riser=s_riser, glass=s_glass, clunk=s_clunk, heartbeat=s_heartbeat, fax=s_fax, murmur=s_murmur, ding=s_ding, sonnerie=s_sonnerie, vibreur=s_vibreur, gresil=s_gresil, mer=s_mer, mouette=s_mouette, corne=s_corne, moteur=s_moteur, clavier=s_clavier, gomme=s_gomme, dechire=s_dechire, voix=s_voix, voix2=s_voix2, voix3=s_voix3, tiroir=s_tiroir, ascenseur=s_ascenseur, crayon=s_crayon, cloche=s_cloche, eau=s_eau, pluie=s_pluie, grillons=s_grillons, ronron=s_ronron, dong=s_dong, applause=s_applause)
SFX = {**S3, **SFX}
for e in data['events']:
    add(sfx, e['t'], SFX[e['type']](e.get('amp', 1)))

ir_t = ta(1.8); ir = rng.standard_normal(len(ir_t)) * np.exp(-ir_t * 3.2); ir[0] = 1
L = 1 << int(np.ceil(np.log2(N + len(ir))))
wet = np.fft.irfft(np.fft.rfft(music, L) * np.fft.rfft(ir / np.abs(ir).sum() * 8, L), L)[:N]
bed = .75 * music + .35 * wet + .9 * sfx
bed = np.tanh(bed / (np.percentile(np.abs(bed), 99.9) + 1e-9) * .9) * .89

# ---------- voix ----------
# Chaque voix est normalisée sur le niveau RMS de ses passages parlés (les pensées
# sortent ~8 dB plus bas du TTS, les chuchotements aussi), puis posée à son repère.
MAKEUP_DB, LIMIT = 3.5, 10 ** (-2 / 20)
VOICE_RMS = {'say': -19.0, 'off': -19.5, 'center': -19.0, 'think': -21.0, 'whisper': -22.0}
VOICE_CREST = 15.0  # dB au-dessus du RMS visé : coupe les pics de souffle des prises très faibles (ex. E01-042)
voice = np.zeros(N)
def peak_limit(x, thr, blk=110, rel=.08):
    nb = -(-len(x) // blk); pk = np.zeros(nb * blk); pk[:len(x)] = np.abs(x); pk = pk.reshape(nb, blk).max(1)
    pk = np.maximum.reduce([pk, np.concatenate([pk[1:], [0]]), np.concatenate([[0], pk[:-1]])])
    need = np.minimum(1, thr / (pk + 1e-9)); gl = np.empty(nb); y = 1.0; r = np.exp(-blk / (rel * SR))
    for i, u in enumerate(need):
        y = u if u < y else u + (y - u) * r; gl[i] = y
    return x * np.interp(np.arange(len(x)), np.arange(nb) * blk + blk / 2, gl)
SPEED = float(data.get('voiceSpeed', 1.0))  # voix légèrement accélérées, sans changer la hauteur
def load_voice(f):
    if SPEED != 1.0:
        import subprocess
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-af', f'atempo={SPEED}', '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'],
                             capture_output=True, check=True).stdout
        return np.frombuffer(raw, np.int16).astype(np.float64) / 32768
    with wave.open(f) as w:
        sr, ch = w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
    if ch > 1: x = x.reshape(-1, ch).mean(1)
    if sr != SR: x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x)
    return x
for v in data.get('voices', []):
    f = f"{data['voiceDir']}/{v['id']}.wav"
    try: x = load_voice(f)
    except FileNotFoundError: continue
    fr = len(x) // 1024 * 1024
    rms = np.sqrt((x[:fr].reshape(-1, 1024) ** 2).mean(1)) if fr else np.array([np.sqrt((x ** 2).mean())])
    act = rms[rms > rms.max() * .1]
    g = 10 ** (VOICE_RMS.get(v['k'], -19.0) / 20) / (np.sqrt((act ** 2).mean()) + 1e-9)
    x = peak_limit(x * g, 10 ** ((VOICE_RMS.get(v['k'], -19.0) + VOICE_CREST) / 20)); n = len(x); e = np.ones(n); k = min(n // 4, int(.008 * SR)); e[:k] = np.linspace(0, 1, k); e[n - k:] = np.linspace(1, 0, k)
    add(voice, v['t'], x * e)

# Ducking : la musique et les bruitages baissent d'environ 10 dB sous les voix
# (attaque 60 ms, relâche 400 ms), puis le tout passe par un limiteur doux.
act = (np.abs(voice) > 10 ** (-45 / 20)).astype(float)
hop = 441; a = act[:N // hop * hop].reshape(-1, hop).max(1)
fa, fr_ = np.exp(-hop / (.06 * SR)), np.exp(-hop / (.4 * SR)); env_ = np.zeros(len(a)); y = 0.0
for i, u in enumerate(a):
    y = u + (y - u) * (fa if u > y else fr_); env_[i] = y
duck = 1 - (1 - 10 ** (-10 / 20)) * np.interp(np.arange(N), np.arange(len(a)) * hop + hop / 2, env_)
mix = bed * duck * .8 + voice
mix[int((DUR - 2.5) * SR):] *= np.linspace(1, 0, N - int((DUR - 2.5) * SR))
# Gain de rattrapage puis limiteur de crête (anticipation 5 ms, relâche 120 ms) : vise ≈ -16 LUFS, crêtes à -2 dBFS (marge pour les crêtes inter-échantillons).
mix *= 10 ** (MAKEUP_DB / 20)
blk = 220; nb = -(-N // blk); pk = np.zeros(nb * blk); pk[:N] = np.abs(mix)
C = blk * 1000  # crêtes vraies : on mesure sur le signal suréchantillonné ×4 (les bips carrés débordent entre les échantillons)
for i in range(0, N, C):
    seg = mix[max(0, i - 64):i + C + 64]; up = np.abs(np.fft.irfft(np.fft.rfft(seg), 4 * len(seg)) * 4)
    up = up.reshape(-1, 4).max(1)[i - max(0, i - 64):][:C]; pk[i:i + len(up)] = np.maximum(pk[i:i + len(up)], up)
pk = pk.reshape(nb, blk).max(1)
pk = np.maximum.reduce([pk, np.concatenate([pk[1:], [0]]), np.concatenate([[0], pk[:-1]])])
need = np.minimum(1, LIMIT / (pk + 1e-9)); gl = np.empty(nb); y = 1.0; rel = np.exp(-blk / (.12 * SR))
for i, u in enumerate(need):
    y = u if u < y else u + (y - u) * rel; gl[i] = y
mix = mix * np.interp(np.arange(N), np.arange(nb) * blk + blk / 2, gl)
mix = np.clip(mix, -LIMIT, LIMIT)
print('voix posées :', len(data.get('voices', [])), '— réduction max du limiteur', round(20 * np.log10(gl.min()), 1), 'dB à', round(gl.argmin() * blk / SR, 1), 's')
pcm = (np.stack([mix, np.concatenate([np.zeros(200), mix[:-200]])], 1) * 32767).astype(np.int16)
with wave.open(sys.argv[2], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('audio ok', round(DUR, 1), 's')
