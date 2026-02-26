import os
from typing import NamedTuple

from pydantic import BaseModel, model_validator, SecretStr

from somecloud.core.root_settings import SECRET_DIR
from somecloud.core.types.utils import secretstr_from_file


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
        self.password = secretstr_from_file(self.password_file)
        return self
