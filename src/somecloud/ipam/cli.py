import click

from rich import print as rprint

from somecloud.core import conf

from .client import NetboxAPI
from .service.config import list_instances, first_instance
from .types.ipam import PrefixList
from .types.extras import CustomFieldList


class CTX_KEYS:
    instance = "NETBOX_INSTANCE"
    conf = "NETBOX_CONF"
    client = "NETBOX_CLIENT"
    table = "SHOW_TABLE"

@click.group()
@click.option(
    "--instance",
    type=click.Choice(choices=list_instances()), default=first_instance()
)
@click.pass_context
def cli(ctx, instance):
    ctx.ensure_object(dict)
    ctx.obj[CTX_KEYS.instance] = instance
    ctx.obj[CTX_KEYS.conf] = _conf = conf.netbox[instance]
    ctx.obj[CTX_KEYS.client] = NetboxAPI.from_config(_conf)

### Show
@cli.group()
@click.option("--table/--no-table", type=bool, default=True)
@click.pass_context
def show(ctx, table):
    ctx.ensure_object(dict)
    ctx.obj[CTX_KEYS.table] = table

@show.command()
@click.pass_context
def prefixes(ctx):
    client = ctx.obj[CTX_KEYS.client]
    prefixes = client.get_prefixes()
    prefix_list = PrefixList(prefixes=list(prefixes))
    rprint(prefix_list.model_dump(exclude_none=True))

@show.command()
@click.pass_context
def custom_fields(ctx):
    client = ctx.obj[CTX_KEYS.client]
    custom_fields = client.get_custom_fields()
    prefix_list = CustomFieldList(custom_fields=list(custom_fields))
    rprint(custom_field_list.model_dump(exclude_none=True))


