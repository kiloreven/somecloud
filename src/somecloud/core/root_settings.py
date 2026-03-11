import os
from pathlib import Path

from platformdirs import PlatformDirs


_SRC_DIR = Path(__file__).resolve().parent.parent
_ROOT_DIR = _SRC_DIR.parent.parent
_DIRS = PlatformDirs("somecloud")

_CONFIG_DIR = os.environ.get("CONFIG_DIR", _DIRS.user_config_dir)
_LOG_DIR = os.environ.get("LOG_DIR", _DIRS.user_log_dir)
_SECRETS_DIR = os.environ.get("SECRETS_DIR", os.path.join(_CONFIG_DIR, "secrets"))
_STATE_DIR = os.environ.get("STATE_DIR", _DIRS.user_state_dir)

PATHS: dict[str, str | Path] = {
    "CONFIG_PATH": str(os.environ.get("CONFIG_PATH", os.path.join(_CONFIG_DIR, "config.toml"))),
    "LOG_DIR": _LOG_DIR,
    "ROOT_DIR": _ROOT_DIR,
    "SECRETS_DIR": _SECRETS_DIR,
    "SRC_DIR": _SRC_DIR,
    "STATE_DIR": _STATE_DIR,
}

CONFIG_FILE_PRESENT = os.path.isfile(PATHS["CONFIG_PATH"])

__all__ = [
    "PATHS",
    "CONFIG_FILE_PRESENT",
]
