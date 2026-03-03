from pydantic import SecretStr

from ..utils import get_secret

RE_IPAM = r'^local|netbox\.[a-zA-Z0-9_-]+$'

def secretstr_from_file(filename: str) -> SecretStr:
    return SecretStr(get_secret(filename))
