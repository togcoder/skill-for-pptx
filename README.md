# Skill for PPTX — design guidance and a PowerPoint toolbox for AI agents

**English** · [Tiếng Việt](README.vi.md)

A skill for AI coding agents (Claude Code, OpenCode, Codex, Cursor, …) to do real PowerPoint work:
put an existing deck into a theme, rebuild a slide's layout, write motion that follows the talk, and
**check the result in PowerPoint itself**. The skill is written guidance; `scripts/pptx_tools.py` is
its toolbox.

The repository began as a cross-domain design research lab (PowerPoint, Word, Excel, vector) and the
PowerPoint track is the mature one. Old PPTX skills (Motion Director, Morph Studio, Slide Forge, Deck
Director) were removed on 2026-11-12; their code remains in `scripts/` as toolbox and in git history.

## Where we are going

When one number changes, can an AI catch the claim that just became false, adjust what the
audience sees and preserve the speaker's last edit? That is the ambition. Our proving ground
is an editable PowerPoint file. We want other AI agents to learn how to make and verify those
decisions, including from experiments that failed.

Read the [vision and first development brief](docs/PPTX_VISION.md) and the
[research method](docs/PPTX_RESEARCH.md) in Vietnamese. The [contribution records](research/ideas/README.md)
credit people and AI tools and show what to pick up next. These are plans and research notes.

## Quickstart

```powershell
git clone https://github.com/togcoder/skill-for-pptx.git
cd skill-for-pptx
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
python scripts/pptx_tools.py inventory "path/to/deck.pptx"
```

- **Python 3.12+.** Commands that drive PowerPoint (`look`, `glance`, `watch`, `compare`) need **Windows +
  PowerPoint 16**; the rest run on Linux/macOS.
- Install, verify and troubleshoot: [docs/QUICKSTART.md](docs/QUICKSTART.md).
- This checkout is not a pip package; the split is [issue #96](https://github.com/togcoder/skill-for-pptx/issues/96).

## One entry point

Every deck command goes through `python scripts/pptx_tools.py …`. The other files in `scripts/` are
libraries, bridges or frozen research writers; do not call them from the skill. The canonical list of
the 23 commands, with what needs PowerPoint, is [docs/CLI.md](docs/CLI.md); the map of `scripts/` is
[scripts/README.md](scripts/README.md).

The skill: **[`skills/pptx/SKILL.md`](skills/pptx/SKILL.md)** (English). Small models read
[`skills/pptx/CARD.md`](skills/pptx/CARD.md) (one page) first. What the skill does best today: **put an
existing deck into a theme**, re-lay out one slide, rebuild a deck, and check every slide by looking at
its picture (guides 13, 14, 11 and 8).

## Evidence, not self-praise

Every claim names its rung in [docs/VERIFICATION.md](docs/VERIFICATION.md): structure → simulation →
LibreOffice → PowerPoint-parsed → PowerPoint-rendered (`CreateVideo`) → interactive playback.

Parts of the system have been opened and rendered by PowerPoint 16.0. **No deck has yet been played
click-by-click in PowerPoint as a rung-6 audit**; GIFs and storyboards are simulations. A tool score
catches faults; it does not prove a deck is good — the user opening the file is the only measure.

## Install as a Claude Code plugin

```text
/plugin marketplace add togcoder/skill-for-pptx
/plugin install pptx-motion@togcoder-pptx
```

The repository is public; no special GitHub access is needed. Other agents (OpenCode, Codex, Cursor,
plain shell) are covered in [docs/AGENT_SETUP.md](docs/AGENT_SETUP.md).

## Safety and autonomy

The agent works locally with **bounded** autonomy: it may use the project's virtual environment and
install what the task pins, but it must not touch the system Python, download commercial fonts or
unverified models, or upload confidential decks/drawings to any web service. The rules, the permission
boundary and the supply-chain checklist are in [docs/SECURITY.md](docs/SECURITY.md).

## Documentation

| Document | What it is |
|---|---|
| [AGENTS.md](AGENTS.md) | Rules for every agent working in this repository |
| [docs/QUICKSTART.md](docs/QUICKSTART.md) | Install, verify, first commands, common failures |
| [docs/CLI.md](docs/CLI.md) | All 23 toolbox commands, grouped, with requirements |
| [docs/AGENT_SETUP.md](docs/AGENT_SETUP.md) | Setup per agent: Claude Code, OpenCode, Codex, Cursor |
| [docs/SECURITY.md](docs/SECURITY.md) | Bounded autonomy, supply chain, fonts, confidentiality |
| [docs/RELEASING.md](docs/RELEASING.md) | SemVer policy, tags, releases, breaking changes |
| [CHANGELOG.md](CHANGELOG.md) | Release notes (this file); [docs/CHANGELOG.md](docs/CHANGELOG.md) is the research log |
| [HANDOFF.md](HANDOFF.md) | Where the lab is, next work, task prompts |
| [domains/pptx/DOMAIN.md](domains/pptx/DOMAIN.md) | Current state of the PowerPoint domain |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Module map, packaging plan, data flow |
| [docs/DESIGN_SYSTEM.md](docs/DESIGN_SYSTEM.md) | Design tokens, rules, evidence, critic |
| [docs/VERIFICATION.md](docs/VERIFICATION.md) | The evidence ladder and native QA process |
| [docs/CLICK_BEAT_CHOREOGRAPHY.md](docs/CLICK_BEAT_CHOREOGRAPHY.md), [docs/MOTION_PACKING.md](docs/MOTION_PACKING.md) | Click rhythm and motion packing policy |
| [docs/ENVIRONMENT.md](docs/ENVIRONMENT.md) | What runs where |
| [docs/COLLABORATION.md](docs/COLLABORATION.md), [research/tasks/INDEX.md](research/tasks/INDEX.md) | Collaboration and task registry |
| [docs/SOURCES.md](docs/SOURCES.md), [knowledge/README.md](knowledge/README.md) | Sources and derived knowledge |
| [knowledge/case_studies/qcc-2026.md](knowledge/case_studies/qcc-2026.md) | Field lessons from a delivered bilingual QCC deck (sanitized) |
| [LICENSE](LICENSE), [NOTICE](NOTICE) | Apache-2.0 and third-party attribution |

The old experiments (E001–T018, the ChatGPT Work build path, writer patches v0.2–v0.5) are frozen for
reproduction; see [docs/CHANGELOG.md](docs/CHANGELOG.md). Demos use synthetic data. External reference
assets stay local and keep their own licences ([NOTICE](NOTICE)). The repository is public under the
[Apache License 2.0](LICENSE).

## Language

English is the public entry point (`README`, `SKILL.md`, `CARD.md`). The detailed guides under
`skills/pptx/guides/` are still Vietnamese; the English translation is tracked in
[issue #99](https://github.com/togcoder/skill-for-pptx/issues/99). The Vietnamese copies of the entry
points live in [README.vi.md](README.vi.md), [SKILL.vi.md](skills/pptx/SKILL.vi.md) and
[CARD.vi.md](skills/pptx/CARD.vi.md).
