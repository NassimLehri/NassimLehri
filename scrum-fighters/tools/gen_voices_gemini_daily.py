#!/usr/bin/env python3
"""Chaque jour : remplace le plus possible de voix gratuites (Chatterbox) par des voix Gemini, dans la limite du quota.

Priorité : épisode par épisode (le 2 d'abord, puis le 3…) ; dans un épisode, Ren, puis Gérard, puis les autres. S'arrête proprement quand tous les modèles
ont atteint leur quota du jour (remise à zéro vers 9 h, heure de Paris). Relancer le lendemain : il reprend où il en était.
Clé : GEMINI_API_KEY dans l'environnement (jamais affichée).

Usage : python3 tools/gen_voices_gemini_daily.py [--episodes 02,03,04,05,06]
"""
import argparse, csv, glob, importlib.util, json, os, re, sys, time, wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location('g', os.path.join(ROOT, 'episode-01', 'tools', 'gen_voices.py'))
g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)

VOICE = {'NARRATEUR': 'Charon', 'REN': 'Orus', 'GARDIEN': 'Schedar', 'EMPLOYÉ': 'Achird', 'COLLÈGUE': 'Enceladus',
         'SOFIA': 'Zephyr', 'YUKI': 'Leda', 'MARCO': 'Rasalgethi', 'GÉRARD': 'Algenib', 'HÉLÈNE': 'Kore',
         'DIRECTEUR FINANCIER': 'Sadachbia', 'DIRECTEUR': 'Zubenelgenubi', 'DIRECTRICE': 'Vindemiatrix',
         'JO': 'Umbriel', 'KEVIN': 'Puck', 'OKABE': 'Gacrux', 'DR MOREL': 'Sulafat'}
g.DESC.update({'KEVIN': "stagiaire de 22 ans, voix jeune, nerveuse et sincère",
               'OKABE': "vieux maître japonais, ancien coach, voix lente, douce et profonde",
               'DR MOREL': "médecin de 50 ans, voix calme, attentive et bienveillante"})
KIND = {'chuchotement': 'en chuchotant', 'pensée': 'pensée intérieure, voix intime, proche du micro',
        'voix off': 'voix off, narrée'}
PRIO = {'REN': 0, 'GÉRARD': 1}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--episodes', default='02,03,04,05,06')
    args = ap.parse_args()

    todo = []
    for e in args.episodes.split(','):
        ep = os.path.join(ROOT, f'episode-{e}')
        f = glob.glob(os.path.join(ep, 'voix-episode-*.csv'))
        if not f:
            continue
        manp = os.path.join(ep, 'voix', 'manifest.json')
        man = {d['id']: d for d in json.load(open(manp, encoding='utf-8'))} if os.path.exists(manp) else {}
        for i, r in enumerate(csv.DictReader(open(f[0], encoding='utf-8-sig'), delimiter=';')):
            if r['personnage'] == 'personnage' or not r['réplique'].strip():
                continue
            if man.get(r['id'], {}).get('model', '').startswith(('gemini', 'aistudio')):
                continue  # déjà en voix Gemini
            todo.append({'ep': ep, 'id': r['id'], 'order': i + 1, 'character': r['personnage'],
                         'voice': VOICE.get(r['personnage'], 'Achird'),
                         'intention': ', '.join(x for x in (KIND.get(r['type'], ''), r.get('intention') or '') if x),
                         'text': r['réplique']})
    todo.sort(key=lambda d: (d['id'][:3], PRIO.get(d['character'], 2), d['id']))  # épisode par épisode (le 2 d'abord)
    print(f'{len(todo)} répliques encore en voix gratuite', flush=True)

    models = [m for m in g.DEFAULT_MODELS.split(',') if m] + ['gemini-2.5-pro-preview-tts']
    done = 0
    for d in todo:
        spoken = dict(d, text=re.sub(r'\bRen\b', 'Renne', d['text']).replace('«', '').replace('»', ''))
        pcm = None
        for essai in range(3):
            if not models:
                break
            try:
                pcm = g.tts(models[0], d['voice'], g.prompt_for(spoken))
            except g.QuotaDuJour:
                print(f'  quota du jour atteint pour {models[0]}', flush=True)
                models.pop(0); pcm = None
                continue
            if pcm and len(pcm) / 48000 <= g.max_dur(d):
                break
            pcm = None
            time.sleep(2)
        if not models:
            break
        if pcm is None:
            print(f'  {d["id"]} ignorée après 3 prises ratées', flush=True)
            continue
        vdir = os.path.join(d['ep'], 'voix'); out = os.path.join(vdir, d['id'] + '.wav')
        with wave.open(out, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
        dur = len(pcm) / 48000
        manp = os.path.join(vdir, 'manifest.json')
        man = {x['id']: x for x in json.load(open(manp, encoding='utf-8'))} if os.path.exists(manp) else {}
        man[d['id']] = {'id': d['id'], 'order': d['order'], 'character': d['character'], 'voice': d['voice'],
                        'intention': d['intention'], 'text': d['text'], 'filename': d['id'] + '.wav',
                        'model': models[0], 'durationSeconds': round(dur, 3), 'durationMs': int(dur * 1000),
                        'sizeBytes': os.path.getsize(out)}
        json.dump(sorted(man.values(), key=lambda x: x['order']), open(manp, 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=2)
        done += 1
        print(f'{d["id"]} {d["character"]} ({models[0]}) : {d["text"][:60]}', flush=True)
        time.sleep(1.5)
    print(f'{done} voix Gemini générées aujourd’hui ; reste {len(todo) - done} en voix gratuite.')


if __name__ == '__main__':
    main()
