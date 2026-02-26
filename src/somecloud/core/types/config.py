import os
import re
import tomllib
from pathlib import Path
from ipaddress import IPv4Network, IPv4Address
from typing import Literal, NamedTuple

from pydantic import BaseModel, Field, model_validator, SecretStr

from ..root_settings import SECRET_DIR


class VMIDRange(NamedTuple):
    first: int
    last: int


class Proxmox(BaseModel):
    host: str
    username: str
    password_file: str
    password: SecretStr | None = None
    vmids: VMIDRange

    @model_validator(mode="after")
    def read_password(self) -> Self:
        file_path = os.path.join(SECRET_DIR, self.password_file)
        if not os.path.isfile(file_path):
            raise ValueError("Password does not exist in secrets dir")
        with open(file_path) as f:
            self.password = SecretStr(f.read().strip("\n"))
        return self

class IPv4Range(NamedTuple):
    first: IPv4Address
    last: IPv4Address


class Net(BaseModel):
    bridge: str
    ipv4_method: Literal["static", "dhcp"]
    ipv4_address: IPv4Address | None = None
    ipv4_gateway: IPv4Address | None = None
    ipv4_cidr: IPv4Network | None = None
    ipv4_range: IPv4Range | None = None
    dns: list[IPv4Address] = []

class HostInterface(Net):
    interface: str

class BaseHost(BaseModel):
    disk: str
    ram_mb: int
    cpu_cores: int
    interfaces: list[HostInterface] = []
    raw_net_config: dict = Field(default={})

    @model_validator(mode="before")
    @classmethod
    def parse_net_config(cls, data: Any) -> Any:
        if isinstance(data, dict):
            interface_keys = [matches[0] for matches in [re.findall(r"^net\d+(?:_.*)?$", v) for v in data.keys()] if matches]
            net_data = {k: data.pop(k) for k in interface_keys}
            interfaces = {}
            for k, d in net_data.items():
                parts = [part for part in re.split(r"^(net\d+)_?", k) if part]
                int_id = parts.pop(0)
                if int_id not in interfaces:
                    interfaces[int_id] = {}
                if parts:
                    # Treat as override
                    interfaces[int_id][parts[0]] = d
                else:
                    # Treat as reference to net
                    interfaces[int_id]["net"] = d
            data["raw_net_config"] = interfaces
        return data


class HostTemplate(BaseHost):
    name: str
    description: str = ""


class Host(BaseHost):
    hostname: str
    template: str | None = None


class HostList(BaseModel):
    hosts: list[Host]
    templates: dict[str, HostTemplate] = {}

    @model_validator(mode="before")
    @classmethod
    def parse_host_inheritance(cls, data: Any) -> Any:
        if isinstance(data, dict):
            templates = {}
            hosts = []

            # Sort into templates and hosts
            for name, host in data.items():
                if host.get("is_template", False):
                    host["name"] = name
                    templates[name] = host
                else:
                    host["hostname"] = name
                    hosts.append(host)

            # Generate recursive bases for templates
            for name, template in templates.items():
                parents = []
                parent = template
                while parent_name := parent.get("template", {}):
                    parent = templates[parent_name]
                    if parent_name not in templates:
                        raise ValueError("Template not found")
                    if parent_name in parents:
                        raise ValueError("Recursive template inheritance")
                    parents.append(parent_name)

                # Build template with keys downwards in hierarchy
                _template = {}
                for parent_name in parents[::-1]:
                    _template.update(templates[parent_name])

                # Override the rest of the keys with the definite definition
                _template.update(template)

                # Replace the sparse template wit the flattened one
                templates[name] = _template

            # Each host must be updated with template data as well
            for host in hosts:
                if template_name := host.get("template", ""):
                    if template_name not in templates:
                        raise ValueError("Host refers to non-existing template")
                    # Need to start out with a plain host before overriding with the specific one
                    _host = {}
                    _host.update(templates[template_name])
                    _host.update(host)
                    [_host.pop(key) for key in ["is_template", "name"]]
                    host.update(_host)

            data["hosts"] = hosts
            data["templates"] = templates
            return data


class Config(BaseModel):
    state_file: str = "state.json"
    port: int = 8000

    nets: dict[str, Net] = Field(alias="net")
    hosts: HostList = Field(alias="host")

    proxmox: dict[str, Proxmox] = {}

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
