from pydantic import BaseModel, SecretStr, model_validator, Field

from somecloud.core.types.utils import secretstr_from_file

from .utils import RE_ALPHANUMUNDERSCORE


class Netbox(BaseModel):
    host: str
    token_file: str
    token: SecretStr | None = None
    instance_name: str

    # This field will be used to generate field names in Netbox, so it must pass that field's validation
    instance_id: str | None = Field(pattern=RE_ALPHANUMUNDERSCORE, default=None)

    @model_validator(mode="after")
    def read_token(self) -> Self:
        self.token = secretstr_from_file(self.token_file)
        return self
