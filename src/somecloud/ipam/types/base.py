from pydantic import BaseModel


class BaseNetboxModel(BaseModel):
    _instance_id: str | None

    def __init__(self, **kwargs):
        self._instance_id = kwargs.pop("_instance_id", None)
        super().__init__(**kwargs)
