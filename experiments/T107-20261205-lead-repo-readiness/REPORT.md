# T107 — Repository readiness: Apache-2.0, quickstart, pinned dependencies, packaging metadata

- Agent: lead (DSH), 2026-12-05
- Branch: `work/T107-lead-repo-readiness`
- Capability: `pptx.skill`
- Status: review requested

## Why

The owner asked for the repository to be shareable and installable, and named
three weaknesses: a 3,562-line `pptx_tools.py` with no Python package standard,
no quickstart / version pins / reproducible install, and no licence plus a
public/private description conflict. He asked the lead to decide the open
review items rather than ask again.

## What was done

| File | Change |
|---|---|
| `LICENSE` | Apache License 2.0, full official text. |
| `NOTICE` | Copyright line and third-party attribution (Zenodo10K, Office theme metadata, Carbon/Material tokens); the licence does not relicense them. |
| `requirements.txt` | Runtime dependencies pinned to the versions the current tree is tested with (Python 3.12+). |
| `requirements-dev.txt` | Includes runtime plus `pytest==9.1.1`. |
| `pyproject.toml` | Project metadata, `requires-python = ">=3.12"`, licence file, dependency groups, pytest config. **Not a pip package**: the file says so and points at the split plan. |
| `.github/workflows/tests.yml` | Installs `requirements-dev.txt` instead of an unversioned package list. |
| `docs/QUICKSTART.md` | New: Python floor, what needs Windows + PowerPoint 16, install/verify, first commands, plugin install, common failures, layout table, licence. |
| `README.md` | New quickstart section; the "private / unlicensed" sentences are corrected to public + Apache-2.0; docs table gains Quickstart, LICENSE and NOTICE. |
| `HANDOFF.md` | Not changed in this branch: `check_layout.py` blocks `HANDOFF.md` on any non-main branch (D006). The lead makes the public/licence correction directly on `main` after merge. |
| `docs/ARCHITECTURE.md` | New "Packaging and module size" section: names the monolith debt, target `src/skill_for_pptx/` layout, and links issue #96. |
| `docs/ENVIRONMENT.md` | Python floor corrected to 3.12+; install from `requirements-dev.txt`; stale test count updated. |
| `lab/tools/check_layout.py` | Root allowlist accepts the standard project files above; the root loop is now `_root_problems(root)`. |
| `tests/test_lab_layout.py` | New negative test: an arbitrary root file and a media file are still reported. |
| `docs/CHANGELOG.md` | T107 entry. |

Also: **remote branch cleanup**. 85 remote branches whose tips were already
merged into `main` were deleted (`git push origin --delete` on the verified
`git branch -r --merged origin/main` list); 113 refs → 29 (28 branches + HEAD).
The open-PR branches `work/T072-opencode-visual-gates` and
`work/T089-opencode-harmful-defaults` were checked and are not in the merged
list, so they remain.

## Decisions on the open review items

- **#63 (T072 visual gates): closed as superseded by the single-surface decision.**
  `glance` is the rebuild gate (issue #83 and T104 adopted it). The two pieces
  still missing there — an empty card/dead area and a rotated evidence picture —
  will be added to `glance`, not to a second critic surface. The branch stays as
  a reference implementation for the empty-card rule.
- **#83: kept open; the rotation check is the next code step.** It is not done in
  this task (this task is repo readiness, and a `pptx_tools.py` change needs its
  own review). The next step is recorded in the issue and in the QCC case study.
- **#56 (open-source landscape): closed as not-doing-as-written.** The 23-project
  × 15-cell benchmark no longer matches the one-skill surface after T087/T105 and
  the lab is frozen; the 2026-11-04 map comment is the record. A smaller
  benchmark can be a new issue if the owner wants one.
- **#57 (anti-linear audit): closed the audit half.** The audit is delivered in
  the issue comment; F1/F8 are landed. The two remaining code defects (F6
  non-ASCII target in `office_link_bridge.py`, F9 no 4:3/40-slide Forge fixture)
  moved to **#97**, so #57 does not stay open as an umbrella.

These decisions are posted on the issues/PRs by the lead in the same session
(#63, #56, #57 closed; #96 and #97 opened).

## Verification

- `python -c "tomllib.load(...)"` parses `pyproject.toml`; 8 runtime deps; the
  declared licence resolves to `LICENSE`.
- `python lab/tools/check_layout.py` → `layout OK`.
- `python -m pytest tests/test_lab_layout.py -q` → 3 passed (the allowlist
  change and its negative case).
- `PYTHONUTF8=1 python -m pytest tests -q` → **651 passed, 14 skipped**,
  63 subtests passed.
- Internal links in README/QUICKSTART/ARCHITECTURE resolve.
- CI on the PR runs the pinned requirements on Ubuntu and Windows.

## Limits

- **Not pip-installable.** `pip install .` is not supported; the Quickstart says
  so. Doing it safely needs the module split in issue #96: a console script over
  the current 3,562-line module would either add a fake package or break the
  top-level imports the tests and skill commands use.
- **No native PowerPoint run.** This task changes no product script; the native
  suite path is unchanged. The only code change is the `check_layout.py`
  allowlist. The pinned set was chosen from the versions this tree runs with
  locally (Python 3.13); CI is Python 3.12, so the PR check is the proof of the
  3.12 side.
- **Licence is a legal statement by the owner.** Apache-2.0 is compatible with
  the MIT/Apache references noted in `NOTICE`; the derived-data attributions are
  recorded, but this is not a legal review. If any script was copied from a
  differently licensed project, the owner should say so before publishing.
- **Branch deletion is irreversible** (commits remain reachable from `main` for
  every deleted branch by construction). No unmerged branch was touched.

## Next

1. Issue #96: split `pptx_tools.py` and add the console script; the acceptance
   criteria are in the issue.
2. Issue #83: add the rotation fault to `glance` with a pure test, then the
   empty-card rule; retarget guide 10 to `glance`/`compare`/`seen`.
3. #79 (T089 harmful defaults) is still the only open PR; it needs a rebase and
   a review, not a code decision.
