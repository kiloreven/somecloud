import os
import sys
from pathlib import Path
_src_path = os.path.join(Path(__file__).resolve().parent, "src")
if _src_path not in sys.path:
    sys.path.insert(0, _src_path)

from somecloud.cli import cli

if __name__ == "__main__":
    cli()

_cli = cli

# import tomllib

# import click
# from flask import Flask
# from rich import print








# app = Flask(__name__)
# 
# @app.route("/configs/user-data")
# def user_data():
#     return "hey"
# 
# @app.route("/configs/network-config")
# def network_config():
#     return "hey"
