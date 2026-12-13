@echo off
setlocal

REM run.bat - Lance l'application Jira Analytics (Windows)
REM
REM Usage : double-cliquez sur ce fichier, ou lancez-le depuis un terminal :
REM   run.bat

REM Se placer dans le dossier de ce script, quel que soit l'endroit d'ou
REM il est lance (evite l'erreur la plus frequente : lancer depuis le
REM mauvais dossier, ou "services"/"vues" ne sont pas trouves).
cd /d "%~dp0"

echo === Jira Analytics ===
echo.

REM Supprime tout cache Python compile (__pycache__) a CHAQUE lancement,
REM sauf dans .venv. Sans ca, remplacer les fichiers .py par une version
REM plus recente (ex: apres une mise a jour) peut laisser Python utiliser
REM un .pyc perime dans certains cas (horodatages confus apres extraction
REM d'archive), causant des erreurs deroutantes comme
REM "ImportError: cannot import name 'X'" alors que X existe bien dans le
REM fichier .py actuel. Operation quasi instantanee, aucun risque a la
REM refaire a chaque lancement.
for /f "delims=" %%d in ('dir /ad /b /s __pycache__ 2^>nul ^| findstr /v /i "\.venv"') do rd /s /q "%%d"
echo Cache Python nettoye.
echo.

REM Verifie que Python est installe et accessible
where python >nul 2>nul
if errorlevel 1 (
    echo ERREUR : Python n'est pas trouve dans le PATH.
    echo Installez Python depuis https://www.python.org/downloads/
    echo et cochez "Add Python to PATH" pendant l'installation.
    echo.
    pause
    exit /b 1
)

REM Cree l'environnement virtuel s'il n'existe pas encore
if not exist ".venv\" (
    echo Creation de l'environnement virtuel...
    python -m venv .venv
    if errorlevel 1 (
        echo ERREUR : impossible de creer l'environnement virtuel.
        pause
        exit /b 1
    )
)

REM Active l'environnement virtuel
call .venv\Scripts\activate.bat

REM Ancien dossier "pages" (versions avant v194) reste apres une mise a jour : renomme en
REM "pages_avant_v194" (jamais supprime). Sinon, un lien direct vers une page l'ouvrirait sans donnees.
python -m services.legacy_pages

REM N'installe les dependances que si requirements.txt a change depuis la
REM derniere installation reussie - comparaison par empreinte (SHA256, via
REM certutil, outil natif Windows) du fichier, PAS un simple "streamlit
REM s'importe-t-il ?" (insuffisant : streamlit peut deja etre installe d'un
REM lancement precedent alors qu'une NOUVELLE dependance vient d'etre
REM ajoutee a requirements.txt entre-temps, ex: fpdf2 ajoute apres un
REM premier lancement - le module resterait alors manquant indefiniment
REM avec l'ancienne verification). Toute modification de requirements.txt
REM change l'empreinte et redeclenche donc l'installation.
REM "skip=1" saute la ligne d'entete de certutil ; la ligne suivante est le
REM hash lui-meme. Ecrit sur une seule ligne (pas de bloc entre parentheses)
REM pour eviter le piege classique de l'expansion differee en batch, ou une
REM variable modifiee DANS un bloc n'est visible qu'a la fin de ce bloc.
set "REQ_HASH_FILE=.venv\.requirements_hash"
set "CURRENT_HASH="
for /f "skip=1 tokens=1" %%h in ('certutil -hashfile requirements.txt SHA256 2^>nul') do if not defined CURRENT_HASH set "CURRENT_HASH=%%h"

set "STORED_HASH="
if exist "%REQ_HASH_FILE%" set /p STORED_HASH=<"%REQ_HASH_FILE%"

REM Par defaut on installe (DO_INSTALL=1) ; on ne saute l'installation que
REM si on est SUR que le hash actuel est connu ET identique au dernier
REM hash reussi - un echec de certutil (rare, mais possible) ne doit
REM jamais faire silencieusement l'impasse sur l'installation.
set "DO_INSTALL=1"
if defined CURRENT_HASH if "%CURRENT_HASH%"=="%STORED_HASH%" set "DO_INSTALL=0"

if "%DO_INSTALL%"=="0" (
    echo Dependances deja a jour.
) else (
    echo Installation des dependances...
    pip install -q -r requirements.txt
    if errorlevel 1 (
        echo ATTENTION : installation des dependances incomplete ^(probleme reseau ?^) - on continue quand meme.
    ) else (
        if defined CURRENT_HASH echo %CURRENT_HASH%>"%REQ_HASH_FILE%"
    )
)

REM Pre-configure les identifiants Streamlit (email vide) pour eviter
REM l'invite interactive "Would you like to use Streamlit's usage
REM statistics..." qui bloque le tout premier lancement en attendant une
REM reponse au clavier - ca peut donner l'impression que l'appli est figee.
if not exist "%USERPROFILE%\.streamlit" mkdir "%USERPROFILE%\.streamlit"
if not exist "%USERPROFILE%\.streamlit\credentials.toml" (
    (
        echo [general]
        echo email = ""
    ) > "%USERPROFILE%\.streamlit\credentials.toml"
)

REM Sauvegarde du .env HORS du dossier de l'application (profil utilisateur) : une nouvelle
REM version decompressee ailleurs, ou un dossier remplace, retrouve sa configuration.
set "ENV_BACKUP_DIR=%USERPROFILE%\.jira-analytics"
set "ENV_BACKUP=%ENV_BACKUP_DIR%\.env"

REM .env absent, ou encore rempli avec les valeurs d'exemple : restauration depuis la sauvegarde.
set "ENV_IS_TEMPLATE=0"
if exist ".env" (
    findstr /c:"your_api_token_here" /c:"your-domain.atlassian.net" .env >nul
    if not errorlevel 1 set "ENV_IS_TEMPLATE=1"
)
if exist "%ENV_BACKUP%" (
    if not exist ".env" (
        copy "%ENV_BACKUP%" .env >nul
        echo Fichier .env restaure depuis la sauvegarde %ENV_BACKUP%
    ) else if "%ENV_IS_TEMPLATE%"=="1" (
        copy /y "%ENV_BACKUP%" .env >nul
        echo Le .env contenait les valeurs d'exemple : restaure depuis la sauvegarde %ENV_BACKUP%
    )
)

REM Sinon, cree .env a partir de .env.example. L'application affiche un message clair
REM tant qu'il contient les valeurs d'exemple.
if not exist ".env" (
    if exist ".env.example" (
        copy .env.example .env >nul
        echo.
        echo ATTENTION : Aucun fichier .env trouve : un fichier .env a ete cree a partir
        echo de .env.example. Completez-le ^(JIRA_URL, JIRA_PROJECT, JIRA_TOKEN...^)
        echo dans un editeur de texte, puis relancez ce script.
        echo.
    )
)

REM Sauvegarde a chaque lancement, seulement si le .env est rempli (jamais le modele).
if exist ".env" (
    findstr /c:"your_api_token_here" /c:"your-domain.atlassian.net" .env >nul
    if errorlevel 1 (
        if not exist "%ENV_BACKUP_DIR%\" mkdir "%ENV_BACKUP_DIR%"
        copy /y .env "%ENV_BACKUP%" >nul
    )
)

echo.
echo Lancement de Streamlit - une fenetre de navigateur devrait s'ouvrir automatiquement.
echo Pour arreter l'application : Ctrl+C dans cette fenetre, ou fermez-la simplement.
echo.
python -m streamlit run app.py

REM Garde la fenetre ouverte a la fin (ou en cas d'erreur) pour que le
REM message reste lisible si le script a ete lance par double-clic.
pause
