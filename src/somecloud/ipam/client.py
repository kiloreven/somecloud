from typing import Self, Generator
from urllib.parse import urljoin

import requests
from pydantic import BaseModel
from pynetbox import api

from .types.config import Netbox
from .types import ipam


def paginated_factory(path: str, model: BaseModel | None = None):
    _model = model
    def inner(func):
        def wrapper(cls, model: Literal[_model] | None = _model) -> Generator[dict] | Generator[BaseModel]:
            return cls._request_paginated(path, model=model)
        return wrapper
    return inner


class NetboxAPI:
    _host: str
    _token: str

    API_PREFIX: str | None = "/api/"
    PAGINATE_LIMIT: int = 50

    def __init__(self, host: str, token: str) -> Self:
        self._host = host
        self._token = token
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
        path: str | None = None,
        url: str | None = None,
        method: str = "GET",
        return_json: bool = True,
        ignore_errors: bool = False,
        headers: dict | None = None,
        data: dict | None = None,
        params: dict | None = None
    ):
        _headers = {"Authorization": f"Token {self._token}"}
        if headers is not None:
            _headers.update(headers)
        kwargs = {"headers": _headers}

        if data is not None:
            kwargs["data"] = data
        if params is not None:
            kwargs["params"] = params

        _url = self._get_url(path, url)

        response = requests.request(method, _url, **kwargs)

        if ignore_errors:
            if return_json:
                raise ValueError("Cannot ignore errors when returning JSON")
            return response
        response.raise_for_status()
        return response.json()

    def _request_paginated(self, path: str | None = None, url: str | None = None, model: BaseModel | None = None, **kwargs):
        kwargs.pop("return_json", None)  # JSON is required for pagination, skipping is not an option
        kwargs.pop("method", None)  # Only get is supported
        params = {"limit": self.PAGINATE_LIMIT}  # Set default pagination limit
        params.update(kwargs.pop("params", {}))  # Override with any params from kwargs

        _next = self._get_url(path, url)
        while _next:
            data = self._request(method="GET", url=_next, params=params, **kwargs)
            for item in data["results"]:
                if model:
                    item = model(**item)
                yield item
            _next = data.get("next", None)

    @classmethod
    def from_config(cls, config: Netbox):
        return cls(host=config.host, token=config.token._secret_value)

    @paginated_factory("/ipam/prefixes", ipam.Prefix)
    def get_prefixes(self): pass

    @paginated_factory("/extras/custom_fields", ipam.Prefix)
    def get_custom_fields(self): pass




    # get_prefixes = _paginated_factory(self, "/ipam/prefixes/", model=ipam.Prefix)
    # def get_prefixes(self, model: BaseModel | None = ipam.Prefix):
    #     path = "/ipam/prefixes/"
    #     return self._request_paginated(path, model=model)

    # def get_custom_fields(self, model: BaseModel | None = 
