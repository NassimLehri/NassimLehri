from pathlib import Path

from services import paths
from services.version import read_version


def _fake_install(monkeypatch, tmp_path):
    """Dossier d'application et profil utilisateur temporaires, sans APP_DATA_DIR."""
    root, home = tmp_path / "appli", tmp_path / "profil"
    (root / "config").mkdir(parents=True)
    home.mkdir()
    monkeypatch.delenv("APP_DATA_DIR", raising=False)
    monkeypatch.setattr(paths, "APP_ROOT", root)
    monkeypatch.setattr(paths.Path, "home", classmethod(lambda cls: home))
    return root, home


def test_default_data_dir_is_outside_the_app_folder(monkeypatch, tmp_path):
    root, home = _fake_install(monkeypatch, tmp_path)
    data = home / ".jira-analytics" / "data"
    assert paths.cache_dir() == data / "cache"
    assert paths.history_path("x.yaml") == data / "x.yaml"
    assert not str(paths.history_path("x.yaml")).startswith(str(root))


def test_old_files_are_copied_once_and_never_deleted(monkeypatch, tmp_path):
    root, home = _fake_install(monkeypatch, tmp_path)
    (root / "config" / "kpi_snapshots.json").write_text("[1]", encoding="utf-8")
    (root / "cache").mkdir()
    (root / "cache" / "issues.json.gz").write_bytes(b"x")
    target = paths.history_path("kpi_snapshots.json")
    assert target.read_text(encoding="utf-8") == "[1]"
    assert (paths.cache_dir() / "issues.json.gz").read_bytes() == b"x"
    assert (root / "config" / "kpi_snapshots.json").exists()          # original gardé
    target.write_text("[1, 2]", encoding="utf-8")                      # nouvelle donnée
    assert paths.history_path("kpi_snapshots.json").read_text(encoding="utf-8") == "[1, 2]"   # pas recopié


def test_unwritable_profile_falls_back_to_app_folder(monkeypatch, tmp_path):
    root, _ = _fake_install(monkeypatch, tmp_path)
    blocker = tmp_path / "fichier"
    blocker.write_text("")
    monkeypatch.setenv("APP_DATA_DIR", str(blocker / "data"))           # impossible à créer
    assert paths.history_path("x.yaml") == root / "config" / "x.yaml"
    assert paths.cache_dir() == root / "cache"


def test_app_data_dir_redirects_user_data(monkeypatch, tmp_path):
    monkeypatch.setenv("APP_DATA_DIR", str(tmp_path / "data"))
    assert paths.cache_dir() == tmp_path / "data" / "cache"
    assert paths.history_path("x.yaml") == tmp_path / "data" / "x.yaml"


def test_read_version(tmp_path):
    f = tmp_path / "VERSION.txt"
    f.write_text("2026-10-13 - v106 (résumé)\n\nsuite", encoding="utf-8")
    assert read_version(f) == ("v106", "2026-10-13")
    f.write_text("n'importe quoi", encoding="utf-8")
    assert read_version(f) == ("inconnue", "")
    assert read_version(Path(tmp_path / "absent.txt")) == ("inconnue", "")
