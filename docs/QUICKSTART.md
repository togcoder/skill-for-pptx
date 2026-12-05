# Quickstart

This repository is a **PowerPoint skill for AI agents** plus a Python toolbox.
An agent reads `skills/pptx/` and uses `scripts/pptx_tools.py` to open, measure,
check and rebuild real `.pptx` files. It is also installable as a Claude Code
plugin.

## Requirements

- **Python 3.12 or newer** (3.12 is what CI runs; 3.13 is used locally).
- **Microsoft PowerPoint 16** (Microsoft 365) on **Windows** for the commands
  that drive PowerPoint itself: `look`, `glance`, `watch`, `compare` and any
  other command that says *"this command needs PowerPoint on Windows"*.
  Everything else (`inventory`, `numbers`, `extract`, `check`, `retable`,
  `components`, `sample`, ...) is plain Python and runs on Windows, Linux or
  macOS.
- No PowerPoint? You can still develop and run the test suite; native tests are
  skipped unless `PPTX_NATIVE=1`.

For other agents (OpenCode, Codex, Cursor), see
[docs/AGENT_SETUP.md](AGENT_SETUP.md). The permission boundary is
[docs/SECURITY.md](SECURITY.md): project virtualenv and pinned dependencies
only; no system-Python installs, no unlicensed downloads, no confidential
uploads.

## Install from a clone (recommended)

This checkout is **not a pip distribution**: `pip install .` does not install
the toolbox. Run it from the checkout; the package split is issue #96.

```bash
git clone https://github.com/togcoder/skill-for-pptx.git
cd skill-for-pptx
python -m venv .venv
```

Activate the environment:

```powershell
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

```bash
# Linux / macOS
source .venv/bin/activate
```

Install the pinned dependencies and run the checks:

```bash
pip install -r requirements-dev.txt
python lab/tools/check_layout.py
python -m pytest tests -q
```

Expected: `layout OK` and roughly `650 passed, 14 skipped` (native tests are
skipped without PowerPoint). On Windows with PowerPoint, the native run is:

```powershell
$env:PPTX_NATIVE = "1"
python -m pytest tests -q
```

## First run

```bash
# What is in a deck, and what a viewer cannot measure by eye
python scripts/pptx_tools.py inventory "path/to/deck.pptx"

# The faults a viewer sees at once (needs PowerPoint; opens the deck)
python scripts/pptx_tools.py glance "path/to/deck.pptx" -o out/glance

# Pictures of every slide plus a contact sheet
python scripts/pptx_tools.py look "path/to/deck.pptx" -o out/look
```

The full command list and their contracts are in
[skills/pptx/guides/9-do-nghe.md](../skills/pptx/guides/9-do-nghe.md). The
method an agent should follow is [skills/pptx/SKILL.md](../skills/pptx/SKILL.md);
a one-page small-model version is
[skills/pptx/CARD.md](../skills/pptx/CARD.md).

## Install as a Claude Code plugin

The repository is public, so no extra GitHub access is needed:

```text
/plugin marketplace add togcoder/skill-for-pptx
/plugin install pptx-motion@togcoder-pptx
```

The plugin exposes the `pptx` skill (`skills/pptx/`) and the `script-writer`
skill. The Python toolbox is not bundled into the plugin; it runs from the
checkout, next to the deck you are working on.

## Common problems

- **"this command needs PowerPoint on Windows (pywin32)"** — install Microsoft
  PowerPoint and run the command on Windows. LibreOffice and Google Slides are
  not substitutes for `glance`/`watch`; they do not expose PowerPoint's own
  drawing facts.
- **Text is unreadable or `glance` reports overflow that you cannot see** — the
  machine probably lacks the font the deck uses. Install the font and re-run;
  PowerPoint's rendered picture is the truth.
- **Mojibake or `check_layout` fails** — save text files as UTF-8 without BOM;
  see the repository rule in `AGENTS.md`.
- **`python: command not found`** — use `py -3.12` on Windows or the `python3`
  from your environment.

## Repository layout

| Path | What it is |
|---|---|
| `skills/pptx/` | The skill: `SKILL.md`, the one-page `CARD.md`, and the numbered guides. |
| `scripts/pptx_tools.py` | The toolbox CLI (large by design; the split is tracked in `docs/ARCHITECTURE.md`). |
| `knowledge/` | Derived design and motion data, plus the case studies. |
| `docs/` | Architecture, design system, verification ladder, changelog. |
| `experiments/` | Per-task evidence; the REPORT of each task lives there. |
| `tests/` | `unittest`/`pytest` suite; native tests are opt-in. |

## Licence

Apache License 2.0; see [LICENSE](../LICENSE). Third-party sources keep their
own licences; see [NOTICE](../NOTICE) and
[docs/SOURCES.md](SOURCES.md).
