from enum import Enum
from typing import Annotated

from pydantic import BaseModel

from .utils import ExtractDictValue, AlphaNumUnderscore


class CustomField(BaseModel):
    class Type(str, Enum):
        text = "text"  # Text
        longtext = "longtext"  # Text (long)
        integer = "integer"  # Integer
        decimal = "decimal"  # Decimal
        boolean = "boolean"  # Boolean (true/false)
        date = "date"  # Date
        datetime = "datetime"  # Date & time
        url = "url"  # URL
        json = "json"  # JSON
        select = "select"  # Selection
        multiselect = "multiselect"  # Multiple selection
        object = "object"  # Object
        multiobject = "multiobject"  # Multiple objects
    
    class FilterLogic(str, Enum):
        disabled = "disabled"
        loose = "loose"
        exact = "exact"

    class UIVisible(str, Enum):
        always = "always"
        if_set = "if-set"
        hidden = "hidden"

    class UIEditable(str, Enum):
        yes = "yes"
        no = "no"
        hidden = "hidden"

    id: int | None = None
    object_types: list[str]
    type: Annotated[Type, ExtractDictValue]
    related_object_type: str | None = None
    name: AlphaNumUnderscore
    label: str = ""
    group_name: str = ""
    description: str | None = None
    required: bool = False
    filter_logic: Annotated[FilterLogic, ExtractDictValue] = FilterLogic.loose
    ui_visible: Annotated[UIVisible, ExtractDictValue] = UIVisible.always
    ui_editable: Annotated[UIEditable, ExtractDictValue] = UIEditable.yes
    is_cloneable: bool = False
    default: dict | None = None
    related_object_filter: dict | None = None
    weight: int = 100
    validation_minimum: int | None = None
    validation_maximum: int | None = None
    validation_regex: str = ""
    choice_set: dict | None = None
    comments: str = ""


class CustomFieldList(BaseModel):
    custom_fields: list[CustomField]
