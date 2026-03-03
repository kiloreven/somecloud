import tomllib

from .root_settings import PATHS

def _get_config_data(path):
    with open(path, "rb") as f:
        config_data = tomllib.load(f)
    return config_data


class LazyConfig(object):
    """
    Config singleton
    """
    __instance__ = None
    _initialized = False
    _wrapped = None
    def __new__(cls, *args, **kwargs):
        if cls.__instance__ is None:
            cls.__instance__ = super().__new__(cls)
        return cls.__instance__

    def __getattribute__(self, name):
        if name in ("_initialized", "_wrapped", "_setup"):
            return super().__getattribute__(name)
        if not getattr(self, "_initialized"):
            self._setup()
        _wrapped = self._wrapped
        return getattr(_wrapped, name)

    @classmethod
    def _setup(cls):
        """
        Re-initialize self when attributes are accessed
        """
        if getattr(cls, "_initialized", False):
            return
        from .types.config import Config
        cls._wrapped = Config(**_get_config_data(PATHS["CONFIG_PATH"]))
        cls._initialized = True


conf = LazyConfig()
