#!/usr/bin/env python3
"""Génère les voix manquantes de l'épisode avec l'API Gemini TTS.

Clé : variable d'environnement GEMINI_API_KEY (jamais dans le code ni le chat).
Entrée : voix-restantes.json (ou --all pour voix-episode-01.csv entier).
Sortie : voix/<ID>.wav (PCM 16 bits mono 24 kHz) + voix/manifest.csv/json mis à jour.

Usage :
  python3 tools/gen_voices.py --list-models        # modèles TTS disponibles
  python3 tools/gen_voices.py --only E01-023        # une seule réplique (test)
  python3 tools/gen_voices.py                       # toutes celles qui manquent
  python3 tools/gen_voices.py --redo E01-004,E01-007  # régénérer des répliques
"""
import argparse, base64, csv, json, os, sys, time, wave, urllib.request, urllib.error

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "https://generativelanguage.googleapis.com/v1beta"
DEFAULT_MODEL = "gemini-3.1-flash-tts-preview"  # les modèles 3.8 lisent la consigne à voix haute

DESC = {
    'REN': "homme de 30 ans, voix posée, calme et déterminée, tension retenue",
    'GÉRARD': "homme de 55 ans, voix grave un peu rauque, mielleuse et menaçante, sourire dans la voix",
    'HÉLÈNE': "femme de 50 ans, PDG, voix ferme et autoritaire, phrases nettes",
    'SOFIA': "femme de 30 ans, Product Owner débordée, débit rapide, énergique",
    'YUKI': "jeune femme de 24 ans, très timide, voix douce et hésitante",
    'MARCO': "homme de 55 ans, testeur vétéran blasé et ironique, voix fatiguée",
    'JO': "administrateur système de nuit, voix décontractée, amusée, un peu mystérieuse",
    'NARRATEUR': "narrateur de bande-annonce d'anime, voix grave, dramatique",
    'GARDIEN': "gardien d'accueil, voix monotone et administrative",
    'EMPLOYÉ': "employé résigné, voix lasse",
    'COLLÈGUE': "collègue qui chuchote dans un couloir, voix soufflée, médisante",
    'DIRECTEUR': "directeur sûr de lui, sceptique et moqueur",
    'DIRECTEUR FINANCIER': "directeur financier, voix sèche et factuelle",
    'DIRECTRICE': "directrice, voix hautaine et soulagée",
}


def key():
    k = os.environ.get("GEMINI_API_KEY", "").strip()
    if not k:
        sys.exit("GEMINI_API_KEY absente : ajoute-la dans les variables de l'environnement puis ouvre une nouvelle session.")
    return k


def call(method, path, body=None, tries=6):
    data = json.dumps(body).encode() if body is not None else None
    for i in range(tries):
        req = urllib.request.Request(API + path, data=data, method=method,
                                     headers={"x-goog-api-key": key(), "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:400]
            if e.code in (429, 500, 503) and i < tries - 1:
                wait = 20 * (i + 1)
                print(f"  HTTP {e.code}, nouvel essai dans {wait}s…", flush=True)
                time.sleep(wait)
                continue
            sys.exit(f"Erreur HTTP {e.code} : {msg}")


def list_models():
    out, tok = [], ""
    while True:
        r = call("GET", "/models?pageSize=1000" + (f"&pageToken={tok}" if tok else ""))
        out += [m["name"].split("/")[-1] for m in r.get("models", [])]
        tok = r.get("nextPageToken")
        if not tok:
            return out


def tts(model, voice, prompt):
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}},
        },
    }
    r = call("POST", f"/models/{model}:generateContent", body)
    try:
        part = r["candidates"][0]["content"]["parts"][0]["inlineData"]
    except (KeyError, IndexError):
        sys.exit("Réponse inattendue : " + json.dumps(r)[:400])
    return base64.b64decode(part["data"])


def prompt_for(d):
    style = DESC.get(d["character"], "")
    if d.get("intention"):
        style += ", " + d["intention"]
    return f"Lis la réplique suivante en français de France, avec ce jeu d'acteur : {style}.\nRéplique : {d['text']}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--list-models", action="store_true")
    ap.add_argument("--only", default="")
    ap.add_argument("--redo", default="")
    args = ap.parse_args()

    if args.list_models:
        print("\n".join(m for m in list_models() if "tts" in m))
        return

    vdir = os.path.join(HERE, "voix")
    os.makedirs(vdir, exist_ok=True)
    todo = json.load(open(os.path.join(HERE, "voix-restantes.json"), encoding="utf-8"))
    redo = set(filter(None, args.redo.split(",")))
    if redo:  # répliques à refaire : on les reprend depuis le manifeste existant
        man = json.load(open(os.path.join(vdir, "manifest.json"), encoding="utf-8"))
        todo = [d for d in man if d["id"] in redo] + [d for d in todo if d["id"] in redo]
    if args.only:
        todo = [d for d in todo if d["id"] in args.only.split(",")]

    manp = os.path.join(vdir, "manifest.json")
    manifest = {d["id"]: d for d in json.load(open(manp, encoding="utf-8"))} if os.path.exists(manp) else {}

    for d in todo:
        out = os.path.join(vdir, d["id"] + ".wav")
        if os.path.exists(out) and d["id"] not in redo:
            continue
        print(f"{d['id']} {d['character']} ({d['voice']}) : {d['text'][:60]}", flush=True)
        pcm = tts(args.model, d["voice"], prompt_for(d))
        with wave.open(out, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
        dur = len(pcm) / 2 / 24000
        manifest[d["id"]] = {**{k: d[k] for k in ("id", "order", "character", "voice", "intention", "text")},
                             "filename": d["id"] + ".wav", "model": args.model,
                             "durationSeconds": round(dur, 3), "durationMs": int(dur * 1000),
                             "sizeBytes": os.path.getsize(out)}
        json.dump(sorted(manifest.values(), key=lambda x: x["order"]), open(manp, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=2)
        time.sleep(1.5)

    rows = sorted(manifest.values(), key=lambda x: x["order"])
    with open(os.path.join(vdir, "manifest.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["fichier", "identifiant", "ordre", "personnage", "voix", "modele", "duree_sec", "duree_ms",
                    "taille_octets", "intention", "texte"])
        for d in rows:
            w.writerow([d["filename"], d["id"], d["order"], d["character"], d["voice"], d["model"],
                        f"{d['durationSeconds']:.3f}", d["durationMs"], d["sizeBytes"], d["intention"], d["text"]])
    print(f"{len(rows)} voix dans {vdir}")


if __name__ == "__main__":
    main()
