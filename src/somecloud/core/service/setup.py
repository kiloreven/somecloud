import os
import shutil
import subprocess
from pathlib import Path
from typing import Literal, Protocol

import click

from ..root_settings import PATHS, CONFIG_FILE_PRESENT
from .. import msg
from ..utils import get_ctx

_SOMECLOUD_SHELL_SUFFIX = "managed by somecloud"
_AUTOCOMPLETE_SRC = os.path.join(PATHS["SRC_DIR"], ".shell-autocomplete")


def _autocomplete_path_for_shell(shell: str) -> str:
    return os.path.join(_AUTOCOMPLETE_SRC, shell)


def info():
    msg.info("Showing current somecloud setup\n")
    dirs = (
        ("ROOT_DIR", "Root"),
        ("SECRETS_DIR", "Secrets"),
        ("STATE_DIR", "App state"),
        ("LOG_DIR", "Logs"),
    )
    msg.info("# Directories #")
    for name, desc in dirs:
        msg.info(f"    {desc}: {PATHS[name]}")

    msg.info("\n# Config #")
    msg.info(f"    Config file: {PATHS["CONFIG_PATH"]}")

    if CONFIG_FILE_PRESENT:
        pass
    else:
        msg.warning("\nMore info will be available when the config file is present.")


def create_directories():
    _config_dir = Path(PATHS["CONFIG_PATH"]).resolve().parent
    msg.info("Checking config directory...")

    if os.path.isdir(_config_dir):
        msg.success("Config directory found!")
    else:
        msg.change("Config directory not found, creating")
        os.mkdir(_config_dir, mode=0o700)

    msg.info("Checking secrets directory...")
    if os.path.isdir(PATHS["SECRETS_DIR"]):
        msg.success("Secrets directory found!")
    else:
        msg.change("Secrets directory not found, creating")
        os.mkdir(PATHS["SECRETS_DIR"], mode=0o700)

    msg.info("Checking state directory...")
    if os.path.isdir(PATHS["STATE_DIR"]):
        msg.success("State directory found!")
    else:
        msg.change("State directory not found, creating")
        os.mkdir(PATHS["STATE_DIR"], mode=0o700)

    msg.info("Checking logs directory...")
    if os.path.isdir(PATHS["LOG_DIR"]):
        msg.success("Logs directory found!")
    else:
        msg.change("Logs directory not found, creating")
        os.mkdir(PATHS["LOG_DIR"], mode=0o700)


def seed_config():
    msg.info("Checking for config file...")
    if os.path.isfile(PATHS["CONFIG_PATH"]):
        msg.success("Config file found!")
    else:
        msg.change("Creating config file from example...")
        example_config = os.path.join(PATHS["ROOT_DIR"], "config.toml.example")
        shutil.copy(example_config, PATHS["CONFIG_PATH"])

    msg.info(f"Config file: {PATHS["CONFIG_PATH"]}")


def _update_bashrc(bashrc_path: str, prefix: str, suffix: str, line: str) -> bool:
    new_line = f"{line}  # {suffix}\n"
    match_found = False
    with open(bashrc_path, "r") as _file:
        lines = _file.readlines()
        for idx, old_line in enumerate(lines):
            match = old_line.startswith(prefix) and old_line.strip("\n").endswith(suffix)
            if match:
                if old_line == new_line:
                    msg.success("Bash line is OK!")
                    return False
                msg.change_ba("Altering existing line...", before=old_line.strip("\n"), after=new_line.strip("\n"))
                lines[idx] = new_line
                match_found = True
        if not match_found:
            msg.change("Line not found, appending...")
            lines.append(new_line)

        msg.change("Writing updated .bashrc...")
        ctx = get_ctx()
        if not ctx.get("UPDATE_BASHRC", False):
            click.confirm(f"About to update {bashrc_path} -- are you sure you want to do that?", abort=True)
            # Confirmation is valid for consecutive invocations
            ctx["UPDATE_BASHRC"] = True
        with open(bashrc_path, "w") as f:
            f.writelines(lines)
        return True


def update_bashrc(executable_path: str):
    bashrc_path = os.path.join(Path.home(), ".bashrc")

    correct_line_alias = f'alias sc="{executable_path}"'
    correct_line_autocomplete = f"source \"{_autocomplete_path_for_shell('bash')}\""

    msg.info("Checking alias...")
    new_alias = _update_bashrc(
        bashrc_path=bashrc_path,
        # The alias could be different from "sc"
        prefix="alias ",
        suffix=_SOMECLOUD_SHELL_SUFFIX,
        line=correct_line_alias,
    )
    msg.info("Checking autocomplete...")
    new_autocomplete = _update_bashrc(
        bashrc_path=bashrc_path,
        # We don't know the path of the code dir, so can't match on more than "source "
        prefix="source ",
        suffix=_SOMECLOUD_SHELL_SUFFIX,
        line=correct_line_autocomplete,
    )
    if new_alias or new_autocomplete:
        msg.info("\n~/.bashrc has been updated -- remember to load the updated file\n\n\t$ source ~/.bashrc\n")


class ShellSetupFunc(Protocol):
    def __call__(self, executable_path: str): ...


def run_setup(shell: Literal["bash", "zsh", "fish"], executable_path: str):
    shell_funcs: dict[str, ShellSetupFunc] = {"bash": update_bashrc}
    shell_func = shell_funcs.get(shell)
    if not shell_func:
        raise RuntimeError(f"No configuration for shell: {shell}")

    # TODO: Add symlink in ~/.local/bin rather than alias
    # TODO: put autocomplete deployment under a separate command

    seed_config()
    create_directories()
    update_bashrc(executable_path)


def compile_autocompletes(executable_path: str):
    executable_name = os.path.basename(executable_path)
    msg.info(f"Compiling autocompletes to {_AUTOCOMPLETE_SRC}...")
    shells = ["bash", "zsh", "fish"]
    for shell in shells:
        env = {f"_{executable_name}_COMPLETE".upper(): f"{shell}_source"}
        capture = subprocess.run([executable_path], env=env, capture_output=True)
        content = capture.stdout

        dst = _autocomplete_path_for_shell(shell)
        if os.path.isfile(dst):
            with open(dst, "rb") as f:
                current_content = f.read()
        else:
            current_content = None

        if content == current_content:
            msg.success(f"Autocomplete for {shell} is already up-to-date!")
        else:
            with open(dst, "wb") as f:
                f.write(content)
            msg.change(f"Autocomplete for {shell} has been updated")
