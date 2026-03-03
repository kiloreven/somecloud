from enum import Enum
from typing import TYPE_CHECKING

from pydantic import BaseModel, ValidationInfo, ValidationError, model_validator

if TYPE_CHECKING:
    from somecloud.local.types.state import State


class StateModel(BaseModel):
    class Status(str, Enum):
        planned = "planned"  # object defined in config but not in ext. target
        provisioned = "provisioned"  # object is defined in ext. target
        operational = "operational"  # for proxmox: vm is running
        deprecated = "deprecated"  # object is removed from config but stil exists in external target
        deleted = "deleted"  # object has been removed from config and ext. target
    status: Status
    _state: BaseModel["State"] | None = None

    # @model_validator(mode="before")
    # @classmethod
    # def retrieve_context(cls, data: Any, info: ValidationInfo):
    #     # if isinstance(data, dict):
    #     #     try:
    #     #         data["_state"] = info.context["_state"]
    #     #     except KeyError:
    #     #         raise ValidationError("Field has to be initiated by `State` object")
    #     # else:
    #     #     raise ValidationError("Field has to be initiated by `State` object")
    #     return data


class ConfiguredVMState(BaseModel):

    proxmox_instance: str | None = None
    proxmox_vm: VMState | None = None
    vm: VM
    uuid: str | None = None


class State(BaseModel):
    # proxmox: ProxmoxState
    # netbox: NetboxState
    vms: ConfiguredVMState
