# Saison 2, bonus 1 : scènes à deux voix pour AI Studio (9 scènes, 50 répliques à faire)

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

## Scène 1 — plans 1, 2 — Multi-speaker

*La plante sur le rebord de la fenêtre, coucher de soleil / Le groupe devant la baie vitrée, ciel orange*

| Nom | Voix |
|---|---|
| Narrateur | Charon |
| Jo | Umbriel |

**Bloc 1 — Narrateur** (Charon) — Style : *voix off, narrée, posée*  
`Six mois après la chute de Monsieur H.`

**Bloc 2 — Narrateur** (Charon) — Style : *voix off, narrée, posée*  
`Un soir comme les autres. Ou presque.`

**Bloc 3 — Jo** (Umbriel) — Style : *voix off, narrée, posée*  
`Marco est parti à dix-huit heures pile. Le modèle à suivre.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : La plante sur le rebord de la fenêtre, coucher de soleil / Le groupe devant la baie vitrée, ciel orange. Narrateur : narrateur de bande-annonce d'anime, voix grave, dramatique. Jo : administrateur système de nuit, voix décontractée, amusée, un peu mystérieuse. Jeu : réplique 1 (Narrateur) voix off, narrée, posée ; réplique 2 (Narrateur) voix off, narrée, posée ; réplique 3 (Jo) voix off, narrée, posée. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Narrateur: Six mois après la chute de Monsieur H.
Narrateur: Un soir comme les autres. Ou presque.
Jo: Marco est parti à dix-huit heures pile. Le modèle à suivre.
```
</details>

Répliques : S2B01-001, S2B01-002, S2B01-003

## Scène 2 — plans 2, 3 — Multi-speaker

*Le groupe devant la baie vitrée, ciel orange / Le groupe dit au revoir devant l’immeuble, la nuit*

| Nom | Voix |
|---|---|
| Yuki | Leda |
| Jo | Umbriel |

**Bloc 1 — Yuki** (Leda) — Style : *naturel*  
`Demain, sur le toit, au lever du soleil. Tout le monde vient ?`

**Bloc 2 — Yuki** (Leda) — Style : *naturel*  
`À demain, vous deux ! Ne rangez pas toute la nuit !`

**Bloc 3 — Jo** (Umbriel) — Style : *en chuchotant*  
`Ranger. Bien sûr.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : Le groupe devant la baie vitrée, ciel orange / Le groupe dit au revoir devant l’immeuble, la nuit. Yuki : jeune femme de 24 ans, très timide, voix douce et hésitante. Jo : administrateur système de nuit, voix décontractée, amusée, un peu mystérieuse. Jeu : réplique 3 (Jo) en chuchotant. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Yuki: Demain, sur le toit, au lever du soleil. Tout le monde vient ?
Yuki: À demain, vous deux ! Ne rangez pas toute la nuit !
Jo: Ranger. Bien sûr.
```
</details>

Répliques : S2B01-004, S2B01-005, S2B01-006

## Scène 3 — plans 3, 4 — Multi-speaker

*Le groupe dit au revoir devant l’immeuble, la nuit / Sofia et Ren seuls devant la baie vitrée*

| Nom | Voix |
|---|---|
| Jo | Umbriel |
| Sofia | Zephyr |

**Bloc 1 — Jo** (Umbriel) — Style : *en chuchotant*  
`Ranger. Bien sûr.`

**Bloc 2 — Sofia** (Zephyr) — Style : *naturel*  
`Tu n’as rien dit de la soirée.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : Le groupe dit au revoir devant l’immeuble, la nuit / Sofia et Ren seuls devant la baie vitrée. Jo : administrateur système de nuit, voix décontractée, amusée, un peu mystérieuse. Sofia : femme de 30 ans, Product Owner débordée, débit rapide, énergique. Jeu : réplique 1 (Jo) en chuchotant. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Jo: Ranger. Bien sûr.
Sofia: Tu n’as rien dit de la soirée.
```
</details>

Répliques : S2B01-006, S2B01-007

## Scène 4 — plans 4, 5, 6, 7 — Multi-speaker

*Sofia et Ren seuls devant la baie vitrée / Le reflet de Sofia dans la vitre / Leurs mains sur le rebord, presque à se toucher / La rue animée, les lanternes allumées*

| Nom | Voix |
|---|---|
| Sofia | Zephyr |
| Ren | Orus |

**Bloc 1 — Sofia** (Zephyr) — Style : *naturel*  
`Tu n’as rien dit de la soirée.`

**Bloc 2 — Ren** (Orus) — Style : *naturel*  
`Je ne dis jamais grand-chose.`

**Bloc 3 — Sofia** (Zephyr) — Style : *naturel*  
`Non. D’habitude, tu écoutes. Ce soir, tu te taisais.`

**Bloc 4 — Ren** (Orus) — Style : *voix off, narrée, posée*  
`On m’a proposé un poste. À Lyon. Pour longtemps.`

**Bloc 5 — Sofia** (Zephyr) — Style : *pensée intérieure, voix intime, proche du micro*  
`Ne lui demande pas de rester. Surtout, ne lui demande pas.`

**Bloc 6 — Sofia** (Zephyr) — Style : *voix off, narrée, posée*  
`Et tu as répondu quoi ?`

**Bloc 7 — Ren** (Orus) — Style : *voix off, narrée, posée*  
`Rien. Je voulais d’abord en parler à quelqu’un.`

**Bloc 8 — Sofia** (Zephyr) — Style : *naturel*  
`Tu te souviens de mon premier mot pour toi ?`

**Bloc 9 — Ren** (Orus) — Style : *naturel*  
`Parfait. J’ai quatre cents exigences.`

**Bloc 10 — Sofia** (Zephyr) — Style : *amusée*  
`Toutes prioritaires.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : Sofia et Ren seuls devant la baie vitrée / Le reflet de Sofia dans la vitre / Leurs mains sur le rebord, presque à se toucher / La rue animée, les lanternes allumées. Sofia : femme de 30 ans, Product Owner débordée, débit rapide, énergique. Ren : homme de 30 ans, voix posée, calme et déterminée, tension retenue. Jeu : réplique 4 (Ren) voix off, narrée, posée ; réplique 5 (Sofia) pensée intérieure, voix intime, proche du micro ; réplique 6 (Sofia) voix off, narrée, posée ; réplique 7 (Ren) voix off, narrée, posée ; réplique 10 (Sofia) amusée. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Sofia: Tu n’as rien dit de la soirée.
Ren: Je ne dis jamais grand-chose.
Sofia: Non. D’habitude, tu écoutes. Ce soir, tu te taisais.
Ren: On m’a proposé un poste. À Lyon. Pour longtemps.
Sofia: Ne lui demande pas de rester. Surtout, ne lui demande pas.
Sofia: Et tu as répondu quoi ?
Ren: Rien. Je voulais d’abord en parler à quelqu’un.
Sofia: Tu te souviens de mon premier mot pour toi ?
Ren: Parfait. J’ai quatre cents exigences.
Sofia: Toutes prioritaires.
```
</details>

Répliques : S2B01-007, S2B01-008, S2B01-009, S2B01-010, S2B01-011, S2B01-012, S2B01-013, S2B01-014, S2B01-015, S2B01-016

## Scène 5 — plans 8, 9, 10, 11 — Multi-speaker

*Souvenir : Sofia débordée derrière ses piles de papier / Souvenir : Sofia glaciale, « Toi, peut-être ? » / La rue, cadrage serré sur Sofia / Souvenir : Sofia sort du bureau de Daichi, les mains tremblantes*

| Nom | Voix |
|---|---|
| Sofia | Zephyr |
| Ren | Orus |

**Bloc 1 — Sofia** (Zephyr) — Style : *voix off, narrée, posée, elle rit*  
`J’en étais fière, en plus.`

**Bloc 2 — Ren** (Orus) — Style : *voix off, narrée, posée*  
`Et la nuit de la grande panne, tu en as gardé combien ?`

**Bloc 3 — Sofia** (Zephyr) — Style : *voix off, narrée, posée*  
`Deux. La connexion et le paiement. Personne n’a réclamé le reste.`

**Bloc 4 — Sofia** (Zephyr) — Style : *voix off, narrée, posée*  
`Et puis il y a eu la rumeur. Je ne t’ai même pas posé la question.`

**Bloc 5 — Ren** (Orus) — Style : *voix off, narrée, posée*  
`Tu avais peur.`

**Bloc 6 — Sofia** (Zephyr) — Style : *voix off, narrée, posée*  
`Toi aussi. Et toi, tu demandais quand même.`

**Bloc 7 — Sofia** (Zephyr) — Style : *naturel*  
`Je ne l’ai jamais dit à personne. Moi aussi, j’ai failli partir.`

**Bloc 8 — Ren** (Orus) — Style : *naturel*  
`Quand ?`

**Bloc 9 — Sofia** (Zephyr) — Style : *voix off, narrée, posée*  
`Le soir où j’ai dit non à Hegemon. J’ai écrit ma lettre de démission.`

**Bloc 10 — Sofia** (Zephyr) — Style : *voix off, narrée, posée*  
`Trois lignes. Ma meilleure user story.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : Souvenir : Sofia débordée derrière ses piles de papier / Souvenir : Sofia glaciale, « Toi, peut-être ? » / La rue, cadrage serré sur Sofia / Souvenir : Sofia sort du bureau de Daichi, les mains tremblantes. Sofia : femme de 30 ans, Product Owner débordée, débit rapide, énergique. Ren : homme de 30 ans, voix posée, calme et déterminée, tension retenue. Jeu : réplique 1 (Sofia) voix off, narrée, posée, elle rit ; réplique 2 (Ren) voix off, narrée, posée ; réplique 3 (Sofia) voix off, narrée, posée ; réplique 4 (Sofia) voix off, narrée, posée ; réplique 5 (Ren) voix off, narrée, posée ; réplique 6 (Sofia) voix off, narrée, posée ; réplique 9 (Sofia) voix off, narrée, posée ; réplique 10 (Sofia) voix off, narrée, posée. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Sofia: J’en étais fière, en plus.
Ren: Et la nuit de la grande panne, tu en as gardé combien ?
Sofia: Deux. La connexion et le paiement. Personne n’a réclamé le reste.
Sofia: Et puis il y a eu la rumeur. Je ne t’ai même pas posé la question.
Ren: Tu avais peur.
Sofia: Toi aussi. Et toi, tu demandais quand même.
Sofia: Je ne l’ai jamais dit à personne. Moi aussi, j’ai failli partir.
Ren: Quand ?
Sofia: Le soir où j’ai dit non à Hegemon. J’ai écrit ma lettre de démission.
Sofia: Trois lignes. Ma meilleure user story.
```
</details>

Répliques : S2B01-017, S2B01-018, S2B01-019, S2B01-020, S2B01-021, S2B01-022, S2B01-023, S2B01-024, S2B01-025, S2B01-026

## Scène 6 — plans 11, 12 — Multi-speaker

*Souvenir : Sofia sort du bureau de Daichi, les mains tremblantes / Retour dans la rue, cadrage serré sur Ren qui écoute*

| Nom | Voix |
|---|---|
| Ren | Orus |
| Sofia | Zephyr |

**Bloc 1 — Ren** (Orus) — Style : *voix off, narrée, posée*  
`Pourquoi tu ne l’as pas envoyée ?`

**Bloc 2 — Sofia** (Zephyr) — Style : *voix off, narrée, posée*  
`Le lendemain matin, il y avait un café sur mon bureau. Encore chaud.`

**Bloc 3 — Sofia** (Zephyr) — Style : *voix off, narrée, posée*  
`Personne n’a jamais dit qui l’avait posé.`

**Bloc 4 — Sofia** (Zephyr) — Style : *voix off, narrée, posée, elle rit*  
`Jo dort, le matin.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : Souvenir : Sofia sort du bureau de Daichi, les mains tremblantes / Retour dans la rue, cadrage serré sur Ren qui écoute. Ren : homme de 30 ans, voix posée, calme et déterminée, tension retenue. Sofia : femme de 30 ans, Product Owner débordée, débit rapide, énergique. Jeu : réplique 1 (Ren) voix off, narrée, posée ; réplique 2 (Sofia) voix off, narrée, posée ; réplique 3 (Sofia) voix off, narrée, posée ; réplique 4 (Sofia) voix off, narrée, posée, elle rit. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Ren: Pourquoi tu ne l’as pas envoyée ?
Sofia: Le lendemain matin, il y avait un café sur mon bureau. Encore chaud.
Sofia: Personne n’a jamais dit qui l’avait posé.
Sofia: Jo dort, le matin.
```
</details>

Répliques : S2B01-027, S2B01-028, S2B01-029, S2B01-031

## Scène 7 — plans 12, 13, 14, 15 — Multi-speaker

*Retour dans la rue, cadrage serré sur Ren qui écoute / De dos, sur la passerelle / De face, Sofia rit / La balustrade, la ville illuminée derrière eux*

| Nom | Voix |
|---|---|
| Ren | Orus |
| Sofia | Zephyr |

**Bloc 1 — Ren** (Orus) — Style : *gêné*  
`Sûrement Jo.`

**Bloc 2 — Sofia** (Zephyr) — Style : *naturel*  
`Tu portes trop de choses à la fois. Une équipe, dix entreprises, et maintenant Lyon.`

**Bloc 3 — Ren** (Orus) — Style : *naturel*  
`Tu veux me fixer une limite de travail en cours ?`

**Bloc 4 — Sofia** (Zephyr) — Style : *naturel*  
`Une seule chose. Celle qui compte.`

**Bloc 5 — Sofia** (Zephyr) — Style : *naturel*  
`Il te faut combien de temps, pour décider ?`

**Bloc 6 — Ren** (Orus) — Style : *naturel*  
`Je ne fais pas d’estimation.`

**Bloc 7 — Sofia** (Zephyr) — Style : *elle rit*  
`J’aurais dû m’y attendre.`

**Bloc 8 — Ren** (Orus) — Style : *naturel*  
`Et si je me trompe ?`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : Retour dans la rue, cadrage serré sur Ren qui écoute / De dos, sur la passerelle / De face, Sofia rit / La balustrade, la ville illuminée derrière eux. Ren : homme de 30 ans, voix posée, calme et déterminée, tension retenue. Sofia : femme de 30 ans, Product Owner débordée, débit rapide, énergique. Jeu : réplique 1 (Ren) gêné ; réplique 7 (Sofia) elle rit. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Ren: Sûrement Jo.
Sofia: Tu portes trop de choses à la fois. Une équipe, dix entreprises, et maintenant Lyon.
Ren: Tu veux me fixer une limite de travail en cours ?
Sofia: Une seule chose. Celle qui compte.
Sofia: Il te faut combien de temps, pour décider ?
Ren: Je ne fais pas d’estimation.
Sofia: J’aurais dû m’y attendre.
Ren: Et si je me trompe ?
```
</details>

Répliques : S2B01-030, S2B01-032, S2B01-033, S2B01-034, S2B01-035, S2B01-036, S2B01-037, S2B01-038

## Scène 8 — plans 15, 16, 17 — Multi-speaker

*La balustrade, la ville illuminée derrière eux / La balustrade, cadrage serré sur Sofia / La balustrade, cadrage serré sur Ren*

| Nom | Voix |
|---|---|
| Ren | Orus |
| Sofia | Zephyr |

**Bloc 1 — Ren** (Orus) — Style : *naturel*  
`Et si je me trompe ?`

**Bloc 2 — Sofia** (Zephyr) — Style : *naturel*  
`Tu l’as dit cent fois à l’équipe. On essaie, on regarde, on ajuste.`

**Bloc 3 — Ren** (Orus) — Style : *naturel*  
`Toi, tu voudrais que je fasse quoi ?`

**Bloc 4 — Sofia** (Zephyr) — Style : *naturel*  
`Je ne répondrai pas à ta place. C’est toi qui m’as appris ça.`

**Bloc 5 — Sofia** (Zephyr) — Style : *pensée intérieure, voix intime, proche du micro*  
`Reste.`

**Bloc 6 — Ren** (Orus) — Style : *naturel*  
`Demain. Sur le toit. Tu auras ma réponse.`

**Bloc 7 — Sofia** (Zephyr) — Style : *naturel*  
`J’apporte les cafés ?`

**Bloc 8 — Ren** (Orus) — Style : *naturel*  
`Non. Les cafés, c’est moi.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : La balustrade, la ville illuminée derrière eux / La balustrade, cadrage serré sur Sofia / La balustrade, cadrage serré sur Ren. Ren : homme de 30 ans, voix posée, calme et déterminée, tension retenue. Sofia : femme de 30 ans, Product Owner débordée, débit rapide, énergique. Jeu : réplique 5 (Sofia) pensée intérieure, voix intime, proche du micro. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Ren: Et si je me trompe ?
Sofia: Tu l’as dit cent fois à l’équipe. On essaie, on regarde, on ajuste.
Ren: Toi, tu voudrais que je fasse quoi ?
Sofia: Je ne répondrai pas à ta place. C’est toi qui m’as appris ça.
Sofia: Reste.
Ren: Demain. Sur le toit. Tu auras ma réponse.
Sofia: J’apporte les cafés ?
Ren: Non. Les cafés, c’est moi.
```
</details>

Répliques : S2B01-038, S2B01-039, S2B01-040, S2B01-041, S2B01-042, S2B01-043, S2B01-044, S2B01-045

## Scène 9 — plans 18, 19, 20 — Multi-speaker

*Ren de dos, seul sur le toit, face à la ville / Souvenir : les cinq sur le muret, au coucher du soleil*

| Nom | Voix |
|---|---|
| Narrateur | Charon |
| Ren | Orus |

**Bloc 1 — Narrateur** (Charon) — Style : *voix off, narrée, posée*  
`Cette nuit-là, Renne n’est pas rentré chez lui.`

**Bloc 2 — Ren** (Orus) — Style : *pensée intérieure, voix intime, proche du micro*  
`J’ai toujours su quand partir. Personne ne m’a appris à rester.`

**Bloc 3 — Ren** (Orus) — Style : *pensée intérieure, voix intime, proche du micro*  
`Un Scrum Master réussit quand on n’a plus besoin de lui.`

**Bloc 4 — Ren** (Orus) — Style : *pensée intérieure, voix intime, proche du micro*  
`Mais un homme ? Il a peut-être le droit de rester sans être utile.`

**Bloc 5 — Narrateur** (Charon) — Style : *voix off, narrée, posée*  
`Le lendemain, il est arrivé le premier. Avec deux cafés.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : Ren de dos, seul sur le toit, face à la ville / Souvenir : les cinq sur le muret, au coucher du soleil. Narrateur : narrateur de bande-annonce d'anime, voix grave, dramatique. Ren : homme de 30 ans, voix posée, calme et déterminée, tension retenue. Jeu : réplique 1 (Narrateur) voix off, narrée, posée ; réplique 2 (Ren) pensée intérieure, voix intime, proche du micro ; réplique 3 (Ren) pensée intérieure, voix intime, proche du micro ; réplique 4 (Ren) pensée intérieure, voix intime, proche du micro ; réplique 5 (Narrateur) voix off, narrée, posée. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Narrateur: Cette nuit-là, Renne n’est pas rentré chez lui.
Ren: J’ai toujours su quand partir. Personne ne m’a appris à rester.
Ren: Un Scrum Master réussit quand on n’a plus besoin de lui.
Ren: Mais un homme ? Il a peut-être le droit de rester sans être utile.
Narrateur: Le lendemain, il est arrivé le premier. Avec deux cafés.
```
</details>

Répliques : S2B01-046, S2B01-047, S2B01-049, S2B01-050, S2B01-051
