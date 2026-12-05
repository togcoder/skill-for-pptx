# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/). The per-task research log is
[docs/CHANGELOG.md](docs/CHANGELOG.md); this file is for people using the
repository, not for the lab's history.

## [Unreleased]

## [0.15.0] - 2026-12-05

The public-readiness release: English entry points, one documented CLI, bounded
autonomy, a quantified agent loop budget, setup per agent, and a release policy.

### Added

- English `README.md`, `skills/pptx/SKILL.md` and `skills/pptx/CARD.md`; the
  Vietnamese copies live at `README.vi.md`, `skills/pptx/SKILL.vi.md` and
  `skills/pptx/CARD.vi.md`.
- `docs/CLI.md`: the canonical list of all 23 `pptx_tools.py` commands, grouped,
  with which ones need PowerPoint and with their exit-code contract.
- `scripts/README.md`: which scripts are the skill entry point, libraries,
  product tools, bridges, fixtures, experimental, or frozen writers — and why
  the skill must not call the last two groups directly.
- `docs/SECURITY.md`: the permission matrix, supply-chain rules, font licensing,
  confidential-material rules and an incident checklist.
- `docs/AGENT_SETUP.md`: setup for Claude Code (plugin and checkout), OpenCode,
  Codex CLI, Cursor and a plain shell, with a verification checklist.
- `docs/RELEASING.md`: SemVer policy, what counts as breaking, deprecation, and
  the release checklist.
- `CHANGELOG.md` (this file) as the user-facing release log.
- A quantified loop budget and stop rules in the skill: 5–8 slide batches, at
  most 3 `glance` rounds per batch, at most 2 full re-renders, and four
  conditions that define "done".
- Apache License 2.0 (`LICENSE`) and third-party attribution (`NOTICE`); the
  repository is no longer described as private or unlicensed.
- `docs/QUICKSTART.md`, pinned `requirements.txt` / `requirements-dev.txt`, and
  `pyproject.toml` metadata (the repository is not yet a pip package; the split
  is issue #96).
- `knowledge/case_studies/qcc-2026.md` and `skills/pptx/guides/15-hien-truong-qcc.md`:
  the field lessons from a delivered bilingual deck (T106).

### Changed

- `AGENTS.md` now states **bounded** local autonomy: project virtualenv and
  pinned dependencies are allowed; system Python installs, unverified downloads
  and confidential uploads are not.
- `README.md` lists the commands that actually exist and points at `docs/CLI.md`
  instead of a partial, drifting list.
- CI installs `requirements-dev.txt` (pinned) instead of an unversioned package
  list.

### Fixed

- The repository no longer claims to be private while GitHub serves it publicly.
- The Python floor is 3.12 everywhere (numpy/scipy pins require it).
- The layout checker accepts the standard root metadata files without weakening
  the "no stray outputs at the root" rule (negative test added).

### Breaking changes

None. The command set is unchanged; the skill's rules gained a stop budget and
the entry points changed language, but the contracts are the same.

## [0.14.0] - 2026-11-12

Baseline before the public-readiness work: one PPTX skill (`skills/pptx`), the
`pptx_tools.py` toolbox, the evidence ladder, and the research log. Older PPTX
skills were removed and their code kept in `scripts/` as toolbox.
