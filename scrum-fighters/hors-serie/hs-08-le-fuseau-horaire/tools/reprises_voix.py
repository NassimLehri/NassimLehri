"""Copie dans voix/ les cinq répliques de la saison 1 rejouées dans « Le fuseau horaire » (sans les régénérer).
À relancer après tout ajout ou retrait de réplique dans shots.js (les numéros HS08-NNN changent) : node tools/render_long.js . --texte, puis ce script."""
import csv, json, os, shutil, wave
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); R = os.path.join(H, '..', '..')
mf = H + '/voix/manifest.json'; os.makedirs(H + '/voix', exist_ok=True)
man = json.load(open(mf)) if os.path.exists(mf) else []
lignes = {r['réplique'].replace('\u00a0', ' '): r for r in csv.DictReader(open(H + '/voix-episode-hs-08.csv', encoding='utf-8-sig'), delimiter=';')}
COUPE = {}
for src in ('E01-028', 'E01-042', 'E07-021', 'E07-045', 'E07-046'):
    d = f'{R}/episode-{src[1:3]}/voix/'; e = next(x for x in json.load(open(d + 'manifest.json')) if x['id'] == src)
    if src in COUPE: e = {**e, 'text': COUPE[src][0], 'durationSeconds': COUPE[src][1], 'durationMs': int(COUPE[src][1] * 1000)}
    l = lignes[e['text'].replace('\u00a0', ' ')]; assert l['personnage'] == e['character'], (src, l)
    n = {**e, 'id': l['id'], 'order': int(l['id'][-3:]), 'filename': l['id'] + '.wav', 'reprise': src}
    if src in COUPE:
        with wave.open(d + e['filename']) as w: p = w.getparams(); x = w.readframes(int(COUPE[src][1] * p.framerate))
        with wave.open(f"{H}/voix/{n['filename']}", 'wb') as w: w.setparams(p); w.writeframes(x)
        n['sizeBytes'] = os.path.getsize(f"{H}/voix/{n['filename']}")
    else: shutil.copy(d + e['filename'], f"{H}/voix/{n['filename']}")
    man = [x for x in man if x.get('reprise') != src and x['id'] != n['id']] + [n]; print(src, '→', n['id'], n['text'])
json.dump(sorted(man, key=lambda x: x['id']), open(mf, 'w'), ensure_ascii=False, indent=1)
