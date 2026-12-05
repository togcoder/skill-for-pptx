# Security and bounded autonomy

This repository runs AI agents that touch real files on the user's machine. The original lab rule gave
agents "full local authority" to install packages and download assets. That is convenient for one owner
on one machine, and unacceptable as a default for a public project. This document defines the boundary.

## The permission matrix

| Action | Without asking | Notes |
|---|---|---|
| Create/use a project virtual environment | **yes** | `.venv/` in the repo or the task folder |
| Install the pinned dependencies into that venv | **yes** | `pip install -r requirements.txt`; pins are in the repo |
| Run `pptx_tools.py`, `pytest`, `check_layout.py` | **yes** | The documented commands |
| Open a local `.pptx`/PDF/image the user supplied | **yes** | Read-only unless the task says to write |
| Use fonts already installed and licensed on the machine | **yes** | Record the font and licence when the deliverable is shared |
| Download an asset from an official, licensed source | **ask first** | Record URL, date and licence; prefer existing assets |
| Install anything into the system Python / global tooling | **no** | Use the venv; never `sudo pip` |
| Download commercial fonts, models or large datasets | **no** | Ask; commercial fonts need a distribution licence |
| Upload a deck, drawing or screenshot to a web service | **no** | Includes translation, OCR and "AI enhance" services |
| Run `curl … | bash`, an unknown installer, or an unvetted binary | **no** | Supply-chain risk |
| Disable a test, the sandbox or a safety check to make something pass | **no** | Fix the cause or report it |

If a task needs an exception, write it in the task REPORT and get the owner's approval before running it.

## Supply chain

- **Pin everything** that a build needs (`requirements.txt`, `requirements-dev.txt`); CI installs the
  pinned file, not "latest".
- Prefer the official package index. If a wheel must come from elsewhere, record the URL, version and
  SHA-256 in the REPORT.
- Do not add a dependency for a one-off: use the standard library, or a tool already in `scripts/`.
- `pip install --require-hashes` is welcome for a reproducibility build; the current pins are versions,
  not hashes, so hashes are a follow-up (issue #96 covers packaging).
- Never commit a virtualenv, a wheel, a token, or a `.env` file.

## Fonts and licences

- Arial, Liberation Sans and fonts shipped with Office are safe for normal use; a font installed on the
  machine still needs a licence for **distribution** if the deck is sent outside the company.
- Do not auto-download commercial fonts from a random website. If a deck needs a font the machine does
  not have, use the fallback and say so; a missing font is a known cause of wrong overflow measurements.
- Record the font, source and licence in the handover when the deck will be shared publicly.
- See [NOTICE](../NOTICE) and [docs/SOURCES.md](SOURCES.md) for the assets already in this repository.

## Confidential material

- Customer drawings, unreleased product photos, supplier data and internal decks stay on the local
  machine. Do not upload them to any web service, including translation/OCR/"presentation AI" tools.
- Case studies in this repository are **sanitized**: no customer, product, company, model or drawing
  name, no business figure, no copied media. See
  [knowledge/case_studies/qcc-2026.md](../knowledge/case_studies/qcc-2026.md) as the model.
- Remove document metadata (author, comments, hidden slides, speaker notes with internal notes) before a
  deck leaves the company; `inventory` and `extract` help find it.

## Agent permissions in practice

- Work in the task worktree, not in the shared checkout; do not delete or move files outside it.
- Prefer read-only inspection before a write; keep the source file untouched and write a new version.
- When a task needs a shell command that installs, downloads or deletes, state it in the REPORT.
- A subagent gets the same limits; "it was the subagent" is not an excuse.

## Reporting a vulnerability

Do **not** open a public issue for a security problem. Use the repository's private security advisory
("Report a vulnerability" on GitHub) or contact the owner. Include the file, the command, the impact and
a minimal reproduction.

## Incident checklist

1. Stop the agent and disconnect the command that is running.
2. Identify what was read, written or uploaded; do not delete evidence.
3. Revoke any token/credential that was exposed.
4. Tell the owner, with the timeline and the affected files.
5. Fix the rule or the tool that allowed it, and add a test where possible.
