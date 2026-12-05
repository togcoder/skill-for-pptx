# T108 — Public entry points: English docs, one CLI, bounded autonomy, release policy

- Agent: lead (DSH), 2026-12-05
- Branch: `work/T108-lead-public-entry-points`
- Capability: `pptx.skill`
- Status: review requested

## Why

A public-readiness critique named six risks: tool confusion between the README and the real CLI; Vietnamese
entry points limiting reach and small-model compliance; no SemVer/release/breaking-change policy; "full local
autonomy" as a supply-chain and font-licensing red flag; no quantitative stop rule for the agent's fix loop;
and no setup path for agents other than Claude Code. This task answers each one in the documentation and
guidance layer. No product script changed.

## What changed, mapped to the critique

| Risk | Fix in this PR |
|---|---|
| Tool confusion: README, the `pptx_tools.py` docstring and `scripts/` disagree | [docs/CLI.md](../../docs/CLI.md) is the canonical list of all 23 commands (grouped, PowerPoint requirement, exit codes). [scripts/README.md](../../scripts/README.md) separates the entry point, libraries, product tools, bridges, fixtures, experimental modules and frozen writers. README and SKILL list only existing commands. `tests/test_cli_docs.py` parses `--help` and fails if a command is missing, duplicated in `docs/CLI.md`, or a doc names a nonexistent one. |
| Vietnamese entry points | `README.md`, `skills/pptx/SKILL.md`, `skills/pptx/CARD.md` are English; `README.vi.md`, `SKILL.vi.md`, `CARD.vi.md` keep the Vietnamese text for the owner. `skills/pptx/guides/README.md` is an English index of the 15 guides; the full translation is issue #99. |
| No versioning / release policy | [CHANGELOG.md](../../CHANGELOG.md) (Keep a Changelog) with 0.15.0; [docs/RELEASING.md](../../docs/RELEASING.md) defines SemVer, what counts as breaking, deprecation and the release checklist. `pyproject.toml` and `.claude-plugin/plugin.json` are bumped to 0.15.0. The tag/release are made after merge (see below). |
| "Full local autonomy" red flag | The `AGENTS.md` rule is now **bounded** local autonomy: project venv + pinned dependencies only; ask before downloads; no system Python, unverified installers or confidential uploads. [docs/SECURITY.md](../../docs/SECURITY.md) has the permission matrix, supply chain, font licensing, confidentiality and an incident checklist. |
| No quantitative exit criteria | The skill has a **loop budget**: 5–8 slide batches, at most 3 `glance` rounds per batch, at most 2 full re-renders, and four "done" conditions (clean or justified faults, every image opened + `seen`, `check`/`numbers`, `watch` reviewed). Guide 8 carries the same rules in Vietnamese. |
| Agent setup only for Claude Code | [docs/AGENT_SETUP.md](../../docs/AGENT_SETUP.md): Claude Code plugin and checkout, OpenCode, Codex CLI, Cursor, plain shell; common requirements and a verification checklist. |

## Decisions

- **English is the public and plugin entry point.** Vietnamese copies are kept, not deleted, so the owner
  keeps his language; the two versions must stay in sync.
- **Guides are not machine-translated in this PR.** Translating 15 guides at once would be unreviewable and
  risks changing rules; issue #99 translates them in use order (8, 9, 13, 10, 11, 14, 6/7, rest).
- **Release 0.15.0 after merge.** The version bump is in the PR; the annotated tag `v0.15.0` and the GitHub
  release are created on the merge commit, as required by `docs/RELEASING.md` (a tag cannot point at an
  unmerged PR).
- **No command was removed or renamed**, so this is a MINOR release with no breaking changes.
- **No product script changed.** The only code touches are the layout allowlist (`CHANGELOG.md` at the root)
  and the new CLI-documentation test.

## Verification

- `python scripts/pptx_tools.py --help` → 23 subcommands; `docs/CLI.md` documents all 23; the new test
  asserts the sets match.
- `python lab/tools/check_layout.py` → `layout OK`.
- `python -m pytest tests -q` → **656 passed, 14 skipped**, 63 subtests passed.
- Link check over README, SKILL, CARD, CLI, SECURITY, AGENT_SETUP, RELEASING, scripts/README and the guide
  index: all relative links resolve.
- CI runs Ubuntu + Windows on the pinned requirements.

## Limits

- The detailed guides are still Vietnamese (issue #99); a non-Vietnamese reader can follow SKILL + CARD +
  CLI + the English guide index, but not the long design reasoning yet.
- The repository is still not a pip package (issue #96); the version is metadata only.
- The permission matrix is a policy, not an enforcement mechanism. There is no sandbox hook in the
  repository; the agent's host must provide the sandbox, and `docs/SECURITY.md` says what to refuse.
- The loop budget is guidance, not a compiler check. A skill cannot enforce "3 rounds"; the review and the
  handover are where it is checked.
- The English/Vietnamese copies can drift. The entry points are small; the PR rule is to edit both. A CI
  translation-diff check is possible later but would be noisy now.

## Next

1. Merge, then tag `v0.15.0` and publish the GitHub release from `CHANGELOG.md`.
2. #99: translate guides in use order.
3. #96: split `pptx_tools.py`, then make the package real (`pip install`, console script).
4. #83: rotation fault in `glance`, empty-card rule, guide 10 repointed to `glance`/`compare`/`seen`.
