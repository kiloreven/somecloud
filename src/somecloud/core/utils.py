import os

from .root_settings import SECRET_DIR

def get_secret(filename: str) -> str:
    file_path = os.path.join(SECRET_DIR, filename)
    if not os.path.isfile(file_path):
        raise ValueError("Password does not exist in secrets dir")
    with open(file_path) as f:
        secret = f.read().strip("\n")
    return secret
