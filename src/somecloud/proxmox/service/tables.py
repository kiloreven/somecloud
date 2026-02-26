from prettytable.colortable import ColorTable

from ..types.nodes import VM


def vms(vms: list[VM]):
    fields = ["Node", "VMID", "Name", "Status", "CPU", "RAM", "Disk", "Net DL/UL"]
    rows = []
    for vm in vms:
        cpu = f"{round(vm.cpu, 3)}/{vm.cpus}"
        ram = f"{vm.mem.human_readable()}/{vm.maxmem.human_readable()}"
        disk = f"{vm.disk.human_readable()}/{vm.maxdisk.human_readable()}"
        net = f"{vm.netin.human_readable()}/{vm.netout.human_readable()}"
        rows.append([vm.node, vm.vmid, vm.name, vm.status, cpu, ram, disk, net])
    table = ColorTable(field_names=fields, align="l", sortby="VMID")
    table.align.update({field: "r" for field in fields[4:]})
    table.add_rows(rows)
    return table


def resources(data: dict):
    keys = []
    for d in data:
        keys.extend(list(d.keys()))
    headers = set(keys)
    rows = [[d.get(key, "") for key in headers] for d in data]
    table = ColorTable(field_names=headers, aligh="l")
    table.add_rows(rows)
    return table
