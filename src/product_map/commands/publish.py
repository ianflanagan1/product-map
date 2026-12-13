"""`product-map publish <maps> [<dir>]`: install the product map in a folder of maps."""

import argparse
from pathlib import Path
from typing import final

from cli_kit import cli
from cli_kit.outcome import Done, NothingToDo, Precondition

from product_map import config
from product_map.commands.build import FOLDER, read, write

_DESCRIPTION = """\
Copies the product map of the app in <dir>, the current folder by default, into the folder of
installed maps <maps>, as a folder named for the app, replacing an older map of the app whole.
The report-problem skill reads that folder, ~/.claude/product-maps on each machine, each time it
runs, so the next report uses the new map. A folder that already has this map is left as it is.
"""


@final
class _Arguments(argparse.Namespace):
    """publish's arguments: the folder of maps, which argparse always gives as it's required, and
    the app's repository."""

    maps: str
    dir: str = "."

    def __init__(self, *, maps: str, **parsed: object) -> None:
        super().__init__(**parsed)
        self.maps = maps


def register(subparsers: cli.Subparsers) -> None:
    parser = subparsers.add_command(
        "publish",
        "install the product map in a folder of maps",
        _DESCRIPTION,
        _Arguments,
        lambda args: publish(Path(args.maps).expanduser(), Path(args.dir)),
    )
    _ = parser.add_argument("maps", help="the folder of maps, such as ~/.claude/product-maps")
    _ = parser.add_argument("dir", nargs="?", default=".", help="the app's repository")


def publish(maps: Path, root: Path) -> Done | NothingToDo:
    settings = config.load(root)
    files = read(settings.out / FOLDER)
    if "index.md" not in files:
        raise Precondition(f"No map in {settings.out / FOLDER}.", f"Run product-map build {root}.")
    target = maps / settings.slug
    # The single file earlier versions installed, which the folder replaces.
    old_file = maps / f"{settings.slug}.md"
    if read(target) == files and not old_file.exists():
        return NothingToDo(f"{maps} already has this map of {settings.name}.")
    write(target, files)
    old_file.unlink(missing_ok=True)
    return Done(f"Published the map of {settings.name}.", str(target / "index.md"))
