from somecloud.core import conf

from .types.config import Netbox
from .client import NetboxAPI


IPAMS = {}


class IPAMBase:
    def assign_ip(subnet: IPv4Network, address: IPv4Address):
        raise NotImplementedError


class NetboxIPAM(IPAMBase):
    _config: Netbox
    _client: NetboxAPI

    def __init__(self, config):
        self._config = config
        self._client = NetboxAPI.from_config(config.instance_name)
        super().__init__()


class LocalIPAM(IPAMBase):
    pass


def _init_ipams():
    IPAMS["local"] = LocalIPAM()
    for name, config in conf.netbox.items():
        if name not in IPAMS:
            IPAMS[f"netbox.{name}"] = NetboxIPAM(config)


_init_ipams()
