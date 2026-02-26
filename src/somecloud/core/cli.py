import click
from rich import print

from . import conf


@click.group()
def cli():
    pass

@cli.command()
def show_config():
    print(conf)
