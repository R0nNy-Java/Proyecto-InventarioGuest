import json, os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
ASSETS_DIR = BASE_DIR / "assets"

SETTINGS_FILE = DATA_DIR / "settings.json"

DEFAULT_SETTINGS = {
    "theme": "cordillera",
    "app_name": "Inventario Guest",
    "seed_projects": False,
    "seed_tasks": False,
    "smtp": {
        "host": "smtp.gmail.com",
        "port": 587,
        "email": "inventarioguest@gmail.com",
        "password": "ynuq rkxn ndtm atqm",
        "use_tls": True
    },
    "accessibility": {
        "tts_enabled": True
    }
}


def load_settings():
    DATA_DIR.mkdir(exist_ok=True, parents=True)
    if not SETTINGS_FILE.exists():
        SETTINGS_FILE.write_text(json.dumps(DEFAULT_SETTINGS, indent=2), encoding="utf-8")
        return DEFAULT_SETTINGS
    try:
        return json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
    except Exception:
        return DEFAULT_SETTINGS


def save_settings(s):
    SETTINGS_FILE.write_text(json.dumps(s, indent=2), encoding="utf-8")
