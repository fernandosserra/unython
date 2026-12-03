import pytest

from scripts import init_db
from scripts import build_release


def test_initialize_database_creates_database_and_applies_migrations(monkeypatch, tmp_path):
    secrets_file = tmp_path / "secrets.toml"
    secrets_file.touch()
    database_config = {
        "host": "db.example",
        "dbname": "unython",
        "user": "unython_app",
        "password": "test-password",
        "port": 5432,
    }
    calls = []

    monkeypatch.setattr(init_db, "SECRETS_PATH", secrets_file)
    monkeypatch.setattr(init_db, "load_db_config", lambda: database_config)
    monkeypatch.setattr(
        init_db,
        "ensure_database_exists",
        lambda config: calls.append(("ensure", config)) or True,
    )
    monkeypatch.setattr(
        init_db.command,
        "upgrade",
        lambda config, revision: calls.append(("upgrade", revision)),
    )

    init_db.initialize_database()

    assert calls == [("ensure", database_config), ("upgrade", "head")]


def test_initialize_database_reports_database_creation_failure(monkeypatch, tmp_path):
    secrets_file = tmp_path / "secrets.toml"
    secrets_file.touch()
    monkeypatch.setattr(init_db, "SECRETS_PATH", secrets_file)
    monkeypatch.setattr(init_db, "load_db_config", lambda: {"password": "configured"})
    monkeypatch.setattr(init_db, "ensure_database_exists", lambda config: False)

    with pytest.raises(RuntimeError, match="CREATEDB"):
        init_db.initialize_database()


def test_initialize_database_rejects_example_password(monkeypatch, tmp_path):
    secrets_file = tmp_path / "secrets.toml"
    secrets_file.touch()
    monkeypatch.setattr(init_db, "SECRETS_PATH", secrets_file)
    monkeypatch.setattr(
        init_db, "load_db_config", lambda: {"password": "replace-me-before-install"}
    )
    monkeypatch.setattr(
        init_db,
        "ensure_database_exists",
        lambda config: pytest.fail("The example password must be rejected before connecting."),
    )

    with pytest.raises(RuntimeError, match="Replace the example database password"):
        init_db.initialize_database()


def test_release_manifest_excludes_local_database_and_secrets():
    files = build_release.repository_files()

    assert ".env.example" in files
    assert "config/secrets.toml.example" in files
    assert "data/unython.db" not in files
    assert "config/secrets.toml" not in files
    assert "frontend-web/package-lock.json" in files
    assert "docs/release-notes-v0.1.0-beta.1.md" not in files
    assert "docs/release-notes-v0.1.0-beta.2.md" in files
