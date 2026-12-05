# T106 — QCC case study: what a delivered bilingual deck taught the skill

- Agent: lead (DSH), 2026-12-05
- Branch: `work/T106-lead-qcc-case-study`
- Capability: `pptx.skill`
- Status: review requested

## What the owner asked

Two things: (1) take the experience of the just-finished QCC project into this
repository, and (2) clean up the repository's open pull requests and issues.

## What was added

| File | Change |
|---|---|
| `knowledge/case_studies/qcc-2026.md` | New: sanitized case study of the delivered 30–40 slide, 20 × 11.25 in English/Japanese QCC deck. Nine failures, cause, fix, and the evidence rung for each. |
| `skills/pptx/guides/15-hien-truong-qcc.md` | New: the rules for a delivered deck, an owner-edited file, and a bilingual pair (per-run compare, save preflight, `t=0` causes, beat waits, `spid`/`grpId` on copies, Latin vs East-Asian font, record-the-show check). |
| `skills/pptx/SKILL.md` | New pointer to guide 15; new rule 15 ("no object visible before its frame"). |
| `skills/pptx/guides/6-chuyen-dong.md` | Rule 1 names the three causes of an object visible at `t=0`, with a link to guide 15. |
| `skills/pptx/guides/8-tu-kiem-tra.md` | New: what to do when `watch` reports `NOTHING CHANGES`; record the show with `CreateVideo` and check ordering; check rotated evidence by eye. |
| `skills/pptx/guides/11-dung-lai-ca-bo.md` | Two hard laws: the owner's hand-edited file is the source and must be compared per run and per chart; open the saved deck in PowerPoint once (dangling `r:embed`, upper-case part extension). |
| `knowledge/README.md`, `README.md`, `domains/pptx/DOMAIN.md` | Index and state entries. |
| `docs/CHANGELOG.md` | T106 entry. |

No script changed. The new material is guidance and evidence (D011). The
missing visual gates are named in the case study and in domain state, not
silently claimed as fixed.

## Method

- Read the project's own handoff and plan documents, and the builder code that
  fixed the failures (its timing finaliser, save wrapper and pacing pass) - all
  outside this repository.
- Checked every proposed rule against the guides already here (6, 8, 11, 13)
  and against what `pptx_tools.py` actually measures, so the new guide does not
  repeat pre-existing rules or promise a tool we do not have. Its new rules are
  cross-linked from guides 6, 8 and 11; the detail lives in guide 15.
- Sanitization: no customer, product, company, model or drawing name; no
  business figure, price or defect rate; no copied file or image. The project
  deck stays outside this public repository, as the project's own rules
  require. Internal project code names are not repeated here.

## Claims and evidence rungs

| Claim | Rung | Evidence |
|---|---|---|
| A shape with an entrance and a motion path that share one `grpId` is shown at `t=0` | 5 | PowerPoint `CreateVideo` frames of that slide; fixed and re-recorded |
| Shapes inside `mc:AlternateContent` are absent from `slide.shapes` and therefore miss entrance effects | 5 | `t=0` frames; `p:cNvPr` scan after the fix |
| Measuring a beat wait from the previous beat's start lets the next beat start inside a long beat | 5 | `watch` strips (a recorded show) and the re-recorded slide |
| A compare that ignores per-run colour/size and chart text silently reverts owner edits | field | The owner's file, the rebuilt file, and a per-run diff after the second rebuild |
| A `python-pptx` save with a dangling `r:embed` or an upper-case `.MOV` part makes PowerPoint refuse the file | field | PowerPoint open/repair refusal before the fix; clean open after it |
| Duplicated slides must remap every `spid` and drop effects on deleted shapes | field | PowerPoint refused to open the file until remapped |
| Setting the Latin font on Japanese runs to a Japanese UI face changes number width and chart label angle | field | English/Japanese pair measured in PowerPoint |
| `watch` can report no click group while the slide has effects | 5 | COM `MainSequence.Count` vs. the `watch` strip; the slide played correctly alone |

**Rungs:** 5 means PowerPoint showed the file and its captures were reviewed
(`docs/VERIFICATION.md` does not define a 5b; this note does not use one).
`field` means the failure and the fix were observed on the delivered deck, but
no SHA-256 and MainSequence record was kept, so it is case-study evidence, not
a rung-4 gate result.

The final deck was presented to a live audience and accepted by the owner.
That is delivery evidence, not a rung-6 audit; no click-by-click capture was
reviewed for every slide, and this report does not claim one.

## Verification run

- `python lab/tools/check_layout.py` -> `layout OK` (four pre-existing
  canonical→experimental import warnings, unrelated).
- `PYTHONUTF8=1 python -m pytest tests -q` -> **650 passed, 14 skipped**,
  63 subtests passed (32.7 s).
- Sanitization grep over the new text for the project's names and figures ->
  no hit (the grep pattern is not repeated here, on purpose).

## Not done, and why

- **No rotation gate in `glance`.** Issue #83 asks for it; it is a code change
  to a product path and needs its own reviewed task. The case study records
  the gap; guide 8 now tells the reviewer to look.
- **No owner-edit style diff command.** Guide 15 tells the agent what to
  compare; a tool that does per-run and chart diffs needs a design and tests.
  Writing it without that would be a second checker with no review.
- **No rebuild of the project deck here.** The deck is confidential and lives
  outside the repo; this task takes the lessons, not the artifacts.

## Next concrete steps

1. `glance`: add the rotation fault (read `Shape.Rotation` next to the existing
   `Left/Top/Width/Height` in the facts step; ~10 lines plus a test). This is
   the smallest part of issue #83 still missing.
2. Guide 10 should use `glance` + `compare` + `seen` like guides 8, 11, 13, 14
   (it still teaches the contact sheet only).
3. If an owner-edit diff is wanted, write the task with fixtures: one deck, two
   hand edits, expected per-run/chart findings.
