# Agent setup — Claude Code, OpenCode, Codex, Cursor, plain shell

The skill is plain Markdown plus a Python CLI. Any agent that can read a file and run a shell command can
use it; the plugin packaging is only a convenience for Claude Code.

## Common requirements

- **Python 3.12+** in the environment that runs the tools.
- **Windows + desktop PowerPoint 16** for `look`, `glance`, `watch` and `compare`; the other commands run
  anywhere.
- The repository cloned locally, e.g. `C:\tools\skill-for-pptx` or `~/src/skill-for-pptx`.
- `PYTHONUTF8=1` on Windows (the guides and the deck may contain Vietnamese/Japanese text).
- The agent must be allowed to run shell commands and read files outside its own workspace (the repo and
  the deck live somewhere on disk). A sandbox that blocks COM cannot run the native commands; that is a
  limitation to state, not to fake.

Install once:

```bash
git clone https://github.com/togcoder/skill-for-pptx.git
cd skill-for-pptx
python -m venv .venv
# Windows: .venv\Scripts\Activate.ps1 ; Linux/macOS: source .venv/bin/activate
pip install -r requirements-dev.txt
python scripts/pptx_tools.py inventory "path/to/any.pptx"   # smoke test (no PowerPoint needed)
```

## Claude Code — plugin (recommended)

```text
/plugin marketplace add togcoder/skill-for-pptx
/plugin install pptx-motion@togcoder-pptx
```

The plugin exposes `skills/pptx` (entry `skills/pptx/SKILL.md`, small-model page `CARD.md`) and
`skills/script-writer`. The Python toolbox is **not** bundled: keep a checkout and pass absolute paths to
`scripts/pptx_tools.py`. To update: `/plugin marketplace update togcoder-pptx` then reinstall the plugin.

## Claude Code — from a checkout

Open Claude Code in the deck's folder and add this to its `CLAUDE.md` (or the repo's):

```markdown
## PPTX work
- Read `C:\tools\skill-for-pptx\skills\pptx\SKILL.md` before any slide work.
- Run the toolkit only through:
  `python "C:\tools\skill-for-pptx\scripts\pptx_tools.py" <command> …`
- Python 3.12+, `PYTHONUTF8=1` on Windows; `look`/`glance`/`watch`/`compare` need PowerPoint 16.
- Do not call other files in `scripts/`; see `scripts/README.md`.
```

Use the absolute path when the current folder is not the repository.

## OpenCode

OpenCode reads `AGENTS.md` from the project. Add a project section (or a dedicated `AGENTS.md`) in the
deck's folder:

```markdown
## PPTX
Read `C:\tools\skill-for-pptx\skills\pptx\SKILL.md` first. Use only:
`python "C:\tools\skill-for-pptx\scripts\pptx_tools.py" <command> …`
Small model: read `skills/pptx/CARD.md` first. Full command list: `docs/CLI.md`.
Native commands need Windows + PowerPoint 16 and a non-sandboxed shell.
```

If OpenCode runs in a container/sandbox with no PowerPoint, tell it to use the pure commands
(`inventory`, `extract`, `numbers`, `check`, `retable`, …) and report the native ones as unavailable.

## Codex CLI

Codex reads `AGENTS.md` from the workspace. Put the same block as OpenCode in the deck folder's
`AGENTS.md`. The Codex sandbox may block PowerPoint COM and network; run native commands with the
approval mode the owner uses, and never disable the sandbox just to make `glance` pass.

## Cursor

Create `.cursor/rules/pptx.mdc` in the deck project:

```markdown
---
description: PPTX work
globs: ["**/*.pptx"]
alwaysApply: false
---
Read C:\tools\skill-for-pptx\skills\pptx\SKILL.md before editing slides.
Use only: python "C:\tools\skill-for-pptx\scripts\pptx_tools.py" <command> …
Full command list: C:\tools\skill-for-pptx\docs\CLI.md.
Windows + PowerPoint 16 is required for look/glance/watch/compare.
```

## Plain shell / any other agent

Set a variable once and use it everywhere:

```powershell
$PPTX = "C:\tools\skill-for-pptx"
python "$PPTX\scripts\pptx_tools.py" glance ".\deck.pptx" -o .\out\glance
```

```bash
export PPTX="$HOME/src/skill-for-pptx"
python "$PPTX/scripts/pptx_tools.py" inventory ./deck.pptx
```

Give the agent the same block of rules from the Claude Code section; nothing in the skill depends on a
specific agent framework.

## Verify the setup

1. `python scripts/pptx_tools.py --help` lists 23 commands (see [CLI.md](CLI.md)).
2. `python scripts/pptx_tools.py inventory <a deck>` works without PowerPoint.
3. `python scripts/pptx_tools.py glance <a deck>` opens PowerPoint and writes `slide-NN.png` +
   `faults-NN.png`; if it says *"this command needs PowerPoint on Windows (pywin32)"*, install PowerPoint
   and `pywin32`, or stay with the pure commands and say the native check was not run.
4. `python lab/tools/check_layout.py` and `python -m pytest tests -q` pass in the checkout.

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `needs PowerPoint on Windows (pywin32)` | No PowerPoint or no `pywin32` in this Python. Use Windows + Office, `pip install pywin32`, or use pure commands. |
| `ModuleNotFoundError: pptx_animator` | Run from the repository root, or use the absolute path to `scripts/pptx_tools.py`; the tool adds its own folder to `sys.path`. |
| Text measured as overflowing but looks fine | The deck's font is not installed. Install the licensed font or use the fallback; PowerPoint's picture is the truth. |
| Mojibake / `check_layout` fails | Save text as UTF-8 without BOM; set `PYTHONUTF8=1` on Windows. |
| PowerPoint repair prompt | The file was saved by tooling that left a dangling relationship; open the builder's save path and fix it before delivery (guide 15). |

## Safety

The permission boundary is in [SECURITY.md](SECURITY.md). In short: project venv only, pinned
dependencies, no system Python installs, no unlicensed font/model downloads, no upload of confidential
decks or drawings.
