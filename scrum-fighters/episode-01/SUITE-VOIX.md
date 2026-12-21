# Suite : génération et intégration des voix (épisode 1)

État : 37 voix sur 72 dans `voix/` (17 d'AI Studio, 20 générées par l'API). Il en reste 35 (E01-021 à E01-058).

Attention : les modèles gemini-3.8-flash-tts et gemini-3.8-flash-lite-tts lisent la consigne à voix haute. Utiliser gemini-3.1-flash-tts-preview (par défaut), gemini-2.5-flash-preview-tts ou gemini-2.5-pro-preview-tts. Le quota gratuit est d'environ 15 répliques par modèle et par jour : lancer `python3 tools/gen_voices.py --model <modèle>` avec chacun des trois.

Le montage est prêt : `python3 tools/voice_durations.py .` rogne les silences et écrit `voix/durees.js`, puis le rendu cale chaque réplique sur sa voix et baisse la musique pendant les dialogues.

1. Vérifier que `GEMINI_API_KEY` est définie (ne jamais l'afficher).
2. `python3 tools/gen_voices.py --list-models`, pour vérifier que le modèle TTS existe (par défaut gemini-3.8-flash-tts).
3. `python3 tools/gen_voices.py --only E01-023`, pour faire un test et écouter.
4. `python3 tools/gen_voices.py`, pour générer les 54 autres (le script reprend où il s'est arrêté).
5. Intégrer au montage : durée de chaque réplique = durée du WAV, ducking de la musique, normalisation des niveaux (les pensées sont environ 8 dB plus faibles), puis un rendu de contrôle.
6. Faire la version YouTube en 1080p (environ 8 à 12 Mbit/s), sans la commiter (fichier de plus de 100 Mo), et l'envoyer directement.
