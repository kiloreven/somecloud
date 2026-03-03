from ipaddress import IPv4Network, IPv4Address
from typing import Literal, NamedTuple

from pydantic import BaseModel, Field

from .utils import RE_IPAM


class IPv4Range(NamedTuple):
    first: IPv4Address
    last: IPv4Address


class Net(BaseModel):
    bridge: str
    ipam: str | None = Field(pattern=RE_IPAM, default=None)
    ipv4_method: Literal["static", "dhcp"]
    ipv4_address: IPv4Address | None = None
    ipv4_gateway: IPv4Address | None = None
    ipv4_cidr: IPv4Network | None = None
    ipv4_range: IPv4Range | None = None
    dns: list[IPv4Address] = []

    def get_ipam_backend(self):
        from somecloud.ipam.backends import IPAMS
        return IPAMS[self.ipam]
