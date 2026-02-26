from enum import Enum

from pydantic import BaseModel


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

    object_types: list[str]
    type: Type | None = None
    related_object_type: str | None = None
    name: str
    label: str | None = None
    group_name: str | None = None
    description: str | None = None
    required: bool = False
    filter_logic: FilterLogic | None = None
    ui_visible: UIVisible | None = None
    ui_editable: UIEditable | None = None
    is_cloneable: bool = False
    default: dict | None = None
    related_object_filter: dict | None = None
    weight: int | None = None
    validation_minimum: int | None = None
    validation_maximum: int | None = None
    validation_regex: str | None = None
    choice_set: dict | None = None
    comments: str | None = None


class CustomFieldList(BaseModel):
    custom_fields: list[CustomField]
