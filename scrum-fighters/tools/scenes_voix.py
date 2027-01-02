#!/usr/bin/env python3
"""Voix en scènes : regroupe les répliques en échanges à deux voix (au plus), pour que les personnages
se répondent avec le bon ton, puis redécoupe l'audio d'une scène en une réplique par fichier.

Utilisé par liste_aistudio.py (scènes à coller dans AI Studio), import_aistudio.py (découpage des
fichiers de scène téléchargés) et gen_voices_gemini_daily.py (une requête par scène au lieu d'une
par réplique).

Usage direct : python3 tools/scenes_voix.py --episodes 02   → écrit voix-aistudio/scenes-episode-02.md
"""
import argparse, csv, difflib, glob, json, os, re, subprocess, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIALOGUE = {'dialogue', 'chuchotement'}     # les pensées et voix off restent seules (voix intime, pas de partenaire)
SPEAKER = {'GÉRARD': 'Gerard', 'HÉLÈNE': 'Helene', 'COLLÈGUE': 'Collegue', 'EMPLOYÉ': 'Employe', 'DR MOREL': 'Morel',
           'MONSIEUR H.': 'MonsieurH', 'DÉV 1': 'Dev1', 'DÉV 2': 'Dev2',
           'JEUNE REN': 'JeuneRen', 'JEUNE DAICHI': 'JeuneDaichi', 'NOUVEAU PO': 'NouveauPO', 'EMPLOYÉ HEGEMON': 'EmployeHegemon',
           'CHEF DE PHÉNIX': 'ChefPhenix', 'MEMBRE DU CONSEIL': 'Conseil', 'JEUNE SOFIA': 'JeuneSofia', 'NOUVELLE PO': 'NouvellePO',
           'HOMME AU CARTON': 'HommeAuCarton', 'MÈRE': 'Mere',
           'JEUNE MARCO': 'JeuneMarco', 'PÈRE': 'Pere', 'DÉVELOPPEUSE': 'Developpeuse', 'JEUNE CHEF': 'JeuneChef',
           'JEUNE JO': 'JeuneJo', 'INÈS': 'Ines', 'BOULANGÈRE': 'Boulangere',
           'JEUNE GÉRARD': 'JeuneGerard', 'CHEFFE DE GARE': 'CheffeDeGare', 'ÉTUDIANTE': 'Etudiante',
           'INFIRMIÈRE': 'Infirmiere', 'POTIÈRE': 'Potiere', 'PETITE YUKI': 'PetiteYuki', 'JEUNE YUKI': 'JeuneYuki',
           'JEUNE HÉLÈNE': 'JeuneHelene', 'JEUNE GARDIEN': 'JeuneGardien',
           'JEUNE OKABE': 'JeuneOkabe', 'JEUNE KENJI': 'JeuneKenji', 'MADAME ONO': 'MadameOno', "DIRECTEUR D'USINE": 'DirecteurUsine', 'DIRECTEUR D’USINE': 'DirecteurUsine',
           'LÉO': 'Leo', "CHEF D'ÉQUIPE": 'ChefEquipe', 'CHEF D’ÉQUIPE': 'ChefEquipe', 'MADAME HAYASHI': 'MadameHayashi', 'RÉCEPTIONNISTE': 'Receptionniste'}
DIRECTION = {'chuchotement': 'en chuchotant', 'pensée': 'pensée intérieure, voix intime, proche du micro',
             'voix off': 'voix off, narrée, posée'}


def ep_path(e):
    """'07' → episode-07 (saison 1) ; 's2-01' → saison-2/episode-01."""
    h = re.fullmatch(r'hs-(\d+)', e, re.I)  # 'hs-01' → hors-serie/hs-01-…
    if h:
        return glob.glob(os.path.join(ROOT, 'hors-serie', f'hs-{h.group(1)}-*'))[0]
    b = re.fullmatch(r's(\d+)-bonus-(\d+)', e, re.I)  # 's2-bonus-01' → saison-2/bonus-01
    if b:
        return os.path.join(ROOT, f'saison-{b.group(1)}', f'bonus-{b.group(2)}')
    m = re.fullmatch(r's(\d+)-(\d+)', e, re.I)
    return os.path.join(ROOT, f'saison-{m.group(1)}', f'episode-{m.group(2)}') if m else os.path.join(ROOT, f'episode-{e}')


def ep_label(e):
    if e.lower().startswith('hs-'):
        return f'Hors-série {int(e[3:])}'
    b = re.fullmatch(r's(\d+)-bonus-(\d+)', e, re.I)
    if b:
        return f'Saison {b.group(1)}, bonus {int(b.group(2))}'
    m = re.fullmatch(r's(\d+)-(\d+)', e, re.I)
    return f'Saison {m.group(1)}, épisode {int(m.group(2))}' if m else f'Épisode {int(e)}'


def line_order(iid):
    return int(iid.rsplit('-', 1)[1])


def speaker(c):
    return SPEAKER.get(c, c.capitalize())


def spoken(t):
    return re.sub(r'\bRen\b', 'Renne', t).replace('«', '').replace('»', '').strip()


def norm(s):
    s = re.sub(r'\bRenne\b', 'Ren', s, flags=re.I)
    s = unicodedata.normalize('NFD', s.lower())
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z ]', ' ', s).split()


def plan_desc(ep_dir):
    out = {}
    for f in glob.glob(os.path.join(ep_dir, 'script-episode-*.md')):
        for m in re.finditer(r'^### Plan (\d+) — .*? — illustration \S+ — (.*)$', open(f, encoding='utf-8').read(), re.M):
            out[int(m.group(1))] = (m.group(2) or '').strip()
    return out


def done_ids(ep_dir):
    manp = os.path.join(ep_dir, 'voix', 'manifest.json')
    man = {x['id']: x for x in json.load(open(manp, encoding='utf-8'))} if os.path.exists(manp) else {}
    return {i for i, x in man.items() if x.get('model', '').startswith(('gemini', 'aistudio'))}


def rows(ep_dir):
    f = glob.glob(os.path.join(ep_dir, 'voix-episode-*.csv'))
    if not f:
        return []
    done = done_ids(ep_dir)
    out = []
    for r in csv.DictReader(open(f[0], encoding='utf-8-sig'), delimiter=';'):
        if r['personnage'] == 'personnage' or not r['réplique'].strip():
            continue
        out.append({'id': r['id'], 'plan': int(re.match(r'\d+', r['plan']).group()), 'who': r['personnage'], 'type': r['type'],
                    'text': r['réplique'], 'em': (r.get('intention') or '').strip(), 'todo': r['id'] not in done})
    return out


def scenes(ep_dir, desc_of=None, max_lines=8):
    """Scènes contenant au moins une réplique à faire. Une scène = répliques de dialogue qui se suivent
    (plans voisins), deux personnages au plus, avec la réplique d'avant (et d'après) pour donner le ton.
    Les pensées / voix off, jouées sans partenaire, sont groupées par personnage et par plans voisins."""
    R = rows(ep_dir); desc_of = desc_of or plan_desc(ep_dir)
    out = []
    for dlg in (True, False):
        seq = [r for r in R if (r['type'] in DIALOGUE) == dlg]
        used = set(); i = 0
        while i < len(seq):
            if not seq[i]['todo'] or seq[i]['id'] in used:
                i += 1; continue
            plan_who = lambda p: {x['who'] for x in seq if x['plan'] == p}
            def ok(L, r):
                W = {x['who'] for x in L}
                if r['plan'] - L[-1]['plan'] > 1 or len(W | {r['who']}) > (2 if dlg else 1):
                    return False
                # nouveau plan : on n'y entre que si tout le monde qui y parle tient dans la scène (sinon, autre scène)
                return r['plan'] == L[-1]['plan'] or len(W | plan_who(r['plan'])) <= (2 if dlg else 1)
            L = [seq[i]]
            if dlg and i > 0 and seq[i - 1]['who'] != seq[i]['who'] and seq[i]['plan'] - seq[i - 1]['plan'] <= 1:
                L.insert(0, seq[i - 1])                  # la réplique d'avant donne le ton de la réponse
            j = i + 1
            while j < len(seq) and len(L) < max_lines and ok(L, seq[j]) and seq[j]['id'] not in used:
                L.append(seq[j]); j += 1
            while len(L) > 1 and not L[-1]['todo'] and not L[-2]['todo']:
                L.pop()                                  # garde au plus une réplique de réponse après la dernière à faire
            if dlg and len(L) > 2 and not L[-1]['todo'] and L[-1]['who'] == L[-2]['who']:
                L.pop()
            used |= {l['id'] for l in L if l['todo']}
            whos = list(dict.fromkeys(l['who'] for l in L)); plans = sorted({l['plan'] for l in L})
            ctx = ' / '.join(d for d in dict.fromkeys(desc_of.get(p, '') for p in plans) if d)
            out.append({'lines': L, 'who': whos, 'plans': plans, 'context': ctx, 'multi': len(whos) == 2})
            i = j
    out.sort(key=lambda s: s['lines'][0]['id'])
    # une pensée / voix off qui suit une scène où son personnage parle déjà rejoint cette scène (même prise, ton continu)
    merged = []
    for sc in out:
        prev = merged[-1] if merged else None
        if prev and sc['lines'][0]['plan'] - prev['lines'][-1]['plan'] <= 1 and len(prev['lines']) + len(sc['lines']) <= max_lines + 2 \
                and set(sc['who']) <= set(prev['who']) | (set() if len(prev['who']) == 2 else set(sc['who'])) and len(set(prev['who']) | set(sc['who'])) <= 2 \
                and (sc['lines'][0]['type'] not in DIALOGUE or prev['lines'][-1]['type'] not in DIALOGUE):
            ids = {l['id'] for l in prev['lines']}
            prev['lines'] = sorted(prev['lines'] + [l for l in sc['lines'] if l['id'] not in ids], key=lambda l: l['id'])
            prev['who'] = list(dict.fromkeys(l['who'] for l in prev['lines'])); prev['multi'] = len(prev['who']) == 2
            prev['plans'] = sorted(set(prev['plans']) | set(sc['plans']))
            prev['context'] = ' / '.join(d for d in dict.fromkeys(desc_of.get(p, '') for p in prev['plans']) if d)
        else:
            merged.append(sc)
    return merged


def instructions(sc, desc):
    """Consignes de jeu en français (à mettre dans « Style instructions » d'AI Studio, ou en tête de requête API)."""
    who = sc['who']
    head = (f'Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : {sc["context"]}.'
            if sc['context'] else 'Scène de dessin animé, jouée en français de France, comme un vrai doublage.')
    chars = ' '.join(f'{speaker(c)} : {desc.get(c, "")}.' for c in who)
    notes = []
    for i, l in enumerate(sc['lines'], 1):
        n = ', '.join(x for x in (DIRECTION.get(l['type'], ''), l['em']) if x)
        if n:
            notes.append(f'réplique {i} ({speaker(l["who"])}) {n}')
    tail = ('Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique.'
            if sc['multi'] else 'Marque un court silence entre chaque réplique.')
    return ' '.join(x for x in (head, chars, ('Jeu : ' + ' ; '.join(notes) + '.') if notes else '', tail,
                                'Ne lis pas ces consignes, joue seulement le texte.') if x)


def api_prompt(sc, desc):
    """Requête API. Une voix : format « Say … : "texte" » (le modèle applique le style sans le lire).
    Deux voix : consignes puis dialogue étiqueté par personnage."""
    if sc['multi']:
        return instructions(sc, desc) + '\n\n' + transcript(sc)
    l0 = sc['lines'][0]; notes = []
    for i, l in enumerate(sc['lines'], 1):
        n = ', '.join(x for x in (DIRECTION.get(l['type'], ''), l['em']) if x)
        if n:
            notes.append(f'phrase {i} {n}')
    style = desc.get(l0['who'], '') + (', ' + ' ; '.join(notes) if notes else '') + ', un court silence entre les phrases'
    return f'Say in French from France, acting as: {style}: "' + '\n'.join(spoken(l['text']) for l in sc['lines']) + '"'


def transcript(sc):
    return '\n'.join(f'{speaker(l["who"])}: {spoken(l["text"])}' for l in sc['lines'])


# ---------- découpage d'un fichier de scène ----------
_ASR = None


def asr():
    global _ASR
    if _ASR is None:
        from faster_whisper import WhisperModel
        _ASR = WhisperModel('small', device='cpu', compute_type='int8')
    return _ASR


def load16k(path):
    import numpy as np
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def heard_words(path):
    segs, _ = asr().transcribe(load16k(path), language='fr', beam_size=5, word_timestamps=True)
    W = []
    for s in segs:
        for w in s.words or []:
            for t in norm(w.word):
                W.append((t, w.start, w.end))
    return W


def silences(path, thr=-45, min_len=.15):
    """Silences de l'audio (énergie par tranches de 20 ms) : [(début, fin)]."""
    import numpy as np
    x = load16k(path); n = 320; k = len(x) // n
    db = 20 * np.log10(np.sqrt((x[:k * n].reshape(k, n) ** 2).mean(1)) + 1e-9)
    thr = max(thr, db.max() - 45)
    out, st = [], None
    for i, v in enumerate(list(db) + [0]):
        if v < thr and st is None: st = i
        elif v >= thr and st is not None:
            if (i - st) * .02 >= min_len: out.append((st * .02, i * .02))
            st = None
    return out


NOMBRE = re.compile(r'(un|une|deux|trois|quatre|cinq|six|sept|huit|neuf|dix|onze|douze|treize|quatorze|quinze|seize|vingts?|trente|quarante|cinquante|soixante|cents?|mille|zero|zéro|\d+)(i[eè]me)?|troisi[eè]me')


def split_times(words, texts, audio=None):
    """Aligne les mots entendus sur les répliques ; renvoie [(début, fin)] par réplique, ou None si l'une manque.
    La frontière entre deux répliques est le plus long silence entre leurs mots reconnus (un mot mal entendu
    en début ou fin de réplique reste ainsi du bon côté)."""
    script = [(t, i) for i, x in enumerate(texts) for t in norm(x)]
    sm = difflib.SequenceMatcher(None, [t for t, _ in script], [w[0] for w in words], autojunk=False)
    hit = {}
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            hit[a + k] = b + k
    rng = []
    for i, x in enumerate(texts):
        idx = [hit[j] for j, (t, li) in enumerate(script) if li == i and j in hit]
        mots = [t for t in norm(x) if not NOMBRE.fullmatch(t)]   # la transcription perd les nombres : ne pas les exiger
        if not idx or len(idx) < max(1, len(mots) * .5):
            return None
        rng.append((min(idx), max(idx)))
    if audio:                                        # coupes calées sur les vrais silences (les temps de la transcription
        gaps = silences(audio)                       # peuvent être décalés de plus d'une demi-seconde sur les mots courts)
        b, prev = [], 0.0
        for i in range(len(rng) - 1):
            lo, hi = words[rng[i][1]][1], words[rng[i + 1][0]][2]
            c = [g for g in gaps if lo < (g[0] + g[1]) / 2 < hi and g[0] >= prev]
            if not c:
                b = None; break
            g = max(c, key=lambda g: g[1] - g[0]); b.append(g); prev = g[1]
        if b is not None:
            end = len(load16k(audio)) / 16000
            starts = [0.0] + [g[1] for g in b]; ends = [g[0] for g in b] + [end]
            lead = [g for g in gaps if g[0] <= .02]; trail = [g for g in gaps if g[1] >= end - .05]
            if lead: starts[0] = lead[0][1]
            if trail: ends[-1] = trail[-1][0]
            return [[max(0, a - .1), z + .2] for a, z in zip(starts, ends)]
    cuts = [0]                                       # indice du premier mot entendu de chaque réplique
    for i in range(len(rng) - 1):
        lo, hi = rng[i][1], rng[i + 1][0]
        if hi <= lo:
            return None
        k = max(range(lo, hi), key=lambda k: words[k + 1][1] - words[k][2])   # plus long silence
        cuts.append(k + 1)
    cuts.append(len(words))
    spans = []
    for i in range(len(texts)):
        w0, w1 = words[cuts[i]], words[cuts[i + 1] - 1]
        nxt = words[cuts[i + 1]][1] if cuts[i + 1] < len(words) else w1[2] + .6
        prv = words[cuts[i] - 1][2] if cuts[i] > 0 else 0
        spans.append([max(prv, w0[1] - .15), min(nxt, w1[2] + .3)])
    return spans


def cut(src, t0, t1, out):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', src, '-ss', f'{t0:.3f}', '-to', f'{t1:.3f}',
                    '-af', 'afade=t=in:d=0.02,areverse,afade=t=in:d=0.04,areverse',
                    '-ac', '1', '-ar', '24000', '-sample_fmt', 's16', out], check=True)


def write_md(e):
    import importlib.util
    spec = importlib.util.spec_from_file_location('d', os.path.join(ROOT, 'tools', 'gen_voices_gemini_daily.py'))
    d = importlib.util.module_from_spec(spec); spec.loader.exec_module(d)
    ep = ep_path(e)
    S = scenes(ep)
    n_todo = len({l['id'] for s in S for l in s['lines'] if l['todo']})  # une réplique peut servir dans deux scènes
    out = [f'# {ep_label(e)} : scènes à deux voix pour AI Studio ({len(S)} scènes, {n_todo} répliques à faire)', '',
           'Pourquoi : en scène, les personnages se répondent avec le bon ton (au lieu de répliques jouées « dans le vide »).', '',
           '## Mode d\'emploi (AI Studio, Gemini 3.8 Flash TTS)', '',
           '1. Modèle **Gemini 3.8 Flash TTS** → **Create new dialog**.',
           '2. À droite, **Speaker settings** : règle Speaker 1 (et Speaker 2) avec la **voix** indiquée dans le tableau de la scène',
           '   (Algenib pour Gérard, Orus pour Ren…). Garde toujours la même voix pour un même personnage.',
           '3. Un **bloc par réplique** : choisis le speaker, mets le **Style** indiqué (texte libre, en français ou en anglais),',
           '   colle le texte. **+ Add speech block** pour la réplique suivante.',
           '4. Lance la lecture de toute la scène, écoute, puis télécharge **un fichier par scène**, sans le renommer.',
           '5. Envoie-moi les fichiers : je découpe chaque scène en répliques et je les range.', '',
           'Astuce : tu peux ajouter des balises d\'expression dans le texte (tape « < »), par exemple <sigh> avant une réplique lasse,',
           'ou <whisper> pour un chuchotement. Pas de balise au milieu d\'un mot.', '',
           'Toutes les répliques de la scène sont jouées, même celles déjà faites (marquées ✓) : elles donnent la réplique,',
           'et la nouvelle prise remplace l\'ancienne pour que le ton soit cohérent. « Ren » est écrit « Renne » exprès.', '']
    for k, s in enumerate(S, 1):
        mode = 'Multi-speaker' if s['multi'] else 'Single-speaker'
        out += [f'## Scène {k} — plans {", ".join(map(str, s["plans"]))} — {mode}', '']
        if s['context']:
            out += [f'*{s["context"]}*', '']
        out += ['| Nom | Voix |', '|---|---|'] + [f'| {speaker(c)} | {d.VOICE.get(c, "Achird")} |' for c in s['who']] + ['']
        for i, l in enumerate(s['lines'], 1):
            style = ', '.join(x for x in (DIRECTION.get(l['type'], ''), l['em']) if x) or 'naturel'
            out += [f'**Bloc {i} — {speaker(l["who"])}** ({d.VOICE.get(l["who"], "Achird")}){"" if l["todo"] else " ✓"} — Style : *{style}*  ',
                    f'`{spoken(l["text"])}`', '']
        out += ['<details><summary>Ancienne interface (tout en un)</summary>', '', 'Consignes :', '```', instructions(s, d.g.DESC), '```',
                'Texte :', '```', transcript(s), '```', '</details>', '']
        out += ['Répliques : ' + ', '.join(f'{l["id"]}{"" if l["todo"] else " ✓"}' for l in s['lines']), '']
    json.dump([{'ids': [l['id'] for l in sc['lines']], 'texts': [l['text'] for l in sc['lines']]} for sc in S],
              open(os.path.join(ROOT, 'voix-aistudio', f'scenes-episode-{e}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    path = os.path.join(ROOT, 'voix-aistudio', f'scenes-episode-{e}.md')
    open(path, 'w', encoding='utf-8').write('\n'.join(out))
    print(f'{ep_label(e)} : {len(S)} scènes, {n_todo} répliques à faire → {os.path.relpath(path, ROOT)}')
    return path


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--episodes', default='02')
    for e in ap.parse_args().episodes.split(','):
        write_md(e)
