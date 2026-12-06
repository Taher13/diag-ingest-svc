import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOG_DIR = os.environ.get("LOG_DIR", str(ROOT / "var" / "logs"))
DB_PATH = os.environ.get("DB_PATH", str(ROOT / "data" / "diag.db"))
