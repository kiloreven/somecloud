import os
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent
SECRET_DIR = os.path.join(ROOT_DIR, ".secrets")
CONFIG_PATH = os.environ.get("CONFIG_PATH", os.path.join(ROOT_DIR, "config.toml"))

