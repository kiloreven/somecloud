from somecloud.core import conf


def list_instances():
    return list(conf.proxmox.keys())


def first_instance():
    instances = list_instances()
    if not instances:
        return None
    return instances[0]
