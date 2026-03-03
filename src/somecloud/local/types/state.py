from enum import Enum
from uuid import UUID

from pydantic import BaseModel, model_validator
from pydantic.networks import IPvAnyAddress

from somecloud.core.types.host import Host
from somecloud.core.types.state import StateModel

from ..service.load import post_process_state_load


class HostAddressAssignment(StateModel):
    class IPVersion(str, Enum):
        ipv4 = "IPv4"
        ipv6 = "IPv6"

    address: IPvAnyAddress
    ip_version: IPVersion
    interface: str
    net: str

    def _get_ipam_ip(self, interface: str):
        pass

    def _get_ipam_prefix(self, interface: str):
        pass


class HostState(Host, StateModel):
    ext_id: UUID | None = None
    ip_addresses: list[HostAddressAssignment] = []


class State(BaseModel):
    checksum: str | None = None

    hosts: list[HostState]

    @model_validator(mode="after")
    def _post_process_state_load(self) -> Self:
        self = post_process_state_load(self)
        return self

    # @model_validator(mode="before")
    # @classmethod
    # def add_context(cls, data: Any, info: ValidationInfo) -> Any:
    #     info.context["_state"] = cls
    #     return data
