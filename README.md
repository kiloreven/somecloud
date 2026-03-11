# somecloud

a bit more than [nocloud](https://docs.cloud-init.io/en/latest/reference/datasources/nocloud.html)

## Setup

1. Set up [`uv`](https://docs.astral.sh/uv/)
2. Install and setup package

```
# Install dependencies
uv sync

# Set up directories and shell alias
uv run sc core setup bash  # other shells currently unsupported
# Confirm that you want to alter .bashrc

# Load alias etc.
source ~/.bashrc
```

...and that should be it. `sc` should be available as a command now.

Run `sc core info` to see where config etc. has ended up.

You can edit the config by running `sc core edit config`
