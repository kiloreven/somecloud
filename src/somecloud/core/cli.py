import os.path
from enum import Enum

import click
from iterfzf import iterfzf
from rich import print

from .root_settings import PATHS
from .service import setup as service
from .service.edit import edit_file
from .utils import get_ctx


class Shell(str, Enum):
    bash = "bash"
    zsh = "zsh"
    fish = "fish"


@click.group()
def cli() -> None:
    pass


### Config
@cli.command()
def show_config():
    from . import conf

    print(conf)


### Setup
@cli.command()
@click.argument("shell", type=click.Choice(Shell))
def setup(shell):
    ctx = get_ctx()
    service.run_setup(shell=shell.value, executable_path=ctx["SC_EXECUTABLE"])


### Info
@cli.command()
def info():
    service.info()


### Edit
@cli.group(help="Edit various files. Will use $EDITOR to invoke editor. File is committed on exit if saved.")
def edit():
    pass


@edit.command(help="Edit main configuration.")
def config():
    edit_file(PATHS["CONFIG_PATH"])


@edit.command(
    help="Edit a named secret. Creates new secret if it does not exist from before. If called without "
    "arguments, you can select from a list of existing secrets."
)
@click.argument("secret_name", required=False)
def secret(secret_name):
    if not secret_name:
        secrets = os.listdir(PATHS["SECRETS_DIR"])
        secret_name = iterfzf(secrets)
    edit_file(os.path.join(PATHS["SECRETS_DIR"], secret_name))


@edit.command(hidden=True, help="For testing and debugging")
def test():
    edit_file(os.path.join(PATHS["STATE_DIR"], "test"))


### Autocomplete
@cli.command(hidden=True, help="Only used during development")
def compile_autocomplete():
    ctx = get_ctx()
    service.compile_autocompletes(ctx["SC_EXECUTABLE"])
