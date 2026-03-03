import os

from typing import TYPE_CHECKING
from pathlib import Path

from somecloud.core import conf


if TYPE_CHECKING:
    from somecloud.local.types.state import State


def state_from_sources():
    from ..types.state import State, HostState
    state = State(
        hosts=[
            HostState(status=HostState.Status.planned, **host.model_dump())
            for host in conf.hosts.hosts
        ]
    )
    return state


def post_process_state_load(state: "State"):
    pass


def write_state(state: "State") -> None:
    data = state.model_dump_json(indent=2)
    with open(conf.CONFIG_PATH, "w") as f:
        f.write(data)


def read_state() -> State:
    if not os.path.isfile(conf.CONFIG_PATH):
        Path(conf.CONFIG_PATH).touch()
    with open(conf.CONFIG_PATH) as f:
        data = f.read()
    from somecloud.core.types.state import State
    state = State.model_validate_json(data)
    return state


def saved_state_is_different(state: "State"):
    saved_state = read_state()
    is_equal = state == saved_state
    return not is_equal
