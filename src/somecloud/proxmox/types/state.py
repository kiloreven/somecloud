from enum import Enum

from pydantic import BaseModel


class VMState(BaseModel):
    vmid: int | None = None
    name: str
    uuid: str


class ProxmoxState(BaseModel):
    vms: list[VMState]


