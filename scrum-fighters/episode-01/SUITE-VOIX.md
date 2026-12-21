# Suite : génération et intégration des voix (épisode 1)

État : les 72 voix sont dans `voix/` et intégrées au montage. Pour refaire une prise : voir l'étape 3.

Important : `gemini-3.8-flash-tts` lit la consigne de style à voix haute. Le script utilise donc `gemini-2.5-flash-preview-tts` puis `gemini-3.1-flash-tts-preview` (format « Say …: "réplique" »). Le niveau gratuit accorde environ 10 requêtes par jour et par modèle, réinitialisées à minuit heure du Pacifique (8 h UTC).

1. Vérifier que `GEMINI_API_KEY` est définie (ne jamais l'afficher).
2. `python3 tools/gen_voices.py` génère les voix manquantes et s'arrête proprement quand les quotas sont épuisés. Relancer le lendemain.
3. Pour refaire une prise ratée : `python3 tools/gen_voices.py --redo E01-0XX`.
4. Intégration (déjà en place) : `node tools/render_long.js . --audio` reconstruit `voix/voices.js`, cale chaque réplique sur la durée de son WAV, mixe les voix (normalisées par type ; les pensées sortent environ 8 dB plus bas du TTS), applique le ducking de la musique (−10 dB) un limiteur par voix contre les pics de souffle, et un limiteur final (environ −16 LUFS, crête vraie < −1 dBFS), puis écrit `audio-long.m4a`.
5. Rendu de contrôle : `node tools/render_long.js . scrum-fighters-episode-01-long.mp4`.
6. Version YouTube en 1080p : `node tools/render_long.js . scrum-fighters-episode-01-long-1080p.mp4 --hd` (environ 6,5 Mbit/s pour rester sous la limite d'envoi de 400 Mio). Ne pas la commiter (plus de 100 Mo) : l'envoyer directement.
