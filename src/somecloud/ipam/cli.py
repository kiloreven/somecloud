import click

from rich import print as rprint

from .client import NetboxAPI
from .service import tables
from .service.config import list_instances, first_instance
from .service.setup import setup_netbox
from .types.extras import CustomFieldList
from .types.ipam import PrefixList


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
    ctx.obj[CTX_KEYS.client] = NetboxAPI.from_config(instance)


@cli.command()
@click.option("--commit", is_flag=True)
@click.pass_context
def setup(ctx, commit: bool):
    instance_name = ctx.obj[CTX_KEYS.instance]
    client = ctx.obj[CTX_KEYS.client]
    print("Commit:", commit)
    setup_netbox(instance_name, client, commit=commit)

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
    if ctx.obj[CTX_KEYS.table]:
        _table = tables.prefixes(prefixes)
        print(_table)
    else:
        prefix_list = PrefixList(prefixes=list(prefixes))
        rprint(prefix_list.model_dump(exclude_none=True))

@show.command()
@click.pass_context
def custom_fields(ctx):
    client = ctx.obj[CTX_KEYS.client]
    custom_fields = client.get_custom_fields()
    custom_field_list = CustomFieldList(custom_fields=list(custom_fields))
    rprint(custom_field_list.model_dump(exclude_none=True))


