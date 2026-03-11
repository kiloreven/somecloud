from uuid import UUID
from typing import Annotated, Any

from pydantic import BaseModel, BeforeValidator, Field, model_validator
from ..service.utils import get_custom_field_name

RE_ALPHANUMUNDERSCORE: str = r"^[a-zA-Z0-9_]*$"


def extract_dict_value(val: Any) -> Any:
    if isinstance(val, dict):
        return val["value"]
    return val


ExtractDictValue = BeforeValidator(extract_dict_value)


AlphaNumUnderscore = Annotated[str, Field(pattern=RE_ALPHANUMUNDERSCORE)]


class CustomFieldModel(BaseModel):
    ext_id: UUID | None = None

    def __init__(self, _instance_id: str | UUID | None = None, **kwargs):
        kwargs["_instance_id"] = _instance_id if _instance_id else None
        super().__init__(**kwargs)

    @model_validator(mode="before")
    @classmethod
    def parse_custom_field(cls, data: Any) -> Any:
        if isinstance(data, dict):
            _instance_id = data.pop("_instance_id", None)
            field_name = get_custom_field_name(_instance_id)
            if value := data.get("custom_fields", {}).get(field_name, None):
                data["ext_id"] = value
        return data
