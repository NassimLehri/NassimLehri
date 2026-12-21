#!/usr/bin/env python3
"""Génère les voix d'un épisode en local et gratuitement avec Chatterbox Multilingual (licence MIT).

Chaque personnage a une voix de référence dans tools/voix-ref/<PERSONNAGE>.wav : Chatterbox la copie,
puis règle l'émotion d'après le type de réplique et l'intention notée dans voix-episode-NN.csv.

Usage (avec le Python où chatterbox-tts est installé) :
  python gen_voices_cb.py ../episode-02                 # toutes les répliques qui manquent
  python gen_voices_cb.py ../episode-01 --redo E01-004  # refaire des répliques
  python gen_voices_cb.py ../episode-01 --redo-ren      # refaire celles qui contiennent « Ren »
Sortie : <episode>/voix/<ID>.wav + voix/manifest.json et manifest.csv.
"""
import argparse, csv, glob, json, os, re, sys, time
import torch, torchaudio as ta

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, 'voix-ref')
MODEL = 'chatterbox-multilingual'

# Prononciation : ce qui est écrit dans le script → ce qu'on fait lire au moteur.
PRON = [
    (r'\bRen\b', 'Renne'),
    (r'\bSAFe\b', 'Safe'),
    (r'\bPO\b', 'Pé-O'),
    (r'\bCodir\b', 'Codir'),
    (r'\bPI Planning\b', 'Pi Planning'),
    (r'\bCEO\b', 'P.D.G.'),
    (r'\bCDD\b', 'C.D.D.'),
    (r'\bUSB\b', 'U.S.B.'),
    (r'\bKPI\b', 'K.P.I.'),
    (r'\bIT\b', 'I.T.'),
    (r'(\d+) ?%', r'\1 pour cent'),
    (r'«|»', ''),
]


def spoken(text):
    for a, b in PRON:
        text = re.sub(a, b, text)
    return re.sub(r'\s+', ' ', text).strip()


def emotion(kind, intention):
    """Renvoie (exaggeration, cfg_weight) d'après le type et l'intention."""
    s = f'{kind} {intention}'.lower()
    if re.search(r'cri|hurl|explos|furi|rage|colère|enrag|tonn|aboie|frappe', s):
        return 1.1, 0.3
    if re.search(r'excit|enthousias|joie|triomph|épique|fier|défi|déterm|exalt', s):
        return 0.8, 0.4
    if re.search(r'chuchot|murmur|basse|souffl|pensée|intime|brisé|triste|las|épuis|fatigu|doux|douce|tendre', s):
        return 0.35, 0.5
    if re.search(r'narrateur|bande-annonce|récitatif', s):
        return 0.6, 0.45
    return 0.5, 0.5


def _norm(s):
    import unicodedata
    s = unicodedata.normalize('NFD', s.lower())
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r"[^a-z ]", " ", s).split()


def fidelity(asr, wav, sr, text):
    """Retranscrit la prise et renvoie sa ressemblance au texte (0 à 1). Les chiffres sont ignorés."""
    import difflib, numpy as np
    x = wav.squeeze().numpy()
    n = int(len(x) * 16000 / sr)
    x = np.interp(np.arange(n) * sr / 16000, np.arange(len(x)), x).astype(np.float32)
    segs, _ = asr.transcribe(x, language='fr', beam_size=1)
    heard = ' '.join(sg.text for sg in segs)
    a = [w for w in _norm(text)]; b = [w for w in _norm(heard)]
    return difflib.SequenceMatcher(None, a, b).ratio(), heard.strip()


def ref_for(char):
    p = os.path.join(REF, char + '.wav')
    if os.path.exists(p):
        return p
    return os.path.join(REF, 'COLLÈGUE.wav')  # figurants


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('episode')
    ap.add_argument('--redo', default='')
    ap.add_argument('--redo-ren', action='store_true')
    ap.add_argument('--recheck', action='store_true', help='refaire les prises Chatterbox jamais vérifiées')
    ap.add_argument('--redo-chars', default='', help='refaire les répliques de ces personnages (séparés par des virgules)')
    ap.add_argument('--seed', type=int, default=1234, help='graine de départ (changer pour obtenir d\'autres prises)')
    args = ap.parse_args()

    ep = os.path.abspath(args.episode)
    src = glob.glob(os.path.join(ep, 'voix-episode-*.csv'))[0]
    rows = []
    with open(src, encoding='utf-8-sig') as f:
        for i, r in enumerate(csv.DictReader(f, delimiter=';')):
            if r['personnage'] == 'personnage' or not r['réplique'].strip():
                continue
            rows.append({'id': r['id'], 'order': i + 1, 'character': r['personnage'], 'kind': r['type'],
                         'intention': r.get('intention') or '', 'text': r['réplique']})

    vdir = os.path.join(ep, 'voix'); os.makedirs(vdir, exist_ok=True)
    manp = os.path.join(vdir, 'manifest.json')
    manifest = {d['id']: d for d in json.load(open(manp, encoding='utf-8'))} if os.path.exists(manp) else {}
    redo = set(filter(None, args.redo.split(',')))
    if args.redo_ren:
        redo |= {r['id'] for r in rows if re.search(r'\bRen\b', r['text'])}
    chars = set(filter(None, args.redo_chars.split(',')))
    if chars:
        redo |= {r['id'] for r in rows if r['character'] in chars and os.path.exists(os.path.join(vdir, r['id'] + '.wav'))
                 and manifest.get(r['id'], {}).get('model') == MODEL}
    if args.recheck:
        redo |= {i for i, v in manifest.items() if v.get('model') == MODEL and 'fidelity' not in v}
    todo = [r for r in rows if r['id'] in redo or not os.path.exists(os.path.join(vdir, r['id'] + '.wav'))]
    print(f'{len(todo)} répliques à générer dans {ep}', flush=True)
    if not todo:
        return write_csv(vdir, manifest)

    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    torch.set_num_threads(os.cpu_count() or 4)
    m = ChatterboxMultilingualTTS.from_pretrained(device='cpu')
    from faster_whisper import WhisperModel
    asr = WhisperModel('small', device='cpu', compute_type='int8')

    for n, d in enumerate(todo, 1):
        text = spoken(d['text'])
        ex, cfg = emotion(d['kind'], d['intention'])
        expect = max(1.0, len(text) / 14.0)  # ~14 caractères par seconde
        best = None
        for attempt in range(4):
            torch.manual_seed(args.seed + attempt)
            t0 = time.time()
            w = m.generate(text, language_id='fr', audio_prompt_path=ref_for(d['character']),
                           exaggeration=ex, cfg_weight=cfg)
            pk = float(w.abs().max())
            if pk > 0.89:  # évite la saturation à l'enregistrement en 16 bits
                w = w * (0.89 / pk)
            dur = w.shape[-1] / m.sr
            ratio = dur / expect
            fid, heard = fidelity(asr, w, m.sr, text)
            score = fid - (0.3 if not 0.6 <= ratio <= 2.2 else 0)
            if len(_norm(heard)) > 1.3 * len(_norm(text)) + 2:  # mots répétés ou ajoutés
                score -= 0.3
            if best is None or score > best[0]:
                best = (score, w, dur, fid, heard)
            if score >= 0.8:
                break
            print(f'   prise {attempt + 1} douteuse (fidélité {fid:.2f}, {dur:.1f}s) : « {heard[:60]} »', flush=True)
        _, w, dur, fid, heard = best
        out = os.path.join(vdir, d['id'] + '.wav')
        ta.save(out, w, m.sr)
        manifest[d['id']] = {'id': d['id'], 'order': d['order'], 'character': d['character'],
                             'voice': os.path.basename(ref_for(d['character'])), 'intention': d['intention'],
                             'text': d['text'], 'filename': d['id'] + '.wav', 'model': MODEL,
                             'durationSeconds': round(dur, 3), 'durationMs': int(dur * 1000),
                             'sizeBytes': os.path.getsize(out), 'fidelity': round(fid, 2), 'heard': heard}
        json.dump(sorted(manifest.values(), key=lambda x: x['order']), open(manp, 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=2)
        print(f'[{n}/{len(todo)}] {d["id"]} {d["character"]} ex={ex} fid={fid:.2f} {dur:.1f}s ({time.time()-t0:.0f}s) : {text[:60]}',
              flush=True)
    write_csv(vdir, manifest)


def write_csv(vdir, manifest):
    rows = sorted(manifest.values(), key=lambda x: x['order'])
    with open(os.path.join(vdir, 'manifest.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['fichier', 'identifiant', 'ordre', 'personnage', 'voix', 'modele', 'duree_sec', 'duree_ms',
                    'taille_octets', 'intention', 'texte'])
        for d in rows:
            w.writerow([d['filename'], d['id'], d['order'], d['character'], d['voice'], d['model'],
                        f"{d['durationSeconds']:.3f}", d['durationMs'], d['sizeBytes'], d['intention'], d['text']])
    print(f'{len(rows)} voix dans {vdir}')


if __name__ == '__main__':
    main()
