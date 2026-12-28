# Scrum Fighters : consignes de l'utilisateur

- Répondre en français.
- **Vidéos et Shorts : aucun rendu d'épisode (720p ou 1080p) ni de Short tant que toutes les répliques de cet épisode ne sont pas en voix Gemini / AI Studio** (manifest `voix/manifest.json` : `model` commençant par `gemini` ou `aistudio`). On peut préparer le reste (calques, miniature, couvertures, textes) et vérifier par instantanés (`--snap`).
- Ne rien changer à l'épisode 1 (publié).
- « Ren » se prononce « Renne » : l'écrire « Renne » dans les textes envoyés à la synthèse vocale.
- Noms de fichiers de publication et des Shorts préfixés par `episode-NN-` (sauf la vidéo d'épisode, déjà numérotée).
- Les vidéos `*-1080p.mp4` ne sont pas versionnées.
- **Saisons 2 et suivantes** : préciser la saison dans le nom de **tous** les fichiers de publication (vidéo, Shorts, miniatures, couvertures, textes) avec `sN-` : vidéo `scrum-fighters-s2-episode-01-1080p.mp4`, Short `s2-episode-01-short-01-nom.mp4`, miniature `s2-episode-01-miniature.jpg`, couverture `s2-episode-01-miniature-short-01.jpg`, publication `s2-episode-01-publication.md`. La saison 1 garde ses noms actuels.
- **Montage des épisodes (saison 2 comprise)** : partir du moteur des épisodes précédents (`scrum-fighters/tools/moteur/` : montage.js, render_long.js, audio_long.py, layers.py, montage.html) et **ne pas oublier les effets** dans `shots.js`, comme aux épisodes 2 à 7 : effets visuels (`fx` : pluie, rayons de soleil, vitesse, tunnel, ondes, battements de cœur, auras, écrans VS, glint…) et bruitages (`sfx`, `whoosh`, `glass`…), choisis plan par plan selon le script.
- **Durée des épisodes (saison 2 et suivantes) : viser environ 11 minutes** avec de vraies voix (≈ 110 à 120 répliques sur ≈ 50 à 55 plans). Estimer la durée dès l'écriture du script et des `shots.js` (voix manquantes simulées à ≈ 72 % de l'estimation d'après la longueur du texte), et ajouter des scènes plutôt que d'étirer les plans si l'épisode est trop court.
- **Pratiques agiles dans les scripts (toutes les saisons)** : ne pas se limiter à Scrum, mettre aussi en scène des pratiques Kanban (limites de travail en cours, tableau visuel, flux), lean (gemba, chaîne de valeur, délai client, andon, kaizen) et no estimate (compter ce qui est terminé, prévoir par le débit), par des scènes plutôt que des cours.
