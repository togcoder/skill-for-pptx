# Releasing

This repository has two logs. Do not confuse them:

- **[CHANGELOG.md](../CHANGELOG.md)** — release notes for users. Keep a Changelog format, newest first.
- **[docs/CHANGELOG.md](CHANGELOG.md)** — the research log, one entry per task, append-only history.

## Semantic Versioning

The project uses SemVer `MAJOR.MINOR.PATCH`. Before 1.0, the rules are slightly softer, but every change
that can break a user's workflow is still written down.

| Bump | When |
|---|---|
| **MAJOR** | A documented command is removed or renamed; a skill contract changes shape (e.g. the plan JSON); the Python floor rises; the licence changes; the repository layout moves in a way that breaks `skills/` paths. |
| **MINOR** | A new command, a new guide, a new agent setup, a new release policy; any backwards-compatible feature. Before 1.0, a breaking change may ship in a MINOR **only** with a deprecation notice in the previous release and a "Breaking changes" section in the changelog. |
| **PATCH** | Documentation corrections, bug fixes, dependency pin updates that do not change behaviour. |

### What counts as breaking here

- A command listed in [docs/CLI.md](CLI.md) disappears or changes its arguments/output shape.
- `skills/pptx/SKILL.md` or `CARD.md` changes a rule that agents are expected to follow; or a guide is
  removed/renamed and links break.
- The minimum Python version rises.
- A default changes in a way that silently alters generated decks (e.g. Morph on by default, a new
  decoration).
- The licence or the data-redistribution policy changes.

### Deprecation

1. In release N, mark the command/file/behaviour "deprecated" in the docs and keep it working.
2. In release N+1 (MINOR), remove it, with a "Breaking changes" entry and a migration line.
3. Emergency security removals may skip step 1; say so in the release notes.

## Version locations

Update all three in the same PR:

- `pyproject.toml` → `[project].version`
- `.claude-plugin/plugin.json` → `"version"`
- `CHANGELOG.md` → the new `## [x.y.z] - YYYY-MM-DD` section

## Release checklist

1. `python lab/tools/check_layout.py` → `layout OK`.
2. `python -m pytest tests -q` → all pass (native tests may be skipped).
3. `python -m compileall -q scripts lab/tools`.
4. Update `CHANGELOG.md`: move `[Unreleased]` items under the new version, add the date, add a
   **Breaking changes** line (or "None").
5. Bump the two version files; commit.
6. Merge through a PR; CI must be green on Ubuntu and Windows.
7. Tag the merge commit: `git tag -a v0.15.0 -m "v0.15.0"` and `git push origin v0.15.0`.
8. Create the GitHub release: `gh release create v0.15.0 --title "v0.15.0" --notes-file release-notes.md`
   (or paste the changelog section). Attach no build artefacts unless the package split (#96) lands.
9. Verify the plugin marketplace picks up the version (`.claude-plugin/plugin.json`).

## Rollback

- A bad release is fixed forward with a PATCH; do not move a published tag.
- If main is broken, revert the merge commit on `main` (`git revert -m 1 <sha>`), release a PATCH, and
  record the incident in the research log.
- Never force-push `main` or rewrite a tag that users may have pulled.

## Communication

- The release notes lead with what a user can do now, not with task IDs.
- Every breaking change gets one line of "what to do instead".
- Security fixes are described without a reproduction until users can update.
