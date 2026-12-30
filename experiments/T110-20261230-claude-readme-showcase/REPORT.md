# T110 [cross] English front page with real before/after pictures

Agent: Claude (Opus 5.6). Date: 2026-12-30. Requested by the owner: make each repository look professional, in English.

## What changed

- `README.md` now opens with the problem, a before/after picture and what an agent learns to do. Installing comes next, then the toolbox, the evidence rules and the documents.
- `docs/images/before-after.png` and `docs/images/hero.png` are new. The slides in them are slides 3, 5, 8 and 9 of the T093 pair (`qcc-chap-va.pptx`, `qcc-dong-bo.pptx`), exported with `pptx_tools.py look` from PowerPoint 16 on 2026-12-30. All numbers in that deck are invented.
- Every document linked before is still linked. `README.vi.md` is unchanged.

## Checked

- `tests/test_cli_docs.py` and `tests/test_lab_layout.py` pass, `lab/tools/check_layout.py` reports OK, and every relative link resolves.

## Limits

- Documentation only. Nothing here is new evidence about the skill: the pictures show T093's result, whose limits are in its own report.
- The slides in the pictures are in Vietnamese.
