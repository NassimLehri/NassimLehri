# Saison 2, épisode 1 : scènes à deux voix pour AI Studio (58 scènes, 149 répliques à faire)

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

## Scène 1 — plans 1, 2, 3 — Single-speaker

| Nom | Voix |
|---|---|
| Narrateur | Charon |

**Bloc 1 — Narrateur** (Charon) — Style : *voix off, narrée, posée*  
`Il y a un an, dans une autre ville, un homme sans visage a ouvert sa porte à Gérard Bastion.`

**Bloc 2 — Narrateur** (Charon) — Style : *voix off, narrée, posée*  
`Depuis, Hegemon a acheté quarante entreprises. La quarante et unième ne le sait pas encore.`

**Bloc 3 — Narrateur** (Charon) ✓ — Style : *voix off, narrée, posée*  
`Un an. Un an que la Tour Monolithe livre toutes les deux semaines.`

**Bloc 4 — Narrateur** (Charon) ✓ — Style : *voix off, narrée, posée*  
`Un an sans Gantt sur les murs.`

**Bloc 5 — Narrateur** (Charon) — Style : *voix off, narrée, posée*  
`Le daily dure quinze minutes. Pas une de plus.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Narrateur : narrateur de bande-annonce d'anime, voix grave, dramatique. Jeu : réplique 1 (Narrateur) voix off, narrée, posée ; réplique 2 (Narrateur) voix off, narrée, posée ; réplique 3 (Narrateur) voix off, narrée, posée ; réplique 4 (Narrateur) voix off, narrée, posée ; réplique 5 (Narrateur) voix off, narrée, posée. Marque un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Narrateur: Il y a un an, dans une autre ville, un homme sans visage a ouvert sa porte à Gérard Bastion.
Narrateur: Depuis, Hegemon a acheté quarante entreprises. La quarante et unième ne le sait pas encore.
Narrateur: Un an. Un an que la Tour Monolithe livre toutes les deux semaines.
Narrateur: Un an sans Gantt sur les murs.
Narrateur: Le daily dure quinze minutes. Pas une de plus.
```
</details>

Répliques : S2E01-001, S2E01-002, S2E01-003 ✓, S2E01-004 ✓, S2E01-005

## Scène 2 — plans 3 — Multi-speaker

| Nom | Voix |
|---|---|
| Sofia | Zephyr |
| Yuki | Leda |

**Bloc 1 — Sofia** (Zephyr) — Style : *confiante*  
`Objectif du sprint : le paiement en un clic. On y est presque.`

**Bloc 2 — Yuki** (Leda) — Style : *fière, amusée*  
`J’ai fini l’API hier soir. À dix-huit heures. Une heure normale !`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Sofia : femme de 30 ans, Product Owner débordée, débit rapide, énergique. Yuki : jeune femme de 24 ans, très timide, voix douce et hésitante. Jeu : réplique 1 (Sofia) confiante ; réplique 2 (Yuki) fière, amusée. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Sofia: Objectif du sprint : le paiement en un clic. On y est presque.
Yuki: J’ai fini l’API hier soir. À dix-huit heures. Une heure normale !
```
</details>

Répliques : S2E01-006, S2E01-007

## Scène 3 — plans 3 — Multi-speaker

| Nom | Voix |
|---|---|
| Yuki | Leda |
| Kevin | Puck |

**Bloc 1 — Yuki** (Leda) — Style : *fière, amusée*  
`J’ai fini l’API hier soir. À dix-huit heures. Une heure normale !`

**Bloc 2 — Kevin** (Puck) — Style : *il brandit son chronomètre, ravi*  
`Quatorze minutes trente. Nouveau record !`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Yuki : jeune femme de 24 ans, très timide, voix douce et hésitante. Kevin : stagiaire de 22 ans, voix jeune, nerveuse et sincère. Jeu : réplique 1 (Yuki) fière, amusée ; réplique 2 (Kevin) il brandit son chronomètre, ravi. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Yuki: J’ai fini l’API hier soir. À dix-huit heures. Une heure normale !
Kevin: Quatorze minutes trente. Nouveau record !
```
</details>

Répliques : S2E01-007, S2E01-008

## Scène 4 — plans 3, 4 — Multi-speaker

| Nom | Voix |
|---|---|
| Kevin | Puck |
| Yuki | Leda |

**Bloc 1 — Kevin** (Puck) — Style : *il brandit son chronomètre, ravi*  
`Quatorze minutes trente. Nouveau record !`

**Bloc 2 — Yuki** (Leda) — Style : *joyeuse*  
`Vingt-six sprints ! Vingt-six démos ! Et zéro nuit blanche !`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Kevin : stagiaire de 22 ans, voix jeune, nerveuse et sincère. Yuki : jeune femme de 24 ans, très timide, voix douce et hésitante. Jeu : réplique 1 (Kevin) il brandit son chronomètre, ravi ; réplique 2 (Yuki) joyeuse. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Kevin: Quatorze minutes trente. Nouveau record !
Yuki: Vingt-six sprints ! Vingt-six démos ! Et zéro nuit blanche !
```
</details>

Répliques : S2E01-008, S2E01-009

## Scène 5 — plans 4 — Multi-speaker

| Nom | Voix |
|---|---|
| Yuki | Leda |
| Jo | Umbriel |

**Bloc 1 — Yuki** (Leda) — Style : *joyeuse*  
`Vingt-six sprints ! Vingt-six démos ! Et zéro nuit blanche !`

**Bloc 2 — Jo** (Umbriel) — Style : *il désigne un pot, pince-sans-rire*  
`Et une plante. Regardez. Elle est vivante. Comme moi.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Yuki : jeune femme de 24 ans, très timide, voix douce et hésitante. Jo : administrateur système de nuit, voix décontractée, amusée, un peu mystérieuse. Jeu : réplique 1 (Yuki) joyeuse ; réplique 2 (Jo) il désigne un pot, pince-sans-rire. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Yuki: Vingt-six sprints ! Vingt-six démos ! Et zéro nuit blanche !
Jo: Et une plante. Regardez. Elle est vivante. Comme moi.
```
</details>

Répliques : S2E01-009, S2E01-010

## Scène 6 — plans 4 — Multi-speaker

| Nom | Voix |
|---|---|
| Jo | Umbriel |
| Marco | Rasalgethi |

**Bloc 1 — Jo** (Umbriel) — Style : *il désigne un pot, pince-sans-rire*  
`Et une plante. Regardez. Elle est vivante. Comme moi.`

**Bloc 2 — Marco** (Rasalgethi) — Style : *taquin*  
`Elle a l’air plus en forme que toi, Jo.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Jo : administrateur système de nuit, voix décontractée, amusée, un peu mystérieuse. Marco : homme de 55 ans, testeur vétéran blasé et ironique, voix fatiguée. Jeu : réplique 1 (Jo) il désigne un pot, pince-sans-rire ; réplique 2 (Marco) taquin. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Jo: Et une plante. Regardez. Elle est vivante. Comme moi.
Marco: Elle a l’air plus en forme que toi, Jo.
```
</details>

Répliques : S2E01-010, S2E01-011

## Scène 7 — plans 4, 5 — Multi-speaker

| Nom | Voix |
|---|---|
| Marco | Rasalgethi |
| Sofia | Zephyr |

**Bloc 1 — Marco** (Rasalgethi) — Style : *taquin*  
`Elle a l’air plus en forme que toi, Jo.`

**Bloc 2 — Sofia** (Zephyr) — Style : *chaleureuse, elle lui tend une part de gâteau*  
`Tu ne viens pas fêter ça ?`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Marco : homme de 55 ans, testeur vétéran blasé et ironique, voix fatiguée. Sofia : femme de 30 ans, Product Owner débordée, débit rapide, énergique. Jeu : réplique 1 (Marco) taquin ; réplique 2 (Sofia) chaleureuse, elle lui tend une part de gâteau. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Marco: Elle a l’air plus en forme que toi, Jo.
Sofia: Tu ne viens pas fêter ça ?
```
</details>

Répliques : S2E01-011, S2E01-012

## Scène 8 — plans 5, 6 — Multi-speaker

| Nom | Voix |
|---|---|
| Sofia | Zephyr |
| Ren | Orus |

**Bloc 1 — Sofia** (Zephyr) — Style : *chaleureuse, elle lui tend une part de gâteau*  
`Tu ne viens pas fêter ça ?`

**Bloc 2 — Ren** (Orus) — Style : *doux*  
`Je profite de la vue.`

**Bloc 3 — Sofia** (Zephyr) — Style : *taquine*  
`Un an sans incendie… Tu vas finir par t’ennuyer, Renne.`

**Bloc 4 — Ren** (Orus) — Style : *un sourire*  
`J’espère bien.`

**Bloc 5 — Ren** (Orus) — Style : *pensée intérieure, voix intime, proche du micro, apaisé, un sourire*  
`Ils n’ont plus besoin de moi pour avancer. C’est exactement ce que je voulais.`

**Bloc 6 — Ren** (Orus) — Style : *pensée intérieure, voix intime, proche du micro, une inquiétude sourde*  
`Alors pourquoi j’ai l’impression que quelque chose approche ?`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Sofia : femme de 30 ans, Product Owner débordée, débit rapide, énergique. Ren : homme de 30 ans, voix posée, calme et déterminée, tension retenue. Jeu : réplique 1 (Sofia) chaleureuse, elle lui tend une part de gâteau ; réplique 2 (Ren) doux ; réplique 3 (Sofia) taquine ; réplique 4 (Ren) un sourire ; réplique 5 (Ren) pensée intérieure, voix intime, proche du micro, apaisé, un sourire ; réplique 6 (Ren) pensée intérieure, voix intime, proche du micro, une inquiétude sourde. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Sofia: Tu ne viens pas fêter ça ?
Ren: Je profite de la vue.
Sofia: Un an sans incendie… Tu vas finir par t’ennuyer, Renne.
Ren: J’espère bien.
Ren: Ils n’ont plus besoin de moi pour avancer. C’est exactement ce que je voulais.
Ren: Alors pourquoi j’ai l’impression que quelque chose approche ?
```
</details>

Répliques : S2E01-012, S2E01-013, S2E01-014, S2E01-015, S2E01-016, S2E01-017

## Scène 9 — plans 7 — Single-speaker

| Nom | Voix |
|---|---|
| Kevin | Puck |

**Bloc 1 — Kevin** (Puck) — Style : *inquiet*  
`Monsieur Takeda… Il y a un mail d’Hélène. À toute l’entreprise. Objet :  Une nouvelle étape .`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Kevin : stagiaire de 22 ans, voix jeune, nerveuse et sincère. Jeu : réplique 1 (Kevin) inquiet. Marque un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Kevin: Monsieur Takeda… Il y a un mail d’Hélène. À toute l’entreprise. Objet :  Une nouvelle étape .
```
</details>

Répliques : S2E01-018

## Scène 10 — plans 9 — Multi-speaker

| Nom | Voix |
|---|---|
| Helene | Kore |
| Sofia | Zephyr |

**Bloc 1 — Helene** (Kore) — Style : *la voix blanche*  
`Ce matin, notre actionnaire principal a vendu ses parts.`

**Bloc 2 — Helene** (Kore) — Style : *après un temps, la voix blanche*  
`Monolithe appartient désormais au groupe Hegemon.`

**Bloc 3 — Sofia** (Zephyr) — Style : *en chuchotant, inquiète*  
`Hegemon… Ce n’est pas eux qui ont racheté la moitié de l’Europe en deux ans ?`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Helene : femme de 50 ans, PDG, voix ferme et autoritaire, phrases nettes. Sofia : femme de 30 ans, Product Owner débordée, débit rapide, énergique. Jeu : réplique 1 (Helene) la voix blanche ; réplique 2 (Helene) après un temps, la voix blanche ; réplique 3 (Sofia) en chuchotant, inquiète. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Helene: Ce matin, notre actionnaire principal a vendu ses parts.
Helene: Monolithe appartient désormais au groupe Hegemon.
Sofia: Hegemon… Ce n’est pas eux qui ont racheté la moitié de l’Europe en deux ans ?
```
</details>

Répliques : S2E01-019, S2E01-020, S2E01-021

## Scène 11 — plans 10, 11 — Multi-speaker

| Nom | Voix |
|---|---|
| Narrateur | Charon |
| Marco | Rasalgethi |

**Bloc 1 — Narrateur** (Charon) — Style : *voix off, narrée, posée*  
`Hegemon. Quatre cents entreprises. Une seule promesse.`

**Bloc 2 — Narrateur** (Charon) — Style : *voix off, narrée, posée, voix de communiqué, lisse*  
`Rien ne changera. Nous croyons en votre culture.`

**Bloc 3 — Marco** (Rasalgethi) — Style : *bras croisés, amer*  
`En trente ans, j’ai lu ce communiqué six fois. Ça finit toujours pareil.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Narrateur : narrateur de bande-annonce d'anime, voix grave, dramatique. Marco : homme de 55 ans, testeur vétéran blasé et ironique, voix fatiguée. Jeu : réplique 1 (Narrateur) voix off, narrée, posée ; réplique 2 (Narrateur) voix off, narrée, posée, voix de communiqué, lisse ; réplique 3 (Marco) bras croisés, amer. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Narrateur: Hegemon. Quatre cents entreprises. Une seule promesse.
Narrateur: Rien ne changera. Nous croyons en votre culture.
Marco: En trente ans, j’ai lu ce communiqué six fois. Ça finit toujours pareil.
```
</details>

Répliques : S2E01-022, S2E01-023, S2E01-024

## Scène 12 — plans 11, 12 — Multi-speaker

| Nom | Voix |
|---|---|
| Marco | Rasalgethi |
| Helene | Kore |

**Bloc 1 — Marco** (Rasalgethi) — Style : *bras croisés, amer*  
`En trente ans, j’ai lu ce communiqué six fois. Ça finit toujours pareil.`

**Bloc 2 — Helene** (Kore) — Style : *lasse, elle cite le communiqué*  
`Une équipe Hegemon arrive lundi. Ils veulent  comprendre notre succès .`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Marco : homme de 55 ans, testeur vétéran blasé et ironique, voix fatiguée. Helene : femme de 50 ans, PDG, voix ferme et autoritaire, phrases nettes. Jeu : réplique 1 (Marco) bras croisés, amer ; réplique 2 (Helene) lasse, elle cite le communiqué. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Marco: En trente ans, j’ai lu ce communiqué six fois. Ça finit toujours pareil.
Helene: Une équipe Hegemon arrive lundi. Ils veulent  comprendre notre succès .
```
</details>

Répliques : S2E01-024, S2E01-025

## Scène 13 — plans 12 — Multi-speaker

| Nom | Voix |
|---|---|
| Helene | Kore |
| Jo | Umbriel |

**Bloc 1 — Helene** (Kore) — Style : *lasse, elle cite le communiqué*  
`Une équipe Hegemon arrive lundi. Ils veulent  comprendre notre succès .`

**Bloc 2 — Jo** (Umbriel) — Style : *en chuchotant, méfiant*  
`Comprendre… ou copier ?`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Helene : femme de 50 ans, PDG, voix ferme et autoritaire, phrases nettes. Jo : administrateur système de nuit, voix décontractée, amusée, un peu mystérieuse. Jeu : réplique 1 (Helene) lasse, elle cite le communiqué ; réplique 2 (Jo) en chuchotant, méfiant. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Helene: Une équipe Hegemon arrive lundi. Ils veulent  comprendre notre succès .
Jo: Comprendre… ou copier ?
```
</details>

Répliques : S2E01-025, S2E01-026

## Scène 14 — plans 12, 13 — Multi-speaker

| Nom | Voix |
|---|---|
| Jo | Umbriel |
| Yuki | Leda |

**Bloc 1 — Jo** (Umbriel) — Style : *en chuchotant, méfiant*  
`Comprendre… ou copier ?`

**Bloc 2 — Yuki** (Leda) — Style : *inquiète*  
`Ils vont nous imposer leurs outils, leurs process… On va redevenir une usine ?`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Jo : administrateur système de nuit, voix décontractée, amusée, un peu mystérieuse. Yuki : jeune femme de 24 ans, très timide, voix douce et hésitante. Jeu : réplique 1 (Jo) en chuchotant, méfiant ; réplique 2 (Yuki) inquiète. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Jo: Comprendre… ou copier ?
Yuki: Ils vont nous imposer leurs outils, leurs process… On va redevenir une usine ?
```
</details>

Répliques : S2E01-026, S2E01-028

## Scène 15 — plans 13, 14, 15 — Single-speaker

| Nom | Voix |
|---|---|
| Narrateur | Charon |

**Bloc 1 — Narrateur** (Charon) — Style : *voix off, narrée, posée*  
`Le soir, l’équipe monte sur le toit. Comme toujours quand ça va mal.`

**Bloc 2 — Narrateur** (Charon) — Style : *voix off, narrée, posée, grave*  
`Ce soir-là, Renne est sûr de lui. C’est sa première erreur.`

**Bloc 3 — Narrateur** (Charon) — Style : *voix off, narrée, posée*  
`Lundi. Les techniciens arrivent à six heures.`

**Bloc 4 — Narrateur** (Charon) — Style : *voix off, narrée, posée*  
`À neuf heures, les écrans s’allument.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Narrateur : narrateur de bande-annonce d'anime, voix grave, dramatique. Jeu : réplique 1 (Narrateur) voix off, narrée, posée ; réplique 2 (Narrateur) voix off, narrée, posée, grave ; réplique 3 (Narrateur) voix off, narrée, posée ; réplique 4 (Narrateur) voix off, narrée, posée. Marque un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Narrateur: Le soir, l’équipe monte sur le toit. Comme toujours quand ça va mal.
Narrateur: Ce soir-là, Renne est sûr de lui. C’est sa première erreur.
Narrateur: Lundi. Les techniciens arrivent à six heures.
Narrateur: À neuf heures, les écrans s’allument.
```
</details>

Répliques : S2E01-027, S2E01-034, S2E01-035, S2E01-036

## Scène 16 — plans 13 — Multi-speaker

| Nom | Voix |
|---|---|
| Yuki | Leda |
| Marco | Rasalgethi |

**Bloc 1 — Yuki** (Leda) — Style : *inquiète*  
`Ils vont nous imposer leurs outils, leurs process… On va redevenir une usine ?`

**Bloc 2 — Marco** (Rasalgethi) — Style : *amer, posé*  
`J’ai connu trois rachats. Le premier mois, on vous sourit. Le deuxième, on vous compte.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Yuki : jeune femme de 24 ans, très timide, voix douce et hésitante. Marco : homme de 55 ans, testeur vétéran blasé et ironique, voix fatiguée. Jeu : réplique 1 (Yuki) inquiète ; réplique 2 (Marco) amer, posé. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Yuki: Ils vont nous imposer leurs outils, leurs process… On va redevenir une usine ?
Marco: J’ai connu trois rachats. Le premier mois, on vous sourit. Le deuxième, on vous compte.
```
</details>

Répliques : S2E01-028, S2E01-029

## Scène 17 — plans 13 — Multi-speaker

| Nom | Voix |
|---|---|
| Marco | Rasalgethi |
| Kevin | Puck |

**Bloc 1 — Marco** (Rasalgethi) — Style : *amer, posé*  
`J’ai connu trois rachats. Le premier mois, on vous sourit. Le deuxième, on vous compte.`

**Bloc 2 — Kevin** (Puck) — Style : *naïf, pour détendre*  
`Ils ne peuvent pas racheter le coucher de soleil, au moins.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Marco : homme de 55 ans, testeur vétéran blasé et ironique, voix fatiguée. Kevin : stagiaire de 22 ans, voix jeune, nerveuse et sincère. Jeu : réplique 1 (Marco) amer, posé ; réplique 2 (Kevin) naïf, pour détendre. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Marco: J’ai connu trois rachats. Le premier mois, on vous sourit. Le deuxième, on vous compte.
Kevin: Ils ne peuvent pas racheter le coucher de soleil, au moins.
```
</details>

Répliques : S2E01-029, S2E01-030

## Scène 18 — plans 13 — Multi-speaker

| Nom | Voix |
|---|---|
| Kevin | Puck |
| Jo | Umbriel |

**Bloc 1 — Kevin** (Puck) — Style : *naïf, pour détendre*  
`Ils ne peuvent pas racheter le coucher de soleil, au moins.`

**Bloc 2 — Jo** (Umbriel) — Style : *pince-sans-rire*  
`Laisse-leur une semaine.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Kevin : stagiaire de 22 ans, voix jeune, nerveuse et sincère. Jo : administrateur système de nuit, voix décontractée, amusée, un peu mystérieuse. Jeu : réplique 1 (Kevin) naïf, pour détendre ; réplique 2 (Jo) pince-sans-rire. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Kevin: Ils ne peuvent pas racheter le coucher de soleil, au moins.
Jo: Laisse-leur une semaine.
```
</details>

Répliques : S2E01-030, S2E01-031

## Scène 19 — plans 13, 14 — Multi-speaker

| Nom | Voix |
|---|---|
| Jo | Umbriel |
| Ren | Orus |

**Bloc 1 — Jo** (Umbriel) — Style : *pince-sans-rire*  
`Laisse-leur une semaine.`

**Bloc 2 — Ren** (Orus) — Style : *calme, sûr de lui*  
`On a survécu à Gérard. Aux Gantt, aux nuits blanches, au craquage.`

**Bloc 3 — Ren** (Orus) — Style : *confiant, un sourire*  
`Ce qu’on a construit, ce n’est pas un process. Personne ne peut l’acheter.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Jo : administrateur système de nuit, voix décontractée, amusée, un peu mystérieuse. Ren : homme de 30 ans, voix posée, calme et déterminée, tension retenue. Jeu : réplique 1 (Jo) pince-sans-rire ; réplique 2 (Ren) calme, sûr de lui ; réplique 3 (Ren) confiant, un sourire. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Jo: Laisse-leur une semaine.
Ren: On a survécu à Gérard. Aux Gantt, aux nuits blanches, au craquage.
Ren: Ce qu’on a construit, ce n’est pas un process. Personne ne peut l’acheter.
```
</details>

Répliques : S2E01-031, S2E01-032, S2E01-033

## Scène 20 — plans 16 — Multi-speaker

| Nom | Voix |
|---|---|
| Yuki | Leda |
| Sofia | Zephyr |

**Bloc 1 — Yuki** (Leda) — Style : *choquée*  
`Vingt-troisième ? Sur vingt-trois ?`

**Bloc 2 — Sofia** (Zephyr) — Style : *indignée*  
`Les points de complexité, ça ne se compare pas d’une équipe à l’autre ! Ils le savent, non ?`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Yuki : jeune femme de 24 ans, très timide, voix douce et hésitante. Sofia : femme de 30 ans, Product Owner débordée, débit rapide, énergique. Jeu : réplique 1 (Yuki) choquée ; réplique 2 (Sofia) indignée. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Yuki: Vingt-troisième ? Sur vingt-trois ?
Sofia: Les points de complexité, ça ne se compare pas d’une équipe à l’autre ! Ils le savent, non ?
```
</details>

Répliques : S2E01-037, S2E01-038

## Scène 21 — plans 16, 17 — Multi-speaker

| Nom | Voix |
|---|---|
| Sofia | Zephyr |
| Jo | Umbriel |

**Bloc 1 — Sofia** (Zephyr) — Style : *indignée*  
`Les points de complexité, ça ne se compare pas d’une équipe à l’autre ! Ils le savent, non ?`

**Bloc 2 — Jo** (Umbriel) — Style : *à voix basse, inquiet*  
`Ils n’ont pas seulement installé des écrans. Il y a des sondes sur le réseau. Partout.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Sofia : femme de 30 ans, Product Owner débordée, débit rapide, énergique. Jo : administrateur système de nuit, voix décontractée, amusée, un peu mystérieuse. Jeu : réplique 1 (Sofia) indignée ; réplique 2 (Jo) à voix basse, inquiet. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Sofia: Les points de complexité, ça ne se compare pas d’une équipe à l’autre ! Ils le savent, non ?
Jo: Ils n’ont pas seulement installé des écrans. Il y a des sondes sur le réseau. Partout.
```
</details>

Répliques : S2E01-038, S2E01-039

## Scène 22 — plans 17, 18 — Multi-speaker

| Nom | Voix |
|---|---|
| Jo | Umbriel |
| Ren | Orus |

**Bloc 1 — Jo** (Umbriel) — Style : *à voix basse, inquiet*  
`Ils n’ont pas seulement installé des écrans. Il y a des sondes sur le réseau. Partout.`

**Bloc 2 — Ren** (Orus) — Style : *à voix basse*  
`Qui les a installées ?`

**Bloc 3 — Jo** (Umbriel) — Style : *inquiet*  
`Personne. Aucun ticket, aucune trace. Comme si elles avaient toujours été là.`

**Bloc 4 — Ren** (Orus) — Style : *posé, ferme*  
`Garde ça pour toi. Pour l’instant. On ne se bat pas sans preuves.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Jo : administrateur système de nuit, voix décontractée, amusée, un peu mystérieuse. Ren : homme de 30 ans, voix posée, calme et déterminée, tension retenue. Jeu : réplique 1 (Jo) à voix basse, inquiet ; réplique 2 (Ren) à voix basse ; réplique 3 (Jo) inquiet ; réplique 4 (Ren) posé, ferme. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Jo: Ils n’ont pas seulement installé des écrans. Il y a des sondes sur le réseau. Partout.
Ren: Qui les a installées ?
Jo: Personne. Aucun ticket, aucune trace. Comme si elles avaient toujours été là.
Ren: Garde ça pour toi. Pour l’instant. On ne se bat pas sans preuves.
```
</details>

Répliques : S2E01-039, S2E01-040, S2E01-041, S2E01-042

## Scène 23 — plans 19 — Single-speaker

| Nom | Voix |
|---|---|
| Narrateur | Charon |

**Bloc 1 — Narrateur** (Charon) — Style : *voix off, narrée, posée, suspense*  
`Et à dix heures…`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Narrateur : narrateur de bande-annonce d'anime, voix grave, dramatique. Jeu : réplique 1 (Narrateur) voix off, narrée, posée, suspense. Marque un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Narrateur: Et à dix heures…
```
</details>

Répliques : S2E01-043

## Scène 24 — plans 21 — Single-speaker

| Nom | Voix |
|---|---|
| Gerard | Algenib |

**Bloc 1 — Gerard** (Algenib) — Style : *trop fort, sourire crispé*  
`Mesdames, messieurs ! Gérard Bastion. Directeur de la transformation, groupe Hegemon.`

**Bloc 2 — Gerard** (Algenib) — Style : *faussement jovial*  
`Je sais. Vous ne vous attendiez pas à me revoir.`

**Bloc 3 — Gerard** (Algenib) — Style : *récité, trop enthousiaste*  
`Hegemon aime ce que vous faites. Nous allons le mesurer… pour le reproduire partout.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Gerard : homme de 55 ans, voix grave un peu rauque, mielleuse et menaçante, sourire dans la voix. Jeu : réplique 1 (Gerard) trop fort, sourire crispé ; réplique 2 (Gerard) faussement jovial ; réplique 3 (Gerard) récité, trop enthousiaste. Marque un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Gerard: Mesdames, messieurs ! Gérard Bastion. Directeur de la transformation, groupe Hegemon.
Gerard: Je sais. Vous ne vous attendiez pas à me revoir.
Gerard: Hegemon aime ce que vous faites. Nous allons le mesurer… pour le reproduire partout.
```
</details>

Répliques : S2E01-044, S2E01-045, S2E01-046

## Scène 25 — plans 21, 22 — Multi-speaker

| Nom | Voix |
|---|---|
| Gerard | Algenib |
| Marco | Rasalgethi |

**Bloc 1 — Gerard** (Algenib) — Style : *récité, trop enthousiaste*  
`Hegemon aime ce que vous faites. Nous allons le mesurer… pour le reproduire partout.`

**Bloc 2 — Marco** (Rasalgethi) — Style : *en chuchotant, les poings serrés*  
`Dites-moi que c’est une blague.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Gerard : homme de 55 ans, voix grave un peu rauque, mielleuse et menaçante, sourire dans la voix. Marco : homme de 55 ans, testeur vétéran blasé et ironique, voix fatiguée. Jeu : réplique 1 (Gerard) récité, trop enthousiaste ; réplique 2 (Marco) en chuchotant, les poings serrés. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Gerard: Hegemon aime ce que vous faites. Nous allons le mesurer… pour le reproduire partout.
Marco: Dites-moi que c’est une blague.
```
</details>

Répliques : S2E01-046, S2E01-047

## Scène 26 — plans 22 — Multi-speaker

| Nom | Voix |
|---|---|
| Marco | Rasalgethi |
| Sofia | Zephyr |

**Bloc 1 — Marco** (Rasalgethi) — Style : *en chuchotant, les poings serrés*  
`Dites-moi que c’est une blague.`

**Bloc 2 — Sofia** (Zephyr) — Style : *en chuchotant, incrédule*  
`Hélène l’a suspendu. Comment il peut revenir ?`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Marco : homme de 55 ans, testeur vétéran blasé et ironique, voix fatiguée. Sofia : femme de 30 ans, Product Owner débordée, débit rapide, énergique. Jeu : réplique 1 (Marco) en chuchotant, les poings serrés ; réplique 2 (Sofia) en chuchotant, incrédule. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Marco: Dites-moi que c’est une blague.
Sofia: Hélène l’a suspendu. Comment il peut revenir ?
```
</details>

Répliques : S2E01-047, S2E01-048

## Scène 27 — plans 22 — Multi-speaker

| Nom | Voix |
|---|---|
| Sofia | Zephyr |
| Jo | Umbriel |

**Bloc 1 — Sofia** (Zephyr) — Style : *en chuchotant, incrédule*  
`Hélène l’a suspendu. Comment il peut revenir ?`

**Bloc 2 — Jo** (Umbriel) — Style : *en chuchotant, sombre*  
`Il n’est pas revenu chez nous. Il est revenu chez eux.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Sofia : femme de 30 ans, Product Owner débordée, débit rapide, énergique. Jo : administrateur système de nuit, voix décontractée, amusée, un peu mystérieuse. Jeu : réplique 1 (Sofia) en chuchotant, incrédule ; réplique 2 (Jo) en chuchotant, sombre. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Sofia: Hélène l’a suspendu. Comment il peut revenir ?
Jo: Il n’est pas revenu chez nous. Il est revenu chez eux.
```
</details>

Répliques : S2E01-048, S2E01-049

## Scène 28 — plans 23 — Multi-speaker

| Nom | Voix |
|---|---|
| Narrateur | Charon |
| Ren | Orus |

**Bloc 1 — Narrateur** (Charon) — Style : *voix off, narrée, posée*  
`Il ne regarde pas Renne. Pas une seule fois.`

**Bloc 2 — Ren** (Orus) — Style : *pensée intérieure, voix intime, proche du micro, surpris, lucide*  
`Ce n’est pas de la haine, dans ses yeux. C’est… de la peur.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Narrateur : narrateur de bande-annonce d'anime, voix grave, dramatique. Ren : homme de 30 ans, voix posée, calme et déterminée, tension retenue. Jeu : réplique 1 (Narrateur) voix off, narrée, posée ; réplique 2 (Ren) pensée intérieure, voix intime, proche du micro, surpris, lucide. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Narrateur: Il ne regarde pas Renne. Pas une seule fois.
Ren: Ce n’est pas de la haine, dans ses yeux. C’est… de la peur.
```
</details>

Répliques : S2E01-050, S2E01-051

## Scène 29 — plans 24, 25 — Multi-speaker

| Nom | Voix |
|---|---|
| Helene | Kore |
| Ren | Orus |

**Bloc 1 — Helene** (Kore) — Style : *épuisée*  
`Je n’ai rien pu faire. Hegemon a exigé son retour.  Sa connaissance du terrain.`

**Bloc 2 — Ren** (Orus) — Style : *doucement*  
`Vous êtes toujours CEO ?`

**Bloc 3 — Helene** (Kore) — Style : *un sourire amer*  
`Sur le papier.`

**Bloc 4 — Helene** (Kore) — Style : *amère*  
`Ils m’ont donné ça. Cent jours pour  aligner  la Tour sur le modèle Hegemon.`

**Bloc 5 — Ren** (Orus) — Style : *calme*  
`Cent jours… Il nous en a fallu trois cents pour apprendre à nous faire confiance.`

**Bloc 6 — Helene** (Kore) — Style : *grave, sincère*  
`Promettez-moi une chose, Renne. Ne les laissez pas casser l’équipe.`

**Bloc 7 — Ren** (Orus) — Style : *sûr de lui, trop sûr*  
`Ils ne la casseront pas.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Helene : femme de 50 ans, PDG, voix ferme et autoritaire, phrases nettes. Ren : homme de 30 ans, voix posée, calme et déterminée, tension retenue. Jeu : réplique 1 (Helene) épuisée ; réplique 2 (Ren) doucement ; réplique 3 (Helene) un sourire amer ; réplique 4 (Helene) amère ; réplique 5 (Ren) calme ; réplique 6 (Helene) grave, sincère ; réplique 7 (Ren) sûr de lui, trop sûr. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Helene: Je n’ai rien pu faire. Hegemon a exigé son retour.  Sa connaissance du terrain.
Ren: Vous êtes toujours CEO ?
Helene: Sur le papier.
Helene: Ils m’ont donné ça. Cent jours pour  aligner  la Tour sur le modèle Hegemon.
Ren: Cent jours… Il nous en a fallu trois cents pour apprendre à nous faire confiance.
Helene: Promettez-moi une chose, Renne. Ne les laissez pas casser l’équipe.
Ren: Ils ne la casseront pas.
```
</details>

Répliques : S2E01-052, S2E01-053, S2E01-054, S2E01-055, S2E01-056, S2E01-057, S2E01-058

## Scène 30 — plans 25, 26 — Multi-speaker

| Nom | Voix |
|---|---|
| Ren | Orus |
| Gerard | Algenib |

**Bloc 1 — Ren** (Orus) — Style : *sûr de lui, trop sûr*  
`Ils ne la casseront pas.`

**Bloc 2 — Gerard** (Algenib) — Style : *pensée intérieure, voix intime, proche du micro, il desserre sa cravate, fatigué*  
`Directeur de la transformation… Le plus beau titre de ma carrière.`

**Bloc 3 — Gerard** (Algenib) — Style : *en chuchotant, les mains qui tremblent*  
`…Il voit tout.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Ren : homme de 30 ans, voix posée, calme et déterminée, tension retenue. Gerard : homme de 55 ans, voix grave un peu rauque, mielleuse et menaçante, sourire dans la voix. Jeu : réplique 1 (Ren) sûr de lui, trop sûr ; réplique 2 (Gerard) pensée intérieure, voix intime, proche du micro, il desserre sa cravate, fatigué ; réplique 3 (Gerard) en chuchotant, les mains qui tremblent. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Ren: Ils ne la casseront pas.
Gerard: Directeur de la transformation… Le plus beau titre de ma carrière.
Gerard: …Il voit tout.
```
</details>

Répliques : S2E01-058, S2E01-059, S2E01-060

## Scène 31 — plans 27, 28 — Single-speaker

| Nom | Voix |
|---|---|
| Narrateur | Charon |

**Bloc 1 — Narrateur** (Charon) — Style : *voix off, narrée, posée*  
`En trois jours, les conversations changent.`

**Bloc 2 — Narrateur** (Charon) — Style : *voix off, narrée, posée*  
`On ne parle plus de clients. On parle de rang.`

**Bloc 3 — Narrateur** (Charon) — Style : *voix off, narrée, posée*  
`Vendredi, rétrospective. Pour la première fois en un an, personne ne parle de ce qui s’est bien passé.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Narrateur : narrateur de bande-annonce d'anime, voix grave, dramatique. Jeu : réplique 1 (Narrateur) voix off, narrée, posée ; réplique 2 (Narrateur) voix off, narrée, posée ; réplique 3 (Narrateur) voix off, narrée, posée. Marque un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Narrateur: En trois jours, les conversations changent.
Narrateur: On ne parle plus de clients. On parle de rang.
Narrateur: Vendredi, rétrospective. Pour la première fois en un an, personne ne parle de ce qui s’est bien passé.
```
</details>

Répliques : S2E01-061, S2E01-062, S2E01-063

## Scène 32 — plans 28 — Multi-speaker

| Nom | Voix |
|---|---|
| Yuki | Leda |
| Sofia | Zephyr |

**Bloc 1 — Yuki** (Leda) — Style : *blessée*  
`On est derniers. Les autres nous regardent dans les couloirs.`

**Bloc 2 — Sofia** (Zephyr) — Style : *agacée*  
`Les autres équipes ne comptent pas comme nous, c’est tout.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Yuki : jeune femme de 24 ans, très timide, voix douce et hésitante. Sofia : femme de 30 ans, Product Owner débordée, débit rapide, énergique. Jeu : réplique 1 (Yuki) blessée ; réplique 2 (Sofia) agacée. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Yuki: On est derniers. Les autres nous regardent dans les couloirs.
Sofia: Les autres équipes ne comptent pas comme nous, c’est tout.
```
</details>

Répliques : S2E01-064, S2E01-065

## Scène 33 — plans 28 — Multi-speaker

| Nom | Voix |
|---|---|
| Sofia | Zephyr |
| Marco | Rasalgethi |

**Bloc 1 — Sofia** (Zephyr) — Style : *agacée*  
`Les autres équipes ne comptent pas comme nous, c’est tout.`

**Bloc 2 — Marco** (Rasalgethi) — Style : *posé*  
`En trente ans, je n’ai jamais vu un chiffre rendre une équipe meilleure. Seulement plus nerveuse.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Sofia : femme de 30 ans, Product Owner débordée, débit rapide, énergique. Marco : homme de 55 ans, testeur vétéran blasé et ironique, voix fatiguée. Jeu : réplique 1 (Sofia) agacée ; réplique 2 (Marco) posé. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Sofia: Les autres équipes ne comptent pas comme nous, c’est tout.
Marco: En trente ans, je n’ai jamais vu un chiffre rendre une équipe meilleure. Seulement plus nerveuse.
```
</details>

Répliques : S2E01-065, S2E01-066

## Scène 34 — plans 28 — Multi-speaker

| Nom | Voix |
|---|---|
| Marco | Rasalgethi |
| Ren | Orus |

**Bloc 1 — Marco** (Rasalgethi) — Style : *posé*  
`En trente ans, je n’ai jamais vu un chiffre rendre une équipe meilleure. Seulement plus nerveuse.`

**Bloc 2 — Ren** (Orus) — Style : *calme, ferme*  
`On ne travaille pas pour un écran. On travaille pour les gens qui utilisent ce qu’on livre.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Marco : homme de 55 ans, testeur vétéran blasé et ironique, voix fatiguée. Ren : homme de 30 ans, voix posée, calme et déterminée, tension retenue. Jeu : réplique 1 (Marco) posé ; réplique 2 (Ren) calme, ferme. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Marco: En trente ans, je n’ai jamais vu un chiffre rendre une équipe meilleure. Seulement plus nerveuse.
Ren: On ne travaille pas pour un écran. On travaille pour les gens qui utilisent ce qu’on livre.
```
</details>

Répliques : S2E01-066, S2E01-067

## Scène 35 — plans 28, 29 — Multi-speaker

| Nom | Voix |
|---|---|
| Ren | Orus |
| Kevin | Puck |

**Bloc 1 — Ren** (Orus) — Style : *calme, ferme*  
`On ne travaille pas pour un écran. On travaille pour les gens qui utilisent ce qu’on livre.`

**Bloc 2 — Kevin** (Puck) — Style : *timide, naïf*  
`Mais… si c’est l’écran qui décide qui reste ?`

**Bloc 3 — Ren** (Orus) — Style : *après un silence, calme*  
`Alors on lui montrera qu’il se trompe.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Ren : homme de 30 ans, voix posée, calme et déterminée, tension retenue. Kevin : stagiaire de 22 ans, voix jeune, nerveuse et sincère. Jeu : réplique 1 (Ren) calme, ferme ; réplique 2 (Kevin) timide, naïf ; réplique 3 (Ren) après un silence, calme. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Ren: On ne travaille pas pour un écran. On travaille pour les gens qui utilisent ce qu’on livre.
Kevin: Mais… si c’est l’écran qui décide qui reste ?
Ren: Alors on lui montrera qu’il se trompe.
```
</details>

Répliques : S2E01-067, S2E01-068, S2E01-069

## Scène 36 — plans 29, 30 — Multi-speaker

| Nom | Voix |
|---|---|
| Ren | Orus |
| Dev1 | Fenrir |

**Bloc 1 — Ren** (Orus) — Style : *après un silence, calme*  
`Alors on lui montrera qu’il se trompe.`

**Bloc 2 — Dev1** (Fenrir) — Style : *en chuchotant, complice*  
`Cette histoire vaut trois points. On met huit ?`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Ren : homme de 30 ans, voix posée, calme et déterminée, tension retenue. Dev1 : jeune développeur qui chuchote, voix nerveuse. Jeu : réplique 1 (Ren) après un silence, calme ; réplique 2 (Dev1) en chuchotant, complice. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Ren: Alors on lui montrera qu’il se trompe.
Dev1: Cette histoire vaut trois points. On met huit ?
```
</details>

Répliques : S2E01-069, S2E01-070

## Scène 37 — plans 30 — Multi-speaker

| Nom | Voix |
|---|---|
| Dev1 | Fenrir |
| Dev2 | Enceladus |

**Bloc 1 — Dev1** (Fenrir) — Style : *en chuchotant, complice*  
`Cette histoire vaut trois points. On met huit ?`

**Bloc 2 — Dev2** (Enceladus) — Style : *en chuchotant, blasé*  
`Mets treize. L’équipe Phénix met treize partout.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Dev1 : jeune développeur qui chuchote, voix nerveuse. Dev2 : développeuse blasée qui chuchote, voix sèche et pressée. Jeu : réplique 1 (Dev1) en chuchotant, complice ; réplique 2 (Dev2) en chuchotant, blasé. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Dev1: Cette histoire vaut trois points. On met huit ?
Dev2: Mets treize. L’équipe Phénix met treize partout.
```
</details>

Répliques : S2E01-070, S2E01-071

## Scène 38 — plans 30, 31 — Multi-speaker

| Nom | Voix |
|---|---|
| Dev2 | Enceladus |
| Gerard | Algenib |

**Bloc 1 — Dev2** (Enceladus) — Style : *en chuchotant, blasé*  
`Mets treize. L’équipe Phénix met treize partout.`

**Bloc 2 — Gerard** (Algenib) — Style : *trop fort, il applaudit*  
`Bravo, l’équipe Phénix ! Cent quarante-deux ! Voilà l’esprit Hegemon !`

**Bloc 3 — Gerard** (Algenib) — Style : *en passant, sans regarder personne*  
`Et courage aux derniers, hein…`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Dev2 : développeuse blasée qui chuchote, voix sèche et pressée. Gerard : homme de 55 ans, voix grave un peu rauque, mielleuse et menaçante, sourire dans la voix. Jeu : réplique 1 (Dev2) en chuchotant, blasé ; réplique 2 (Gerard) trop fort, il applaudit ; réplique 3 (Gerard) en passant, sans regarder personne. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Dev2: Mets treize. L’équipe Phénix met treize partout.
Gerard: Bravo, l’équipe Phénix ! Cent quarante-deux ! Voilà l’esprit Hegemon !
Gerard: Et courage aux derniers, hein…
```
</details>

Répliques : S2E01-071, S2E01-072, S2E01-073

## Scène 39 — plans 32, 33 — Multi-speaker

| Nom | Voix |
|---|---|
| Yuki | Leda |
| Sofia | Zephyr |

**Bloc 1 — Yuki** (Leda) — Style : *pensée intérieure, voix intime, proche du micro, angoissée*  
`Si on reste derniers, ils vont nous séparer.`

**Bloc 2 — Yuki** (Leda) — Style : *pensée intérieure, voix intime, proche du micro, hésitante, tentée*  
`Juste un peu plus. Personne ne verra la différence.`

**Bloc 3 — Sofia** (Zephyr) — Style : *surprise, douce*  
`Tu es encore là ? Il est vingt-deux heures.`

**Bloc 4 — Yuki** (Leda) — Style : *trop vite, gênée*  
`Je… je vérifiais un truc. J’y vais.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Yuki : jeune femme de 24 ans, très timide, voix douce et hésitante. Sofia : femme de 30 ans, Product Owner débordée, débit rapide, énergique. Jeu : réplique 1 (Yuki) pensée intérieure, voix intime, proche du micro, angoissée ; réplique 2 (Yuki) pensée intérieure, voix intime, proche du micro, hésitante, tentée ; réplique 3 (Sofia) surprise, douce ; réplique 4 (Yuki) trop vite, gênée. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Yuki: Si on reste derniers, ils vont nous séparer.
Yuki: Juste un peu plus. Personne ne verra la différence.
Sofia: Tu es encore là ? Il est vingt-deux heures.
Yuki: Je… je vérifiais un truc. J’y vais.
```
</details>

Répliques : S2E01-074, S2E01-075, S2E01-076, S2E01-077

## Scène 40 — plans 33, 34 — Multi-speaker

| Nom | Voix |
|---|---|
| Yuki | Leda |
| Kevin | Puck |

**Bloc 1 — Yuki** (Leda) — Style : *trop vite, gênée*  
`Je… je vérifiais un truc. J’y vais.`

**Bloc 2 — Kevin** (Puck) — Style : *perplexe*  
`Obligatoire… pour une conférence sur l’auto-organisation ?`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Yuki : jeune femme de 24 ans, très timide, voix douce et hésitante. Kevin : stagiaire de 22 ans, voix jeune, nerveuse et sincère. Jeu : réplique 1 (Yuki) trop vite, gênée ; réplique 2 (Kevin) perplexe. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Yuki: Je… je vérifiais un truc. J’y vais.
Kevin: Obligatoire… pour une conférence sur l’auto-organisation ?
```
</details>

Répliques : S2E01-077, S2E01-078

## Scène 41 — plans 34 — Multi-speaker

| Nom | Voix |
|---|---|
| Kevin | Puck |
| Ren | Orus |

**Bloc 1 — Kevin** (Puck) — Style : *perplexe*  
`Obligatoire… pour une conférence sur l’auto-organisation ?`

**Bloc 2 — Ren** (Orus) — Style : *calme*  
`On va y aller. Je veux savoir à qui on parle.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Kevin : stagiaire de 22 ans, voix jeune, nerveuse et sincère. Ren : homme de 30 ans, voix posée, calme et déterminée, tension retenue. Jeu : réplique 1 (Kevin) perplexe ; réplique 2 (Ren) calme. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Kevin: Obligatoire… pour une conférence sur l’auto-organisation ?
Ren: On va y aller. Je veux savoir à qui on parle.
```
</details>

Répliques : S2E01-078, S2E01-079

## Scène 42 — plans 34, 35 — Multi-speaker

| Nom | Voix |
|---|---|
| Ren | Orus |
| Marco | Rasalgethi |

**Bloc 1 — Ren** (Orus) — Style : *calme*  
`On va y aller. Je veux savoir à qui on parle.`

**Bloc 2 — Marco** (Rasalgethi) — Style : *grinçant*  
`Obligatoire. Le mot préféré des gens qui n’ont rien à dire.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Ren : homme de 30 ans, voix posée, calme et déterminée, tension retenue. Marco : homme de 55 ans, testeur vétéran blasé et ironique, voix fatiguée. Jeu : réplique 1 (Ren) calme ; réplique 2 (Marco) grinçant. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Ren: On va y aller. Je veux savoir à qui on parle.
Marco: Obligatoire. Le mot préféré des gens qui n’ont rien à dire.
```
</details>

Répliques : S2E01-079, S2E01-080

## Scène 43 — plans 35, 36 — Multi-speaker

| Nom | Voix |
|---|---|
| Marco | Rasalgethi |
| Jo | Umbriel |

**Bloc 1 — Marco** (Rasalgethi) — Style : *grinçant*  
`Obligatoire. Le mot préféré des gens qui n’ont rien à dire.`

**Bloc 2 — Jo** (Umbriel) — Style : *il désigne une caméra au plafond*  
`Ou de ceux qui veulent compter qui vient.`

**Bloc 3 — Marco** (Rasalgethi) — Style : *en chuchotant, méfiant*  
`Je n’aime pas cette salle.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Marco : homme de 55 ans, testeur vétéran blasé et ironique, voix fatiguée. Jo : administrateur système de nuit, voix décontractée, amusée, un peu mystérieuse. Jeu : réplique 1 (Marco) grinçant ; réplique 2 (Jo) il désigne une caméra au plafond ; réplique 3 (Marco) en chuchotant, méfiant. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Marco: Obligatoire. Le mot préféré des gens qui n’ont rien à dire.
Jo: Ou de ceux qui veulent compter qui vient.
Marco: Je n’aime pas cette salle.
```
</details>

Répliques : S2E01-080, S2E01-081, S2E01-083

## Scène 44 — plans 36 — Single-speaker

| Nom | Voix |
|---|---|
| Narrateur | Charon |

**Bloc 1 — Narrateur** (Charon) — Style : *voix off, narrée, posée*  
`Le même auditorium. Les mêmes projecteurs.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Narrateur : narrateur de bande-annonce d'anime, voix grave, dramatique. Jeu : réplique 1 (Narrateur) voix off, narrée, posée. Marque un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Narrateur: Le même auditorium. Les mêmes projecteurs.
```
</details>

Répliques : S2E01-082

## Scène 45 — plans 36, 37 — Multi-speaker

| Nom | Voix |
|---|---|
| Marco | Rasalgethi |
| Gerard | Algenib |

**Bloc 1 — Marco** (Rasalgethi) — Style : *en chuchotant, méfiant*  
`Je n’aime pas cette salle.`

**Bloc 2 — Gerard** (Algenib) — Style : *au micro, emphatique, en sueur*  
`Pour vous parler de l’agilité à l’échelle… le meilleur coach du groupe Hegemon !`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Marco : homme de 55 ans, testeur vétéran blasé et ironique, voix fatiguée. Gerard : homme de 55 ans, voix grave un peu rauque, mielleuse et menaçante, sourire dans la voix. Jeu : réplique 1 (Marco) en chuchotant, méfiant ; réplique 2 (Gerard) au micro, emphatique, en sueur. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Marco: Je n’aime pas cette salle.
Gerard: Pour vous parler de l’agilité à l’échelle… le meilleur coach du groupe Hegemon !
```
</details>

Répliques : S2E01-083, S2E01-084

## Scène 46 — plans 37, 38, 39 — Multi-speaker

| Nom | Voix |
|---|---|
| Gerard | Algenib |
| Daichi | Algieba |

**Bloc 1 — Gerard** (Algenib) — Style : *au micro, emphatique, en sueur*  
`Pour vous parler de l’agilité à l’échelle… le meilleur coach du groupe Hegemon !`

**Bloc 2 — Daichi** (Algieba) — Style : *sur scène, voix chaleureuse et assurée*  
`L’agilité, ce n’est pas un processus. C’est la confiance.`

**Bloc 3 — Daichi** (Algieba) — Style : *sur scène, charismatique*  
`Un bon Scrum Master réussit quand on n’a plus besoin de lui.`

**Bloc 4 — Daichi** (Algieba) — Style : *sur scène, posé*  
`On m’a appris qu’un Scrum Master protège son équipe. C’est vrai.`

**Bloc 5 — Daichi** (Algieba) — Style : *sur scène, doux, insidieux*  
`Mais une équipe qu’on ne voit pas… on ne peut pas l’aider.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Gerard : homme de 55 ans, voix grave un peu rauque, mielleuse et menaçante, sourire dans la voix. Daichi : homme de 32 ans, coach charismatique, voix chaleureuse, douce et assurée, mais froide au fond. Jeu : réplique 1 (Gerard) au micro, emphatique, en sueur ; réplique 2 (Daichi) sur scène, voix chaleureuse et assurée ; réplique 3 (Daichi) sur scène, charismatique ; réplique 4 (Daichi) sur scène, posé ; réplique 5 (Daichi) sur scène, doux, insidieux. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Gerard: Pour vous parler de l’agilité à l’échelle… le meilleur coach du groupe Hegemon !
Daichi: L’agilité, ce n’est pas un processus. C’est la confiance.
Daichi: Un bon Scrum Master réussit quand on n’a plus besoin de lui.
Daichi: On m’a appris qu’un Scrum Master protège son équipe. C’est vrai.
Daichi: Mais une équipe qu’on ne voit pas… on ne peut pas l’aider.
```
</details>

Répliques : S2E01-084, S2E01-085, S2E01-086, S2E01-087, S2E01-088

## Scène 47 — plans 39, 40 — Multi-speaker

| Nom | Voix |
|---|---|
| Daichi | Algieba |
| Sofia | Zephyr |

**Bloc 1 — Daichi** (Algieba) — Style : *sur scène, doux, insidieux*  
`Mais une équipe qu’on ne voit pas… on ne peut pas l’aider.`

**Bloc 2 — Sofia** (Zephyr) — Style : *en chuchotant, stupéfaite*  
`Renne… C’est ta phrase. Mot pour mot.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Daichi : homme de 32 ans, coach charismatique, voix chaleureuse, douce et assurée, mais froide au fond. Sofia : femme de 30 ans, Product Owner débordée, débit rapide, énergique. Jeu : réplique 1 (Daichi) sur scène, doux, insidieux ; réplique 2 (Sofia) en chuchotant, stupéfaite. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Daichi: Mais une équipe qu’on ne voit pas… on ne peut pas l’aider.
Sofia: Renne… C’est ta phrase. Mot pour mot.
```
</details>

Répliques : S2E01-088, S2E01-089

## Scène 48 — plans 40, 41 — Multi-speaker

| Nom | Voix |
|---|---|
| Sofia | Zephyr |
| Kevin | Puck |

**Bloc 1 — Sofia** (Zephyr) — Style : *en chuchotant, stupéfaite*  
`Renne… C’est ta phrase. Mot pour mot.`

**Bloc 2 — Kevin** (Puck) — Style : *en chuchotant, admiratif, sans comprendre*  
`Il est génial… Il parle exactement comme vous, monsieur Takeda !`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Sofia : femme de 30 ans, Product Owner débordée, débit rapide, énergique. Kevin : stagiaire de 22 ans, voix jeune, nerveuse et sincère. Jeu : réplique 1 (Sofia) en chuchotant, stupéfaite ; réplique 2 (Kevin) en chuchotant, admiratif, sans comprendre. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Sofia: Renne… C’est ta phrase. Mot pour mot.
Kevin: Il est génial… Il parle exactement comme vous, monsieur Takeda !
```
</details>

Répliques : S2E01-089, S2E01-090

## Scène 49 — plans 41 — Multi-speaker

| Nom | Voix |
|---|---|
| Kevin | Puck |
| Marco | Rasalgethi |

**Bloc 1 — Kevin** (Puck) — Style : *en chuchotant, admiratif, sans comprendre*  
`Il est génial… Il parle exactement comme vous, monsieur Takeda !`

**Bloc 2 — Marco** (Rasalgethi) — Style : *en chuchotant, il lui donne un coup de coude*  
`Chut, Kevin.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Kevin : stagiaire de 22 ans, voix jeune, nerveuse et sincère. Marco : homme de 55 ans, testeur vétéran blasé et ironique, voix fatiguée. Jeu : réplique 1 (Kevin) en chuchotant, admiratif, sans comprendre ; réplique 2 (Marco) en chuchotant, il lui donne un coup de coude. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Kevin: Il est génial… Il parle exactement comme vous, monsieur Takeda !
Marco: Chut, Kevin.
```
</details>

Répliques : S2E01-090, S2E01-091

## Scène 50 — plans 42 — Single-speaker

| Nom | Voix |
|---|---|
| Ren | Orus |

**Bloc 1 — Ren** (Orus) — Style : *pensée intérieure, voix intime, proche du micro, le visage fermé, tendu*  
`Mes mots. Ma façon de les dire. Ma façon de faire les pauses.`

**Bloc 2 — Ren** (Orus) — Style : *pensée intérieure, voix intime, proche du micro, il comprend, glacé*  
`Il n’y a qu’une personne au monde qui parle comme ça.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Ren : homme de 30 ans, voix posée, calme et déterminée, tension retenue. Jeu : réplique 1 (Ren) pensée intérieure, voix intime, proche du micro, le visage fermé, tendu ; réplique 2 (Ren) pensée intérieure, voix intime, proche du micro, il comprend, glacé. Marque un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Ren: Mes mots. Ma façon de les dire. Ma façon de faire les pauses.
Ren: Il n’y a qu’une personne au monde qui parle comme ça.
```
</details>

Répliques : S2E01-092, S2E01-093

## Scène 51 — plans 43, 44 — Multi-speaker

| Nom | Voix |
|---|---|
| Daichi | Algieba |
| Jo | Umbriel |

**Bloc 1 — Daichi** (Algieba) — Style : *sur scène, chaleureux mais froid*  
`Et chez Hegemon, la confiance… se mesure. Chaque jour. Pour chacun d’entre vous.`

**Bloc 2 — Daichi** (Algieba) — Style : *sur scène, un sourire*  
`Ce que l’on mesure, on peut le protéger.`

**Bloc 3 — Jo** (Umbriel) — Style : *en chuchotant, sourcils froncés*  
`La confiance se mesure.  Voilà à quoi servent les sondes.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Daichi : homme de 32 ans, coach charismatique, voix chaleureuse, douce et assurée, mais froide au fond. Jo : administrateur système de nuit, voix décontractée, amusée, un peu mystérieuse. Jeu : réplique 1 (Daichi) sur scène, chaleureux mais froid ; réplique 2 (Daichi) sur scène, un sourire ; réplique 3 (Jo) en chuchotant, sourcils froncés. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Daichi: Et chez Hegemon, la confiance… se mesure. Chaque jour. Pour chacun d’entre vous.
Daichi: Ce que l’on mesure, on peut le protéger.
Jo: La confiance se mesure.  Voilà à quoi servent les sondes.
```
</details>

Répliques : S2E01-094, S2E01-095, S2E01-096

## Scène 52 — plans 45 — Single-speaker

| Nom | Voix |
|---|---|
| Narrateur | Charon |

**Bloc 1 — Narrateur** (Charon) — Style : *voix off, narrée, posée*  
`Il traverse la salle. Il ne serre aucune main.`

**Bloc 2 — Narrateur** (Charon) — Style : *voix off, narrée, posée*  
`Il s’arrête devant une seule personne.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Narrateur : narrateur de bande-annonce d'anime, voix grave, dramatique. Jeu : réplique 1 (Narrateur) voix off, narrée, posée ; réplique 2 (Narrateur) voix off, narrée, posée. Marque un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Narrateur: Il traverse la salle. Il ne serre aucune main.
Narrateur: Il s’arrête devant une seule personne.
```
</details>

Répliques : S2E01-097, S2E01-098

## Scène 53 — plans 46, 47 — Multi-speaker

| Nom | Voix |
|---|---|
| Daichi | Algieba |
| Ren | Orus |

**Bloc 1 — Daichi** (Algieba) — Style : *doucement, sourire chaleureux, regard froid*  
`Ça fait longtemps, Renne.`

**Bloc 2 — Ren** (Orus) — Style : *en chuchotant, sous le choc*  
`Daichi…`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Daichi : homme de 32 ans, coach charismatique, voix chaleureuse, douce et assurée, mais froide au fond. Ren : homme de 30 ans, voix posée, calme et déterminée, tension retenue. Jeu : réplique 1 (Daichi) doucement, sourire chaleureux, regard froid ; réplique 2 (Ren) en chuchotant, sous le choc. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Daichi: Ça fait longtemps, Renne.
Ren: Daichi…
```
</details>

Répliques : S2E01-099, S2E01-100

## Scène 54 — plans 49, 50 — Multi-speaker

| Nom | Voix |
|---|---|
| Ren | Orus |
| Daichi | Algieba |

**Bloc 1 — Ren** (Orus) — Style : *la voix serrée*  
`Qu’est-ce que tu fais ici, Daichi ?`

**Bloc 2 — Daichi** (Algieba) — Style : *doux, souriant*  
`Mon travail. Le même que le tien. Juste… en plus grand.`

**Bloc 3 — Daichi** (Algieba) — Style : *affectueux, un peu condescendant*  
`Tu n’as pas changé. Toujours debout au fond de la salle.`

**Bloc 4 — Daichi** (Algieba) — Style : *voix off, narrée, posée, chaleureux, un peu condescendant*  
`Tu as bien travaillé ici. Vraiment.`

**Bloc 5 — Daichi** (Algieba) — Style : *voix off, narrée, posée, calme, menaçant*  
`Maintenant, on va le faire à grande échelle. À ma façon.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Ren : homme de 30 ans, voix posée, calme et déterminée, tension retenue. Daichi : homme de 32 ans, coach charismatique, voix chaleureuse, douce et assurée, mais froide au fond. Jeu : réplique 1 (Ren) la voix serrée ; réplique 2 (Daichi) doux, souriant ; réplique 3 (Daichi) affectueux, un peu condescendant ; réplique 4 (Daichi) voix off, narrée, posée, chaleureux, un peu condescendant ; réplique 5 (Daichi) voix off, narrée, posée, calme, menaçant. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Ren: Qu’est-ce que tu fais ici, Daichi ?
Daichi: Mon travail. Le même que le tien. Juste… en plus grand.
Daichi: Tu n’as pas changé. Toujours debout au fond de la salle.
Daichi: Tu as bien travaillé ici. Vraiment.
Daichi: Maintenant, on va le faire à grande échelle. À ma façon.
```
</details>

Répliques : S2E01-101, S2E01-102, S2E01-103, S2E01-104, S2E01-105

## Scène 55 — plans 51 — Multi-speaker

| Nom | Voix |
|---|---|
| Sofia | Zephyr |
| Ren | Orus |

**Bloc 1 — Sofia** (Zephyr) — Style : *inquiète, doucement*  
`Renne… Tu le connais ?`

**Bloc 2 — Ren** (Orus) — Style : *le regard lointain*  
`C’était mon meilleur ami.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Sofia : femme de 30 ans, Product Owner débordée, débit rapide, énergique. Ren : homme de 30 ans, voix posée, calme et déterminée, tension retenue. Jeu : réplique 1 (Sofia) inquiète, doucement ; réplique 2 (Ren) le regard lointain. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Sofia: Renne… Tu le connais ?
Ren: C’était mon meilleur ami.
```
</details>

Répliques : S2E01-106, S2E01-107

## Scène 56 — plans 51, 52 — Multi-speaker

| Nom | Voix |
|---|---|
| Ren | Orus |
| Jo | Umbriel |

**Bloc 1 — Ren** (Orus) — Style : *le regard lointain*  
`C’était mon meilleur ami.`

**Bloc 2 — Jo** (Umbriel) — Style : *sourcil levé*  
`C’était  ?`

**Bloc 3 — Ren** (Orus) — Style : *après un long silence*  
`…Je ne sais plus.`

**Bloc 4 — Ren** (Orus) — Style : *pensée intérieure, voix intime, proche du micro, intime*  
`Un an que je n’avais plus peur.`

**Bloc 5 — Ren** (Orus) — Style : *pensée intérieure, voix intime, proche du micro, troublé*  
`Et il a suffi d’une poignée de main.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Ren : homme de 30 ans, voix posée, calme et déterminée, tension retenue. Jo : administrateur système de nuit, voix décontractée, amusée, un peu mystérieuse. Jeu : réplique 1 (Ren) le regard lointain ; réplique 2 (Jo) sourcil levé ; réplique 3 (Ren) après un long silence ; réplique 4 (Ren) pensée intérieure, voix intime, proche du micro, intime ; réplique 5 (Ren) pensée intérieure, voix intime, proche du micro, troublé. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Ren: C’était mon meilleur ami.
Jo: C’était  ?
Ren: …Je ne sais plus.
Ren: Un an que je n’avais plus peur.
Ren: Et il a suffi d’une poignée de main.
```
</details>

Répliques : S2E01-107, S2E01-108, S2E01-109, S2E01-110, S2E01-111

## Scène 57 — plans 52, 53, 54 — Multi-speaker

| Nom | Voix |
|---|---|
| Narrateur | Charon |
| MonsieurH | Alnilam |

**Bloc 1 — Narrateur** (Charon) — Style : *voix off, narrée, posée, grave*  
`Sur l’écran du hall, l’équipe pilote est toujours vingt-troisième. Mais ce soir, ce n’est pas le classement qui inquiète Renne.`

**Bloc 2 — Narrateur** (Charon) — Style : *voix off, narrée, posée*  
`Prochain épisode :  L’indice .`

**Bloc 3 — MonsieurH** (Alnilam) — Style : *voix grave, très calme*  
`Alors, monsieur Mori ? Il vous a reconnu ?`

**Bloc 4 — MonsieurH** (Alnilam) — Style : *très calme, satisfait*  
`Bien. Les gens résistent aux étrangers. Jamais à leurs amis.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Narrateur : narrateur de bande-annonce d'anime, voix grave, dramatique. MonsieurH : président sans visage, homme de 70 ans, voix grave, très calme, lente et glaçante. Jeu : réplique 1 (Narrateur) voix off, narrée, posée, grave ; réplique 2 (Narrateur) voix off, narrée, posée ; réplique 3 (MonsieurH) voix grave, très calme ; réplique 4 (MonsieurH) très calme, satisfait. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Narrateur: Sur l’écran du hall, l’équipe pilote est toujours vingt-troisième. Mais ce soir, ce n’est pas le classement qui inquiète Renne.
Narrateur: Prochain épisode :  L’indice .
MonsieurH: Alors, monsieur Mori ? Il vous a reconnu ?
MonsieurH: Bien. Les gens résistent aux étrangers. Jamais à leurs amis.
```
</details>

Répliques : S2E01-112, S2E01-113, S2E01-114, S2E01-116

## Scène 58 — plans 54 — Single-speaker

| Nom | Voix |
|---|---|
| Daichi | Algieba |

**Bloc 1 — Daichi** (Algieba) — Style : *voix off, narrée, posée, au téléphone, posé*  
`Il m’a reconnu.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Daichi : homme de 32 ans, coach charismatique, voix chaleureuse, douce et assurée, mais froide au fond. Jeu : réplique 1 (Daichi) voix off, narrée, posée, au téléphone, posé. Marque un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Daichi: Il m’a reconnu.
```
</details>

Répliques : S2E01-115
