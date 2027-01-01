#!/usr/bin/env python3
"""Refait des répliques dont le timbre est faux (trop aigu, soufflé) : garde la première prise timbrée, grave et aux mots exacts.
Reprend où il en était (les répliques déjà refaites sont sautées) ; s'arrête quand le quota Gemini du jour est épuisé.
Usage : python3 tools/refaire_voix.py [--liste]
"""
import difflib, importlib.util, json, os, re, sys, tempfile, time, unicodedata, wave
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from controle_timbre import mesure  # noqa: E402
spec = importlib.util.spec_from_file_location('d', os.path.join(ROOT, 'tools', 'gen_voices_gemini_daily.py'))
d = importlib.util.module_from_spec(spec); spec.loader.exec_module(d); g = d.g

GER = "Homme de 60 ans, voix de basse très grave, masculine, lente et bien timbrée, {}."
REN = "Homme de 38 ans, voix grave, calme et bien timbrée, {}."
# ordre de sortie des épisodes ; l'épisode 2 est publié : ne pas y toucher
LISTE = [
    ('E03-042', GER.format('basse, complice et mielleuse')),
    ('E04-040', GER.format('posée, menaçante, sûre de faire mal')),
    ('E05-074', GER.format('basse, froide, il donne un ordre en secret')),
    ('E06-033', REN.format('tranquille et ferme, avec un léger sourire')),
    ('E03-077', GER.format('satisfaite et sournoise')),
    ('E04-018', REN.format('fatiguée, qui se veut rassurante')),
    ('E04-025', REN.format('forte et assurée, il interpelle toute une salle')),
    ('E04-043', GER.format('posée et menaçante')),
    ('E04-065', GER.format('satisfaite et ironique')),
    ('E05-057', GER.format('froide et autoritaire')),
    ('E06-012', REN.format('douce et sincère')),
    ('E06-023', REN.format('basse, il parle pour lui-même')),
    ('E06-024', GER.format('basse, méprisante')),
    ('E06-038', GER.format('basse, troublée, il se parle à lui-même')),
    ('E06-073', GER.format('basse, moqueuse')),
    ('E07-028', GER.format('basse, sûre de lui, obstinée')),
]
MARQUE = 'timbre refait'


def norm(s):
    s = ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if not unicodedata.combining(c))
    return re.sub(r'\b(renne|rennes|reine|ren)\b', 'ren', ' '.join(re.findall(r'[a-z0-9]+', s)))


def main():
    models = [m for m in g.DEFAULT_MODELS.split(',') if m] + ['gemini-2.5-pro-preview-tts']
    tmp = tempfile.mkdtemp(); reste = []
    for iid, consigne in LISTE:
        ep = os.path.join(ROOT, 'episode-' + iid[1:3]); mp = os.path.join(ep, 'voix', 'manifest.json')
        x = next(v for v in json.load(open(mp, encoding='utf-8')) if v['id'] == iid)
        if MARQUE in x.get('intention', ''): continue
        if '--liste' in sys.argv: print(iid, x['character'], x['text']); continue
        ok = False
        for essai in range(3):
            pcm = None
            while models and pcm is None:
                try:
                    pcm = g.tts(models[0], d.VOICE[x['character']], consigne + ' Ne chuchote pas. Dis en français, sans lire cette consigne :\n' + re.sub(r'\bRen\b', 'Renne', x['text'])) or b''
                except (g.QuotaDuJour, TimeoutError, ConnectionError) as e:
                    print(' ', type(e).__name__, models.pop(0), flush=True)
            if not models: break
            if not pcm: continue
            f = os.path.join(tmp, iid + '.wav')
            with wave.open(f, 'wb') as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
            f0, vo, _ = mesure(f); dit = ' '.join(m[0] for m in d.sv.heard_words(f))
            fid = difflib.SequenceMatcher(None, norm(x['text']).replace(' ', ''), norm(dit).replace(' ', '')).ratio()
            ok = 75 <= f0 <= 145 and vo >= .25 and fid >= .8
            print(f"{iid} essai {essai + 1} ({models[0]}) {len(pcm) / 48000:.1f} s, {f0:.0f} Hz, timbré {vo:.2f}, mots {fid:.2f} {'GARDÉ' if ok else 'rejeté'} | {dit}", flush=True)
            if ok:
                d.save_line(ep, iid, f, x['order'], x['character'], consigne + ' (' + MARQUE + ')', x['text'], models[0]); break
            time.sleep(1)
        if not ok: reste.append(iid)
        if not models: break
    print('reste à refaire :', [i for i, _ in LISTE if MARQUE not in next(v for v in json.load(open(os.path.join(ROOT, 'episode-' + i[1:3], 'voix', 'manifest.json'), encoding='utf-8')) if v['id'] == i).get('intention', '')])


if __name__ == '__main__':
    main()
