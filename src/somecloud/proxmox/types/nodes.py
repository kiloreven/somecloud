from pydantic import BaseModel, ByteSize, BeforeValidator

from .utils import ProxDuration


class Node(BaseModel):
    id: str
    node: str
    status: str
    level: str = ''
    type: str
    # Config
    maxcpu: int
    maxdisk: ByteSize
    maxmem: ByteSize
    ssl_fingerprint: str
    # Stats
    uptime: ProxDuration
    cpu: float
    disk: ByteSize
    mem: ByteSize


class VM(BaseModel):
    # Base
    vmid: int
    status: str
    name: str
    node: str
    # Config
    cpus: int
    maxmem: ByteSize
    maxdisk: ByteSize
    # Stats
    uptime: ProxDuration
    cpu: float
    disk: ByteSize
    mem: ByteSize
    netin: ByteSize
    netout: ByteSize
    pid: int | None = None
    # Stats host
    memhost: ByteSize | None = None
    # Warnings
    pressurecpufull: int | None = None
    pressurecpusome: int | None = None
    pressureiofull: int | None = None
    pressureiosome: int | None = None
    pressurememoryfull: int | None = None
    pressurememorysome: int | None = None
