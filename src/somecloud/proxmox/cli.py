import click
from proxmoxer import ProxmoxAPI

from rich import print as rprint
from prettytable.colortable import ColorTable

from somecloud.core import conf
from .client import ProxAPI
from .service import tables
from .service.config import list_instances, first_instance

class CTX_KEYS:
    instance = "PROXMOX_INSTANCE"
    conf = "PROXMOX_CONF"
    client = "PROXMOX_CLIENT"
    table = "SHOW_TABLE"



@click.group()
@click.option(
    "--instance",
    type=click.Choice(choices=list_instances()), default=first_instance()
)
@click.pass_context
def cli(ctx, instance: str):
    ctx.ensure_object(dict)
    ctx.obj[CTX_KEYS.instance] = instance
    ctx.obj[CTX_KEYS.conf] = _conf = conf.proxmox[instance]
    ctx.obj[CTX_KEYS.client] = ProxAPI.from_config(_conf)


### Show
@cli.group()
@click.option("--table/--no-table", type=bool, default=True)
@click.pass_context
def show(ctx, table):
    ctx.ensure_object(dict)
    ctx.obj[CTX_KEYS.table] = table


@show.command()
@click.pass_context
def vms(ctx):
    client = ctx.obj[CTX_KEYS.client]
    _vms = client.get_vms()
    if ctx.obj[CTX_KEYS.table]:
        _table = tables.vms(_vms)
        print(_table)
        # print(
        #     f"{vm.vmid} - {vm.name} ({vm.status}) | "
        #     f"\tCPU: {vm.cpu}/{vm.cpus} | "
        #     f"RAM: {vm.mem.human_readable()}/{vm.maxmem.human_readable()} | "
        #     f"Disk: {vm.disk.human_readable()}/{vm.maxdisk.human_readable()} | "
        #     f"Net D/U: {vm.netin.human_readable()}/{vm.netout.human_readable()}"
        # )

    else:
        rprint(_vms)

@show.command()
@click.pass_context
def nodes(ctx):
    client = ctx.obj[CTX_KEYS.client]
    _nodes = client.get_nodes()
    if ctx.obj[CTX_KEYS.table]:
        _table = tables.nodes(_nodes)
        print(_table)
    else:
        rprint(_nodes)

@show.command()
@click.pass_context
def resources(ctx):
    client = ctx.obj[CTX_KEYS.client]
    _resources = client.client.cluster.resources.get()
    if ctx.obj[CTX_KEYS.table]:
        _table = tables.resources(_resources)
        print(_table)
    else:
        rprint(_resources)
