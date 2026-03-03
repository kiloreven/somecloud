import click

from somecloud.core import msg

from .service import load


@click.group()
@click.pass_context
def cli(ctx):
    pass


@cli.group()
@click.pass_context
def show(ctx):
    pass


@show.command()
@click.pass_context
def state(ctx):
    pass


@cli.group()
@click.pass_context
def update(ctx):
    pass


@update.command()
@click.pass_context
def state(ctx):
    msg.info("Checking state...")
    state = load.state_from_sources()
    if load.saved_state_is_different(state):
        load.write_state(state)
        msg.change("State updated")
    else:
        msg.info("State looks good")
