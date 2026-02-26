from pydantic import SecretStr

from ..utils import get_secret


def secretstr_from_file(filename: str) -> SecretStr:
    return SecretStr(get_secret(filename))
