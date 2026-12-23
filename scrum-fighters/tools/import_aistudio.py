#!/usr/bin/env python3
"""Range les voix téléchargées depuis AI Studio, sans qu'il faille les renommer.

Chaque fichier est retranscrit (faster-whisper), puis rapproché de la réplique la plus ressemblante
des fichiers episode-NN/voix-episode-NN.csv. Il remplace alors episode-NN/voix/<ID>.wav.

Usage : python import_aistudio.py <dossier_ou_zip> [--dry-run]
Un fichier de scène (plusieurs répliques à la suite, voir voix-aistudio/scenes-episode-NN.md) est reconnu
et redécoupé : une réplique par fichier.
Un rapport est écrit dans voix-aistudio/import-rapport.md (correspondances douteuses à vérifier).
"""
import argparse, csv, difflib, glob, json, os, re, subprocess, sys, tempfile, unicodedata, zipfile
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scenes_voix as sv

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO = ('.wav', '.mp3', '.m4a', '.ogg', '.flac', '.aac', '.webm')


def norm(s):
    s = re.sub(r'\bRenne\b', 'Ren', s, flags=re.I)
    s = unicodedata.normalize('NFD', s.lower())
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z ]', ' ', s).split()


def load16k(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('source')
    ap.add_argument('--dry-run', action='store_true')
    args = ap.parse_args()

    src = args.source
    if zipfile.is_zipfile(src):
        tmp = tempfile.mkdtemp()
        zipfile.ZipFile(src).extractall(tmp)
        src = tmp
    files = sorted(p for p in glob.glob(os.path.join(src, '**', '*'), recursive=True)
                   if p.lower().endswith(AUDIO) and '__MACOSX' not in p)
    print(len(files), 'fichiers audio', flush=True)

    lines = []
    for f in sorted(glob.glob(os.path.join(ROOT, 'episode-0*', 'voix-episode-*.csv'))):
        for r in csv.DictReader(open(f, encoding='utf-8-sig'), delimiter=';'):
            if r['personnage'] != 'personnage' and r['réplique'].strip():
                lines.append({**r, 'ep': os.path.dirname(f), 'words': norm(r['réplique'])})

    byid = {l['id']: l for l in lines}
    scenes = [sc for f in glob.glob(os.path.join(ROOT, 'voix-aistudio', 'scenes-episode-*.json'))
              for sc in json.load(open(f, encoding='utf-8')) if len(sc['ids']) > 1]
    # et toute suite de 2 à 8 répliques consécutives d'un même épisode (scène faite à la main, liste périmée…)
    for ep in sorted({l['ep'] for l in lines}):
        L = [l for l in lines if l['ep'] == ep]
        for n in range(2, 9):
            for i in range(len(L) - n + 1):
                W = L[i:i + n]
                scenes.append({'ids': [x['id'] for x in W], 'texts': [x['réplique'] for x in W]})
                for k in range(1, n - 1):            # même suite sans une réplique (ex. une pensée jouée à part)
                    V = W[:k] + W[k + 1:]
                    scenes.append({'ids': [x['id'] for x in V], 'texts': [x['réplique'] for x in V]})
    cutdir = tempfile.mkdtemp()

    taken, report = {}, []
    def take(iid, score, p, heard, doubt):
        l = byid[iid]; prev = taken.get(iid)
        if prev and prev[0] >= score:
            report.append(f'- DOUBLON ignoré : `{os.path.basename(p)}` ≈ {iid} (déjà pris par une meilleure prise)')
            return
        taken[iid] = (score, p, l, heard, doubt)
        print(f'{os.path.basename(p)[:40]:40} → {iid} {score:.2f}{"  ⚠" if doubt else ""}', flush=True)

    for p in files:
        words = sv.heard_words(p)
        hw = [w[0] for w in words]; heard = ' '.join(hw)
        scored = sorted(((difflib.SequenceMatcher(None, l['words'], hw).ratio(), l) for l in lines),
                        key=lambda x: -x[0])
        best, l = scored[0]
        second = scored[1][0] if len(scored) > 1 else 0
        # fichier de scène ? (plusieurs répliques à la suite)
        cands = sorted(((difflib.SequenceMatcher(None, [t for x in sc['texts'] for t in norm(x)], hw).ratio(), k) for k, sc in enumerate(scenes)),
                       reverse=True)[:40]
        if cands and cands[0][0] > best + .02 and cands[0][0] > .6:
            sc, spans = None, None
            for r, k in cands:                       # la meilleure suite qui se découpe proprement
                if r < best:
                    break
                spans = sv.split_times(words, scenes[k]['texts'], p)
                if spans:
                    sc = scenes[k]; break
            if spans is None:
                report.append(f'- SCÈNE non découpée : `{os.path.basename(p)}` (≈ {", ".join(scenes[cands[0][1]]["ids"])}) — une réplique manque ou est dans le désordre')
                continue
            for iid, (t0, t1) in zip(sc['ids'], spans):
                seg = os.path.join(cutdir, f'{iid}_{len(taken)}.wav'); sv.cut(p, t0, t1, seg)
                part = [w[0] for w in words if w[1] >= t0 - .05 and w[2] <= t1 + .05]
                r = difflib.SequenceMatcher(None, byid[iid]['words'], part).ratio()
                take(iid, r, seg, ' '.join(part), r < .75)
            continue
        take(l['id'], best, p, heard, best < 0.75 or best - second < 0.05)

    for iid, (score, p, l, heard, doubt) in sorted(taken.items()):
        if doubt:
            report.append(f'- À VÉRIFIER {iid} ({score:.2f}) `{os.path.basename(p)}` : entendu « {heard} » / script « {l["réplique"]} »')
        if args.dry_run:
            continue
        vdir = os.path.join(l['ep'], 'voix'); os.makedirs(vdir, exist_ok=True)
        out = os.path.join(vdir, iid + '.wav')
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', p, '-ac', '1', '-ar', '24000', '-sample_fmt', 's16', out],
                       check=True)
        manp = os.path.join(vdir, 'manifest.json')
        man = {d['id']: d for d in json.load(open(manp, encoding='utf-8'))} if os.path.exists(manp) else {}
        dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', out],
                                   capture_output=True, text=True).stdout)
        old = man.get(iid, {})
        man[iid] = {**old, 'id': iid, 'character': l['personnage'], 'intention': l.get('intention') or '',
                    'text': l['réplique'], 'filename': iid + '.wav', 'model': 'aistudio',
                    'durationSeconds': round(dur, 3), 'durationMs': int(dur * 1000), 'sizeBytes': os.path.getsize(out),
                    'fidelity': round(score, 2), 'heard': heard, 'order': old.get('order', 0)}
        json.dump(sorted(man.values(), key=lambda x: (x.get('order', 0), x['id'])), open(manp, 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=2)

    missing = [l['id'] for l in lines if l['id'] not in taken]
    os.makedirs(os.path.join(ROOT, 'voix-aistudio'), exist_ok=True)
    with open(os.path.join(ROOT, 'voix-aistudio', 'import-rapport.md'), 'w') as f:
        f.write(f'# Import AI Studio\n\n{len(taken)} répliques importées sur {len(files)} fichiers.\n\n')
        f.write('\n'.join(report) + '\n\n')
        f.write(f'Répliques non fournies (gardent la voix gratuite) : {len(missing)}\n')
    print(f'{len(taken)} importées, {sum(1 for t in taken.values() if t[4])} à vérifier, {len(missing)} non fournies')


if __name__ == '__main__':
    main()
