# Scrum Fighters — Épisode 1 : prompts pour générer les images

Les prompts sont en anglais : les générateurs d'images (Midjourney, ChatGPT/DALL·E, Leonardo…) donnent de meilleurs résultats ainsi.

## 0. Bloc de style (à coller à la fin de CHAQUE prompt)

```
1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain
```

**Prompt négatif** (si l'outil le permet, sinon ajouter « no … » à la fin) :

```
chibi, cute, childish, kawaii, 3D render, photorealistic, blurry, text, letters, watermark, logo, extra fingers, deformed hands, fused fingers, extra limbs
```

**Format** : 16:9, au moins 1920×1080 (Midjourney : `--ar 16:9`).

---

## 1. Fiches personnages (à générer EN PREMIER)

Ces fiches servent de référence pour garder les mêmes visages d'une image à l'autre (Midjourney : référence de personnage, `--cref` ou `--oref` selon la version ; ChatGPT : joindre la fiche à chaque demande).

### Ren Takeda (le Scrum Master)
```
Character reference sheet of Ren Takeda, a 30-year-old Japanese man, lean athletic build, spiky dark navy-black hair with sharp upward spikes and a few bangs over the forehead, intense blue eyes, determined expression, navy blue suit jacket worn open over a light grey shirt with open collar, no tie, small yellow sticky-note pad clipped to his belt, front view, three-quarter view, side view, full body plus four facial expressions (neutral, determined, shocked, exhausted), plain white background, [BLOC DE STYLE]
```

### Gérard Bastion (le manager)
```
Character reference sheet of Gérard Bastion, a 55-year-old French manager, tall and stiff posture, slicked-back grey hair with receding temples, thin rectangular metal glasses, square heavy jaw, faint wrinkles, cold polite smile, impeccable charcoal grey suit, white shirt, dark burgundy tie, gold cufflinks, front view, three-quarter view, side view, full body plus four facial expressions (fake friendly smile, cold stare, smirk, furious), plain white background, [BLOC DE STYLE]
```

### Hélène Vasseur (la directrice générale)
```
Character reference sheet of Hélène Vasseur, a 48-year-old female CEO, sleek dark auburn bob haircut, sharp green eyes, stern and intelligent expression, dark navy blazer, light blue blouse, thin gold necklace, confident posture, front view, three-quarter view, side view, full body plus four facial expressions (neutral, stern, angry, doubtful), plain white background, [BLOC DE STYLE]
```

---

## 2. Plans de l'épisode 1 (dans l'ordre de la vidéo)

Les images avec des personnages sur **fond vert uni** me permettent de les détacher du décor pour les animer en profondeur (effet de parallaxe). C'est indiqué quand c'est utile.

| # | Plan (minutage dans la vidéo) | Prompt |
|---|---|---|
| 01 | La Tour Monolithe (0:09) | `Extreme low-angle shot of a massive black glass corporate skyscraper towering into a stormy night sky, lightning bolts striking behind it, heavy rain, a few lit windows, ominous and oppressive atmosphere, no people, [BLOC DE STYLE]` |
| 02 | Ren arrive, vu de dos (0:19) | `Back view of a young man with spiky dark hair walking alone in the rain toward the brightly lit glass entrance of a huge black skyscraper, his silhouette backlit by warm light from the lobby, suit jacket flapping in the wind, wet plaza reflecting the light, [BLOC DE STYLE]` |
| 03 | Présentation de Ren (0:23) | `Medium shot of Ren Takeda (see reference), confident determined look, slight smile, faint blue energy aura flickering around him, dramatic radial speed lines in the background, deep blue tones, [BLOC DE STYLE]` |
| 03b | Idem, détouré | même prompt avec `isolated on a flat pure green background` à la place du fond |
| 04 | L'open space traditionnel (0:28) | `Wide shot of an old-fashioned grey open-plan office, rows of identical desks with bulky old monitors, tall stacks of paper on every desk, grey filing cabinets, an old fax machine, employees hunched over their screens, flat fluorescent lighting, dull and lifeless atmosphere, [BLOC DE STYLE]` |
| 05 | Ren sous le choc, gros plan sur les yeux (0:34) | `Extreme close-up on the eyes of Ren Takeda (see reference), wide shocked eyes with tiny pupils, a single drop of sweat on his temple, dramatic speed lines behind, dark blue background, [BLOC DE STYLE]` |
| 06 | Gérard, première apparition (0:40) | `Medium shot of Gérard Bastion (see reference), half of his face in deep shadow, a bright white glint on his glasses, cold polite smile, behind him a dark wall covered with colorful Gantt chart bars, menacing atmosphere, [BLOC DE STYLE]` |
| 06b | Gérard, lunettes opaques | même prompt avec `his glasses completely opaque white from reflected light, hiding his eyes, smirk` |
| 07 | La poignée de main (0:49) | `Dramatic close-up of a crushing handshake between two men, side view, one wearing a navy blue sleeve with a light grey cuff, the other a charcoal grey sleeve with white cuff and gold cufflink, the grey-suited hand squeezing too hard, tense knuckles, visible veins, anatomically correct hands with five fingers each, dark red background with radial speed lines, [BLOC DE STYLE]` |
| 08 | La salle du Codir (0:54) | `Wide shot of a dark luxurious boardroom at night, long black glass table in strong perspective, about ten executives as dark silhouettes seated on both sides, floor-to-ceiling windows with city lights behind, cold blue lighting, [BLOC DE STYLE]` |
| 09 | Hélène frappe la table (0:58) | `Medium shot of Hélène Vasseur (see reference) slamming her fist on a glass boardroom table, angry determined expression, impact shockwave lines from her fist, papers flying, dark blue background, [BLOC DE STYLE]` |
| 10 | Ren propose son pilote (1:06) | `Medium shot of Ren Takeda (see reference) speaking calmly and confidently in a boardroom, one hand open in an explaining gesture, soft hopeful light rays from the side, blue tones, [BLOC DE STYLE]` |
| 11 | Gérard déroule son affiche (1:14) | `Gérard Bastion (see reference) proudly unrolling a huge poster showing a complex pyramid diagram with four colored layers and many boxes, smug confident smile, golden triumphant lighting, the poster content without any readable text, [BLOC DE STYLE]` |
| 11b | L'affiche seule | `A large blank poster on an easel showing a four-level pyramid diagram made of colored boxes (red, purple, blue, green), connected by arrows, flat front view, no text, [BLOC DE STYLE]` (j'ajouterai le texte moi-même) |
| 12 | Le verdict d'Hélène (1:35) | `Medium shot of Hélène Vasseur (see reference) standing at the head of a dark boardroom table, stern serious expression, raising three fingers, dim cold lighting, [BLOC DE STYLE]` |
| 13a | Écran VS : Ren | `Ren Takeda (see reference) in a dramatic battle-ready pose, clenched teeth, intense glare, powerful blue energy aura blazing around him, isolated on a flat pure green background, [BLOC DE STYLE]` |
| 13b | Écran VS : Gérard | `Gérard Bastion (see reference) standing arms crossed, opaque glinting glasses, cold smirk, dark red menacing aura around him, isolated on a flat pure green background, [BLOC DE STYLE]` |
| 14 | L'ascenseur (1:46) | `Inside a brushed steel elevator, Ren Takeda and Gérard Bastion (see references) standing side by side facing the camera, Gérard looking straight ahead with a faint cold smile, Ren glancing sideways at him with suspicion and a drop of sweat, red digital floor display above, tense silent atmosphere, [BLOC DE STYLE]` |
| 15 | Teaser : les rumeurs (2:01) | `Dark office at night filled with twisting purple-black smoke shaped like snakes, slithering between desks and whispering into the ears of faceless employee silhouettes, eerie and threatening atmosphere, [BLOC DE STYLE]` |

---

## 3. Conseils pratiques

- **Générer 4 variantes par plan** et garder la meilleure. C'est surtout utile pour la poignée de main (plan 07) : les mains restent le point faible des IA, il faut souvent plusieurs essais.
- **Pas de texte dans les images** : les IA écrivent mal. J'ajoute moi-même les bulles, titres et onomatopées.
- **Bouches qui parlent (optionnel)** : pour les plans 03, 06, 09, 10, 12 et 14, une deuxième version identique avec la bouche ouverte me permet d'animer la parole (outil « Vary Region » de Midjourney, ou retouche partielle dans ChatGPT).
- **Nommer les fichiers avec le numéro du plan** (`01.png`, `03b.png`, `07.png`…) et les déposer dans `scrum-fighters/episode-01/images/`, ou me les envoyer directement ici.
- **Monétisation** : garder des personnages originaux et ne pas citer de nom d'auteur ou de série dans les prompts, pour éviter les réclamations de droits d'auteur sur YouTube.
