import click

info = lambda msg: click.secho(msg, fg="cyan")
success = lambda msg: click.secho(msg, fg="green")
change = lambda msg: click.secho(msg, fg="magenta")
change_ba = lambda msg, before, after: change(f"{msg}\n\tBefore: {before}\n\tAfter: {after}\n")
warning = lambda msg: click.secho(msg, fg="yellow")
error = lambda msg: click.secho(msg, fg="red", err=True)
