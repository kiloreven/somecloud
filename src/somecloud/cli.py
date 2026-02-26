import click

from .ipam import cli as ipam_cli
from .proxmox import cli as prox_cli
from .core import cli as core_cli


@click.group()
def cli():
    pass

@cli.command()
def shell():
    from IPython import embed
    embed(colors="neutral")


cli.add_command(core_cli.cli, name="core")
cli.add_command(prox_cli.cli, name="proxmox")
cli.add_command(ipam_cli.cli, name="netbox")
