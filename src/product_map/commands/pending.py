"""`product-map pending [<dir>]`: list the pages and actions waiting for a description."""

import argparse
import json
from pathlib import Path
from typing import final

from cli_kit import cli
from cli_kit.outcome import NothingToDo

from product_map import config, descriptions, scan

_DESCRIPTION = """\
Prints, as JSON, each page and action of the app in <dir>, the current folder by default, whose
description is missing or was written from facts that have since changed: its key and its facts.
Describe them with product-map describe.
"""


@final
class _Arguments(argparse.Namespace):
    dir: str = "."


def register(subparsers: cli.Subparsers) -> None:
    parser = subparsers.add_command(
        "pending",
        "list the pages and actions waiting for a description",
        _DESCRIPTION,
        _Arguments,
        lambda args: pending(Path(args.dir)),
    )
    _ = parser.add_argument("dir", nargs="?", default=".", help="the app's repository")


def pending(root: Path) -> NothingToDo:
    settings = config.load(root)
    waiting = descriptions.pending(scan.app(settings), descriptions.load(settings.out))
    if not waiting:
        return NothingToDo("Every page and action is described.")
    print(json.dumps([{"key": e.key, "facts": e.facts()} for e in waiting], indent=2))
    return NothingToDo(f"{len(waiting)} waiting for a description.")
