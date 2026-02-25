import tomllib

from flask import Flask
from rich import print

from src.types.config import Config

with open("config.toml", "rb") as f:
    config_data = tomllib.load(f)


config = Config.model_validate(config_data)
print(config)


app = Flask(__name__)

@app.route("/configs/user-data")
def user_data():
    return "hey"

@app.route("/configs/network-config")
def network_config():
    return "hey"
