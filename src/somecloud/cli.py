import click
import inspect
from tomllib import TOMLDecodeError

from pydantic import ValidationError

from .core.root_settings import CONFIG_FILE_PRESENT
from .core import msg, cli as core_cli
from .core.utils import get_ctx

_LOAD_FULL = CONFIG_FILE_PRESENT

if _LOAD_FULL:
    try:
        from .ipam import cli as ipam_cli
        from .local import cli as local_cli
        from .proxmox import cli as prox_cli
    except (TOMLDecodeError, ValidationError) as e:
        msg.error("Could not load config, run `sc core edit config` to edit the config file.")
        msg.error(f"Error: {e}")
        _LOAD_FULL = False
else:
    msg.warning(
        "\nConfig file is not present. "
        "Only basic commands are loaded. "
        'Run "sc core setup" to set up environment with sample config.\n'
    )


@click.group()
def cli():
    ctx = get_ctx()
    # Use the invocation path to set up aliases etc
    exec_path = inspect.stack()[-1][1]
    ctx["SC_EXECUTABLE"] = exec_path


@cli.command(hidden=True)
def shell():
    from IPython import embed

    embed(colors="neutral")


cli.add_command(core_cli.cli, name="core")


# Only load core commands if config could be loaded
if _LOAD_FULL:
    cli.add_command(ipam_cli.cli, name="netbox")
    cli.add_command(local_cli.cli, name="local")
    cli.add_command(prox_cli.cli, name="proxmox")
