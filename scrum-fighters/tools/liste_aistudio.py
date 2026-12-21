#!/usr/bin/env python3
"""Liste les répliques encore en voix gratuite, prêtes à coller dans AI Studio (pour les faire à la main).

Usage : python3 tools/liste_aistudio.py [--episodes 02]
Écrit voix-aistudio/restantes-episode-NN.md et affiche le nombre de répliques restantes.
"""
import argparse, csv, glob, importlib.util, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location('d', os.path.join(ROOT, 'tools', 'gen_voices_gemini_daily.py'))
d = importlib.util.module_from_spec(spec); spec.loader.exec_module(d)
g = d.g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--episodes', default='02')
    args = ap.parse_args()
    os.makedirs(os.path.join(ROOT, 'voix-aistudio'), exist_ok=True)
    for e in args.episodes.split(','):
        ep = os.path.join(ROOT, f'episode-{e}')
        f = glob.glob(os.path.join(ep, 'voix-episode-*.csv'))
        if not f:
            continue
        manp = os.path.join(ep, 'voix', 'manifest.json')
        man = {x['id']: x for x in json.load(open(manp, encoding='utf-8'))} if os.path.exists(manp) else {}
        rows, total = [], 0
        for r in csv.DictReader(open(f[0], encoding='utf-8-sig'), delimiter=';'):
            if r['personnage'] == 'personnage' or not r['réplique'].strip():
                continue
            total += 1
            if man.get(r['id'], {}).get('model', '').startswith(('gemini', 'aistudio')):
                continue
            rows.append({'id': r['id'], 'character': r['personnage'],
                         'intention': ', '.join(x for x in (d.KIND.get(r['type'], ''), r.get('intention') or '') if x),
                         'text': re.sub(r'\bRen\b', 'Renne', r['réplique']).replace('«', '').replace('»', '')})
        chars = sorted({r['character'] for r in rows}, key=lambda c: (-d.PRIO.get(c, 2), -sum(r['character'] == c for r in rows)))
        out = [f'# Épisode {int(e)} : répliques restantes pour AI Studio ({len(rows)} sur {total})', '',
               'Où : aistudio.google.com → **Generate speech** → **Single-speaker audio**, modèle **Gemini 2.5 Pro TTS** (ou Flash TTS).', '',
               '1. Choisis la voix indiquée pour le personnage, puis enchaîne toutes ses répliques.',
               '2. Colle la ligne « À coller », génère, écoute, télécharge (régénère si la prise est ratée).',
               '3. Inutile de renommer les fichiers : je les reconnais automatiquement.',
               '4. Envoie-moi les fichiers (ou un zip) ici : je les range et je mets la liste à jour.', '',
               '« Ren » est écrit « Renne » exprès, pour la prononciation.', '',
               'Ordre : la génération automatique du matin commence par Ren puis Gérard ; cette liste commence donc',
               'par les autres personnages et finit par Ren, pour que vous ne fassiez pas les mêmes répliques.', '']
        if not rows:
            out.append('Toutes les répliques de cet épisode sont déjà en voix Gemini.')
        for c in chars:
            mine = [r for r in rows if r['character'] == c]
            out += [f'## {c} — voix : {d.VOICE.get(c, "Achird")} ({len(mine)} répliques)', '']
            for r in mine:
                out += [f'**{r["id"]}**  ', f'À coller : `{g.prompt_for(r)}`', '']
        path = os.path.join(ROOT, 'voix-aistudio', f'restantes-episode-{e}.md')
        open(path, 'w', encoding='utf-8').write('\n'.join(out))
        print(f'Épisode {e} : {len(rows)} répliques restantes sur {total} → {os.path.relpath(path, ROOT)}')


if __name__ == '__main__':
    main()
