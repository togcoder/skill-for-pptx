<p align="center">
  <img src="docs/images/hero.png" alt="Skill for PPTX. Hand an AI agent a messy deck; get back slides you can present, checked in PowerPoint itself." width="100%">
</p>

[![tests](https://github.com/togcoder/skill-for-pptx/actions/workflows/tests.yml/badge.svg)](https://github.com/togcoder/skill-for-pptx/actions/workflows/tests.yml)
[![release](https://img.shields.io/github/v/release/togcoder/skill-for-pptx)](https://github.com/togcoder/skill-for-pptx/releases/latest)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)

**English** | [Tiếng Việt](README.vi.md)

Real decks are patchwork. Five people pasted slides from five files, the pie chart is in 3D, a photo is stretched, and the meeting is tomorrow. Ask an AI agent for help and it usually starts over, losing your numbers and your animations on the way.

This skill teaches the agent to work the way a careful designer would: keep what is yours, decide what each slide has to say, rebuild it as native editable PowerPoint, and then **look at every slide in PowerPoint** before calling it finished.

![Four slides before and after: a 3D column chart becomes a line, a 3D pie becomes a ranked bar chart, stretched photos are restored, and the result slide loses its star and shadows](docs/images/before-after.png)

<sub>A test deck with invented numbers, rendered by PowerPoint 16. Open them yourself: [before](experiments/T093-20261108-claude-harmonize-deck/artifacts/qcc-chap-va.pptx), [after](experiments/T093-20261108-claude-harmonize-deck/artifacts/qcc-dong-bo.pptx).</sub>

## What your agent learns to do

- **Bring a deck into one theme** without breaking its animations, videos or notes.
- **Rebuild a slide around its message.** A wall of text becomes three points. A table of 48 cells becomes one number and a line, with the full table in the appendix.
- **Fix what a viewer notices first:** 3D charts, stretched pictures, unreadable colours, text that runs off its box.
- **Time the slide to the talk,** so each click reveals the next thing the speaker says.
- **Keep the numbers honest.** Before and after are compared, and any number that went missing is reported.

Everything stays editable. Charts remain charts and tables remain tables.

## Install

In Claude Code:

```text
/plugin marketplace add togcoder/skill-for-pptx
/plugin install pptx-motion@togcoder-pptx
```

For OpenCode, Codex, Cursor or a plain shell, follow [Agent setup](docs/AGENT_SETUP.md).

Then ask in your own words: *"Put this deck into our theme and fix the slides that are hard to read."*

## Or use the toolbox directly

```powershell
git clone https://github.com/togcoder/skill-for-pptx.git
cd skill-for-pptx
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
python scripts/pptx_tools.py inventory "path/to/deck.pptx"
```

One command, 23 tools. A few to start with:

| Tool | What it does | Needs PowerPoint |
| :--- | :--- | :---: |
| `look` | Exports every slide as a picture, plus one contact sheet | yes |
| `glance` | Marks the faults a viewer sees at once | yes |
| `watch` | Plays the real show and photographs it after every click | yes |
| `rechart` | Turns a chart, 3D included, into a flat native one from its own numbers | |
| `retable` | Restyles a table in place, keeping text, merges and size | |
| `numbers` | Lists every number the new deck lost | |
| `check` | Pass or fail: transitions, animations, videos, numbers, pictures | |

You need Python 3.12 or later. The tools marked *yes* need Windows and PowerPoint 16; the rest also run on Linux and macOS. The full list is in [docs/CLI.md](docs/CLI.md).

## Evidence, not self-praise

Many tools report that a deck is "valid". That says nothing about how it looks. Here, every claim names how it was checked, from file structure up to interactive playback, in [docs/VERIFICATION.md](docs/VERIFICATION.md).

What has not been done yet: no deck has been audited click by click in a live PowerPoint show, and the GIFs and storyboards in the experiments are simulations. A tool can catch faults. Only the person opening the file can say it is good.

## Where this is going

When one number changes, can an agent find the claim that just became false, adjust what the audience sees, and keep the speaker's last edit? That is the ambition. The [vision](docs/PPTX_VISION.md), the [research method](docs/PPTX_RESEARCH.md) and the [contribution records](research/ideas/README.md) are open, failed experiments included. These are plans and research notes, mostly in Vietnamese.

## Find your way around

| If you want to | Read |
| :--- | :--- |
| See what the agent reads | [SKILL.md](skills/pptx/SKILL.md), or [CARD.md](skills/pptx/CARD.md), the one-page version for small models |
| Set it up, or fix a setup | [Quickstart](docs/QUICKSTART.md) |
| Know what it may touch on your machine | [Security](docs/SECURITY.md): no uploads of your decks, no changes to system Python |
| Learn from a real delivery | [Field lessons from a bilingual deck](knowledge/case_studies/qcc-2026.md) |
| Contribute | [AGENTS.md](AGENTS.md), [Architecture](docs/ARCHITECTURE.md), [Collaboration](docs/COLLABORATION.md) |
| Follow changes | [CHANGELOG.md](CHANGELOG.md), [Releasing](docs/RELEASING.md) |

<details>
<summary>More documents</summary>

[Handoff](HANDOFF.md), [PowerPoint domain card](domains/pptx/DOMAIN.md), [Design system](docs/DESIGN_SYSTEM.md), [Click rhythm](docs/CLICK_BEAT_CHOREOGRAPHY.md), [Motion packing](docs/MOTION_PACKING.md), [Environment](docs/ENVIRONMENT.md), [Task registry](research/tasks/INDEX.md), [Sources](docs/SOURCES.md), [Derived knowledge](knowledge/README.md), [Map of `scripts/`](scripts/README.md), [Research log](docs/CHANGELOG.md).

The repository began as a design research lab covering PowerPoint, Word, Excel and vector work. PowerPoint is the mature part. Older experiments are kept so their results can be reproduced.

</details>

The detailed guides are still in Vietnamese; their translation is tracked in [issue #99](https://github.com/togcoder/skill-for-pptx/issues/99).

## License

[Apache 2.0](LICENSE). Third-party notices are in [NOTICE](NOTICE). Demo decks use invented data.
