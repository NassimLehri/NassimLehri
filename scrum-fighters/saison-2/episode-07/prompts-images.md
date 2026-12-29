# Scrum Fighters, saison 2, épisode 7 : « Le visage » : prompts des illustrations

Script : `script-episode-07.md` (58 plans, 106 répliques, environ 11 minutes). Le final : la salle blanche du siège, l'offre de Monsieur H., les preuves devant le conseil, le visage de Monsieur H. et le verre d'eau, la démission de Daichi, la coopérative, six mois plus tard (kaizen, clients dans les revues), le toit au lever du soleil, et Okabe à Tokyo.

**Monsieur H.** : fiche `00_REF_MONSIEUR_H.png` (visage dans l'ombre) jusqu'au plan 21 ; fiche `00_REF_MONSIEUR_H_VISAGE.png` (visage révélé) à partir du plan 22.

**Grand plan à dix personnages (2)** : si Gemini en oublie, génère deux moitiés (Ren et cinq personnes, puis Ren et quatre autres) et je les assemble.

**Images de référence** : elles sont toutes jointes au message, dans des fichiers nommés `s2e07-ref-…`. Chaque prompt commence par une ligne `S2E07 · image NN · fichier …` qui donne la saison, l'épisode, le numéro de l'image, le nom à lui donner et les références à joindre.

**Il y a 55 images à générer.** 3 plans réutilisent une image existante ou n'en demandent pas (voir plus bas).

**Mode d'emploi** (comme pour les épisodes 1 et 2)
- La colonne « À joindre » dit quelles fiches et quelles images joindre. Fiches de la saison 2 : `saison-2/references/` ; fiches de la saison 1 : `episode-01/images/00_REF_…` ; décors : chemin indiqué (depuis `scrum-fighters/`).
- Pour un **décor** joint, commence ton message par : « Garde exactement ce décor (même salle, mêmes matériaux, même lumière). »
- Nomme chaque image comme indiqué dans la ligne du prompt : saison, épisode, numéro puis un mot-clé (par exemple `s2e07-07_Mot_cle.png`). Pour moi, seuls la saison, l'épisode et le numéro comptent.
- **Aucun texte dans les images** : j'ajoute moi-même à l'animation les écrans, les libellés, les lettres et les chiffres.
- **Des visages dessinés pour tous les figurants**, jamais de têtes vides.

**Rappels de tenue**
- **Ren** : blazer marine ouvert, chemise grise, pas de cravate.
- **Sofia** : gilet beige sur chemise blanche à col, queue de cheval.
- **Marco** : fiche S2 (gilet noir, chemise bleu clair) ; fiche « Marco Hegemon » (costume noir trop raide) quand il est au siège.
- **Jo** : sweat noir, barbe courte. **Yuki** : carré noir à frange, sweat vert, casque autour du cou. **Kevin** : fiche CDI, lunettes rondes, chemise bleu ciel.
- **Gérard** : fiche Hegemon (costume noir, cravate bordeaux, badge à l'hexagone) ; fiche « Gérard déchu » (sans cravate, sans badge, barbe de trois jours) après sa chute.
- **Daichi** : costume anthracite, col roulé noir, longue queue de cheval basse, épinglette hexagonale.
- **Hélène** : une femme, carré auburn, tailleur marine, chemisier bleu clair.
- **Lina Cheng** : carré noir asymétrique avec une mèche blanche, blazer blanc sur col roulé gris clair.
- **Nadia** : cheveux bouclés en chignon avec un crayon planté dedans, sweat jaune moutarde, badge de stagiaire, carnet à spirale.
- **Monsieur H.** : visage toujours dans l'ombre, lunettes rondes d'un blanc opaque, gants noirs (les gants noirs sont réservés à lui).

**Images réutilisées ou plans sans image**
- **01** : La tour noire de Hegemon : réutilisée : épisode 1, image 00.
- **05** : Carton titre « LE VISAGE » : réutilisée : épisode 1, image 00 (la tour noire).
- **48** : Fond noir : rien.

## Découpage

| # | Plan | À joindre |
|---|---|---|
| S2E07 · 01 | La tour noire de Hegemon | *réutilisée : épisode 1, image 00* |
| S2E07 · 02 | Contre-plongée : les dix marchent de front sur le parvis | fiches Ren, Sofia, Yuki, Marco S2, Jo, Kevin CDI, Nadia, Hélène, Lina Cheng, Gérard déchu ; image `saison-2/episode-01/images/00_Siege_Hegemon_nuit.png` (la tour noire) |
| S2E07 · 03 | L'ascenseur ; tout le monde serré, Nadia entre Kevin et Gérard | fiches Nadia, Kevin CDI, Gérard déchu, Jo, Marco S2, Yuki |
| S2E07 · 03b | Le couloir du dernier étage ; Hélène marche à côté de Ren | fiches Hélène, Ren |
| S2E07 · 04 | Les portes s'ouvrent sur une salle immense, blanche et vide ; au fond, un homme de dos | fiche Monsieur H. |
| S2E07 · 05 | Carton titre « LE VISAGE » | *réutilisée : épisode 1, image 00 (la tour noire)* |
| S2E07 · 06 | Monsieur H. de dos, au loin ; le groupe au premier plan | fiches Monsieur H., Ren, Sofia, Jo, Yuki ; même décor que 04 |
| S2E07 · 07 | Daichi, debout contre le mur latéral, silencieux, le regard ailleurs | fiche Daichi ; même décor que 04 |
| S2E07 · 08 | Monsieur H., toujours de dos, la ville à ses pieds | fiche Monsieur H. ; même décor que 04 |
| S2E07 · 09 | Monsieur H. lève une main gantée | fiche Monsieur H. ; même décor que 04 |
| S2E07 · 10 | Yuki et Kevin regardent Ren ; Sofia reste droite | fiches Yuki, Kevin CDI, Sofia ; même décor que 04 |
| S2E07 · 11 | Ren s'avance seul de quelques pas, une aura bleue très calme | fiche Ren ; même décor que 04 |
| S2E07 · 12 | Monsieur H., immobile | fiche Monsieur H. ; même décor que 04 |
| S2E07 · 12b | Monsieur H. tourne légèrement la tête vers le groupe, sans montrer son visage | fiche Monsieur H. ; même décor que 04 |
| S2E07 · 13 | Sofia rejoint Ren, à sa hauteur | fiches Sofia, Ren ; même décor que 04 |
| S2E07 · 14 | Hélène fait un pas en avant | fiche Hélène ; même décor que 04 |
| S2E07 · 15 | Jo ouvre son ordinateur, Kevin branche un projecteur ; le mur blanc s'allume de douze visages | fiches Jo, Kevin CDI ; même décor que 04 |
| S2E07 · 16 | Les preuves projetées (vierges, j'ajoute les textes) | fiche Lina Cheng ; même décor que 04 |
| S2E07 · 17 | Kevin devant la carte de la chaîne de valeur projetée | fiche Kevin CDI ; même décor que 04 |
| S2E07 · 18 | Gérard s'avance, déchu mais droit | fiche Gérard déchu ; même décor que 04 |
| S2E07 · 19 | Marco pose un badge noir à l'hexagone sur la table | fiche Marco S2 (mains, manches bleu clair) |
| S2E07 · 20 | Sur le mur, un membre du conseil se penche vers sa caméra | rien |
| S2E07 · 21 | Silence ; Monsieur H. commence à se retourner, lentement, à contre-jour | fiche Monsieur H. ; même décor que 04 |
| S2E07 · 22 | Gros plan : le visage de Monsieur H. révélé | fiche `00_REF_MONSIEUR_H_VISAGE.png` |
| S2E07 · 23 | Nadia et Jo, côte à côte | fiches Nadia, Jo ; même décor que 04 |
| S2E07 · 24 | Monsieur H., la voix qui se fêle | fiche `00_REF_MONSIEUR_H_VISAGE.png` ; même décor que 04 |
| S2E07 · 25 | Il regarde ses mains gantées | fiche `00_REF_MONSIEUR_H_VISAGE.png` |
| S2E07 · 25b | Gérard, au dernier rang, le regarde sans y croire | fiche Gérard déchu ; même décor que 04 |
| S2E07 · 26 | Gros plan Ren, qui comprend | fiche Ren |
| S2E07 · 27 | Ren traverse la salle blanche et pose un verre d'eau devant lui | fiches Ren, `00_REF_MONSIEUR_H_VISAGE.png` ; même décor que 04 |
| S2E07 · 28 | Gros plan : Monsieur H. retire son gant et prend le verre ; sa main nue tremble | rien |
| S2E07 · 29 | Daichi quitte le mur et s'avance au centre | fiche Daichi ; même décor que 04 |
| S2E07 · 30 | Gros plan : Daichi détache son épinglette hexagonale et la pose à côté du verre d'eau | rien |
| S2E07 · 30b | Monsieur H., le verre à la main, regarde Daichi | fiche `00_REF_MONSIEUR_H_VISAGE.png` ; même décor que 04 |
| S2E07 · 31 | Ren et Daichi face à face, comme à l'épisode 1 | fiches Ren, Daichi ; image `saison-2/episode-01/images/28_Daichi_tend_la_main.png` (même composition) |
| S2E07 · 32 | Ren lui tend la main ; le sourire de Daichi atteint ses yeux | fiches Ren, Daichi ; même décor que 04 |
| S2E07 · 33 | Les deux auras, bleue et rouge, se rejoignent au lieu de s'affronter | fiches Ren, Daichi ; même décor que 04 |
| S2E07 · 34 | Sur le mur, le membre du conseil, grave | image 20 de cet épisode (la même femme) |
| S2E07 · 35 | Gros plan Hélène, droite, souriante | fiche Hélène |
| S2E07 · 36 | L'équipe éclate de joie dans la salle blanche | fiches Yuki, Marco S2, Jo, Kevin CDI, Nadia, Sofia, Lina Cheng |
| S2E07 · 36b | Ren revient vers Monsieur H., seul devant la baie vitrée | fiches Ren, `00_REF_MONSIEUR_H_VISAGE.png` ; même décor que 04 |
| S2E07 · 37 | La Tour Monolithe au printemps, les fenêtres ouvertes | image `saison-2/episode-01/images/01_La_Tour_en_ete_ciel.png` (la même tour) |
| S2E07 · 38 | Une revue de sprint ; des clients au premier rang | fiche Sofia ; décor : image 45 de l'épisode 2 (salle de revue), quand tu l'auras |
| S2E07 · 39 | Kevin anime une rétro avec une autre équipe, Nadia à côté (tableau vierge) | fiches Kevin CDI, Nadia |
| S2E07 · 40 | Lina, assise en cercle avec des employés ; le boîtier d'ARGUS débranché au mur | fiche Lina Cheng |
| S2E07 · 41 | Marco devant un groupe de jeunes développeurs, un post-it à la main | fiche Marco S2 |
| S2E07 · 41b | Yuki, référente technique, devant de nouveaux développeurs, un tableau Kanban derrière elle | fiche Yuki |
| S2E07 · 41c | La première assemblée de la coopérative ; Hélène à la tribune, une forêt de mains levées | fiche Hélène |
| S2E07 · 42 | Une salle de classe d'école de management ; Gérard au tableau | fiche Gérard déchu (pour le visage) |
| S2E07 · 43 | Un petit bureau modeste à deux tables ; Daichi et Ren, en chemise, des post-its partout | fiches Ren, Daichi |
| S2E07 · 44 | Jo devant une plante devenue immense | fiche Jo |
| S2E07 · 45 | Le toit au lever du soleil ; sept silhouettes alignées sur le muret | fiches Ren, Sofia, Yuki, Marco S2, Jo, Kevin CDI, Nadia ; décor `saison-2/episode-01/images/07c_Toit_equipe_inquiete.png` |
| S2E07 · 45b | Kevin, sur le muret, se tourne vers Ren | fiches Kevin CDI, Ren ; même décor que 45 |
| S2E07 · 46 | Sofia et Ren, un peu à l'écart, le soleil dans le dos | fiches Sofia, Ren ; même décor que 45 |
| S2E07 · 47 | Gros plan Ren face au soleil | fiche Ren |
| S2E07 · 48 | Fond noir | *rien* |
| S2E07 · 49 | Tokyo, un petit jardin japonais à l'aube ; Okabe verse de l'eau dans deux tasses | fiche `episode-05/images/00_REF_OKABE.png` ; image `episode-05/images/34_Flashback_N_B_Okabe_verse.png` (même geste, en couleur) |
| S2E07 · 50 | Les deux tasses fumantes sur une table basse, l'une devant une place vide | même décor que 49 |

## Tous les prompts, à copier un par un

```
=== ACTE 1 : LE SIÈGE ===

▶ S2E07 · image 02 · fichier s2e07-02_Parvis_dix_marchent.png · à joindre : fiches Ren, Sofia, Yuki, Marco S2, Jo, Kevin CDI, Nadia, Hélène, Lina Cheng, Gérard déchu ; image saison-2/episode-01/images/00_Siege_Hegemon_nuit.png (la tour noire)
Epic low-angle wide shot of ten people walking side by side across a vast black stone plaza toward the black Hegemon skyscraper (see attached image) at dawn: Ren Takeda (see reference) in the center slightly ahead, flanked by Sofia (see reference, white collared shirt under her beige cardigan, ponytail), Yuki (see reference, black bob with fringe, green hoodie, headphones around her neck), Marco (see reference, silver hair, full grey beard, black waistcoat, light-blue shirt), Jo (see reference, black hoodie, stubble), Kevin (see reference, round glasses, light-blue shirt, employee badge), Nadia (see reference, curly dark hair in a messy bun with a pencil stuck in it, mustard-yellow hoodie, intern badge, spiral notebook), Hélène Vasseur (see reference, a woman, auburn bob, navy suit, light-blue blouse), Dr Lina Cheng (see reference, short sharp asymmetric black bob with a silver-white streak, white blazer over a light grey turtleneck) and Gérard Bastion (see reference, fallen: same black suit wrinkled and too big, no tie, open collar, no badge, grey stubble, dark circles, glasses), the sky turning pale gold behind the tower, wind, heroic shonen march, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 03 · fichier s2e07-03_Ascenseur_tous_serres.png · à joindre : fiches Nadia, Kevin CDI, Gérard déchu, Jo, Marco S2, Yuki
Medium shot inside a sleek black elevator crowded with people, Nadia (see reference, curly dark hair in a messy bun with a pencil stuck in it, mustard-yellow hoodie, intern badge, spiral notebook) squeezed between Kevin (see reference, round glasses, light-blue shirt, employee badge) and Gérard Bastion (see reference, fallen: same black suit wrinkled and too big, no tie, open collar, no badge, grey stubble, dark circles, glasses), whispering nervously, Jo (see reference, black hoodie, stubble), Marco (see reference, silver hair, full grey beard, black waistcoat, light-blue shirt) and Yuki (see reference, black bob with fringe, green hoodie, headphones around her neck) pressed behind them, the floor numbers glowing above, cold light, a touch of comedy in the tension, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 03b · fichier s2e07-03b_Couloir_Helene_Ren.png · à joindre : fiches Hélène, Ren
Medium shot of Hélène Vasseur (see reference, a woman, auburn bob, navy suit, light-blue blouse) and Ren Takeda (see reference) walking side by side down a long black marble corridor with tall black doors at the end, the rest of the group following behind them blurred, solemn atmosphere, every person in the background has a real drawn face, no blank faceless heads, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 04 · fichier s2e07-04_Portes_salle_blanche.png · à joindre : fiche Monsieur H.
Wide shot through opening elevator doors onto an immense, perfectly white and empty room at the top of a black skyscraper, a floor-to-ceiling window over a grey city, and far away at the window a tall man seen from behind, Monsieur H. (see reference, tall man whose face stays hidden in deep shadow, round glasses glinting opaque white, black three-piece suit, black leather gloves), his gloved hands clasped behind his back, blinding white light, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

=== ACTE 2 : L'OFFRE ===

▶ S2E07 · image 06 · fichier s2e07-06_Monsieur_H_dos_groupe.png · à joindre : fiches Monsieur H., Ren, Sofia, Jo, Yuki ; même décor que 04
Wide shot of an immense, perfectly white and empty room at the top of a black skyscraper, a floor-to-ceiling window over a grey city, Monsieur H. (see reference, tall man whose face stays hidden in deep shadow, round glasses glinting opaque white, black three-piece suit, black leather gloves) far away by the window with his back turned, and in the foreground the backs and shoulders of the group, Ren Takeda (see reference) in front, small figures in a huge white void, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 07 · fichier s2e07-07_Daichi_mur_lateral.png · à joindre : fiche Daichi ; même décor que 04
Medium shot of Daichi Mori (see reference, charcoal suit, black turtleneck, no tie, long black hair in a low ponytail, small hexagon pin) standing against a white side wall, arms crossed, looking down and away, silent, his face unreadable, cold white light, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 08 · fichier s2e07-08_Monsieur_H_dos_ville.png · à joindre : fiche Monsieur H. ; même décor que 04
Medium shot from behind of Monsieur H. (see reference, tall man whose face stays hidden in deep shadow, round glasses glinting opaque white, black three-piece suit, black leather gloves) standing at the tall window, the grey city spread far below him, his reflection faint in the glass with only the opaque white glint of his glasses visible, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 09 · fichier s2e07-09_Monsieur_H_main_gantee.png · à joindre : fiche Monsieur H. ; même décor que 04
Close shot of a raised black-gloved hand, fingers spread in an elegant offering gesture, the back of Monsieur H. (see reference, tall man whose face stays hidden in deep shadow, round glasses glinting opaque white, black three-piece suit, black leather gloves) out of focus, white light, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 10 · fichier s2e07-10_Yuki_Kevin_Sofia.png · à joindre : fiches Yuki, Kevin CDI, Sofia ; même décor que 04
Medium shot of Yuki (see reference, black bob with fringe, green hoodie, headphones around her neck) and Kevin (see reference, round glasses, light-blue shirt, employee badge) turning their heads toward someone off-screen with tempted, uncertain eyes, and Sofia (see reference, white collared shirt under her beige cardigan, ponytail) beside them standing straight with a firm unimpressed face, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 11 · fichier s2e07-11_Ren_avance_aura.png · à joindre : fiche Ren ; même décor que 04
Low-angle medium shot of Ren Takeda (see reference) stepping forward alone into the white room, a very calm soft blue aura around him, serene eyes, hands relaxed, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 12 · fichier s2e07-12_Monsieur_H_immobile.png · à joindre : fiche Monsieur H. ; même décor que 04
Medium shot of Monsieur H. (see reference, tall man whose face stays hidden in deep shadow, round glasses glinting opaque white, black three-piece suit, black leather gloves) from behind, perfectly still at the window, his shadow stretching long across the white floor, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 12b · fichier s2e07-12b_Monsieur_H_tourne_tete.png · à joindre : fiche Monsieur H. ; même décor que 04
Medium close shot of Monsieur H. (see reference, tall man whose face stays hidden in deep shadow, round glasses glinting opaque white, black three-piece suit, black leather gloves) turning his head slightly over his shoulder, his face still hidden in shadow, only the white glint of one lens visible, a menacing calm, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 13 · fichier s2e07-13_Sofia_rejoint_Ren.png · à joindre : fiches Sofia, Ren ; même décor que 04
Medium shot of Sofia (see reference, white collared shirt under her beige cardigan, ponytail) stepping up to stand beside Ren Takeda (see reference) in the white room, both facing forward, Sofia speaking with conviction, Ren glancing at her with pride, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

=== ACTE 3 : LES PREUVES ===

▶ S2E07 · image 14 · fichier s2e07-14_Helene_pas_en_avant.png · à joindre : fiche Hélène ; même décor que 04
Medium shot of Hélène Vasseur (see reference, a woman, auburn bob, navy suit, light-blue blouse) stepping forward with a confident, dignified stance, chin raised, a hint of a smile, the white room behind her, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 15 · fichier s2e07-15_Projecteur_mur_visio.png · à joindre : fiches Jo, Kevin CDI ; même décor que 04
Wide shot of Jo (see reference, black hoodie, stubble) kneeling with an open laptop and Kevin (see reference, round glasses, light-blue shirt, employee badge) plugging in a small projector on the white floor, the huge white wall lighting up with a grid of twelve video-call windows showing twelve board members (men and women aged 50 to 70, serious faces), an immense, perfectly white and empty room at the top of a black skyscraper, a floor-to-ceiling window over a grey city, every person in the background has a real drawn face, no blank faceless heads, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 16 · fichier s2e07-16_Preuves_projetees.png · à joindre : fiche Lina Cheng ; même décor que 04
Wide shot of the white wall covered with projected blank documents, tables and a rising graph, no readable text, Dr Lina Cheng (see reference, short sharp asymmetric black bob with a silver-white streak, white blazer over a light grey turtleneck) standing in front of it like a witness, her silhouette crossing the projection light, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 17 · fichier s2e07-17_Kevin_carte_chaine_valeur.png · à joindre : fiche Kevin CDI ; même décor que 04
Medium shot of Kevin (see reference, round glasses, light-blue shirt, employee badge) standing in front of a projected diagram of small boxes linked by very long arrows, pointing at one long arrow, confident for once, the projector light on his glasses, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 18 · fichier s2e07-18_Gerard_avance_droit.png · à joindre : fiche Gérard déchu ; même décor que 04
Medium shot of Gérard Bastion (see reference, fallen: same black suit wrinkled and too big, no tie, open collar, no badge, grey stubble, dark circles, glasses) stepping forward in the white room, his back straight for the first time, holding a thick stack of handwritten pages, his eyes humble but firm, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 19 · fichier s2e07-19_Marco_pose_badge.png · à joindre : fiche Marco S2 (mains, manches bleu clair)
Close-up of an older man's hand in a light-blue shirt sleeve placing a black hexagon-shaped badge on a white table next to a thin folder, white light, decisive gesture, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 20 · fichier s2e07-20_Membre_conseil_camera.png · à joindre : rien
Close shot of a projected video-call window: a stern grey-haired woman board member around 65 with a pearl necklace leaning toward her camera, frowning, the projection slightly grainy on a white wall, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

=== ACTE 4 : LE VISAGE ===

▶ S2E07 · image 21 · fichier s2e07-21_Monsieur_H_se_retourne.png · à joindre : fiche Monsieur H. ; même décor que 04
Dramatic medium shot of Monsieur H. (see reference, tall man whose face stays hidden in deep shadow, round glasses glinting opaque white, black three-piece suit, black leather gloves) slowly turning around against the bright window, a strong backlight turning him into a dark silhouette, his face still unreadable, dust in the light, suspense, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 22 · fichier s2e07-22_Visage_Monsieur_H.png · à joindre : fiche 00_REF_MONSIEUR_H_VISAGE.png
Close-up of Monsieur H. (see reference, face now fully visible: about 70, round soft tired face, thin white moustache, clear round glasses, black three-piece suit), his face fully lit for the first time, deeply tired eyes visible through his clear glasses, an ordinary vulnerable old man, soft white light, no menace left, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 23 · fichier s2e07-23_Nadia_Jo_cote_a_cote.png · à joindre : fiches Nadia, Jo ; même décor que 04
Medium shot of Nadia (see reference, curly dark hair in a messy bun with a pencil stuck in it, mustard-yellow hoodie, intern badge, spiral notebook) and Jo (see reference, black hoodie, stubble) standing side by side, Nadia whispering with wide surprised eyes, Jo answering with a knowing, slightly sad look, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 24 · fichier s2e07-24_Monsieur_H_voix_fele.png · à joindre : fiche 00_REF_MONSIEUR_H_VISAGE.png ; même décor que 04
Medium shot of Monsieur H. (see reference, face now fully visible: about 70, round soft tired face, thin white moustache, clear round glasses, black three-piece suit) standing by the window, speaking with a cracking voice, looking at a distant memory, his shoulders lowered, the grey city behind him, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 25 · fichier s2e07-25_Monsieur_H_mains_gantees.png · à joindre : fiche 00_REF_MONSIEUR_H_VISAGE.png
Medium close-up of Monsieur H. (see reference, face now fully visible: about 70, round soft tired face, thin white moustache, clear round glasses, black three-piece suit) looking down at his own black-gloved hands held in front of him, a lost expression, white light, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 25b · fichier s2e07-25b_Gerard_regarde_sans_croire.png · à joindre : fiche Gérard déchu ; même décor que 04
Medium shot of Gérard Bastion (see reference, fallen: same black suit wrinkled and too big, no tie, open collar, no badge, grey stubble, dark circles, glasses) at the back of the group, staring in disbelief, his glasses slightly crooked, his mouth half open, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 26 · fichier s2e07-26_Ren_comprend.png · à joindre : fiche Ren
Close-up of Ren Takeda (see reference) in white light, his eyes softening as he understands, compassion instead of anger, a faint blue glow, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 27 · fichier s2e07-27_Ren_pose_verre_eau.png · à joindre : fiches Ren, 00_REF_MONSIEUR_H_VISAGE.png ; même décor que 04
Medium-wide shot of Ren Takeda (see reference) placing a simple glass of water on a small white table in front of Monsieur H. (see reference, face now fully visible: about 70, round soft tired face, thin white moustache, clear round glasses, black three-piece suit), the whole group watching from a distance, the vast white room around them, quiet tenderness, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 28 · fichier s2e07-28_Main_nue_verre.png · à joindre : rien
Extreme close-up of an old man's bare, wrinkled hand trembling as it takes a glass of water, a black leather glove lying beside it on a white table, the water rippling, soft white light, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

=== ACTE 5 : LE CHOIX DE DAICHI ===

▶ S2E07 · image 29 · fichier s2e07-29_Daichi_avance_centre.png · à joindre : fiche Daichi ; même décor que 04
Medium-wide shot of Daichi Mori (see reference, charcoal suit, black turtleneck, no tie, long black hair in a low ponytail, small hexagon pin) walking from the side wall to the center of the white room, facing the projected board members, his head high, his expression resolved, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 30 · fichier s2e07-30_Epinglette_posee.png · à joindre : rien
Extreme close-up of a man's hand in a charcoal suit sleeve placing a small silver hexagon pin on a white table next to a glass of water and a black glove, white light, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 30b · fichier s2e07-30b_Monsieur_H_verre_regarde_Daichi.png · à joindre : fiche 00_REF_MONSIEUR_H_VISAGE.png ; même décor que 04
Medium shot of Monsieur H. (see reference, face now fully visible: about 70, round soft tired face, thin white moustache, clear round glasses, black three-piece suit) holding the glass of water with his bare hand, looking up at someone off-screen with hurt surprise, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 31 · fichier s2e07-31_Ren_Daichi_face_a_face.png · à joindre : fiches Ren, Daichi ; image saison-2/episode-01/images/28_Daichi_tend_la_main.png (même composition)
Medium shot of Ren Takeda (see reference) and Daichi Mori (see reference, charcoal suit, black turtleneck, no tie, long black hair in a low ponytail, small hexagon pin) facing each other in the white room, in the same composition as the attached image, but this time Daichi's face is open and humble, and Ren's eyes are warm, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 32 · fichier s2e07-32_Ren_tend_main_Daichi_sourit.png · à joindre : fiches Ren, Daichi ; même décor que 04
Medium close shot of Ren Takeda (see reference) holding out his hand, and Daichi Mori (see reference, charcoal suit, black turtleneck, no tie, long black hair in a low ponytail, small hexagon pin) taking it with a real smile that reaches his eyes for the first time, a soft light between them, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 33 · fichier s2e07-33_Auras_se_rejoignent.png · à joindre : fiches Ren, Daichi ; même décor que 04
Epic wide shot of Ren Takeda (see reference) and Daichi Mori (see reference, charcoal suit, black turtleneck, no tie, long black hair in a low ponytail, small hexagon pin) shaking hands in the center of the white room, a blue flame aura and a red aura rising and intertwining above them into a single luminous spiral, sparkles, the group watching in awe, shonen climax of reconciliation, every person in the background has a real drawn face, no blank faceless heads, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

=== ACTE 6 : LA TOUR ===

▶ S2E07 · image 34 · fichier s2e07-34_Membre_conseil_grave.png · à joindre : image 20 de cet épisode (la même femme)
Close shot of the same projected video-call window: the grey-haired woman board member with a pearl necklace, now sitting back, grave and decided, the other board windows around her nodding, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 35 · fichier s2e07-35_Helene_souriante.png · à joindre : fiche Hélène
Close-up of Hélène Vasseur (see reference, a woman, auburn bob, navy suit, light-blue blouse) standing straight with a radiant, proud smile, her eyes shining, white light, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 36 · fichier s2e07-36_Equipe_joie_salle_blanche.png · à joindre : fiches Yuki, Marco S2, Jo, Kevin CDI, Nadia, Sofia, Lina Cheng
Wide shot of the group bursting into joy in the white room: Yuki (see reference, black bob with fringe, green hoodie, headphones around her neck) jumping into the arms of Marco (see reference, silver hair, full grey beard, black waistcoat, light-blue shirt), Jo (see reference, black hoodie, stubble) lifting Kevin (see reference, round glasses, light-blue shirt, employee badge) off the ground, Nadia (see reference, curly dark hair in a messy bun with a pencil stuck in it, mustard-yellow hoodie, intern badge, spiral notebook) hugging Sofia (see reference, white collared shirt under her beige cardigan, ponytail), Dr Lina Cheng (see reference, short sharp asymmetric black bob with a silver-white streak, white blazer over a light grey turtleneck) laughing with her hand on her mouth, bright warm light filling the room, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 36b · fichier s2e07-36b_Ren_revient_Monsieur_H.png · à joindre : fiches Ren, 00_REF_MONSIEUR_H_VISAGE.png ; même décor que 04
Medium shot of Ren Takeda (see reference) standing beside Monsieur H. (see reference, face now fully visible: about 70, round soft tired face, thin white moustache, clear round glasses, black three-piece suit) at the tall window, the old man holding the glass of water, both looking at the city, a quiet conversation, the group leaving in the background, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

=== ACTE 7 : SIX MOIS PLUS TARD ===

▶ S2E07 · image 37 · fichier s2e07-37_Tour_printemps.png · à joindre : image saison-2/episode-01/images/01_La_Tour_en_ete_ciel.png (la même tour)
Wide shot of the same glass skyscraper as the attached image in spring, many windows open, blossoming cherry trees and people chatting on the plaza at its foot, a bright blue sky, peaceful renewal, every person in the background has a real drawn face, no blank faceless heads, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 38 · fichier s2e07-38_Revue_clients_premier_rang.png · à joindre : fiche Sofia ; décor : image 45 de l'épisode 2 (salle de revue), quand tu l'auras
Medium-wide shot of a sprint review room, Sofia (see reference, white collared shirt under her beige cardigan, ponytail) presenting in front of a screen, and in the front row several clients with real faces, including a woman in her fifties with short grey hair and reading glasses taking notes, relaxed friendly atmosphere, every person in the background has a real drawn face, no blank faceless heads, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 39 · fichier s2e07-39_Kevin_retro_kaizen.png · à joindre : fiches Kevin CDI, Nadia
Medium shot of Kevin (see reference, round glasses, light-blue shirt, employee badge) standing in front of a whiteboard with a single sticky note circled, facilitating a retrospective for a team of five seated developers, Nadia (see reference, curly dark hair in a messy bun with a pencil stuck in it, mustard-yellow hoodie, intern badge, spiral notebook) beside him holding sticky notes, warm daylight, every person in the background has a real drawn face, no blank faceless heads, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 40 · fichier s2e07-40_Lina_cercle_ARGUS_debranche.png · à joindre : fiche Lina Cheng
Medium shot of Dr Lina Cheng (see reference, short sharp asymmetric black bob with a silver-white streak, white blazer over a light grey turtleneck) sitting in a small circle of chairs with five employees, listening with an open warm face, on the wall behind them a small black box with a hexagon, its cable unplugged and hanging loose, soft daylight, every person in the background has a real drawn face, no blank faceless heads, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 41 · fichier s2e07-41_Marco_jeunes_devs.png · à joindre : fiche Marco S2
Medium shot of Marco (see reference, silver hair, full grey beard, black waistcoat, light-blue shirt) standing in front of a group of young developers seated on desks, holding up a single sticky note with a grandfatherly grin, the young people laughing, daylight, every person in the background has a real drawn face, no blank faceless heads, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 41b · fichier s2e07-41b_Yuki_referente_Kanban.png · à joindre : fiche Yuki
Medium shot of Yuki (see reference, black bob with fringe, green hoodie, headphones around her neck) confidently explaining something with a marker in front of a Kanban board of sticky notes, three new young developers listening, her headphones around her neck, bright light, every person in the background has a real drawn face, no blank faceless heads, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 41c · fichier s2e07-41c_Assemblee_cooperative.png · à joindre : fiche Hélène
Wide shot of a large auditorium full of employees of all ages, a forest of raised hands, Hélène Vasseur (see reference, a woman, auburn bob, navy suit, light-blue blouse) at a simple podium smiling at the crowd, warm light, democratic celebration, every person in the background has a real drawn face, no blank faceless heads, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 42 · fichier s2e07-42_Gerard_enseigne.png · à joindre : fiche Gérard déchu (pour le visage)
Medium-wide shot of a business school classroom, Gérard Bastion (see the fallen reference for his face, now clean-shaven and rested, a simple grey cardigan over a white shirt, glasses) standing at a blackboard with a crossed-out bar chart drawn in chalk, turning toward his young students with a gentle self-mocking smile, the students attentive, afternoon light, every person in the background has a real drawn face, no blank faceless heads, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 43 · fichier s2e07-43_Petit_bureau_Daichi_Ren.png · à joindre : fiches Ren, Daichi
Medium shot of a small modest office with two desks facing each other, walls covered with sticky notes, Daichi Mori (see reference, same face and long low ponytail, simple white shirt with rolled-up sleeves, no jacket, no pin) holding a phone and laughing, Ren Takeda (see reference, same face, wearing only his grey shirt with rolled-up sleeves, no blazer) leaning back in his chair with a smile, a glass of water and the old ceramic tea cup on the desk, warm light, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 44 · fichier s2e07-44_Jo_plante_immense.png · à joindre : fiche Jo
Medium shot of Jo (see reference, black hoodie, stubble) standing proudly next to an enormous lush green office plant reaching the ceiling in a small pot by his desk, a watering can in hand, a rare satisfied smile, sunlight, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

=== ACTE 8 : LE TOIT ===

▶ S2E07 · image 45 · fichier s2e07-45_Toit_aube_sept_silhouettes.png · à joindre : fiches Ren, Sofia, Yuki, Marco S2, Jo, Kevin CDI, Nadia ; décor saison-2/episode-01/images/07c_Toit_equipe_inquiete.png
Epic wide shot from behind of seven people sitting side by side on the low wall of the same rooftop (see attached rooftop) at sunrise: Ren Takeda (see reference), Sofia (see reference, white collared shirt under her beige cardigan, ponytail), Yuki (see reference, black bob with fringe, green hoodie, headphones around her neck), Marco (see reference, silver hair, full grey beard, black waistcoat, light-blue shirt), Jo (see reference, black hoodie, stubble), Kevin (see reference, round glasses, light-blue shirt, employee badge) and Nadia (see reference, curly dark hair in a messy bun with a pencil stuck in it, mustard-yellow hoodie, intern badge, spiral notebook), their silhouettes outlined in gold against a huge rising sun over the city, sunbeams, peaceful triumphant mood, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 45b · fichier s2e07-45b_Kevin_se_tourne_Ren.png · à joindre : fiches Kevin CDI, Ren ; même décor que 45
Medium shot of Kevin (see reference, round glasses, light-blue shirt, employee badge) sitting on the rooftop wall at sunrise, turning toward Ren Takeda (see reference) with a big proud smile, Ren raising his eyebrows with amused pride, golden light, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 46 · fichier s2e07-46_Sofia_Ren_soleil_dos.png · à joindre : fiches Sofia, Ren ; même décor que 45
Medium shot of Sofia (see reference, white collared shirt under her beige cardigan, ponytail) and Ren Takeda (see reference) standing a little apart from the others on the rooftop, the rising sun behind them, Sofia laughing, Ren smiling warmly at her, golden rim light, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 47 · fichier s2e07-47_Ren_face_soleil.png · à joindre : fiche Ren
Close-up of Ren Takeda (see reference) facing the rising sun, eyes half closed, a deep peaceful smile, golden light on his face, wind in his hair, sunbeams, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

=== POST-GÉNÉRIQUE ===

▶ S2E07 · image 49 · fichier s2e07-49_Okabe_jardin_tasses.png · à joindre : fiche episode-05/images/00_REF_OKABE.png ; image episode-05/images/34_Flashback_N_B_Okabe_verse.png (même geste, en couleur)
Medium shot of a small traditional Japanese garden at dawn, mossy stones and a maple tree, Okabe (see reference, a very old Japanese man, calm wise face) kneeling on a wooden veranda and pouring water from a small iron kettle into two simple ceramic cups, the same gesture as the attached image but in soft color, misty golden light, serene, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

▶ S2E07 · image 50 · fichier s2e07-50_Deux_tasses_place_vide.png · à joindre : même décor que 49
Close-up of two simple ceramic cups of steaming water on a low wooden table on a Japanese veranda at dawn, one in front of an empty cushion, morning mist in the garden behind, quiet anticipation, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

```
