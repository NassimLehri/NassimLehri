"""Ancien dossier pages/ écarté au lancement (services/legacy_pages.py) : renommé, jamais supprimé."""

from services.legacy_pages import BACKUP_NAME, move_legacy_pages


def test_old_pages_folder_is_renamed_not_deleted(tmp_path):
    (tmp_path / "vues").mkdir()
    (tmp_path / "pages").mkdir()
    (tmp_path / "pages" / "ma_page.py").write_text("x = 1")
    moved = move_legacy_pages(tmp_path)
    assert moved == tmp_path / BACKUP_NAME and not (tmp_path / "pages").exists()
    assert (moved / "ma_page.py").read_text() == "x = 1"
    (tmp_path / "pages").mkdir()
    assert move_legacy_pages(tmp_path) == tmp_path / f"{BACKUP_NAME}_2"
    assert move_legacy_pages(tmp_path) is None   # plus rien à faire


def test_nothing_moved_without_vues(tmp_path):
    (tmp_path / "pages").mkdir()
    assert move_legacy_pages(tmp_path) is None and (tmp_path / "pages").is_dir()
