import re
from typing import Any

from pydantic import BaseModel, Field, model_validator

from .net import Net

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

