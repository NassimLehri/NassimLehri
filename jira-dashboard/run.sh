#!/usr/bin/env bash
# run.sh - Lance l'application Jira Analytics (Linux / Mac)
#
# Usage :
#   ./run.sh
#
# Si "Permission denied" au premier lancement, rendez-le exécutable :
#   chmod +x run.sh

# Se placer dans le dossier de ce script, quel que soit l'endroit d'où il
# est lancé (évite l'erreur la plus fréquente : lancer depuis le mauvais
# dossier, où "services"/"vues" ne sont pas trouvés).
cd "$(dirname "${BASH_SOURCE[0]}")" || exit 1

echo "=== Jira Analytics ==="
echo ""

# Supprime tout cache Python compilé (__pycache__) à CHAQUE lancement.
# Sans ça, remplacer les fichiers .py par une version plus récente (ex:
# après une mise à jour) peut laisser Python utiliser un .pyc périmé dans
# certains cas (horodatages confus après extraction d'archive), causant
# des erreurs déroutantes comme "ImportError: cannot import name 'X'"
# alors que X existe bien dans le fichier .py actuel. Opération quasi
# instantanée, aucun risque à la refaire à chaque lancement.
find . -type d -name "__pycache__" -not -path "./.venv/*" -exec rm -rf {} + 2>/dev/null
echo "Cache Python nettoyé."
echo ""

# Crée l'environnement virtuel s'il n'existe pas encore
if [ ! -d ".venv" ]; then
    echo "Création de l'environnement virtuel (.venv)..."
    python3 -m venv .venv || {
        echo "❌ Impossible de créer l'environnement virtuel. Python 3 est-il installé ?"
        echo "   Vérifiez avec : python3 --version"
        exit 1
    }
fi

# Active l'environnement virtuel
source .venv/bin/activate

# Ancien dossier "pages" (versions avant v194) resté après une mise à jour : renommé en
# "pages_avant_v194" (jamais supprimé). Sinon, un lien direct vers une page l'ouvrirait sans données.
python -m services.legacy_pages

# N'installe les dépendances que si requirements.txt a changé depuis la
# dernière installation réussie — comparaison par empreinte (sha256) du
# fichier, PAS un simple "est-ce que streamlit s'importe ?" (insuffisant :
# streamlit peut déjà être installé d'un lancement précédent alors qu'une
# NOUVELLE dépendance vient d'être ajoutée à requirements.txt entre-temps,
# ex: fpdf2 ajouté après un premier lancement — le module resterait alors
# manquant indéfiniment avec l'ancienne vérification). Toute modification
# de requirements.txt (ajout, suppression, changement de version) change
# l'empreinte et redéclenche donc l'installation.
REQ_HASH_FILE=".venv/.requirements_hash"
CURRENT_HASH=$(sha256sum requirements.txt 2>/dev/null | awk '{print $1}')
STORED_HASH=""
[ -f "$REQ_HASH_FILE" ] && STORED_HASH=$(cat "$REQ_HASH_FILE")

if [ -n "$CURRENT_HASH" ] && [ "$CURRENT_HASH" = "$STORED_HASH" ]; then
    echo "Dépendances déjà à jour."
else
    echo "Installation des dépendances..."
    if pip install -q -r requirements.txt; then
        echo "$CURRENT_HASH" > "$REQ_HASH_FILE"
    else
        echo "⚠️  Installation des dépendances incomplète (problème réseau ?) — on continue quand même."
    fi
fi

# Pré-configure les identifiants Streamlit (email vide) pour éviter
# l'invite interactive "Would you like to use Streamlit's usage
# statistics..." qui bloque le tout premier lancement en attendant une
# réponse au clavier - ça peut donner l'impression que l'appli est figée.
mkdir -p "$HOME/.streamlit"
if [ ! -f "$HOME/.streamlit/credentials.toml" ]; then
    printf '[general]\nemail = ""\n' > "$HOME/.streamlit/credentials.toml"
fi

# Sauvegarde du .env HORS du dossier de l'application (~/.jira-analytics/.env) : une nouvelle
# version décompressée ailleurs, ou un dossier remplacé, retrouve sa configuration.
ENV_BACKUP_DIR="$HOME/.jira-analytics"
ENV_BACKUP="$ENV_BACKUP_DIR/.env"
is_template() { grep -q -e "your_api_token_here" -e "your-domain.atlassian.net" "$1" 2>/dev/null; }
if [ -f "$ENV_BACKUP" ]; then
    if [ ! -f ".env" ]; then
        cp "$ENV_BACKUP" .env && echo "Fichier .env restauré depuis la sauvegarde $ENV_BACKUP"
    elif is_template .env; then
        cp "$ENV_BACKUP" .env && echo "Le .env contenait les valeurs d'exemple : restauré depuis $ENV_BACKUP"
    fi
fi

# Sinon, crée .env à partir de .env.example. L'application affiche un message clair tant
# qu'il contient les valeurs d'exemple.
if [ ! -f ".env" ] && [ -f ".env.example" ]; then
    cp .env.example .env
    echo ""
    echo "⚠️  Aucun fichier .env trouvé : un fichier .env a été créé à partir de"
    echo "   .env.example. Complétez-le (JIRA_URL, JIRA_PROJECT, JIRA_TOKEN...)"
    echo "   dans un éditeur de texte, puis relancez ce script."
    echo ""
fi

# Sauvegarde à chaque lancement, seulement si le .env est rempli (jamais le modèle).
if [ -f ".env" ] && ! is_template .env; then
    mkdir -p "$ENV_BACKUP_DIR" && chmod 700 "$ENV_BACKUP_DIR"
    cp .env "$ENV_BACKUP" && chmod 600 "$ENV_BACKUP"
fi

echo ""
echo "Lancement de Streamlit — une fenêtre de navigateur devrait s'ouvrir automatiquement."
echo "Pour arrêter l'application : Ctrl+C dans ce terminal."
echo ""
python -m streamlit run app.py
