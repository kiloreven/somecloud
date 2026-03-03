from typing import Self, Generator
from urllib.parse import urljoin

import requests
from pydantic import BaseModel
from pynetbox import api

from somecloud.core import conf

from .types.config import Netbox
from .types import ipam, extras


def paginated_factory(path: str, model: BaseModel | None = None, with_instance_id: bool = False):
    _model = model
    def inner(func):
        def wrapper(cls, model: Literal[_model] | None = _model) -> Generator[dict] | Generator[BaseModel]:
            return cls._request_paginated(path, model=model, with_instance_id=with_instance_id)
        return wrapper
    return inner


class NetboxAPI:
    _host: str
    _token: str
    _instance_id: str
    _ignore_errors: bool

    API_PREFIX: str | None = "/api/"
    PAGINATE_LIMIT: int = 50

    def __init__(self, host: str, token: str, instance_id: str, ignore_errors: bool = False) -> Self:
        self._host = host
        self._token = token
        self._instance_id = instance_id
        self._ignore_errors = ignore_errors
        return super().__init__()

    def _paginated_factory(self, path: str, model: BaseModel | None = None):
        _model = model
        def func(model: BaseModel | None = _model):
            return self._request_paginated(path, model=model)
        return func

    def _get_url(self, path: str | None, url: str | None):
        if url is not None:
            if path is not None:
                raise ValueError("Only one of `url` and `path` can be used")
        elif path is not None:
            if self.API_PREFIX is not None:
                path = urljoin(self.API_PREFIX, path.lstrip("/"))
            url = urljoin(self._host, path)
        else:
            raise ValueError("Either `url` or `path` must be provided")
        return url

    def _request(
        self,
        method: str = "GET",
        path: str | None = None,
        url: str | None = None,
        return_json: bool = True,
        ignore_errors: bool = False,
        headers: dict | None = None,
        data: dict | None = None,
        params: dict | None = None,
        json: dict | None = None
    ):
        _headers = {"Authorization": f"Token {self._token}"}
        if headers is not None:
            _headers.update(headers)
        kwargs = {"headers": _headers}

        if data is not None:
            kwargs["data"] = data
        if params is not None:
            kwargs["params"] = params
        if json is not None:
            kwargs["json"] = json

        _url = self._get_url(path, url)

        response = requests.request(method, _url, **kwargs)

        if self._ignore_errors or ignore_errors:
            return response
        response.raise_for_status()
        return response.json()

    def _request_paginated(self, path: str | None = None, url: str | None = None, model: BaseModel | None = None, **kwargs):
        kwargs.pop("return_json", None)  # JSON is required for pagination, skipping is not an option
        kwargs.pop("method", None)  # Only get is supported
        with_instance_id = kwargs.pop("with_instance_id", False)
        params = {"limit": self.PAGINATE_LIMIT}  # Set default pagination limit
        params.update(kwargs.pop("params", {}))  # Override with any params from kwargs

        _next = self._get_url(path, url)
        while _next:
            data = self._request(method="GET", url=_next, params=params, **kwargs)
            for item in data["results"]:
                if model:
                    if with_instance_id:
                        item["_instance_id"] = self._instance_id
                    item = model(**item)
                yield item
            _next = data.get("next", None)

    @classmethod
    def from_config(cls, instance_name: str):
        config = conf.netbox[instance_name]
        return cls(host=config.host, token=config.token._secret_value, instance_id=config.instance_id)

    # IPAM
    @paginated_factory("/ipam/prefixes/", ipam.Prefix, with_instance_id=True)
    def get_prefixes(self): pass

    # Extras
    @paginated_factory("/extras/custom-fields/", extras.CustomField, with_instance_id=True)
    def get_custom_fields(self): pass
    def get_custom_field(self, instance_id: int):
        data = self._request(path=f"/extras/custom-fields/{instance_id}")
        return extras.CustomField(_instance_id=self._instance_id, **data)

    def get_custom_field_by_name(self, name: str):
        data = self._request(path=f"/extras/custom-fields/", params={"name": name})
        if items := data.get("results"):
            return extras.CustomField(_instance_id=self._instance_id, **items[0])
        return None

    def create_custom_field(self, instance: extras.CustomField):
        path = "/extras/custom-fields/"
        data = self._request("POST", path=path, json=instance.model_dump())
        return extras.CustomField(_instance_id=self._instance_id, **data)
