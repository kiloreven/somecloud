from pydantic import BaseModel, SecretStr, model_validator

from somecloud.core.types.utils import secretstr_from_file


class Netbox(BaseModel):
    host: str
    token_file: str
    token: SecretStr | None = None

    @model_validator(mode="after")
    def read_token(self) -> Self:
        self.token = secretstr_from_file(self.token_file)
        return self
