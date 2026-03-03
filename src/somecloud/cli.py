import click

from .core import cli as core_cli
from .ipam import cli as ipam_cli
from .local import cli as local_cli
from .proxmox import cli as prox_cli


@click.group()
def cli():
    pass


@cli.command()
def shell():
    from IPython import embed
    embed(colors="neutral")


cli.add_command(core_cli.cli, name="core")
cli.add_command(ipam_cli.cli, name="netbox")
cli.add_command(local_cli.cli, name="local")
cli.add_command(prox_cli.cli, name="proxmox")
