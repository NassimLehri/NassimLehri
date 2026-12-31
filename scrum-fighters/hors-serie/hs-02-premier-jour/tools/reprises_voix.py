"""Copie dans voix/ les 5 répliques de la saison 1 rejouées dans « Premier jour » (sans les régénérer).
À relancer après tout ajout ou retrait de réplique dans shots.js (les numéros HS02-NNN changent) : node tools/render_long.js . --texte, puis ce script."""
import csv, json, os, shutil
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); R = os.path.join(H, '..', '..')
mf = H + '/voix/manifest.json'; os.makedirs(H + '/voix', exist_ok=True)
man = json.load(open(mf)) if os.path.exists(mf) else []
lignes = {r['réplique']: r for r in csv.DictReader(open(H + '/voix-episode-hs-02.csv', encoding='utf-8-sig'), delimiter=';')}
for src in ('E04-013', 'E05-074', 'E04-055', 'E05-075', 'E07-058'):
    d = f'{R}/episode-{src[1:3]}/voix/'; e = next(x for x in json.load(open(d + 'manifest.json')) if x['id'] == src)
    l = lignes[e['text']]; assert l['personnage'] == e['character'], (src, l)
    n = {**e, 'id': l['id'], 'order': int(l['id'][-3:]), 'filename': l['id'] + '.wav', 'reprise': src}
    shutil.copy(d + e['filename'], f"{H}/voix/{n['filename']}")
    man = [x for x in man if x.get('reprise') != src and x['id'] != n['id']] + [n]; print(src, '→', n['id'], n['text'])
json.dump(sorted(man, key=lambda x: x['id']), open(mf, 'w'), ensure_ascii=False, indent=1)
