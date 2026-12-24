# Retouches d'images : épisodes 5, 6 et 7 (vérification du 24/12)

Aucun bras ni main en trop trouvé. Cinq incohérences d'une image à l'autre.

Pour que Gemini ne transforme pas les personnages : joins TOUJOURS l'image à corriger + l'extrait de référence indiqué (dossier `references-retouches/`), et commence le message par :
« Première image : l'image à corriger. Image(s) suivante(s) : références des personnages, à respecter exactement (visage, coiffure, tenue, couleurs). Ne modifie rien d'autre que ce qui est demandé. »

## Épisode 5, image 05 — Ren au sol, dos contre le canapé (plan à 0:46)
Défaut : juste avant (images 03 et 04), Ren porte un pull bleu marine foncé à col rond ; ici il est en chemise blanche.

Joindre : `05_Ren_au_sol_dos_contre.png` + `ep05-img05-ref-Ren-pull-bleu-marine.jpg`

Prompt :
Corrige cette image en gardant exactement le même style anime des années 90, le même cadrage 16:9, le même salon sombre, le même canapé, la même lumière bleutée qui passe entre les rideaux et la même pose : Ren assis par terre, dos contre le canapé, les deux mains sur le visage, genoux repliés. Change uniquement sa tenue : il porte le même pull bleu marine foncé à col rond que sur l'image de référence (pas de chemise blanche), et son pantalon sombre. Exactement deux bras et deux mains. Aucun texte, aucun autre personnage.

## Épisode 5, image 20 — Ren tend la main vers la clé USB (plan à 4:46)
Défaut : dans l'image 18 (Ren et Jo marchent, juste avant), Ren porte une veste de survêtement bleu marine zippée ; ici sa manche est une manche de costume avec boutons et poignet de chemise blanche.

Joindre : `20_Ren_tend_la_main_et.png` + `ep05-img20-ref-Ren-veste-survetement.jpg` + `ep05-img20-ref-main-Jo-cle-USB.jpg`

Prompt :
Corrige cette image en gardant exactement le même style anime des années 90, le même cadrage 16:9, la même lumière orangée de réverbère et le même geste : à gauche, la main de Ren qui s'approche ; à droite, la main ouverte de Jo, manche de sweat à capuche noir, qui tient la clé USB argentée. Change uniquement la manche de Ren : c'est la manche d'une veste de survêtement bleu marine zippée, sans boutons, sans poignet de chemise visible. Exactement deux mains en tout. Aucun texte.

## Épisode 6, image 31 — Jo projette les preuves (plans à 7:28 et 7:45)
Défaut : autour de la table, dans les images 28 et 29, l'ordre est (de gauche à droite) Marco, Sofia, Ren, Yuki, Jo. Ici Ren est au bout à gauche et Marco à sa place.

Joindre : `31_Jo_projette_preuves.png` + `ep06-img31-ref-ordre-Marco-Sofia-Ren-Yuki.jpg`

Prompt :
Corrige cette image en gardant exactement le même style anime des années 90, le même cadrage 16:9, la même salle sombre éclairée par l'écran de projection et Jo au premier plan à droite devant son ordinateur portable. Les quatre personnes assises côte à côte sur la gauche sont, de gauche à droite : Marco (cheveux gris, barbe, gilet noir sur chemise bleu clair), Sofia (queue de cheval brune, gilet beige), Ren (cheveux noirs en bataille, veste bleu marine, chemise grise), Yuki (cheveux noirs au carré, sweat vert, casque autour du cou). Mêmes visages et mêmes tenues que sur l'image de référence. Chacun a exactement deux bras. Aucun texte.

## Épisode 7, image 54 — Tout le Codir sursaute (plan à 11:03, 5 s) — facultatif
Défaut : dans l'image 50, juste avant, toute l'équipe (Ren, Sofia, Marco, Yuki, Jo, Kevin) est debout au fond de la salle ; ici on ne voit que Ren et une autre personne.

Joindre : `54_Tout_le_Codir_sursaute.png` + `ep07-img50-54-ref-equipe-complete.jpg`

Prompt :
Corrige cette image en gardant exactement le même style anime des années 90, le même cadrage 16:9, la même salle du Codir de nuit, la même table et les mêmes directeurs qui sursautent, Gérard au pupitre au fond. Au fond à droite, debout contre le mur, toute l'équipe, exactement comme sur l'image de référence : Ren (veste bleu marine), Sofia (gilet beige), Marco (gilet noir), Yuki (sweat vert), Jo (sweat noir), Kevin (chemise bleu clair, lunettes). Ils restent calmes, ils ne sursautent pas. Aucun texte.

## Épisode 7, image 50 — Les directeurs se tournent lentement vers Gérard (plan à 10:27)
Défaut : au fond à droite, le « Marco » est un homme jeune aux cheveux noirs (Marco a les cheveux gris et une barbe grise), et Kevin porte un pull noir au lieu de sa chemise bleu clair.

Joindre : `50_Les_directeurs_se_tournent_lentement.png` + `ep07-img50-54-ref-equipe-complete.jpg`

Prompt :
Corrige cette image en gardant exactement le même style anime des années 90, le même cadrage 16:9, la même salle du Codir de nuit, Gérard au pupitre au fond, les mêmes directeurs assis autour de la table et Ren debout à gauche. Corrige uniquement l'équipe debout au fond à droite, pour qu'elle soit exactement comme sur l'image de référence : Sofia (queue de cheval brune, gilet beige), Marco (cheveux gris, barbe grise, gilet noir sur chemise bleu clair), Yuki (cheveux noirs au carré, sweat vert, casque autour du cou), Jo (cheveux noirs en bataille, sweat à capuche noir, badge), Kevin (cheveux châtain clair, lunettes rondes, chemise bleu clair, badge). Chacun a exactement deux bras. Aucun texte.
