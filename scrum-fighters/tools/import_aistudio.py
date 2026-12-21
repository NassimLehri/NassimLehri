#!/usr/bin/env python3
"""Range les voix téléchargées depuis AI Studio, sans qu'il faille les renommer.

Chaque fichier est retranscrit (faster-whisper), puis rapproché de la réplique la plus ressemblante
des fichiers episode-NN/voix-episode-NN.csv. Il remplace alors episode-NN/voix/<ID>.wav.

Usage : python import_aistudio.py <dossier_ou_zip> [--dry-run]
Un rapport est écrit dans voix-aistudio/import-rapport.md (correspondances douteuses à vérifier).
"""
import argparse, csv, difflib, glob, json, os, re, subprocess, sys, tempfile, unicodedata, zipfile
import numpy as np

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

    from faster_whisper import WhisperModel
    asr = WhisperModel('small', device='cpu', compute_type='int8')

    taken, report = {}, []
    for p in files:
        segs, _ = asr.transcribe(load16k(p), language='fr', beam_size=5)
        heard = ' '.join(s.text for s in segs).strip()
        hw = norm(heard)
        scored = sorted(((difflib.SequenceMatcher(None, l['words'], hw).ratio(), l) for l in lines),
                        key=lambda x: -x[0])
        best, l = scored[0]
        second = scored[1][0] if len(scored) > 1 else 0
        doubt = best < 0.75 or best - second < 0.05
        prev = taken.get(l['id'])
        if prev and prev[0] >= best:
            report.append(f'- DOUBLON ignoré : `{os.path.basename(p)}` ≈ {l["id"]} (déjà pris par une meilleure prise)')
            continue
        taken[l['id']] = (best, p, l, heard, doubt)
        print(f'{os.path.basename(p)[:40]:40} → {l["id"]} {best:.2f}{"  ⚠" if doubt else ""}', flush=True)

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
