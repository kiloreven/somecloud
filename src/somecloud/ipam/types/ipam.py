from datetime import datetime
from pydantic import BaseModel, IPvAnyNetwork

from .utils import CustomFieldModel


class ValueLabelField(BaseModel):
    value: int | str
    label: str


class StubBase(BaseModel):
    # snubbelrisk
    id: int
    url: str
    display: str
    name: str
    description: str = ""


class StubVLAN(StubBase):
    vid: int


class StubScope(StubBase):
    slug: str


class StubRole(StubBase):
    slug: str


class StubVRF(StubBase):
    rd: str | None


class Prefix(CustomFieldModel):
    id: int
    url: str
    display_url: str
    display: str
    family: ValueLabelField
    prefix: IPvAnyNetwork
    vrf: StubVRF | None = None
    scope_type: str | None = None
    scope_id: int | None = None
    scope: StubScope | None = None
    tenant: str | None = None
    vlan: StubVLAN | None = None
    status: ValueLabelField
    role: StubRole | None = None
    is_pool: bool = False
    mark_utilized: bool = False
    description: str
    comments: str
    tags: list[str]
    custom_fields: dict
    created: datetime
    last_updated: datetime
    children: int = 0


class PrefixList(BaseModel):
    prefixes: list[Prefix]
