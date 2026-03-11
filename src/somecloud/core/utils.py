import os

import click

from .root_settings import PATHS

def get_secret(filename: str) -> str:
    file_path = os.path.join(PATHS["SECRETS_DIR"], filename)
    if not os.path.isfile(file_path):
        raise ValueError("Password does not exist in secrets dir")
    with open(file_path) as f:
        secret = f.read().strip("\n")
    return secret


def get_ctx() -> dict:
    context = click.get_current_context()
    context.ensure_object(dict)
    return context.obj
