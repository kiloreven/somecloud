from argparse import OPTIONAL
from typing import Generator, Literal, TypeVar, TypedDict, NotRequired, Optional, overload, Callable, Protocol, Iterable
from urllib.parse import urljoin

import requests
from pydantic import BaseModel
from requests import Response

from somecloud.core import conf

from .types import ipam, extras
from .types.extras import CustomField

PydanticModelType = TypeVar("PydanticModelType", bound=type[BaseModel])
PydanticModelInstanceType = TypeVar("PydanticModelInstanceType", bound=BaseModel)


def paginated_factory(path: str, model: PydanticModelType | None = None, with_instance_id: bool = False):

    def inner(func):
        def wrapper(cls, _model: PydanticModelType | None = model) -> Generator[dict] | Generator[BaseModel]:
            return cls._request_paginated(path, model=_model, with_instance_id=with_instance_id)

        return wrapper

    return inner


class RequestKwargs(TypedDict):
    json: NotRequired[dict]
    headers: NotRequired[dict[str, str]]
    data: NotRequired[dict[str, str]]
    params: NotRequired[dict[str, str]]


RestMethodType = Literal["GET", "POST", "PUT", "PATCH", "DELETE"]


class RestPathType(TypedDict):
    path: str
    model: type[BaseModel]
    methods: RestMethodType | tuple[RestMethodType]
    with_instance_id: NotRequired[bool]


class GeneratedAPIMethod(Protocol):
    # GET [list]
    @overload
    def __call__(self, return_raw: bool) -> PydanticModelInstanceType | Response: ...

    # POST
    @overload
    def __call__(
        self, instance: PydanticModelInstanceType, return_raw: bool
    ) -> PydanticModelInstanceType | Response: ...

    # GET, DELETE [instance]
    @overload
    def __call__(self, instance_id: int, return_raw: bool) -> PydanticModelInstanceType | Response: ...

    # PUT
    @overload
    def __call__(
        self, instance_id: int, instance: PydanticModelInstanceType, return_raw: bool
    ) -> PydanticModelInstanceType | Response: ...


class NetboxAPI:
    _host: str
    _token: str
    _instance_id: str
    _ignore_errors: bool

    API_PREFIX: str | None = "/api/"
    PAGINATE_LIMIT: int = 50

    def __init__(self, host: str, token: str, instance_id: str, ignore_errors: bool = False):
        self._host = host
        self._token = token
        self._instance_id = instance_id
        self._ignore_errors = ignore_errors
        super().__init__()

    def _get_url(self, path: str | None, url: str | None) -> str:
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
        json: dict | None = None,
    ):
        _headers = {"Authorization": f"Token {self._token}"}
        if headers is not None:
            _headers.update(headers)
        kwargs: RequestKwargs = {"headers": _headers}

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
        if return_json:
            return response.json()
        return response

    def _request_paginated(
        self, path: str | None = None, url: str | None = None, model: type[BaseModel] | None = None, **kwargs
    ):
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

    def _get_object(
        self, path: str, instance_id: int, model: type[PydanticModelInstanceType], return_raw: bool = False
    ) -> PydanticModelInstanceType | Response:
        _path = urljoin(path, f"{instance_id}/")
        response = self._request(path=path, return_json=False)
        if return_raw:
            return response
        _kwargs = response.json()
        _kwargs["_instance_id"] = self._instance_id
        return model(**_kwargs)

    def _create_object(
        self,
        path: str,
        instance: PydanticModelInstanceType,
        model: type[PydanticModelInstanceType],
        return_raw: bool = False,
    ) -> PydanticModelInstanceType | Response:
        response = self._request(path=path, method="POST", json=instance.model_dump(), return_json=False)
        if return_raw:
            return response
        _kwargs = response.json()
        _kwargs["_instance_id"] = self._instance_id
        return model(**_kwargs)

    @classmethod
    def from_config(cls, instance_name: str):
        config = conf.netbox[instance_name]
        return cls(host=config.host, token=config.token._secret_value, instance_id=config.instance_id)

    # IPAM
    @paginated_factory("/ipam/prefixes/", ipam.Prefix, with_instance_id=True)
    def get_prefixes(self):
        pass

    # Extras
    @paginated_factory("/extras/custom-fields/", extras.CustomField, with_instance_id=True)
    def get_custom_fields(self):
        pass

    def get_custom_field(self, instance_id: int):
        data = self._request(path=f"/extras/custom-fields/{instance_id}")
        return extras.CustomField(**data)

    def get_custom_field_by_name(self, name: str):
        data = self._request(path=f"/extras/custom-fields/", params={"name": name})
        if items := data.get("results"):
            return extras.CustomField(**items[0])
        return None

    def create_custom_field(self, instance: extras.CustomField):
        path = "/extras/custom-fields/"
        data = self._request("POST", path=path, json=instance.model_dump())
        return extras.CustomField(**data)
