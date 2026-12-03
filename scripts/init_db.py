"""Create the configured PostgreSQL database if needed and apply its migrations."""

import os
import sys
from pathlib import Path

from alembic import command
from alembic.config import Config

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.utils.database_manager import ensure_database_exists, load_db_config


SECRETS_PATH = ROOT / "config" / "secrets.toml"


def initialize_database() -> None:
    if not SECRETS_PATH.exists() and not (os.getenv("PGHOST") or os.getenv("DB_HOST")):
        raise RuntimeError(
            "Configure config/secrets.toml from config/secrets.toml.example "
            "or provide PGHOST/DB_HOST and the related database variables."
        )

    db_config = load_db_config()
    if db_config.get("password") == "replace-me-before-install":
        raise RuntimeError("Replace the example database password in config/secrets.toml.")

    if not ensure_database_exists(db_config):
        raise RuntimeError(
            "Could not verify or create the PostgreSQL database. Check the connection "
            "settings and ensure the database user has CREATEDB, or create the database manually."
        )

    alembic_config = Config(str(ROOT / "alembic.ini"))
    command.upgrade(alembic_config, "head")


def main() -> None:
    initialize_database()
    print("Database is ready and all Alembic migrations are applied.")


if __name__ == "__main__":
    main()
