# Moteur de montage pour les épisodes 2 et suivants

Version du moteur de l'épisode 1 (avec voix) intégrant les retours des spectateurs de l'épisode 1.
L'épisode 1 lui-même reste tel qu'il a été publié.

- Fondu enchaîné de 0,35 s entre les plans, au lieu d'un passage par le noir à chaque coupe.
- Caméra en mouvement continu (plus d'arrêt à chaque coupe).
- Rendu à 30 images par seconde (au lieu de 24).
- Voix accélérées de 8 % sans changer la hauteur (`VOICE_SPEED` dans render_long.js), silences entre répliques un peu raccourcis.
- `CLIP=début,fin` : rendu d'un extrait seulement.

À copier dans chaque épisode lors de son montage avec les voix (montage.js à la racine, les deux autres dans tools/),
en reprenant les effets propres à l'épisode (ex. tableau blanc de l'épisode 7).
