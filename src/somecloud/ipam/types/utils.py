from uuid import UUID
from typing import Annotated

from pydantic import BaseModel, BeforeValidator, Field, model_validator
from ..service.utils import get_custom_field_name


RE_ALPHANUMUNDERSCORE = r'^[a-zA-Z0-9_]*$'

def extract_dict_value(val: Any) -> Any:
    if isinstance(val, dict):
        return val["value"]
    return val
ExtractDictValue = BeforeValidator(extract_dict_value)


AlphaNumUnderscore = Annotated[str, Field(pattern=RE_ALPHANUMUNDERSCORE)]


class CustomFieldModel(BaseModel):
    ext_id: UUID | None = None

    @model_validator(mode="before")
    @classmethod
    def parse_custom_field(self, data: Any) -> Any:
        if isinstance(data, dict):
            _instance_id = data.pop("_instance_id", None)
            field_name = get_custom_field_name(_instance_id)
            if value := data.get("custom_fields", {}).get(field_name, None):
                data["ext_id"] = value
        return data

