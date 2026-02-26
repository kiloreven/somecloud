import tomllib

from .types.config import Config
from .root_settings import CONFIG_PATH


class _Config(Config):
    """
    Config singleton
    """
    __instance__ = None
    def __new__(cls, *args, **kwargs):
        if cls.__instance__ is None:
            cls.__instance__ = super().__new__(cls)
        return cls.__instance__

    def __init__(self, path):
        if getattr(self, "_initialized", False):
            return
        with open(path, "rb") as f:
            config_data = tomllib.load(f)
        super().__init__(**config_data)
        self._initialized = True


conf = _Config(CONFIG_PATH)
