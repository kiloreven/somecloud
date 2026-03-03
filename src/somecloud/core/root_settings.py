import os
from pathlib import Path

_ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent

PATHS = {
    "ROOT_DIR": _ROOT_DIR,
    "SECRET_DIR": os.path.join(_ROOT_DIR, ".secrets"),
    "CONFIG_PATH": os.environ.get("CONFIG_PATH", os.path.join(_ROOT_DIR, "config.toml"))
}
