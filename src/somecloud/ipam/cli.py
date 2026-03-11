import click

from rich import print as rprint

from .client import NetboxAPI
from .service import tables
from .service.config import list_instances, first_instance
from .service.setup import setup_netbox
from .types.extras import CustomFieldList
from .types.ipam import PrefixList
from ..core import msg
from ..core.utils import get_ctx


class CTX_KEYS:
    instance = "NETBOX_INSTANCE"
    conf = "NETBOX_CONF"
    client = "NETBOX_CLIENT"
    raw = "SHOW_TABLE"


@click.group()
@click.option("-i", "--instance", type=click.Choice(choices=list_instances()), default=first_instance())
def cli(instance):
    ctx = get_ctx()
    ctx[CTX_KEYS.instance] = instance
    ctx[CTX_KEYS.client] = NetboxAPI.from_config(instance)
    msg.info(f"\n# Current Netbox instance: {instance} #")


@cli.command()
@click.option("--commit", is_flag=True)
def setup(commit: bool):
    ctx = get_ctx()
    instance_name = ctx[CTX_KEYS.instance]
    client = ctx[CTX_KEYS.client]
    setup_netbox(instance_name, client, commit=commit)
    if not commit:
        msg.warning('Changes are not committed. Re-run with "--commit" to apply changes.')


### Show
@cli.group()
@click.option("-r", "--raw", is_flag=True)
def show(raw):
    ctx = get_ctx()
    ctx[CTX_KEYS.raw] = raw


@show.command()
def prefixes():
    ctx = get_ctx()
    client = ctx[CTX_KEYS.client]
    _prefixes = client.get_prefixes()
    if ctx[CTX_KEYS.raw]:
        prefix_list = PrefixList(prefixes=list(_prefixes))
        rprint(prefix_list.model_dump(exclude_none=True))
    else:
        _table = tables.prefixes(_prefixes)
        click.echo(_table, color=True)


@show.command()
def custom_fields():
    ctx = get_ctx()
    client = ctx[CTX_KEYS.client]
    _custom_fields = client.get_custom_fields()
    custom_field_list = CustomFieldList(custom_fields=list(_custom_fields))
    rprint(custom_field_list.model_dump(exclude_none=True))
