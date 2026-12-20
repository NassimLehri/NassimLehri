#!/usr/bin/env python3
"""Génère les illustrations manquantes avec l'API d'images de Gemini.

Clé : variable d'environnement GEMINI_API_KEY (jamais dans le code ni le chat).
Source : episode-0X/prompts-images.md (bloc « à copier »).
Sortie : episode-0X/images/NN_mots_cles.png (le plan est ignoré s'il existe déjà).

Les fiches personnages sont jointes à chaque requête selon les personnages cités
dans le prompt, ainsi qu'une image de l'épisode 1 comme référence de style.

Usage :
  python3 tools/gen_images.py --list-models
  python3 tools/gen_images.py --dry-run                 # montre ce qui serait généré
  python3 tools/gen_images.py --only 2:21,2:22          # test sur quelques plans
  python3 tools/gen_images.py --episodes 2,5            # épisodes choisis
  python3 tools/gen_images.py                           # tout ce qui manque (2,5,3,4,6,7)
  python3 tools/gen_images.py --redo 2:21               # régénérer un plan
"""
import argparse, base64, glob, io, json, os, re, sys, time, unicodedata, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # scrum-fighters/
API = "https://generativelanguage.googleapis.com/v1beta"
ORDER = [2, 5, 3, 4, 6, 7]
STYLE_REF = "episode-01/images/03_*.png"

# nom cité dans le prompt -> motif du fichier de référence (le plus spécifique d'abord)
REFS = [
    ("Ren Takeda exhausted version", "episode-03/images/00_REF_REN_FATIGUE*.png"),
    ("Ren Takeda", "episode-01/images/00_REF_Ren_Takeda*.png"),
    ("Gérard Bastion", "episode-01/images/00_REF_Gerard*.png"),
    ("Hélène Vasseur", "episode-01/images/00_REF_Helene*.png"),
    ("Sofia", "episode-01/images/00_REF_Sofia*.png"),
    ("Yuki", "episode-01/images/00_REF_Yuki*.png"),
    ("Marco", "episode-01/images/00_REF_Marco*.png"),
    ("Jo (see reference)", "episode-01/images/00_REF_Jo*.png"),
    ("Kevin", "episode-0[45]/images/00_REF_KEVIN*.png|episode-05/images/28_*.png"),
    ("Dr Morel", "episode-05/images/00_REF_DR_MOREL*.png"),
    ("Okabe", "episode-05/images/00_REF_OKABE*.png"),
]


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
            with urllib.request.urlopen(req, timeout=300) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")
            if e.code == 429 and "free_tier" in msg and "limit: 0" in msg:
                sys.exit("Quota gratuit nul pour les modèles d'image : active la facturation du projet Google "
                         "(aistudio.google.com, menu Facturation), puis relance.")
            msg = msg[:600]
            if e.code in (429, 500, 503) and i < tries - 1:
                wait = 30 * (i + 1)
                print(f"  HTTP {e.code}, nouvel essai dans {wait}s…", flush=True)
                time.sleep(wait)
                continue
            sys.exit(f"Erreur HTTP {e.code} : {msg}")


def list_models():
    out, tok = [], ""
    while True:
        r = call("GET", "/models?pageSize=1000" + (f"&pageToken={tok}" if tok else ""))
        out += [m["name"].split("/")[-1] for m in r.get("models", [])
                if "generateContent" in m.get("supportedGenerationMethods", [])]
        tok = r.get("nextPageToken")
        if not tok:
            return out


def pick_model():
    imgs = [m for m in list_models() if "image" in m and "tts" not in m]
    if not imgs:
        sys.exit("Aucun modèle d'image Gemini disponible pour cette clé.")
    # préférence : « pro » puis le plus récent (tri lexical)
    imgs.sort(key=lambda m: ("pro" in m, "preview" not in m, m), reverse=True)
    return imgs[0]


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return "_".join(re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_").split("_")[:5])


def shots(ep):
    md = open(os.path.join(ROOT, f"episode-0{ep}/prompts-images.md"), encoding="utf-8").read()
    desc = {m.group(1): m.group(2) for m in re.finditer(r"^\| (\w+) \| [^|]+ \| (.+) \|$", md, re.M)}
    block = md.split("```")[1]
    out = []
    for m in re.finditer(r"^\[(\w+)\] (.+)$", block, re.M):
        code, prompt = m.group(1), m.group(2).replace(" --ar 16:9", "")
        if code.startswith("REF_"):
            name = f"00_{code}.png"
        else:
            name = f"{code}_{slug(desc.get(code, prompt[:40]))}.png"
        out.append({"ep": ep, "code": code, "prompt": prompt, "file": name})
    return out


def exists(s):
    d = os.path.join(ROOT, f"episode-0{s['ep']}/images")
    pref = "00_" + s["code"] if s["code"].startswith("REF_") else s["code"] + "_"
    return any(os.path.basename(f).startswith(pref) for f in glob.glob(d + "/*.png"))


def find(patterns):
    for p in patterns.split("|"):
        f = sorted(glob.glob(os.path.join(ROOT, p)))
        if f:
            return f[0]
    return None


def refs_for(prompt):
    used, files, rest = [], [], prompt
    for name, pat in REFS:
        if name in rest:
            rest = rest.replace(name, "")  # évite que « Ren Takeda » réutilise la version épuisée
            f = find(pat)
            if f and f not in files:
                used.append(name.replace(" (see reference)", ""))
                files.append(f)
    return used, files


def img_part(path, max_side=1024):
    from PIL import Image
    im = Image.open(path).convert("RGB")
    im.thumbnail((max_side, max_side))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=90)
    return {"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(buf.getvalue()).decode()}}


def generate(model, s):
    names, files = refs_for(s["prompt"])
    style = find(STYLE_REF)
    parts, intro = [], []
    for n, f in zip(names, files):
        parts.append(img_part(f))
        intro.append(f"Image {len(parts)}: character reference sheet of {n}.")
    if style:
        parts.append(img_part(style))
        intro.append(f"Image {len(parts)}: STYLE reference only (line work, coloring, lighting). Do not copy its composition or characters.")
    text = ("Create ONE new illustration in landscape 16:9 format. "
            + " ".join(intro)
            + " Keep every character exactly on-model with their reference sheet: same face, hair, eyes, outfit. "
            "Absolutely no text, letters, numbers, captions or watermark in the image. "
            "Anatomically correct hands with five fingers.\n\nScene: " + s["prompt"])
    body = {"contents": [{"role": "user", "parts": parts + [{"text": text}]}],
            "generationConfig": {"responseModalities": ["IMAGE", "TEXT"], "imageConfig": {"aspectRatio": "16:9"}}}
    r = call("POST", f"/models/{model}:generateContent", body)
    for c in r.get("candidates", []):
        for p in c.get("content", {}).get("parts", []):
            d = p.get("inlineData") or p.get("inline_data")
            if d and d.get("data"):
                return base64.b64decode(d["data"]), names
    raise RuntimeError("pas d'image dans la réponse : " + json.dumps(r)[:400])


def save(png, path):
    from PIL import Image
    im = Image.open(io.BytesIO(png)).convert("RGB")
    w, h = im.size
    if abs(w / h - 16 / 9) > 0.02:  # recadrage centré en 16:9
        if w / h > 16 / 9:
            nw = int(h * 16 / 9); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
        else:
            nh = int(w * 9 / 16); im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    if im.width < 1344:
        im = im.resize((1344, 756), Image.LANCZOS)
    im.save(path, "PNG")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list-models", action="store_true")
    ap.add_argument("--model", default="")
    ap.add_argument("--episodes", default="")
    ap.add_argument("--only", default="", help="ex. 2:21,5:41")
    ap.add_argument("--redo", default="", help="ex. 2:21 (écrase)")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    if a.list_models:
        print("\n".join(m for m in list_models() if "image" in m))
        return

    eps = [int(x) for x in a.episodes.split(",") if x] or ORDER
    only = set(filter(None, a.only.split(",")))
    redo = set(filter(None, a.redo.split(",")))
    todo = []
    for ep in eps:
        for s in shots(ep):
            tag = f"{ep}:{s['code']}"
            if only and tag not in only and tag not in redo:
                continue
            if redo and tag in redo:
                todo.append(s); continue
            if not exists(s):
                todo.append(s)
    # les fiches personnages d'abord, pour qu'elles servent de référence aux plans suivants
    todo.sort(key=lambda s: (not s["code"].startswith("REF_"), ORDER.index(s["ep"]) if s["ep"] in ORDER else 9))
    if a.limit:
        todo = todo[:a.limit]
    print(f"{len(todo)} image(s) à générer")
    if a.dry_run:
        for s in todo:
            print(f"  ép.{s['ep']} {s['file']}  refs={refs_for(s['prompt'])[0]}")
        return

    model = a.model or pick_model()
    print("modèle :", model, flush=True)
    log = os.path.join(ROOT, "tools/gen_images.log")
    for n, s in enumerate(todo, 1):
        d = os.path.join(ROOT, f"episode-0{s['ep']}/images"); os.makedirs(d, exist_ok=True)
        tag = f"{s['ep']}:{s['code']}"
        if tag in redo:
            for f in glob.glob(os.path.join(d, (s["code"] + "_*.png") if not s["code"].startswith("REF_") else f"00_{s['code']}*.png")):
                os.remove(f)
        print(f"[{n}/{len(todo)}] ép.{s['ep']} {s['file']}", flush=True)
        try:
            png, names = generate(model, s)
        except RuntimeError as e:
            print("  échec :", e); continue
        save(png, os.path.join(d, s["file"]))
        with open(log, "a", encoding="utf-8") as f:
            f.write(json.dumps({"t": time.strftime("%F %T"), "ep": s["ep"], "file": s["file"], "model": model, "refs": names}, ensure_ascii=False) + "\n")
        time.sleep(2)


if __name__ == "__main__":
    main()
