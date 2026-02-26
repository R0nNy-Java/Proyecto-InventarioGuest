from datetime import datetime
import json
from pathlib import Path
from .settings import BASE_DIR

LOG_FILE = BASE_DIR / "data" / "log.txt"

def log(action: str, user: str = "-", details: str = ""):
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{now}] user={user} action={action} details={details}"
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")
