from pydantic import BaseModel, Field, model_validator

from somecloud.proxmox.types.config import Proxmox
from somecloud.ipam.types.config import Netbox

from .host import HostList, HostInterface
from .net import Net


class Config(BaseModel):
    # Global
    state_file: str = "state.json"
    port: int = 8000

    # Objects
    nets: dict[str, Net] = Field(alias="net")
    hosts: HostList = Field(alias="host")

    # Services
    proxmox: dict[str, Proxmox] = {}
    netbox: dict[str, Netbox] = {}

    @model_validator(mode="before")
    @classmethod
    def move_global_out(cls, data: Any) -> Any:
        if isinstance(data, dict):
            _global = data.pop("global", {})
            data.update(_global)
        return data

    @model_validator(mode="before")
    @classmethod
    def move_netname(cls, data: Any) -> Any:
        if isinstance(data, dict):
            nets = data.get("net", {})
            for netname, net in nets.items():
                parents = []
                parent = net
                while parent_name := parent.get("template", ""):
                    if parent_name not in nets:
                        raise ValueError("Template not found")
                    if parent_name in parents:
                        raise ValueError("Recursive template inheritance")
                    parent = nets[parent_name]
                    parents.append(parent_name)
                _net = {}
                for parent_name in parents[::-1]:
                    _net.update(nets[parent_name])
                _net.update(net)
                data["net"][netname] = _net
        return data

    @model_validator(mode="after")
    def populate_host_interfaces(self) -> Self:
        for host in self.hosts.hosts:
            for int_name, data in host.raw_net_config.items():
                net_name = data.get("net", "")
                if not net_name:
                    raise ValueError("No network set for interface")
                net = self.nets.get(net_name, None)
                if not net:
                    raise ValueError("Network is not defined")
                int_spec = net.model_dump()
                int_spec.update(data)
                int_spec.pop("net")  # avoid using "net" when we have a rendered interface
                host.interfaces.append(HostInterface(interface=int_name, **int_spec))
        return self
