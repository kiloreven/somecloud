import click

from .proxmox import cli as prox_cli
from .core import cli as core_cli


@click.group()
def cli():
    pass


cli.add_command(prox_cli.cli, name="proxmox")
cli.add_command(core_cli.cli, name="core")
