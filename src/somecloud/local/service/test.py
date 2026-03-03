from somecloud.core import conf
from ..types.state import HostState


def hosts_state_from_config():
    return [HostState(status=HostState.Status.planned, **host.model_dump()) for host in conf.hosts.hosts]
