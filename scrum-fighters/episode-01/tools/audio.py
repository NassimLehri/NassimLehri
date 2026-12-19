"""Bande-son synthétisée de l'épisode 1 : musique par sections + bruitages
synchronisés sur les événements exportés par l'animation (events.json).
Usage : python3 audio.py events.json audio.wav
"""
import json, sys, wave
import numpy as np

SR = 44100
DUR = 132.0
N = int(SR * DUR)
rng = np.random.default_rng(7)
music = np.zeros(N)
sfx = np.zeros(N)


def t_axis(d):
    return np.arange(int(SR * d)) / SR


def env(n, a=0.01, r=0.3, sustain=True):
    e = np.ones(n)
    na, nr = int(SR * a), int(SR * r)
    if na: e[:na] = np.linspace(0, 1, na)
    if nr and nr < n: e[-nr:] *= np.linspace(1, 0, nr)
    return e


def add(buf, t0, sig, g=1.0):
    i = int(t0 * SR)
    if i >= N: return
    j = min(N, i + len(sig))
    buf[i:j] += sig[: j - i] * g


def smooth(x, k):
    k = max(1, int(k))
    return np.convolve(x, np.ones(k) / k, mode='same')


def note(f, d, harm=8, roll=1.0, a=0.02, r=0.4, vib=0.0):
    t = t_axis(d)
    ph = 2 * np.pi * f * t + (vib * np.sin(2 * np.pi * 5 * t) if vib else 0)
    s = sum(np.sin(n * ph) / (n ** roll) for n in range(1, harm + 1))
    return s * env(len(t), a, r) / 2


def pad(freqs, d, g=0.12):
    s = sum(note(f, d, harm=5, roll=1.4, a=d * 0.3, r=d * 0.4) + note(f * 1.003, d, harm=5, roll=1.4, a=d * 0.3, r=d * 0.4) for f in freqs)
    return s * g / len(freqs)


def taiko(g=1.0):
    t = t_axis(0.7)
    f = 55 + 75 * np.exp(-t * 18)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6)
    nz = smooth(rng.standard_normal(len(t)), 30) * np.exp(-t * 30) * 0.8
    return (s + nz) * g


def noise(d):
    return rng.standard_normal(int(SR * d))


def mtof(m):
    return 440 * 2 ** ((m - 69) / 12)


# ---------------- MUSIQUE ----------------
A2, C3, D3, E3, F3, G3, A3 = (mtof(m) for m in (45, 48, 50, 52, 53, 55, 57))
# 0-9 : nappe sombre
add(music, 0, pad([A2, E3, A3], 9.5, 0.16))
# 9-13 : montée de tambours
for k, t in enumerate(np.concatenate([np.arange(9.6, 11.6, 0.5), np.arange(11.6, 13.0, 0.25), np.arange(13.0, 13.2, 0.0625)])):
    add(music, t, taiko(0.25 + 0.04 * k))
add(music, 9.2, pad([A2, E3], 4.2, 0.12))
# 13.2-19 : thème épique (accords de puissance + tambours)
for t in np.arange(13.2, 19, 0.5):
    add(music, t, taiko(0.55 if int((t - 13.2) * 2) % 4 == 0 else 0.35))
for i, (r, d) in enumerate([(A2, 1.5), (F3 / 2, 1.0), (G3 / 2, 1.0), (A2, 2.3)]):
    t0 = 13.2 + [0, 1.5, 2.5, 3.5][i]
    for f in (r, r * 1.5, r * 2):
        add(music, t0, note(f, d, harm=10, roll=0.9, a=0.02, r=0.3), 0.07)
# 19-34.5 : pulsation de tension
for t in np.arange(19.2, 34.5, 0.3):
    add(music, t, note(A2 if int(t / 0.3) % 8 < 6 else C3, 0.22, harm=6, roll=1.1, a=0.005, r=0.15), 0.09)
add(music, 19, pad([A2, C3, E3], 15.5, 0.1))
# 34.5-40 : choc
add(music, 34.5, pad([A2, mtof(46), E3, mtof(51)], 5.5, 0.14))
# 40-54 : thème du méchant (triton)
for i, t in enumerate(np.arange(40, 54, 1.75)):
    add(music, t, note([D3 / 2, mtof(44) / 2][i % 2], 1.6, harm=7, roll=1.0, a=0.05, r=0.6), 0.14)
add(music, 40, pad([D3, F3, mtof(56)], 14, 0.1))
# 54-66 : drame
add(music, 54, pad([C3, mtof(51), G3], 12, 0.12))
for t in np.arange(58.3, 66, 1.0):
    add(music, t, taiko(0.3))
# 66-74 : espoir (Ren)
add(music, 66, pad([F3, A3, mtof(60), mtof(64)], 8.2, 0.12))
for i, m in enumerate([65, 69, 72, 76, 74, 72, 69, 72]):
    add(music, 66.5 + i * 0.9, note(mtof(m), 0.85, harm=3, roll=2.0, a=0.03, r=0.5), 0.05)
# 74-84 : fanfare pompeuse… légèrement fausse
for i, t in enumerate(np.arange(75.6, 84, 1.2)):
    root = [C3, F3, G3, C3][i % 4]
    for f in (root, root * 1.26, root * 1.5 * (1.012 if i % 3 == 2 else 1)):
        add(music, t, note(f, 1.1, harm=9, roll=0.9, a=0.03, r=0.3), 0.045)
    add(music, t, taiko(0.2))
# 84-95 : analyse : pulsation qui accélère
t = 84.2
while t < 91.5:
    add(music, t, note(A2 * 2, 0.08, harm=4, a=0.002, r=0.05), 0.12)
    t += max(0.08, 0.45 - (t - 84.2) * 0.05)
add(music, 84, pad([A2, mtof(51)], 11, 0.1))
# 95-101 : verdict
add(music, 95, pad([D3, F3, A3], 6.3, 0.13))
# 101.3-106 : VS épique
for t in np.arange(101.3, 106, 0.25):
    add(music, t, taiko(0.5 if int((t - 101.3) * 4) % 4 == 0 else 0.25))
for f in (A2, E3, A3):
    add(music, 101.3, note(f, 4.6, harm=10, roll=0.9, a=0.02, r=1.0), 0.07)
# 106-120.4 : quasi-silence + drone grave
add(music, 106, pad([A2 / 2, mtof(34)], 14.4, 0.16))
# 121-132 : motif héroïque de fin
mel = [(57, .4), (60, .4), (62, .4), (64, .8), (62, .4), (64, .4), (69, 1.6)]
tt = 126.8
for m, d in mel:
    add(music, tt, note(mtof(m), d + 0.1, harm=8, roll=1.0, a=0.02, r=0.2, vib=0.4), 0.08)
    tt += d
add(music, 121.2, pad([A2, E3, mtof(60)], 5.5, 0.12))
add(music, 126.8, pad([A2, E3, A3, mtof(61)], 5.2, 0.14))
for t in np.arange(126.8, 131, 0.5):
    add(music, t, taiko(0.3))

# ---------------- BRUITAGES ----------------
def s_impact(a):
    t = t_axis(1.6)
    boom = np.sin(2 * np.pi * np.cumsum(40 + 80 * np.exp(-t * 10)) / SR) * np.exp(-t * 2.5)
    tk = np.zeros(len(t)); tk0 = taiko(); tk[: len(tk0)] = tk0
    return (boom + smooth(noise(1.6), 8) * np.exp(-t * 9) * 0.7 + tk) * a


def s_whoosh(a):
    d = 0.7; t = t_axis(d); n = noise(d)
    e = np.sin(np.pi * t / d) ** 2
    return (smooth(n, 6) - smooth(n, 60)) * e * 0.8 * a


def s_beep(a):
    t = t_axis(0.09)
    return np.sign(np.sin(2 * np.pi * 1760 * t)) * env(len(t), 0.002, 0.02) * 0.18 * a


def s_alarm(a):
    out = np.zeros(int(SR * 1.5))
    for k in range(3):
        t = t_axis(0.22)
        s = np.sign(np.sin(2 * np.pi * (880 if k % 2 else 660) * t)) * env(len(t), 0.005, 0.03) * 0.14
        i = int(k * 0.4 * SR); out[i:i + len(s)] += s
    return out * a


def s_thunder(a):
    d = 3.0; t = t_axis(d); n = noise(d)
    crack = (n - smooth(n, 4)) * np.exp(-t * 25) * 0.6
    rumble = smooth(n, 220) * 12 * np.exp(-t * 1.2) * (1 + 0.5 * np.sin(2 * np.pi * 3 * t))
    return (crack + rumble) * a


def s_glint(a):
    t = t_axis(0.5)
    f = 2500 + 3000 * t / 0.5
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) * 0.12 * a


def s_crunch(a):
    out = np.zeros(int(SR * 0.6))
    for k in range(6):
        d = 0.05; t = t_axis(d); n = noise(d)
        s = (n - smooth(n, 3)) * np.exp(-t * 60) * 0.5
        i = int((k * 0.035 + rng.random() * 0.02) * SR); out[i:i + len(s)] += s
    return out * a


def s_sting(a):
    return sum(note(f, 2.5, harm=9, roll=0.9, a=0.005, r=2.0) for f in (mtof(57), mtof(58), mtof(63), mtof(64))) * 0.06 * a


def s_fanfare(a):
    out = np.zeros(int(SR * 1.6))
    for i, m in enumerate((60, 64, 67, 72)):
        s = note(mtof(m), 1.3 - i * 0.1, harm=10, roll=0.85, a=0.01, r=0.3) * 0.07
        j = int(i * 0.08 * SR); out[j:j + len(s)] += s
    return out * a


def s_riser(a):
    d = 2.1; t = t_axis(d); n = noise(d)
    f = 200 + 1800 * (t / d) ** 2
    return ((n - smooth(n, 10)) * 0.25 + np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.1) * (t / d) ** 2 * a


def s_glass(a):
    d = 1.6; t = t_axis(d); n = noise(d)
    s = (n - smooth(n, 3)) * np.exp(-t * 8) * 0.6
    for k in range(14):
        f = 2500 + rng.random() * 4500; st = rng.random() * 0.6
        tt = t_axis(0.3); tone = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 18) * 0.12
        i = int(st * SR); s[i:i + len(tone)] += tone[: len(s) - i]
    return s * a


def s_clunk(a):
    t = t_axis(1.0)
    return (np.sin(2 * np.pi * 70 * t) * np.exp(-t * 9) + np.sin(2 * np.pi * 210 * t) * np.exp(-t * 14) * 0.4 + smooth(noise(1.0), 15) * np.exp(-t * 30)) * 0.8 * a


def s_heartbeat(a):
    out = np.zeros(int(SR * 0.6))
    for k, g in ((0, 1.0), (0.22, 0.7)):
        t = t_axis(0.25); s = np.sin(2 * np.pi * (55 + 30 * np.exp(-t * 30)) * t) * np.exp(-t * 18) * g
        i = int(k * SR); out[i:i + len(s)] += s
    return out * 0.9 * a


SFX = dict(impact=s_impact, whoosh=s_whoosh, beep=s_beep, alarm=s_alarm, thunder=s_thunder, glint=s_glint,
           crunch=s_crunch, sting=s_sting, fanfare=s_fanfare, riser=s_riser, glass=s_glass, clunk=s_clunk,
           heartbeat=s_heartbeat, bam=lambda a: s_impact(1.3 * a))

events = json.load(open(sys.argv[1]))
for e in events:
    add(sfx, e['t'], SFX[e['type']](e.get('amp', 1)))

# Réverbération légère (convolution FFT) sur la musique
ir_t = t_axis(1.8)
ir = rng.standard_normal(len(ir_t)) * np.exp(-ir_t * 3.2); ir[0] = 1
L = 1 << int(np.ceil(np.log2(N + len(ir))))
wet = np.fft.irfft(np.fft.rfft(music, L) * np.fft.rfft(ir / np.abs(ir).sum() * 8, L), L)[:N]
mix = 0.75 * music + 0.35 * wet + 0.9 * sfx
# coupure nette au claquement des portes, fondu final
cut = int(120.4 * SR); mix[cut:int(121.1 * SR)] *= np.linspace(0.15, 1, int(121.1 * SR) - cut) ** 2
mix[int(130.5 * SR):] *= np.linspace(1, 0, N - int(130.5 * SR))
mix = np.tanh(mix / (np.percentile(np.abs(mix), 99.9) + 1e-9) * 0.9) * 0.89
# stéréo : léger décalage
left = mix; right = np.concatenate([np.zeros(200), mix[:-200]])
pcm = (np.stack([left, right], 1) * 32767).astype(np.int16)
with wave.open(sys.argv[2], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', sys.argv[2])
