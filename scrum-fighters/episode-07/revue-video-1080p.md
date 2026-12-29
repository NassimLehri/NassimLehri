# Épisode 7 « Le Sprint Ultime » : revue de la vidéo 1080p (29 décembre)

Vidéo : `scrum-fighters-episode-07-1080p.mp4` (non versionnée), 13 min 02, 1920×1080, 373 Mio, 81 plans, 94 voix Gemini posées.

## Contrôles passés
- Voix : 94/94 en Gemini, aucune tronquée (transcription des 16 nouvelles), bon personnage partout ; « Renne » prononcé correctement (une fois entendu « reine », proche).
- Bulles : texte qui s'écrit au rythme de la voix, rien de coupé une fois écrit, bulles dans le cadre.
- Niveaux : −16,2 LUFS intégré, plage 11,7 LU, limiteur à −5,2 dB au plus : homogène, voix audibles sur la musique.
- Effets : chaque plan (hors écrans noirs et VS) a un effet visuel et un bruitage ; les 32 ajoutés aujourd'hui s'affichent (rayons, lueurs, tunnel, battements de cœur, vitesse…).

## Correctifs proposés (petits, non appliqués)
1. Plan 6 (tableau blanc) : la phrase « Cette nuit, personne ne se bat seul. » passe sur deux lignes et des traits du dessin dépassent à droite du cadre blanc : élargir un peu le cadre du texte.
2. Plan 40 (Codir, l'équipe entre) : la bulle de Sofia cache le début de « CLAC ! » : déplacer l'onomatopée vers la droite.
3. Plan 55 (« ASSEZ ! ») : « BAM ! » recouvre le libellé « JAUGE DE GÉRARD » : remonter l'onomatopée ou la jauge.
4. Plans 38 et 52 : le pourcentage de la jauge de Gérard, gris sur le bois, se lit mal : l'éclaircir ou lui donner un contour.
5. Durée 13 min 02 : rien à faire pour la saison 1 (la cible de 11 min vaut pour la saison 2).

## Correctifs appliqués (29 décembre)
1. Plan 6 : cadre du texte du tableau élargi (u 0,19 → 0,52, v 0,36 → 0,64) : la phrase tient sur une ligne, plus aucun trait qui dépasse.
2. Plan 40 : « CLAC ! » déplacé à droite, au-dessus de la porte (x 0,74, y 0,3), hors de la bulle de Sofia.
3. Plan 55 : « BAM ! » remonté (y 0,58), au-dessus de la jauge.
4. Jauges : libellé et pourcentage cernés de noir (moteur `montage.js`), lisibles sur le bois.
Vidéo 1080p refaite après ces correctifs.

## Revue du second rendu (29 décembre)
Vidéo refaite : 13 min 02 (782,5 s), 1920×1080, 391 Mo, 81 plans, 94 voix Gemini.
- Les 4 correctifs sont visibles dans la vidéo : tableau du plan 6, « CLAC ! » à droite au plan 40, « BAM ! » au-dessus de la jauge au plan 55, jauges cernées de noir.
- Niveaux inchangés : −16,2 LUFS intégré, plage 11,7 LU.
- Planche de 16 images réparties sur l'épisode : bulles dans le cadre, effets présents (éclair, vitesse, onomatopées, ondes, jauges, étiquettes d'écran).
- Point restant (image, non bloquant pour les Shorts) : plan 72 (image 70, le toit au coucher du soleil, vers 11:40), Yuki est en short, jambes nues, alors qu'elle est toujours en jean. Retouche à prévoir si tu veux la corriger avant publication.

## Image 70 corrigée (29 décembre)
Yuki est en jean : image retouchée installée **et calques régénérés** (`images/layers/70_fg.png`, `70_bg.jpg`, sinon l'ancienne image reste affichée). Vérifié par instantanés à 11:33 et 11:41. Troisième rendu 1080p lancé ensuite.

Troisième rendu 1080p vérifié (29 décembre) : 13:02, 1920x1080, −16,2 LUFS, LRA 11,7 ; 20 images contrôlées, Yuki en jean à 11:33 et 11:41, effets présents. Version à publier.
