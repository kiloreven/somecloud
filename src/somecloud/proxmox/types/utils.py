from typing import Annotated, Any

from pydantic import BeforeValidator
from pydantic_extra_types.pendulum_dt import Duration


def int_to_duration(value: Any) -> Any:
    if isinstance(value, int):
        return f"PT{value}S"
    return value

ProxDuration = Annotated[Duration, BeforeValidator(int_to_duration)]
