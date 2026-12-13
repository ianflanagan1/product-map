# product-map

A product map of an app: its pages, what's on each, who can use them, what people do there, the messages they can see and the choices it offers, in the words its screens use. It's what the [report-problem](https://github.com/ianflanagan1/claude-report-problem) skill reads to help colleagues describe a problem: it can offer them the app's real pages, buttons and messages as answers, and ask about what actually changes the app's behaviour, such as being logged in. Built on [cli-kit](../cli-kit).

Almost all of it is read from the code, the same every time. Claude writes only a few plain sentences for each page and action, and only when the facts read about it have changed since the last build.

```
$ product-map pending ~/projects/dog-cafe
[{"key": "page:favs", "facts": {...}}, ...]
➖ 2 waiting for a description.
$ product-map build ~/projects/dog-cafe
✅ Built the product map.
docs/product-map/map/index.md
```

## How it's built

1. **Read** (`adapters/`): the app's routes, which page each renders and whether it needs a login; each page's title, text, buttons, fields, tick boxes and links from its templates; the messages its scripts show; the messages its forms' checks fail with; and the choices in its enums. Code is read as text, never run.
2. **Describe** (Claude): each page and action gets a short description of what it's for and how people reach it, kept in `descriptions.json` with a fingerprint of the facts it was written from. While those facts don't change, nothing is asked of Claude again.
3. **Write** (`render.py`): the map as Markdown files in `map/`, below. What developers wrote in the code is shown to Claude to describe an entry but never written into the map. The map is rewritten only when what it says changes, so the version it names doesn't change on every commit.

## The map's files

A map is a folder, so Claude reads a large app's map a part at a time, as it reads a codebase: the index first, then only the areas a report is about, found by name or by searching for the words a colleague quotes.

| File | |
|---|---|
| `index.md` | the front matter, below; what's on every page; and each area, with its file, its pages and their addresses, and the things people do there |
| `areas/<area>.md` | an area's pages, each with its description, who can use it, what's on it, its links and the messages it can show; then the things people do there |
| `choices.md` | the choices the app offers, such as types and statuses |

An area is a part of the app as people find their way round it, read from its addresses: the pages under `/billing/...` are the area `billing`, named for its first page, and the things people do at `/billing/...` or `/api/v1/billing/...` go with them. Pages with no address, and things people do with no area of their own, are in `areas/other.md`.

## The app's settings

Settings the app's team shares are committed in its repository's `.config/` directory, as [repo-settings](../repo-settings) describes. product-map reads two files there, as they are in the worktree it's given, so a branch can change them. Its own is `.config/ianf-product-map.toml`:

```toml
#:schema https://raw.githubusercontent.com/ianflanagan1/product-map/main/schema/ianf-product-map.v1.json
version = 1                 # needed: the version of this file's format
name = "Shop"               # needed: what people call the app
adapter = "dog-cafe"        # needed: how its code is laid out: see below
source = "app"              # its code, from the repository's root; "." if left out
static = "static"           # its public scripts, if any; none if left out
out = "docs/product-map"    # where the map and its descriptions are kept; this if left out
```

The other is `.config/ianf-tracker.toml`, where problems with the app are filed: jira-tools' file, so a colleague's report goes where the team's own issues do; see jira-tools' `ianf-tracker.example.toml`. Without it, or without its `site` and `space`, there's no map: a map that couldn't say where to file a problem would leave a colleague with a report and nowhere to send it. A setting left out of `ianf-product-map.toml` takes its default, and the command says so.

The first line names the file's schema, so an editor with a TOML language server checks it as you type; [`schema/`](schema) has one for each version of the format.

Commit `out` with the app: the map and its descriptions are versioned and reviewed with the code they describe.

## The map's front matter

A map's `index.md` opens with TOML between `+++` lines, for scripts to read without reading the map: the report-problem skill's `maps.sh` reads the app's name and where to file from it, and `jira create --tracker <map>/index.md` files there.

```toml
+++
app = "Shop"
built_from = "v1.4.0-12-gabc1234, 2026-10-11"

[tracker]
version = 1
kind = "jira"
site = "your-site.atlassian.net"
space = "PROJ"
+++
```

`[tracker]` is a copy of `.config/ianf-tracker.toml`, version and all, so a change to it builds the map again; `built_from` alone changing doesn't.

## Commands

| Command | |
|---|---|
| `product-map pending [<dir>]` | prints, as JSON, each page and action waiting for a description, with its facts |
| `product-map describe [<dir>]` | keeps the descriptions on stdin, each under a `## <key>` line, an action's with a `Title:` line |
| `product-map build [<dir>] [--check]` | writes the map once everything is described; `--check` writes nothing and fails when it's out of date |
| `product-map publish <maps> [<dir>]` | installs the map in a folder of maps, such as `~/.claude/product-maps`, as the folder `<name>/` |

`<dir>` is the app's repository, the current folder by default.

## The product-map skill

`/product-map [<dir>]` runs `pending`, writes the descriptions waiting, gives them to `describe` and runs `build`. Only you start it. It can read the app's code but not change it, and it doesn't publish.

It runs on Haiku at low effort, as a subagent (`agents/describer.md`) that starts without your conversation and has only the Bash, Read, Grep and Glob tools. A caller waits for its result, as CI's `claude --print` needs.

Install it as a plugin, from this folder or from GitHub:

```
/plugin marketplace add ianflanagan1/product-map
/plugin install product-map@product-map
```

## Getting the map to colleagues

The map lives in the app's repository, where it's reviewed with the code. The report-problem plugin is public and has no maps: each machine keeps the maps it may see in `~/.claude/product-maps/`, which the skill reads each time it runs. So a map reaches colleagues apart from the plugin, and only those you give it to.

The folder is `product-maps` in Claude Code's own folder, on each system:

| System | Folder |
|---|---|
| macOS | `~/.claude/product-maps/`, that is `/Users/<you>/.claude/product-maps/` |
| Linux | `~/.claude/product-maps/`, that is `/home/<you>/.claude/product-maps/` |
| Windows | `%USERPROFILE%\.claude\product-maps\`, that is `C:\Users\<you>\.claude\product-maps\` |

With `CLAUDE_CONFIG_DIR` set, it's `product-maps` in that folder instead. Getting a map there:

1. On every push to main, the app's CI runs `build` (Dog Cafe's is `.github/workflows/product-map.yml`). When the map would change, Claude describes what's new and the workflow opens a pull request with the new map, so a person reads it before colleagues do.
2. Once that's merged, `product-map publish ~/.claude/product-maps` in the app's repository installs it on your machine. For a colleague, give them the folder `docs/product-map/map/` to save as `<name>` in their `product-maps` folder, where `<name>` is the app's name in lower case with hyphens, as `publish` names it.
3. Their next report uses it. Nothing to restart or update.

## Adapters

An adapter reads one kind of app into `facts.App`; everything after works for any. `dog-cafe` reads apps laid out like Dog Cafe: controllers listed in `config/routerRegisterFromAttributes.php` and routed by `#[Get]`-style attributes, pages in `resources/views/pages/<page>/`, form checks in `FormRequests`, messages in `ErrorCode.php` and choices in `src/Enums`. To read another kind, such as a Laravel app from `php artisan route:list --json` and its Blade templates and lang files, add a module to `adapters/` with a `scan(source, static)` function, list it in `adapters/__init__.py`, and test it against a miniature app in `tests/conftest.py`.

## Setup

```sh
cd ~/projects/cli/product-map
devbox run -- task setup   # turns on the git pre-commit hook, builds .venv, links product-map into ~/.local/bin, then direnv allow
```

It says so if `~/.local/bin` isn't on your PATH.

## Development

The tools, tasks and their settings come from python-preset-ianf-strict-2, which `pyproject.toml` takes as a dev dependency and `devbox.json` includes, both pinned to its release tag on GitHub.

Before each commit the hook runs `task pre-commit`: it applies ruff's fixes and formatting, then runs ruff, basedpyright, vulture, `uv audit` and the unit tests, and adds the fixers' changes to the commit. Stage everything first (`git add -A`): the hook refuses a commit that leaves changes unstaged or files untracked. `devbox run -- task check` is CI's version: it changes nothing, fails where a fixer would change a file, and runs the integration tests too. `devbox run -- task --list` lists the rest.

To run parallel Claude Code sessions, each in its own worktree, start each with `task agent:start` from the repository root. That needs the agent-worktrees repository checked out at `~/projects/go/agent-worktrees`; the other tasks work without it. `task setup` links the commands only in the main checkout, never in an agent slot.
