from proxmoxer import ProxmoxAPI

from .types.nodes import VM, Node


class ProxAPI:
    client: ProxmoxAPI

    def __init__(self, host: str, user: str, password: str, verify_ssl: bool = False):
        self.client = ProxmoxAPI(host, user=user, password=password, verify_ssl=verify_ssl)

    @classmethod
    def from_config(cls, config: configtypes.Proxmox) -> ProxAPI:
        return cls(host=config.host, user=config.username, password=config.password._secret_value)

    def get_nodes(self) -> list[Node]:
        return [Node(**node) for node in self.client.nodes.get()]

    def get_vms(self):
        vms = []
        nodes = self.get_nodes()
        for node in nodes:
            node_vms = self.client.nodes(node.node).qemu().get()
            vms.extend([VM(node=node.node, **vm) for vm in node_vms])
        return vms
