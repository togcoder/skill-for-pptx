# T109 [pptx] · Design ambition and continuous research

## Frame

Can a new contributor find a bounded PowerPoint experiment, trace earlier work including a
superseded PR, and tell a proposal from a result? A broken link, missing credit, unlabelled
assumption or experiment presented as delivered would disprove that the handoff is complete.
The native target is editable PowerPoint. Ideas from other disciplines enter as hypotheses.

## Frozen input

- Owner direction, 2026-12-15. Keep the product focused on PowerPoint. Aim for accuracy,
  professionalism and exceptional design. Make research cumulative and credit every contributor.
- Base `81c4e4438f017e98c4f32a02be747d6a9a39f108`. Windows, Python 3.13.5.
- Prior contributors, evidence and unresolved questions are in [the records](../../research/ideas/T109.md).
  They sample existing work. There was no exhaustive historical review.
- No private reference media was copied. The proposed timing exercise uses synthetic data.

## Method

Read the existing charter, protocol, decisions, roadmap, PPTX guides, prior reports and reviews.
Follow a superseded contribution from its review to the retained skill, and an unmerged proposal
to its pinned report. Compare the guidance with the existing security and verification boundaries.

```sh
python lab/tools/check_layout.py
python lab/tools/coord.py check
python lab/tools/coord.py board
python -m unittest discover -s tests -v
git diff --check 81c4e44 HEAD
git grep -n -E "(open|testing|parked) ·" -- "research/ideas/T*.md" "research/ideas/inbox-*.md"
```

## Evidence

| Claim | Rung | Evidence |
|---|---|---|
| A new experiment has been specified | 0 | [Phút thứ 61](../../docs/PPTX_VISION.md#bat-dau) and [research instructions](../../docs/PPTX_RESEARCH.md) |
| Work can be traced in the sample | 1 | [Seven decisions and questions](../../research/ideas/T109.md), including T081, T086 and the separate T089 branch |
| Contributors encounter the process during work | 1 | [Agent entry](../../AGENTS.md), [protocol](../../lab/PROTOCOL.md), [report](../../lab/templates/EXPERIMENT_REPORT.md), [review](../../lab/templates/REVIEW.md) and [PR template](../../.github/pull_request_template.md) |

## Negative results and limitations

The local baseline and documentation run both reported 658 tests, 16 skipped, no failures.
Both layout and coordination checks passed with the same four existing experimental import
warnings. Checked 83 repository links and anchors added by this change. All resolved. Verified
the seven sample IDs are unique, and the synthetic totals are 61, 60 and 59 minutes.

Documentation only. The ledger is maintained by contributors. No automated recovery, new rendering
capability, presentation or user preference is claimed. A link cannot restore unrecorded work.
No new code or design data enters a product path.

## Next

The next PPTX builder can take T109-06 through script approval and comparison. At release review,
the integrator can test T109-07 on a different unfinished contribution and record missing evidence.

## Review response

No independent design review has been recorded for this direction. Future experiments and product
changes follow the existing review rules.
