"""
services/legacy_pages.py
========================
Ancien dossier « pages » (versions avant v194, où les pages y vivaient) resté après une mise à jour
décompressée par-dessus l'ancienne version.

Sa seule présence remet Streamlit dans son ancien mode « menu automatique » : un lien direct vers une page
l'ouvre alors seule, sans données ni menu regroupé. Il est donc écarté au lancement (run.bat / run.sh, puis
app.py en filet de sécurité) : RENOMMÉ « pages_avant_v194 », jamais supprimé — un fichier qu'on y aurait
ajouté soi-même n'est pas perdu.

Usage : python -m services.legacy_pages   (depuis le dossier de l'application)
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parents[1]
BACKUP_NAME = "pages_avant_v194"


def move_legacy_pages(root: Path = ROOT) -> Optional[Path]:
    """Renomme root/pages en root/pages_avant_v194 (suffixe _2, _3… si déjà pris) quand root/vues existe.
    Retourne le nouveau chemin, ou None s'il n'y avait rien à faire."""
    old = root / "pages"
    if not old.is_dir() or not (root / "vues").is_dir():
        return None
    target, n = root / BACKUP_NAME, 1
    while target.exists():
        n += 1
        target = root / f"{BACKUP_NAME}_{n}"
    old.rename(target)
    return target


if __name__ == "__main__":
    import sys
    try:   # console Windows : jamais d'erreur d'encodage pour un accent
        sys.stdout.reconfigure(errors="replace")
    except (AttributeError, ValueError):
        pass
    try:
        moved = move_legacy_pages()
    except OSError as exc:   # dossier verrouillé (explorateur ouvert dessus...) : l'application avertira
        print(f"Ancien dossier « pages » non déplacé ({exc}) : supprimez-le à la main.")
    else:
        if moved:
            print(f"Ancien dossier « pages » (versions avant v194) renommé en « {moved.name} » ; "
                  "vous pouvez le supprimer.")
