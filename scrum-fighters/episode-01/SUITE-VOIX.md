# Suite : génération et intégration des voix (épisode 1)

État : 17 voix sur 72 dans `voix/` (venues d'AI Studio). Il reste 55 répliques, listées dans `voix-restantes.json`.

1. Vérifier que `GEMINI_API_KEY` est définie (ne jamais l'afficher).
2. `python3 tools/gen_voices.py --list-models`, pour vérifier que le modèle TTS existe (par défaut gemini-3.8-flash-tts).
3. `python3 tools/gen_voices.py --only E01-023`, pour faire un test et écouter.
4. `python3 tools/gen_voices.py`, pour générer les 54 autres (le script reprend où il s'est arrêté).
5. Intégrer au montage : durée de chaque réplique = durée du WAV, ducking de la musique, normalisation des niveaux (les pensées sont environ 8 dB plus faibles), puis un rendu de contrôle.
6. Faire la version YouTube en 1080p (environ 8 à 12 Mbit/s), sans la commiter (fichier de plus de 100 Mo), et l'envoyer directement.
