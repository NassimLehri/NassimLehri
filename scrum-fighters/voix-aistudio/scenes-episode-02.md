# Épisode 2 : scènes à deux voix pour AI Studio (13 scènes, 32 répliques à faire)

Pourquoi : en scène, les personnages se répondent avec le bon ton (au lieu de répliques jouées « dans le vide »).

## Mode d'emploi (AI Studio, Gemini 3.8 Flash TTS)

1. Modèle **Gemini 3.8 Flash TTS** → **Create new dialog**.
2. À droite, **Speaker settings** : règle Speaker 1 (et Speaker 2) avec la **voix** indiquée dans le tableau de la scène
   (Algenib pour Gérard, Orus pour Ren…). Garde toujours la même voix pour un même personnage.
3. Un **bloc par réplique** : choisis le speaker, mets le **Style** indiqué (texte libre, en français ou en anglais),
   colle le texte. **+ Add speech block** pour la réplique suivante.
4. Lance la lecture de toute la scène, écoute, puis télécharge **un fichier par scène**, sans le renommer.
5. Envoie-moi les fichiers : je découpe chaque scène en répliques et je les range.

Astuce : tu peux ajouter des balises d'expression dans le texte (tape « < »), par exemple <sigh> avant une réplique lasse,
ou <whisper> pour un chuchotement. Pas de balise au milieu d'un mot.

Toutes les répliques de la scène sont jouées, même celles déjà faites (marquées ✓) : elles donnent la réplique,
et la nouvelle prise remplace l'ancienne pour que le ton soit cohérent. « Ren » est écrit « Renne » exprès.

## Scène 1 — plans 3 — Single-speaker

*Sa main écrit une liste de noms, trois sont entourés*

| Nom | Voix |
|---|---|
| Gerard | Algenib |

**Bloc 1 — Gerard** (Algenib) — Style : *voix off, narrée, posée, lentement, savourant chaque nom*  
`Sofia. Marco. Yuki.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : Sa main écrit une liste de noms, trois sont entourés. Gerard : homme de 55 ans, voix grave un peu rauque, mielleuse et menaçante, sourire dans la voix. Jeu : réplique 1 (Gerard) voix off, narrée, posée, lentement, savourant chaque nom. Marque un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Gerard: Sofia. Marco. Yuki.
```
</details>

Répliques : E02-006

## Scène 2 — plans 10 — Multi-speaker

*L’équipe au travail, petite énergie bleue*

| Nom | Voix |
|---|---|
| Marco | Rasalgethi |
| Sofia | Zephyr |

**Bloc 1 — Marco** (Rasalgethi) — Style : *naturel*  
`Bon. Ça compile. C’est déjà plus que l’an dernier.`

**Bloc 2 — Sofia** (Zephyr) ✓ — Style : *naturel*  
`Le client pilote veut voir une démo vendredi.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : L’équipe au travail, petite énergie bleue. Marco : homme de 55 ans, testeur vétéran blasé et ironique, voix fatiguée. Sofia : femme de 30 ans, Product Owner débordée, débit rapide, énergique. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Marco: Bon. Ça compile. C’est déjà plus que l’an dernier.
Sofia: Le client pilote veut voir une démo vendredi.
```
</details>

Répliques : E02-017, E02-018 ✓

## Scène 3 — plans 14 — Multi-speaker

*Machine à café : Gérard chuchote à trois employés*

| Nom | Voix |
|---|---|
| Gerard | Algenib |
| Employe | Achird |

**Bloc 1 — Gerard** (Algenib) ✓ — Style : *en chuchotant, chuchoté, complice*  
`Entre nous… vous saviez que Renne s’est fait virer de sa dernière boîte ?`

**Bloc 2 — Employe** (Achird) — Style : *naturel*  
`Sérieux ?`

**Bloc 3 — Gerard** (Algenib) ✓ — Style : *en chuchotant*  
`Une équipe entière a démissionné à cause de lui. Mais je n’ai rien dit, hein.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : Machine à café : Gérard chuchote à trois employés. Gerard : homme de 55 ans, voix grave un peu rauque, mielleuse et menaçante, sourire dans la voix. Employe : employé résigné, voix lasse. Jeu : réplique 1 (Gerard) en chuchotant, chuchoté, complice ; réplique 3 (Gerard) en chuchotant. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Gerard: Entre nous… vous saviez que Renne s’est fait virer de sa dernière boîte ?
Employe: Sérieux ?
Gerard: Une équipe entière a démissionné à cause de lui. Mais je n’ai rien dit, hein.
```
</details>

Répliques : E02-025 ✓, E02-026, E02-027 ✓

## Scène 4 — plans 14, 15 — Multi-speaker

*Machine à café : Gérard chuchote à trois employés / La rumeur se propage de bureau en bureau*

| Nom | Voix |
|---|---|
| Gerard | Algenib |
| Collegue | Enceladus |

**Bloc 1 — Gerard** (Algenib) ✓ — Style : *en chuchotant*  
`Une équipe entière a démissionné à cause de lui. Mais je n’ai rien dit, hein.`

**Bloc 2 — Collegue** (Enceladus) — Style : *en chuchotant*  
`Il paraît qu’il s’est fait virer…`

**Bloc 3 — Collegue** (Enceladus) — Style : *en chuchotant*  
`Une équipe entière a démissionné !`

**Bloc 4 — Collegue** (Enceladus) — Style : *en chuchotant*  
`Moi, je l’ai trouvé bizarre dès le premier jour.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : Machine à café : Gérard chuchote à trois employés / La rumeur se propage de bureau en bureau. Gerard : homme de 55 ans, voix grave un peu rauque, mielleuse et menaçante, sourire dans la voix. Collegue : collègue qui chuchote dans un couloir, voix soufflée, médisante. Jeu : réplique 1 (Gerard) en chuchotant ; réplique 2 (Collegue) en chuchotant ; réplique 3 (Collegue) en chuchotant ; réplique 4 (Collegue) en chuchotant. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Gerard: Une équipe entière a démissionné à cause de lui. Mais je n’ai rien dit, hein.
Collegue: Il paraît qu’il s’est fait virer…
Collegue: Une équipe entière a démissionné !
Collegue: Moi, je l’ai trouvé bizarre dès le premier jour.
```
</details>

Répliques : E02-027 ✓, E02-028, E02-029, E02-030

## Scène 5 — plans 17 — Multi-speaker

*Bureau de Gérard : tête-à-tête avec Sofia*

| Nom | Voix |
|---|---|
| Gerard | Algenib |
| Sofia | Zephyr |

**Bloc 1 — Gerard** (Algenib) — Style : *paternel, désolé*  
`Sofia, je vais être honnête avec toi, parce que je t’apprécie.`

**Bloc 2 — Gerard** (Algenib) — Style : *naturel*  
`Renne m’a dit qu’il te trouvait… trop junior pour être PO.`

**Bloc 3 — Sofia** (Zephyr) ✓ — Style : *blessée, incrédule*  
`Il a dit ça ?`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : Bureau de Gérard : tête-à-tête avec Sofia. Gerard : homme de 55 ans, voix grave un peu rauque, mielleuse et menaçante, sourire dans la voix. Sofia : femme de 30 ans, Product Owner débordée, débit rapide, énergique. Jeu : réplique 1 (Gerard) paternel, désolé ; réplique 3 (Sofia) blessée, incrédule. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Gerard: Sofia, je vais être honnête avec toi, parce que je t’apprécie.
Gerard: Renne m’a dit qu’il te trouvait… trop junior pour être PO.
Sofia: Il a dit ça ?
```
</details>

Répliques : E02-033, E02-034, E02-035 ✓

## Scène 6 — plans 19, 20 — Single-speaker

*Gérard tend la main, un train de lumière derrière lui / Gérard regarde Sofia partir, sourire froid dans le reflet*

| Nom | Voix |
|---|---|
| Gerard | Algenib |

**Bloc 1 — Gerard** (Algenib) — Style : *séducteur, généreux*  
`Moi, je crois en toi. Dans mon Train, tu serais Product Manager. Avec une vraie équipe.`

**Bloc 2 — Gerard** (Algenib) — Style : *pensée intérieure, voix intime, proche du micro*  
`Et d’une.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : Gérard tend la main, un train de lumière derrière lui / Gérard regarde Sofia partir, sourire froid dans le reflet. Gerard : homme de 55 ans, voix grave un peu rauque, mielleuse et menaçante, sourire dans la voix. Jeu : réplique 1 (Gerard) séducteur, généreux ; réplique 2 (Gerard) pensée intérieure, voix intime, proche du micro. Marque un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Gerard: Moi, je crois en toi. Dans mon Train, tu serais Product Manager. Avec une vraie équipe.
Gerard: Et d’une.
```
</details>

Répliques : E02-037, E02-038

## Scène 7 — plans 23, 24, 25, 26 — Multi-speaker

*Marco lit le message dans sa cuisine / Le Daily : tout le monde évite le regard de Ren / Les auras de Sofia et Marco virent au gris / Ren pose sa question, sincère*

| Nom | Voix |
|---|---|
| Marco | Rasalgethi |
| Ren | Orus |

**Bloc 1 — Marco** (Rasalgethi) — Style : *à voix basse, amer*  
`J’en ai vu passer, des consultants. Mais des mouchards…`

**Bloc 2 — Ren** (Orus) ✓ — Style : *naturel*  
`Bonjour à tous. On fait le point ? Qui veut commencer ?`

**Bloc 3 — Marco** (Rasalgethi) — Style : *sec, sans le regarder*  
`Rien à signaler.`

**Bloc 4 — Ren** (Orus) ✓ — Style : *naturel*  
`Qu’est-ce qui vous bloque, en ce moment ?`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : Marco lit le message dans sa cuisine / Le Daily : tout le monde évite le regard de Ren / Les auras de Sofia et Marco virent au gris / Ren pose sa question, sincère. Marco : homme de 55 ans, testeur vétéran blasé et ironique, voix fatiguée. Ren : homme de 30 ans, voix posée, calme et déterminée, tension retenue. Jeu : réplique 1 (Marco) à voix basse, amer ; réplique 3 (Marco) sec, sans le regarder. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Marco: J’en ai vu passer, des consultants. Mais des mouchards…
Ren: Bonjour à tous. On fait le point ? Qui veut commencer ?
Marco: Rien à signaler.
Ren: Qu’est-ce qui vous bloque, en ce moment ?
```
</details>

Répliques : E02-042, E02-044 ✓, E02-046, E02-047 ✓

## Scène 8 — plans 29 — Multi-speaker

*Même plan, resserré sur l’équipe*

| Nom | Voix |
|---|---|
| Ren | Orus |
| Marco | Rasalgethi |

**Bloc 1 — Ren** (Orus) ✓ — Style : *naturel*  
`Je n’ai jamais—`

**Bloc 2 — Marco** (Rasalgethi) — Style : *naturel*  
`Laisse tomber. Le Daily est fini.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : Même plan, resserré sur l’équipe. Ren : homme de 30 ans, voix posée, calme et déterminée, tension retenue. Marco : homme de 55 ans, testeur vétéran blasé et ironique, voix fatiguée. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Ren: Je n’ai jamais—
Marco: Laisse tomber. Le Daily est fini.
```
</details>

Répliques : E02-050 ✓, E02-051

## Scène 9 — plans 32 — Multi-speaker

*Yuki chuchote son avertissement*

| Nom | Voix |
|---|---|
| Yuki | Leda |
| Ren | Orus |

**Bloc 1 — Yuki** (Leda) — Style : *en chuchotant*  
`Mais fais attention… Gérard parle à tout le monde.`

**Bloc 2 — Yuki** (Leda) — Style : *en chuchotant*  
`Sauf à toi.`

**Bloc 3 — Ren** (Orus) ✓ — Style : *touché, doux*  
`Merci, Yuki.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : Yuki chuchote son avertissement. Yuki : jeune femme de 24 ans, très timide, voix douce et hésitante. Ren : homme de 30 ans, voix posée, calme et déterminée, tension retenue. Jeu : réplique 1 (Yuki) en chuchotant ; réplique 2 (Yuki) en chuchotant ; réplique 3 (Ren) touché, doux. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Yuki: Mais fais attention… Gérard parle à tout le monde.
Yuki: Sauf à toi.
Ren: Merci, Yuki.
```
</details>

Répliques : E02-055, E02-056, E02-057 ✓

## Scène 10 — plans 33, 34, 35 — Multi-speaker

*Couloir : Ren bloque le passage de Gérard / Gérard, faussement innocent, ombre de serpent / Gérard, la main sur l’épaule de Ren*

| Nom | Voix |
|---|---|
| Ren | Orus |
| Gerard | Algenib |

**Bloc 1 — Ren** (Orus) ✓ — Style : *naturel*  
`Gérard. Il faut qu’on parle.`

**Bloc 2 — Gerard** (Algenib) — Style : *naturel*  
`Toujours, Renne. Ma porte est toujours ouverte.`

**Bloc 3 — Ren** (Orus) ✓ — Style : *naturel*  
`Des rumeurs circulent sur moi. Mon ancienne entreprise, des notes envoyées à la direction…`

**Bloc 4 — Gerard** (Algenib) — Style : *faussement surpris*  
`Des rumeurs ? Ici ? Voyons, Renne…`

**Bloc 5 — Gerard** (Algenib) — Style : *naturel*  
`Vous savez, quand une équipe ne vous fait pas confiance, il faut parfois se demander pourquoi.`

**Bloc 6 — Gerard** (Algenib) — Style : *en chuchotant, chuchoté, menaçant*  
`Un conseil d’ami : on ne gagne rien à jouer les victimes.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : Couloir : Ren bloque le passage de Gérard / Gérard, faussement innocent, ombre de serpent / Gérard, la main sur l’épaule de Ren. Ren : homme de 30 ans, voix posée, calme et déterminée, tension retenue. Gerard : homme de 55 ans, voix grave un peu rauque, mielleuse et menaçante, sourire dans la voix. Jeu : réplique 4 (Gerard) faussement surpris ; réplique 6 (Gerard) en chuchotant, chuchoté, menaçant. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Ren: Gérard. Il faut qu’on parle.
Gerard: Toujours, Renne. Ma porte est toujours ouverte.
Ren: Des rumeurs circulent sur moi. Mon ancienne entreprise, des notes envoyées à la direction…
Gerard: Des rumeurs ? Ici ? Voyons, Renne…
Gerard: Vous savez, quand une équipe ne vous fait pas confiance, il faut parfois se demander pourquoi.
Gerard: Un conseil d’ami : on ne gagne rien à jouer les victimes.
```
</details>

Répliques : E02-058 ✓, E02-059, E02-060 ✓, E02-061, E02-062, E02-063

## Scène 11 — plans 36, 37 — Multi-speaker

*Gérard chez Hélène, l’air préoccupé / Hélène à la fenêtre, le doute s’installe*

| Nom | Voix |
|---|---|
| Gerard | Algenib |
| Helene | Kore |

**Bloc 1 — Gerard** (Algenib) — Style : *faussement préoccupé*  
`Hélène, je ne voudrais pas vous alarmer… mais l’équipe pilote est inquiète.`

**Bloc 2 — Gerard** (Algenib) — Style : *naturel*  
`Ambiance tendue, Daily écourté. On parle même de… surveillance.`

**Bloc 3 — Helene** (Kore) — Style : *naturel*  
`Des faits, Gérard. Pas des impressions.`

**Bloc 4 — Gerard** (Algenib) — Style : *naturel*  
`Bien sûr. Je vous en apporterai.`

**Bloc 5 — Helene** (Kore) — Style : *pensée intérieure, voix intime, proche du micro*  
`Trois mois… Ai-je misé sur le mauvais cheval ?`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : Gérard chez Hélène, l’air préoccupé / Hélène à la fenêtre, le doute s’installe. Gerard : homme de 55 ans, voix grave un peu rauque, mielleuse et menaçante, sourire dans la voix. Helene : femme de 50 ans, PDG, voix ferme et autoritaire, phrases nettes. Jeu : réplique 1 (Gerard) faussement préoccupé ; réplique 5 (Helene) pensée intérieure, voix intime, proche du micro. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Gerard: Hélène, je ne voudrais pas vous alarmer… mais l’équipe pilote est inquiète.
Gerard: Ambiance tendue, Daily écourté. On parle même de… surveillance.
Helene: Des faits, Gérard. Pas des impressions.
Gerard: Bien sûr. Je vous en apporterai.
Helene: Trois mois… Ai-je misé sur le mauvais cheval ?
```
</details>

Répliques : E02-066, E02-067, E02-068, E02-069, E02-070

## Scène 12 — plans 38, 39 — Single-speaker

*Salle des serveurs, Jo voit défiler les logs / Même plan, resserré sur les écrans de Jo*

| Nom | Voix |
|---|---|
| Jo | Umbriel |

**Bloc 1 — Jo** (Umbriel) — Style : *amusé, curieux*  
`Tiens… un message anonyme sur le canal de l’équipe pilote.`

**Bloc 2 — Jo** (Umbriel) — Style : *naturel*  
`Posté depuis l’étage de la direction. À 23h12.`

**Bloc 3 — Jo** (Umbriel) — Style : *naturel*  
`Anonyme, mon œil.`

**Bloc 4 — Jo** (Umbriel) — Style : *pensée intérieure, voix intime, proche du micro*  
`Je garde ça au chaud.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : Salle des serveurs, Jo voit défiler les logs / Même plan, resserré sur les écrans de Jo. Jo : administrateur système de nuit, voix décontractée, amusée, un peu mystérieuse. Jeu : réplique 1 (Jo) amusé, curieux ; réplique 4 (Jo) pensée intérieure, voix intime, proche du micro. Marque un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Jo: Tiens… un message anonyme sur le canal de l’équipe pilote.
Jo: Posté depuis l’étage de la direction. À 23h12.
Jo: Anonyme, mon œil.
Jo: Je garde ça au chaud.
```
</details>

Répliques : E02-072, E02-073, E02-074, E02-075

## Scène 13 — plans 41, 42, 43 — Single-speaker

*Gérard devant un tableau blanc à cinq colonnes / Gérard rebouche son feutre, lunettes opaques*

| Nom | Voix |
|---|---|
| Gerard | Algenib |

**Bloc 1 — Gerard** (Algenib) — Style : *naturel*  
`Les rumeurs, c’était l’échauffement.`

**Bloc 2 — Gerard** (Algenib) — Style : *voix off, narrée, posée, calme, comme une liste de courses*  
`Épuiser. Isoler. Déstabiliser. Humilier. Provoquer.`

**Bloc 3 — Gerard** (Algenib) — Style : *naturel*  
`On ne bat pas un idéaliste en l’attaquant.`

**Bloc 4 — Gerard** (Algenib) — Style : *murmuré, satisfait*  
`On le laisse s’user… jusqu’à ce qu’il se brise tout seul.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : Gérard devant un tableau blanc à cinq colonnes / Gérard rebouche son feutre, lunettes opaques. Gerard : homme de 55 ans, voix grave un peu rauque, mielleuse et menaçante, sourire dans la voix. Jeu : réplique 2 (Gerard) voix off, narrée, posée, calme, comme une liste de courses ; réplique 4 (Gerard) murmuré, satisfait. Marque un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Gerard: Les rumeurs, c’était l’échauffement.
Gerard: Épuiser. Isoler. Déstabiliser. Humilier. Provoquer.
Gerard: On ne bat pas un idéaliste en l’attaquant.
Gerard: On le laisse s’user… jusqu’à ce qu’il se brise tout seul.
```
</details>

Répliques : E02-079, E02-080, E02-081, E02-082
