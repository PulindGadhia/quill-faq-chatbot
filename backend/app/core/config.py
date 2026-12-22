"""Application configuration loaded from environment variables with safe local defaults."""

from __future__ import annotations

import os
import secrets
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = Path(os.environ.get("ASKORA_DATA_DIR", str(BASE_DIR / "data")))
DATA_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = Path(os.environ.get("ASKORA_DB_PATH", str(DATA_DIR / "askora.db")))
SECRET_FILE = DATA_DIR / ".runtime_secret"


def _load_or_create_secret() -> str:
    env_secret = os.environ.get("ASKORA_SECRET_KEY", "").strip()
    if env_secret:
        return env_secret
    if SECRET_FILE.exists():
        stored = SECRET_FILE.read_text(encoding="utf-8").strip()
        if len(stored) >= 32:
            return stored
    generated = secrets.token_urlsafe(48)
    SECRET_FILE.write_text(generated, encoding="utf-8")
    try:
        os.chmod(SECRET_FILE, 0o600)
    except OSError:
        pass
    return generated


SECRET_KEY = _load_or_create_secret()
EMBEDDING_MODEL_NAME = os.environ.get("ASKORA_EMBEDDING_MODEL", "intfloat/multilingual-e5-small")
DEFAULT_ADMIN_USERNAME = os.environ.get("ASKORA_ADMIN_USERNAME", "admin")
DEFAULT_ADMIN_PASSWORD = os.environ.get("ASKORA_ADMIN_PASSWORD") or secrets.token_urlsafe(32)
TOKEN_TTL_SECONDS = int(os.environ.get("ASKORA_TOKEN_TTL_SECONDS", "43200"))  # 12 hours
CORS_ORIGINS = [
    origin.strip()
    for origin in os.environ.get(
        "ASKORA_CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173,http://127.0.0.1:4173",
    ).split(",")
    if origin.strip()
]
