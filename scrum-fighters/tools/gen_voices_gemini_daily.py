#!/usr/bin/env python3
"""Chaque jour : remplace le plus possible de voix gratuites (Chatterbox) par des voix Gemini, dans la limite du quota.

Priorité : épisode par épisode (le 2 d'abord, puis le 3…) ; dans un épisode, Ren, puis Gérard, puis les autres. S'arrête proprement quand tous les modèles
ont atteint leur quota du jour (remise à zéro vers 9 h, heure de Paris). Relancer le lendemain : il reprend où il en était.
Clé : GEMINI_API_KEY dans l'environnement (jamais affichée).

Mode par défaut : en scènes (tools/scenes_voix.py). Une requête = un échange à deux voix (ou un monologue) :
les personnages se répondent avec le bon ton, et le quota du jour couvre bien plus de répliques.
L'audio de la scène est redécoupé en répliques ; seules les répliques encore en voix gratuite sont remplacées
(les autres servent seulement à donner la réplique).

Usage : python3 tools/gen_voices_gemini_daily.py [--episodes 02,03,04,05,06,07] [--une-par-une]
"""
import argparse, csv, glob, importlib.util, json, os, re, sys, time, wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location('g', os.path.join(ROOT, 'episode-01', 'tools', 'gen_voices.py'))
g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scenes_voix as sv  # noqa: E402

VOICE = {'NARRATEUR': 'Charon', 'REN': 'Orus', 'GARDIEN': 'Schedar', 'EMPLOYÉ': 'Achird', 'COLLÈGUE': 'Enceladus',
         'SOFIA': 'Zephyr', 'YUKI': 'Leda', 'MARCO': 'Rasalgethi', 'GÉRARD': 'Algenib', 'HÉLÈNE': 'Kore',
         'DIRECTEUR FINANCIER': 'Sadachbia', 'DIRECTEUR': 'Zubenelgenubi', 'DIRECTRICE': 'Vindemiatrix',
         'JO': 'Umbriel', 'KEVIN': 'Puck', 'OKABE': 'Gacrux', 'DR MOREL': 'Sulafat',
         'DAICHI': 'Algieba', 'MONSIEUR H.': 'Alnilam', 'DÉV 1': 'Fenrir', 'DÉV 2': 'Enceladus',
         # saison 2, épisodes 3 à 7
         'LINA': 'Erinome', 'NADIA': 'Laomedeia', 'JEUNE REN': 'Orus', 'JEUNE DAICHI': 'Algieba', 'MANAGER': 'Iapetus',
         'NOUVEAU PO': 'Fenrir', 'EMPLOYÉ HEGEMON': 'Enceladus', 'CHEF DE PHÉNIX': 'Fenrir', 'MEMBRE DU CONSEIL': 'Enceladus',
         # hors-série 1
         'JEUNE SOFIA': 'Zephyr', 'VICTOR': 'Sadaltager', 'ROSA': 'Vindemiatrix', 'AMIR': 'Schedar', 'NOUVELLE PO': 'Callirrhoe',
         # hors-série 2
         'HOMME AU CARTON': 'Zubenelgenubi', 'MÈRE': 'Sulafat', 'CLIENTE': 'Autonoe', 'CLAIRE': 'Achernar',
         # hors-série 3
         'JEUNE MARCO': 'Rasalgethi', 'PÈRE': 'Schedar', 'DELMAS': 'Iapetus', 'DÉVELOPPEUSE': 'Despina', 'CHEFFE': 'Pulcherrima', 'JEUNE CHEF': 'Zubenelgenubi',
         # hors-série 4
         'JEUNE JO': 'Umbriel', 'INÈS': 'Aoede', 'BOULANGÈRE': 'Gacrux',
         # hors-série 5
         'JEUNE GÉRARD': 'Algenib', 'PAUL': 'Schedar', 'VALMONT': 'Sadaltager', 'CHEFFE DE GARE': 'Gacrux', 'ÉTUDIANTE': 'Leda',
         # hors-série 6
         'INFIRMIÈRE': 'Despina',
         # hors-série 7
         'SATO': 'Sadaltager', 'MIKA': 'Callirrhoe', 'AOI': 'Autonoe', 'POTIÈRE': 'Gacrux',
         # hors-série 8
         'PETITE YUKI': 'Leda', 'JEUNE YUKI': 'Leda', 'HANA': 'Achernar', 'PAPA': 'Achird', 'LENOIR': 'Fenrir', 'CHAUFFEUSE': 'Vindemiatrix',
         # hors-série 9
         'JEUNE HÉLÈNE': 'Kore', 'ARMAND': 'Algieba', 'DELORME': 'Alnilam', 'ASSISTANT': 'Zubenelgenubi', 'JEUNE GARDIEN': 'Iapetus',
         # hors-série 10
         'JEUNE OKABE': 'Alnilam', 'FUMI': 'Sulafat', 'JEUNE KENJI': 'Achird', 'MADAME ONO': 'Vindemiatrix', "DIRECTEUR D'USINE": 'Sadaltager', 'OUVRIER': 'Schedar',
         # saison 3
         'AWA': 'Pulcherrima', 'KENJI': 'Achird', 'INGRID': 'Sulafat', 'TIAGO': 'Iapetus', 'CLARA': 'Despina', 'LÉO': 'Sadachbia',
         'VOYAGEUSE': 'Callirrhoe', "CHEF D'ÉQUIPE": 'Sadaltager', 'HARUTO': 'Enceladus', 'MADAME HAYASHI': 'Vindemiatrix', 'RÉCEPTIONNISTE': 'Autonoe'}
g.DESC.update({'KEVIN': "stagiaire de 22 ans, voix jeune, nerveuse et sincère",
               'OKABE': "vieux maître japonais, ancien coach, voix lente, douce et profonde",
               'DR MOREL': "médecin de 50 ans, voix calme, attentive et bienveillante",
               'DAICHI': "homme de 32 ans, coach charismatique, voix chaleureuse, douce et assurée, mais froide au fond",
               'MONSIEUR H.': "président sans visage, homme de 70 ans, voix grave, très calme, lente et glaçante",
               'DÉV 1': "jeune développeur qui chuchote, voix nerveuse",
               'DÉV 2': "développeuse blasée qui chuchote, voix sèche et pressée",
               'LINA': "scientifique de 38 ans, voix nette, précise et froide, qui se fissure peu à peu",
               'NADIA': "stagiaire de 20 ans, voix vive, curieuse et spontanée",
               'JEUNE REN': "jeune homme de 25 ans, idéaliste, voix épuisée mais obstinée",
               'JEUNE DAICHI': "jeune homme de 25 ans, voix inquiète et fraternelle",
               'MANAGER': "manager de 50 ans qui hurle, voix rauque et méprisante",
               'NOUVEAU PO': "jeune product owner hésitant, voix timide",
               'EMPLOYÉ HEGEMON': "employé de siège poli et pressé, voix neutre",
               'CHEF DE PHÉNIX': "chef d'équipe de 45 ans, voix grave qui se brise d'émotion",
               'MEMBRE DU CONSEIL': "administratrice de 65 ans, voix grave, sévère et posée",
               'JEUNE SOFIA': "jeune femme de 23 ans, voix vive, curieuse et enthousiaste",
               'VICTOR': "directeur de 45 ans, voix de vendeur, chaleureuse et souriante, condescendante, il ne crie jamais",
               'ROSA': "infirmière à domicile de 52 ans, voix chaude, fatiguée et pleine d'humanité",
               'AMIR': "développeur de 35 ans, grand timide, voix grave, douce et basse",
               'NOUVELLE PO': "jeune femme de 25 ans, voix claire, un peu timide",
               'HOMME AU CARTON': "Scrum Master de 45 ans qui quitte l'entreprise, voix lasse, douce et bienveillante",
               'MÈRE': "mère de 50 ans au téléphone, voix chaude et tendre",
               'CLIENTE': "cliente de 60 ans au téléphone, voix fatiguée, digne, qui n'en peut plus d'attendre",
               'CLAIRE': "femme de 52 ans, nouvelle employée, voix douce, polie et un peu intimidée",
               'JEUNE MARCO': "jeune homme de 22 ans, testeur passionné, voix claire, vive et rieuse, qui se voile quand il doute",
               'PÈRE': "ouvrier, contrôleur d'usine de 55 ans, voix grave, bourrue, lente et tendre",
               'DELMAS': "chef de service de 55 ans, voix sèche et pressée, chaleureuse quand il promet",
               'DÉVELOPPEUSE': "développeuse de 35 ans, voix amusée et complice",
               'CHEFFE': "cheffe de service de 45 ans, voix aimable et désolée",
               'JEUNE CHEF': "chef de service de 28 ans, voix distraite et indifférente",
               'JEUNE JO': "jeune informaticien de 26 ans, voix claire, solaire et rieuse, qui s'éteint peu à peu",
               'INÈS': "Scrum Master de 35 ans, voix chaude, franche et courageuse",
               'BOULANGÈRE': "boulangère de 60 ans, voix forte, bourrue et drôle, au grand cœur",
               'JEUNE GÉRARD': "jeune chef de projet de 26 ans, voix claire, chaleureuse et sincère, qui se raidit peu à peu",
               'PAUL': "développeur au grand cœur, voix grave, chaude et franche",
               'VALMONT': "grand patron de 60 ans, voix grave, lente, feutrée et paternelle, glaçante, il ne crie jamais",
               'CHEFFE DE GARE': "cheffe de gare de 50 ans, voix forte, bourrue et directe",
               'ÉTUDIANTE': "étudiante de 21 ans, voix vive, franche et malicieuse",
               'INFIRMIÈRE': "infirmière de nuit de 45 ans, voix chaude, pressée et fatiguée",
               'SATO': "employé japonais de 55 ans, voix grave, posée et digne, lasse mais sans colère",
               'MIKA': "jeune employée de 28 ans, voix douce et hésitante",
               'AOI': "stagiaire de 21 ans, voix vive, solaire et étonnée",
               'POTIÈRE': "vieille potière de 75 ans, voix rocailleuse, rieuse et chaleureuse",
               'PETITE YUKI': "fillette de 9 ans, voix enfantine, claire et vive",
               'JEUNE YUKI': "jeune développeuse de 22 ans, voix douce, appliquée et timide",
               'HANA': "fillette de 9 ans, voix enfantine, toute petite, inquiète",
               'PAPA': "marin au long cours, père de famille, voix grave, chaude, douce et un peu malicieuse",
               'LENOIR': "patron de 40 ans, voix pressée, énergique, toujours en mouvement",
               'CHAUFFEUSE': "conductrice de bus de 55 ans, voix forte, bourrue et chaleureuse",
               'JEUNE HÉLÈNE': "jeune femme de 24 ans, standardiste, voix claire, vive, rayonnante et franche",
               'ARMAND': "gardien de nuit de 55 ans, voix basse, rocailleuse, lente, malicieuse et tendre",
               'DELORME': "vieux président d'entreprise de 68 ans, voix grave, digne, un peu traînante, lasse",
               'ASSISTANT': "assistant de direction de 30 ans, voix aimable, lisse et empressée",
               'JEUNE GARDIEN': "jeune gardien de 25 ans, voix polie et gênée",
               'JEUNE OKABE': "jeune chef d'atelier de 26 ans, voix grave, sèche et coupante, qui s'adoucit peu à peu",
               'FUMI': "vieille ouvrière de 60 ans, voix douce, lente, tranquille et malicieuse",
               'JEUNE KENJI': "apprenti de 19 ans, voix jeune, sincère et un peu tremblante",
               'MADAME ONO': "rizicultrice de 65 ans, voix rocailleuse, sèche et directe, au grand cœur",
               "DIRECTEUR D'USINE": "directeur d'usine de 60 ans, voix ronde, joviale et satisfaite",
               'OUVRIER': "ouvrier de 45 ans, voix grave, bourrue et franche",
               'AWA': "infirmière cheffe sénégalaise de 45 ans, voix chaude, ferme et directe, jamais agressive",
               'KENJI': "chef d'atelier japonais de 61 ans, voix grave, lente, posée et malicieuse",
               'INGRID': "directrice d'école norvégienne de 58 ans, voix vive, enjouée et chaleureuse",
               'TIAGO': "développeur portugais de 32 ans, voix détendue, souriante et franche",
               'CLARA': "directrice d'institut de 44 ans, voix élégante, douce et sincère, passionnée, jamais menaçante",
               'LÉO': "jeune auditeur de 26 ans, voix appliquée et raide, touchante, qui se fissure",
               'VOYAGEUSE': "voyageuse de 35 ans, voix émue et admirative",
               "CHEF D'ÉQUIPE": "chef d'équipe de 50 ans, voix solennelle, fière et rayonnante",
               'HARUTO': "jeune développeur japonais de 28 ans, voix basse, polie et fatiguée, qui s'éclaire",
               'MADAME HAYASHI': "fleuriste de 72 ans, voix fine, digne et lasse, sans colère",
               'RÉCEPTIONNISTE': "réceptionniste de 28 ans, voix claire, aimable et étonnée"})
for _d in (VOICE, g.DESC):  # les scripts écrivent l'apostrophe courbe : même voix avec ’ ou '
    _d.update({k.replace("'", '’'): v for k, v in list(_d.items()) if "'" in k})
KIND = {'chuchotement': 'en chuchotant', 'pensée': 'pensée intérieure, voix intime, proche du micro',
        'voix off': 'voix off, narrée'}
PRIO = {'REN': 0, 'GÉRARD': 1}


def tts_scene(model, sc, prompt):
    if sc['multi']:
        sp = {"multiSpeakerVoiceConfig": {"speakerVoiceConfigs": [
            {"speaker": sv.speaker(c), "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE.get(c, 'Achird')}}} for c in sc['who']]}}
    else:
        sp = {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE.get(sc['who'][0], 'Achird')}}}
    r = g.call("POST", f"/models/{model}:generateContent", {"contents": [{"parts": [{"text": prompt}]}],
               "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": sp}})
    try:
        return g.base64.b64decode(r["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
    except (KeyError, IndexError):
        print("  réponse sans audio : " + json.dumps(r)[:160], flush=True)
        return None


def save_line(ep, iid, src, order, character, intention, text, model):
    vdir = os.path.join(ep, 'voix'); out = os.path.join(vdir, iid + '.wav')
    os.replace(src, out)
    with wave.open(out) as w:
        dur = w.getnframes() / w.getframerate()
    manp = os.path.join(vdir, 'manifest.json')
    man = {x['id']: x for x in json.load(open(manp, encoding='utf-8'))} if os.path.exists(manp) else {}
    man[iid] = {**man.get(iid, {}), 'id': iid, 'order': order, 'character': character, 'voice': VOICE.get(character, 'Achird'),
                'intention': intention, 'text': text, 'filename': iid + '.wav', 'model': model,
                'durationSeconds': round(dur, 3), 'durationMs': int(dur * 1000), 'sizeBytes': os.path.getsize(out)}
    json.dump(sorted(man.values(), key=lambda x: (x.get('order', 0), x['id'])), open(manp, 'w', encoding='utf-8'),
              ensure_ascii=False, indent=2)


def main_scenes(episodes):
    import tempfile
    jobs = [(sv.ep_path(e), sc) for e in episodes for sc in sv.scenes(sv.ep_path(e))]
    total = len({l['id'] for _, sc in jobs for l in sc['lines'] if l['todo']})  # une réplique peut servir dans deux scènes
    print(f'{total} répliques encore en voix gratuite, en {len(jobs)} scènes', flush=True)
    models = [m for m in g.DEFAULT_MODELS.split(',') if m] + ['gemini-2.5-pro-preview-tts']  # pas les 3.8 : ils lisent les consignes à voix haute
    done, tmp = 0, tempfile.mkdtemp()
    for ep, sc in jobs:
        prompt = sv.api_prompt(sc, g.DESC)
        spans = None
        for essai in range(3):
            if not models:
                break
            try:
                pcm = tts_scene(models[0], sc, prompt)
            except (g.QuotaDuJour, TimeoutError, ConnectionError) as e:
                print(f'  {"quota du jour atteint pour" if isinstance(e, g.QuotaDuJour) else "pas de réponse de"} {models[0]}, modèle suivant', flush=True)
                models.pop(0); continue
            if not pcm:
                time.sleep(2); continue
            raw = os.path.join(tmp, 'scene.wav')
            with wave.open(raw, 'wb') as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
            spans = sv.split_times(sv.heard_words(raw), [l['text'] for l in sc['lines']], raw)
            if spans and all(t1 - t0 <= g.max_dur({'text': l['text']}) for (t0, t1), l in zip(spans, sc['lines'])):
                break
            print(f'  scène {sc["lines"][0]["id"]}… : découpage impossible ({models[0]}), nouvelle prise', flush=True)
            spans = None; time.sleep(2)
        if not models:
            break
        if spans is None:
            print(f'  scène {sc["lines"][0]["id"]}… ignorée après 3 prises ratées', flush=True); continue
        for k, (l, (t0, t1)) in enumerate(zip(sc['lines'], spans)):
            if not l['todo']:
                continue
            seg = os.path.join(tmp, f'{l["id"]}.wav'); sv.cut(raw, t0, t1, seg)
            save_line(ep, l['id'], seg, sv.line_order(l['id']), l['who'],
                      ', '.join(x for x in (KIND.get(l['type'], ''), l['em']) if x), l['text'], models[0])
            done += 1
            print(f'{l["id"]} {l["who"]} ({models[0]}, scène) : {l["text"][:60]}', flush=True)
        time.sleep(1.5)
    reste = sum(r['todo'] for e in episodes for r in sv.rows(sv.ep_path(e)))
    print(f'{total - reste} voix Gemini générées aujourd’hui ; reste {reste} en voix gratuite.')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--episodes', default='hs-01,02,03,04,05,06,07,s2-01,s2-02,s2-03,s2-04,s2-05,s2-06,s2-07,s2-bonus-01')
    ap.add_argument('--une-par-une', action='store_true', help='ancien mode : une requête par réplique')
    args = ap.parse_args()
    # demande de l'utilisateur : les reprises de Gérard et de Ren (ép. 3 à 7) passent avant toutes les autres voix
    import subprocess
    subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'refaire_voix.py')])
    if not args.une_par_une:
        return main_scenes(args.episodes.split(','))

    todo = []
    for e in args.episodes.split(','):
        ep = sv.ep_path(e)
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
    todo.sort(key=lambda d: (d['id'].rsplit('-', 1)[0], PRIO.get(d['character'], 2), d['id']))  # épisode par épisode (le 2 d'abord)
    print(f'{len(todo)} répliques encore en voix gratuite', flush=True)

    models = [m for m in g.DEFAULT_MODELS.split(',') if m] + ['gemini-2.5-pro-preview-tts']  # pas les 3.8 : ils lisent les consignes à voix haute
    done = 0
    for d in todo:
        spoken = dict(d, text=re.sub(r'\bRen\b', 'Renne', d['text']).replace('«', '').replace('»', ''))
        pcm = None
        for essai in range(3):
            if not models:
                break
            try:
                pcm = g.tts(models[0], d['voice'], g.prompt_for(spoken))
            except (g.QuotaDuJour, TimeoutError, ConnectionError) as e:
                print(f'  {"quota du jour atteint pour" if isinstance(e, g.QuotaDuJour) else "pas de réponse de"} {models[0]}, modèle suivant', flush=True)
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
