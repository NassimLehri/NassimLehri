# Saison 2, épisode 1 : « Le rachat » : images des scènes ajoutées (pour atteindre 11 min)

L'épisode passe de 34 à 54 plans et de 57 à 116 répliques. La durée estimée avec de vraies voix est d'environ **10 min 50**, contre 5 min 15 auparavant.

**Il y a 18 images à générer.** Deux plans n'ont pas besoin d'image nouvelle :
- **00** (prologue) reprend l'image 72 de l'épisode 7 de la saison 1, la tour noire de Hegemon.
- Le plan **Hélène reprend** réutilise l'image 05 avec un autre cadrage.

Mêmes règles que pour `s2-episode-01-prompts-images.md` :
- **Aucun texte dans les images.** J'ajoute à l'animation le dossier « 100 jours », le message de H. et les étiquettes.
- **Des visages dessinés pour tous les figurants**, jamais de têtes vides.
- Nomme chaque fichier avec son numéro, par exemple `07c_Toit_equipe_inquiete.png`. Seul ce qui est avant le premier « _ » compte.
- Pour un **décor** joint, commence ton message par : « Garde exactement ce décor (même salle, mêmes matériaux, même lumière). »

**Rappels de tenue**
- **Ren** : blazer marine ouvert, chemise grise, pas de cravate.
- **Sofia** : gilet beige sur chemise blanche à col, queue de cheval.
- **Marco** : fiche S2, barbe grise, gilet noir, chemise bleu clair.
- **Jo** : sweat noir, barbe courte.
- **Yuki** : carré noir à frange, sweat vert, casque.
- **Kevin** : fiche CDI, lunettes rondes, chemise bleu ciel.
- **Gérard** : costume noir, chemise noire, cravate bordeaux, lunettes, cheveux gris coiffés en arrière, mains nues, badge noir à l'hexagone.
- **Daichi** : costume anthracite, col roulé noir, longue queue de cheval basse, épinglette hexagonale, pas de cravate.
- **Hélène** : une femme, carré auburn, tailleur marine, chemisier bleu clair.

## Découpage des plans ajoutés

| # | Plan | À joindre |
|---|---|---|
| 02a | Le daily : l'équipe debout devant son tableau, Kevin chronomètre | fiches Sofia, Yuki, Jo, Marco S2, Kevin CDI, Ren ; décor `saison-2/episode-01/images/02_Equipe_gateau.png` |
| 03b | Sofia rejoint Ren près du pilier, une part de gâteau à la main | fiches Sofia, Ren ; image `03_Ren_cafe_pilier.png` |
| 07c | Le toit au coucher du soleil : l'équipe inquiète sur le muret | fiches Yuki, Sofia, Ren, Marco S2, Jo, Kevin CDI ; décor `episode-07/images/70_Toit_au_coucher_du_soleil.png` |
| 07d | Ren debout face au soleil couchant, sûr de lui | fiche Ren ; même décor que 07c |
| 10b | Salle des serveurs, la nuit : Ren penché derrière Jo | fiches Ren, Jo ; image `10_Jo_terminal_nuit.png` |
| 16b | Gros plan du bureau : Hélène fait glisser un dossier noir vers Ren | fiches Hélène, Ren ; image `16_Bureau_Helene_Ren.png` |
| 16c | Le soir, Gérard seul dans son bureau vitré, son téléphone s'allume | fiche Gérard Hegemon |
| 17b | Rétrospective : l'équipe autour des post-its, le classement derrière la vitre | fiches Ren, Sofia, Yuki, Marco S2, Jo, Kevin CDI |
| 17c | Kevin pose sa question ; Yuki détourne le regard | fiches Kevin CDI, Yuki ; même salle que 17b |
| 18b | Gérard félicite bruyamment une autre équipe ; l'équipe pilote au fond | fiches Gérard Hegemon, Sofia, Jo ; décor `02_Equipe_gateau.png` |
| 19b | Sofia passe derrière Yuki, qui referme vite sa fenêtre | fiches Sofia, Yuki ; image `19_Yuki_hesite_nuit.png` |
| 20b | Le couloir vers l'auditorium : la foule, Marco et Jo dans le flot | fiches Marco S2, Jo |
| 21b | Gérard au micro sur scène, en sueur | fiche Gérard Hegemon ; décor `21_Auditorium_comble.png` |
| 22b | Le coach de profil sous le projecteur, visage encore dans l'ombre | fiche Daichi ; décor `22_Daichi_de_dos_scene.png` |
| 23b | Kevin prend des notes, Marco lui donne un coup de coude | fiches Kevin CDI, Marco S2 ; image `23_Sofia_se_tourne_vers_Ren.png` (même rangée) |
| 28b | Ren et Daichi face à face, la poignée de main, l'équipe figée derrière | fiches Ren, Daichi, Sofia, Jo, Marco S2 ; image `28_Daichi_tend_la_main.png` |
| 31c | L'auditorium se vide ; l'équipe autour de Ren, Daichi s'éloigne | fiches Ren, Sofia, Jo, Marco S2, Yuki, Kevin CDI ; décor `21_Auditorium_comble.png` |
| 31d | La nuit, Ren seul sur le toit, de dos, face à la ville | fiche Ren ; décor `episode-07/images/70_Toit_au_coucher_du_soleil.png` (de nuit) |

## Tous les prompts, à copier d'un coup

```
=== OUVERTURE ===

[02a] Wide shot of the same bright open-plan office in the morning (see attached room), the team standing in a half circle in front of a large sticky-note board for their daily stand-up: Sofia (see reference, white collared shirt under her beige cardigan) pointing at a column of notes, Yuki (see reference) grinning proudly, Jo (see reference) holding a coffee, Marco (see reference) nodding, Ren Takeda (see reference) standing slightly back and listening, Kevin (see reference) holding up a stopwatch with a delighted face, sunlight through the windows, light cheerful atmosphere, every person in the background has a real drawn face, no blank faceless heads, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

[03b] Medium shot near a pillar in the bright open-plan office, Sofia (see reference, white collared shirt under her beige cardigan) walking up to Ren Takeda (see reference) and holding out a small plate with a slice of cake, teasing warm smile, Ren leaning on the pillar with his coffee cup, gentle smile, the happy team blurred in the background, soft golden daylight, subtle tender atmosphere, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

=== LE SOIR DU RACHAT ===

[07c] Wide shot of the same rooftop at sunset (see attached rooftop), the team sitting on the low concrete wall with the city behind them: Yuki (see reference) hugging her knees, worried, Marco (see reference) with a grim tired face, Kevin (see reference) trying to smile, Jo (see reference) with a can in his hand, deadpan, Sofia (see reference, white collared shirt under her beige cardigan) looking at Ren, Ren Takeda (see reference) standing a little apart, calm, orange and purple sky, long shadows, melancholic atmosphere, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

[07d] Low-angle medium shot of Ren Takeda (see reference) standing on the same rooftop facing the setting sun, hands in his pockets, his blazer moving in the wind, confident serene smile, a faint calm blue aura, the sun flaring behind the city, heroic but slightly overconfident mood, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

=== LES SONDES ===

[10b] The same dark server room at night (see attached image), Jo (see reference) sitting at his terminal and turning his head toward Ren Takeda (see reference), who leans over his shoulder, one hand on the back of the chair, both faces lit green-blue by the screen, worried serious expressions, blinking server lights behind them, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

=== LE PLAN À CENT JOURS ===

[16b] Close-up on Hélène's desk in the same office (see attached room), Hélène Vasseur's hand (see reference, a woman, navy suit sleeve, light-blue blouse cuff) sliding a thick black folder with a small embossed black hexagon across the desk toward Ren Takeda (see reference), whose hand stops it, Hélène's tired face slightly blurred in the background, late afternoon light through the blinds, heavy atmosphere, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

[16c] Gérard Bastion (see reference, black suit, black shirt, burgundy tie, glasses, grey hair combed back, black hexagon badge) alone in a new glass-walled office in the evening, sitting at an empty desk, loosening his tie with one bare hand, his smartphone lighting up on the desk with a cold white glow, rain streaks on the window behind him, city lights, his face tired and anxious, a drop of sweat, lonely uneasy atmosphere, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

=== LA RÉTROSPECTIVE ===

[17b] Wide shot of a small glass-walled meeting room, the team seated around a table covered with colored sticky notes for a retrospective: Yuki (see reference) slumped and hurt, Sofia (see reference, white collared shirt under her beige cardigan) annoyed with arms crossed, Marco (see reference) speaking calmly, Jo (see reference) leaning back, Kevin (see reference) taking notes, Ren Takeda (see reference) standing at the whiteboard, through the glass wall behind them the giant leaderboard screen of the open space glows red, tense subdued atmosphere, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

[17c] Medium shot in the same glass-walled meeting room, Kevin (see reference) raising his hand timidly with a worried naive face, next to him Yuki (see reference) turning her eyes away toward the red glow of the leaderboard screen behind the glass, guilty troubled expression, sticky notes on the table, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

[18b] Medium-wide shot of the same bright open-plan office (see attached room), Gérard Bastion (see reference) clapping his bare hands loudly in front of another team of four smiling developers, too-wide forced grin, while in the background Sofia (see reference, white collared shirt under her beige cardigan) and Jo (see reference) watch from their desks with cold, unimpressed faces, the giant leaderboard screen above, every person in the background has a real drawn face, no blank faceless heads, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

[19b] The same empty open-plan office at night (see attached image), Yuki (see reference) at her desk quickly closing her laptop lid with a startled guilty face, Sofia (see reference, white collared shirt under her beige cardigan, coat over her arm) standing behind her, surprised and kind, the red glow of the leaderboard screen in the background, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

=== LA CONFÉRENCE ===

[20b] Wide shot of a corridor crowded with employees walking toward the double doors of an auditorium, Marco (see reference) grumbling in the stream of people, Jo (see reference) next to him discreetly pointing up at a small black dome camera on the ceiling, cold light, every person in the crowd has a real drawn face, no blank faceless heads, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

[21b] Medium shot of Gérard Bastion (see reference) on the same auditorium stage (see attached auditorium) at a microphone stand, one arm flung out toward the wings in a grand introduction, emphatic forced smile, sweat on his forehead, spotlights glaring on his glasses, the full audience in the dark foreground, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

[22b] Side view medium shot of Daichi Mori (see reference: long black hair in a low ponytail, charcoal suit, black turtleneck, small hexagon pin, no tie) on the same stage, under a vertical spotlight beam, his face still mostly in shadow, only his calm mouth and jaw lit, one hand open toward the audience, dust floating in the light beam, mysterious charismatic mood, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

[23b] In the same row of the dark auditorium audience (see attached image), Kevin (see reference) scribbling eagerly in a notebook with shining admiring eyes, Marco (see reference) next to him nudging him with his elbow and a stern face, the stage light on their faces, comic contrast, every person in the background has a real drawn face, no blank faceless heads, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

[28b] Medium two-shot in the auditorium aisle, Ren Takeda (see reference) and Daichi Mori (see reference) face to face, their hands clasped in a handshake, Daichi smiling warmly with cold eyes, Ren tense and pale, behind Ren the frozen team: Sofia (see reference, white collared shirt under her beige cardigan), Jo (see reference) and Marco (see reference), blue light on Ren's side and dark red light on Daichi's side, crowd blurred, every person in the background has a real drawn face, no blank faceless heads, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

[31c] Wide shot of the same auditorium emptying after the conference (see attached auditorium), house lights half on, the team gathered around Ren Takeda (see reference) in the aisle: Sofia (see reference, white collared shirt under her beige cardigan) touching his arm, Jo (see reference) with a raised eyebrow, Marco (see reference), Yuki (see reference) and Kevin (see reference) worried, far away at the bright exit doors the small backlit silhouette of a man with a low ponytail walking out, melancholic atmosphere, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9

[31d] The same rooftop at night (see attached rooftop, now in darkness), Ren Takeda (see reference) standing alone seen from behind, hands in his pockets, looking at the glittering city lights, a faint flickering blue aura around him, deep blue night sky, quiet lonely troubled mood, 1990s Japanese shonen anime style, clean confident bold ink lines, angular faces, sharp almond-shaped eyes, strong jawlines, flat cel shading with a single hard shadow tone, vivid but grounded colors, dramatic cinematic lighting, hand-drawn cel animation look, subtle film grain, anatomically correct hands with five fingers, no text, no letters, no watermark --ar 16:9
```

## Conseils

- **07c et 31c** : six personnages dans la même image. Si Gemini en oublie un, mieux vaut l'enlever du prompt que d'avoir un sosie : je cadrerai autrement.
- **16b** : ce sont surtout des mains. Vérifie bien qu'il y a cinq doigts et que la manche d'Hélène est bleu marine.
- **16c, 18b, 21b** : Gérard a les mains nues. Les gants sont réservés à Monsieur H.
- **22b** : le visage de Daichi doit rester dans l'ombre, car on le découvre au plan 25.
