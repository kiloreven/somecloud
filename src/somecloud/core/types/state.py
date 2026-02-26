from pydantic import BaseModel


class ConfiguredVMState(BaseModel):
    class Status(str, Enum):
        planned = "planned"  # VM is in config but not proxmox
        provisioned = "provisioned"  # vm is in proxmox but not running
        running = "running"  # vm is running in proxmox
        deprecated = "deprecated"  # vm is no longer in config but still in proxmox
        deleted = "deleted"  # vm has been removed from config and proxmox

    proxmox_instance: str | None = None
    proxmox_vm: VMState | None = None
    vm: VM
    uuid: str | None = None


class State(BaseModel):
    proxmox: ProxmoxState
    netbox: NetboxState
    vms: ConfiguredVMState
