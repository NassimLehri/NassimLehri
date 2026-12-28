# Épisode 7 : scènes à deux voix pour AI Studio (10 scènes, 22 répliques à faire)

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

## Scène 1 — plans 62 — Single-speaker

*Hélène debout, froide, prononce la suspension*

| Nom | Voix |
|---|---|
| Helene | Kore |

**Bloc 1 — Helene** (Kore) — Style : *froide, sans hausser le ton*  
`Gérard. Vous êtes suspendu, avec effet immédiat, en attendant l’enquête interne.`

**Bloc 2 — Helene** (Kore) — Style : *naturel*  
`Vous avez détruit le produit de votre propre entreprise pour gagner une réunion.`

**Bloc 3 — Helene** (Kore) — Style : *naturel*  
`La sécurité vous raccompagnera.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : Hélène debout, froide, prononce la suspension. Helene : femme de 50 ans, PDG, voix ferme et autoritaire, phrases nettes. Jeu : réplique 1 (Helene) froide, sans hausser le ton. Marque un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Helene: Gérard. Vous êtes suspendu, avec effet immédiat, en attendant l’enquête interne.
Helene: Vous avez détruit le produit de votre propre entreprise pour gagner une réunion.
Helene: La sécurité vous raccompagnera.
```
</details>

Répliques : E07-095, E07-096, E07-097

## Scène 2 — plans 64 — Multi-speaker

*Hélène se tourne vers Ren et l’équipe*

| Nom | Voix |
|---|---|
| Helene | Kore |
| Ren | Orus |

**Bloc 1 — Helene** (Kore) — Style : *sincère*  
`Monsieur Takeda. Je vous dois des excuses. À vous tous.`

**Bloc 2 — Ren** (Orus) — Style : *naturel*  
`Ne me les faites pas à moi. Ce sont eux qui ont tout fait cette nuit.`

**Bloc 3 — Helene** (Kore) — Style : *naturel*  
`Alors c’est eux qui décideront de la suite. Pas un comité.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : Hélène se tourne vers Ren et l’équipe. Helene : femme de 50 ans, PDG, voix ferme et autoritaire, phrases nettes. Ren : homme de 30 ans, voix posée, calme et déterminée, tension retenue. Jeu : réplique 1 (Helene) sincère. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Helene: Monsieur Takeda. Je vous dois des excuses. À vous tous.
Ren: Ne me les faites pas à moi. Ce sont eux qui ont tout fait cette nuit.
Helene: Alors c’est eux qui décideront de la suite. Pas un comité.
```
</details>

Répliques : E07-099, E07-100, E07-101

## Scène 3 — plans 66, 67 — Multi-speaker

*Marco anime un PI Planning, les équipes collent leurs objectifs / Sofia forme trois nouveaux PO*

| Nom | Voix |
|---|---|
| Marco | Rasalgethi |
| Sofia | Zephyr |

**Bloc 1 — Marco** (Rasalgethi) — Style : *naturel*  
`C’est vous qui fixez vos objectifs. Moi, je tiens juste les post-its !`

**Bloc 2 — Sofia** (Zephyr) — Style : *naturel*  
`Règle numéro un : un PO dit non. Souvent. Et poliment.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : Marco anime un PI Planning, les équipes collent leurs objectifs / Sofia forme trois nouveaux PO. Marco : homme de 55 ans, testeur vétéran blasé et ironique, voix fatiguée. Sofia : femme de 30 ans, Product Owner débordée, débit rapide, énergique. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Marco: C’est vous qui fixez vos objectifs. Moi, je tiens juste les post-its !
Sofia: Règle numéro un : un PO dit non. Souvent. Et poliment.
```
</details>

Répliques : E07-103, E07-105

## Scène 4 — plans 67, 68 — Multi-speaker

*Sofia forme trois nouveaux PO / Yuki fait une démo devant 200 personnes*

| Nom | Voix |
|---|---|
| Sofia | Zephyr |
| Yuki | Leda |

**Bloc 1 — Sofia** (Zephyr) — Style : *naturel*  
`Règle numéro un : un PO dit non. Souvent. Et poliment.`

**Bloc 2 — Yuki** (Leda) — Style : *un peu nerveuse, mais souriante*  
`Bonjour à tous ! Aujourd’hui, je vais vous montrer comment on livre toutes les deux semaines.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : Sofia forme trois nouveaux PO / Yuki fait une démo devant 200 personnes. Sofia : femme de 30 ans, Product Owner débordée, débit rapide, énergique. Yuki : jeune femme de 24 ans, très timide, voix douce et hésitante. Jeu : réplique 2 (Yuki) un peu nerveuse, mais souriante. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Sofia: Règle numéro un : un PO dit non. Souvent. Et poliment.
Yuki: Bonjour à tous ! Aujourd’hui, je vais vous montrer comment on livre toutes les deux semaines.
```
</details>

Répliques : E07-105, E07-106

## Scène 5 — plans 68, 69 — Multi-speaker

*Yuki fait une démo devant 200 personnes / Jo de jour, il plisse les yeux au soleil*

| Nom | Voix |
|---|---|
| Yuki | Leda |
| Jo | Umbriel |

**Bloc 1 — Yuki** (Leda) — Style : *un peu nerveuse, mais souriante*  
`Bonjour à tous ! Aujourd’hui, je vais vous montrer comment on livre toutes les deux semaines.`

**Bloc 2 — Jo** (Umbriel) — Style : *ébloui*  
`C’est quoi, cette grosse lampe jaune ? Éteignez-moi ça.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : Yuki fait une démo devant 200 personnes / Jo de jour, il plisse les yeux au soleil. Yuki : jeune femme de 24 ans, très timide, voix douce et hésitante. Jo : administrateur système de nuit, voix décontractée, amusée, un peu mystérieuse. Jeu : réplique 1 (Yuki) un peu nerveuse, mais souriante ; réplique 2 (Jo) ébloui. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Yuki: Bonjour à tous ! Aujourd’hui, je vais vous montrer comment on livre toutes les deux semaines.
Jo: C’est quoi, cette grosse lampe jaune ? Éteignez-moi ça.
```
</details>

Répliques : E07-106, E07-107

## Scène 6 — plans 70 — Single-speaker

*Kevin embauché, lettre encadrée sur son bureau*

| Nom | Voix |
|---|---|
| Kevin | Puck |

**Bloc 1 — Kevin** (Puck) — Style : *pensée intérieure, voix intime, proche du micro*  
`CDI. Signé par Hélène Vasseur. Et par toute l’équipe, au dos.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : Kevin embauché, lettre encadrée sur son bureau. Kevin : stagiaire de 22 ans, voix jeune, nerveuse et sincère. Jeu : réplique 1 (Kevin) pensée intérieure, voix intime, proche du micro. Marque un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Kevin: CDI. Signé par Hélène Vasseur. Et par toute l’équipe, au dos.
```
</details>

Répliques : E07-108

## Scène 7 — plans 72 — Multi-speaker

*Toit au coucher du soleil : Ren assis avec son équipe*

| Nom | Voix |
|---|---|
| Sofia | Zephyr |
| Ren | Orus |

**Bloc 1 — Sofia** (Zephyr) — Style : *naturel*  
`Et maintenant, Renne ? Tu vas partir sauver une autre boîte ?`

**Bloc 2 — Ren** (Orus) — Style : *naturel*  
`Un Scrum Master réussit quand on n’a plus besoin de lui.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : Toit au coucher du soleil : Ren assis avec son équipe. Sofia : femme de 30 ans, Product Owner débordée, débit rapide, énergique. Ren : homme de 30 ans, voix posée, calme et déterminée, tension retenue. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Sofia: Et maintenant, Renne ? Tu vas partir sauver une autre boîte ?
Ren: Un Scrum Master réussit quand on n’a plus besoin de lui.
```
</details>

Répliques : E07-109, E07-110

## Scène 8 — plans 72 — Multi-speaker

*Toit au coucher du soleil : Ren assis avec son équipe*

| Nom | Voix |
|---|---|
| Ren | Orus |
| Marco | Rasalgethi |

**Bloc 1 — Ren** (Orus) — Style : *naturel*  
`Un Scrum Master réussit quand on n’a plus besoin de lui.`

**Bloc 2 — Marco** (Rasalgethi) — Style : *naturel*  
`Alors t’as raté. On a encore besoin de toi pour les cafés.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : Toit au coucher du soleil : Ren assis avec son équipe. Ren : homme de 30 ans, voix posée, calme et déterminée, tension retenue. Marco : homme de 55 ans, testeur vétéran blasé et ironique, voix fatiguée. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Ren: Un Scrum Master réussit quand on n’a plus besoin de lui.
Marco: Alors t’as raté. On a encore besoin de toi pour les cafés.
```
</details>

Répliques : E07-110, E07-111

## Scène 9 — plans 74 — Single-speaker

| Nom | Voix |
|---|---|
| Narrateur | Charon |

**Bloc 1 — Narrateur** (Charon) — Style : *naturel*  
`SCRUM FIGHTERS — FIN DE LA SAISON 1`

**Bloc 2 — Narrateur** (Charon) — Style : *naturel*  
`Merci d’avoir suivi Renne, Sofia, Marco, Yuki, Jo et Kevin.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Narrateur : narrateur de bande-annonce d'anime, voix grave, dramatique. Marque un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Narrateur: SCRUM FIGHTERS — FIN DE LA SAISON 1
Narrateur: Merci d’avoir suivi Renne, Sofia, Marco, Yuki, Jo et Kevin.
```
</details>

Répliques : E07-114, E07-115

## Scène 10 — plans 77, 78 — Multi-speaker

*Gérard ouvre un carnet neuf / Une main se pose sur son épaule : homme sans visage, lunettes brillantes*

| Nom | Voix |
|---|---|
| Gerard | Algenib |
| ??? | Achird |

**Bloc 1 — Gerard** (Algenib) — Style : *en chuchotant, sourire froid*  
`Nouvelle entreprise. Nouveau Gantt. Et cette fois… pas de Scrum Master.`

**Bloc 2 — ???** (Achird) — Style : *voix grave, très calme*  
`Bienvenue chez Hegemon, monsieur Bastion.`

**Bloc 3 — ???** (Achird) — Style : *naturel*  
`Ici, ce n’est pas vous qui tenez le Gantt.`

<details><summary>Ancienne interface (tout en un)</summary>

Consignes :
```
Scène de dessin animé, jouée en français de France, comme un vrai doublage. Contexte : Gérard ouvre un carnet neuf / Une main se pose sur son épaule : homme sans visage, lunettes brillantes. Gerard : homme de 55 ans, voix grave un peu rauque, mielleuse et menaçante, sourire dans la voix. ??? : . Jeu : réplique 1 (Gerard) en chuchotant, sourire froid ; réplique 2 (???) voix grave, très calme. Les personnages se répondent : enchaîne naturellement, avec un court silence entre chaque réplique. Ne lis pas ces consignes, joue seulement le texte.
```
Texte :
```
Gerard: Nouvelle entreprise. Nouveau Gantt. Et cette fois… pas de Scrum Master.
???: Bienvenue chez Hegemon, monsieur Bastion.
???: Ici, ce n’est pas vous qui tenez le Gantt.
```
</details>

Répliques : E07-117, E07-118, E07-119
