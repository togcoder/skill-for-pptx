# T114 [pptx] · A research brief for Co-Scientist Workbench

## Frame

Can a researcher reproduce a possible loss of slide content, compare alternative repairs and
continue through a presentation experiment without asking the owner to choose a design?
The handoff fails if it requires unpublished inputs, equates proxy scores with human judgement
or leaves a routine comparison to the owner. The target is editable PowerPoint, including
what a viewer sees on each click. Controlled comparisons from visualization research inform
the experiment. Their results do not establish what works in PowerPoint.

The owner requested autonomous comparisons and one batch of essential questions.
Codex's [T109-06](../../research/ideas/T109.md) supplies a time-limit example.
Workbench's [T113-01 and T113-03](https://github.com/togcoder/skill-for-pptx/blob/35ef7907bac3376696a0973fd9fb5d81f65fc07d/research/ideas/T113.md)
supply the experimental compiler and evaluator. Can a layout pass validation and still omit a qualifier?

## Frozen input

- 2026-12-26. Publish the Vietnamese brief and a prompt for the next research run.
- Base `9278a0a27e36043a161f197f2930f0538402b3a6`. [Cinema v3 source](https://github.com/togcoder/skill-for-pptx/blob/35ef7907bac3376696a0973fd9fb5d81f65fc07d/experiments/T113-20261225-workbench-cinema-v3) at `35ef7907bac3376696a0973fd9fb5d81f65fc07d`.
- Windows, Python 3.13, UTF-8. Documentation and an isolated Python probe only.
  No full render, PowerPoint interaction, Workbench run or audience test in this task.

## Method

Use the [brief](../../docs/CSW_RESEARCH.md) for the frozen slide, expected values and links
to the original functions. The isolated diagnostic below exercises only field selection and
the default fact score. It substitutes plain style labels, an empty decoration list and
identity text fitting for the rendering stack. Run from a checkout containing the pinned
Git object, after inspecting the referenced functions. The snippet takes no external input.

```python
import json
import re
import subprocess
import textwrap
from pathlib import Path
from types import SimpleNamespace

ref = "35ef7907bac3376696a0973fd9fb5d81f65fc07d"
engine = "experiments/T113-20261225-workbench-cinema-v3/v3_engine/"
def lines(name, start, end):
    blob = subprocess.check_output(["git", "show", f"{ref}:{engine}{name}.py"])
    return "\n".join(blob.decode("utf-8").splitlines()[start-1:end])

slide = json.loads(Path("docs/CSW_RESEARCH.md").read_text(encoding="utf-8").split("```json")[1].split("```")[0])
labels = "frame_style accent accent2 accent3 ink muted line display_role mono_role body_role"
style = SimpleNamespace(**{k: k for k in labels.split()}, ooxml_decor_shapes=lambda sid: [])
env = {"STYLE_PACKS": {slide["style"]: style}, "_fit_paragraphs_to_box": lambda p, w, h: p}
src = ["from __future__ import annotations", lines("declarative_compiler", 39, 98),
       lines("declarative_compiler", 174, 431), lines("arena_judge", 51, 51)]
exec("\n".join(src), env)
scoring = textwrap.dedent(lines("arena_judge", 745, 755))
for layout in sorted(env["ALLOWED_LAYOUTS"]):
    case = {**slide, "layout": layout}
    env["_validate_story_spec_strict"]([case])
    _, boxes, _ = env["_build_layout_geometry"](case, style)
    texts = [r[0] for b in boxes for p in b["paragraphs"] for r in p["runs"]]
    env.update(all_text_corpus=texts, required_facts=None, re=re)
    exec(scoring, env)
    print(layout, sum(x in texts for x in slide["body"]), env["d5_score"])
env.update(all_text_corpus=[])
exec(scoring, env)
print("empty corpus", env["d5_score"])
```

## Evidence

| Observation | Rung | Evidence |
|---|---|---|
| Four body items accepted, fewer than four selected by five of seven layouts | 2, isolated model | [Input and per-layout results](../../docs/CSW_RESEARCH.md#probe) at the pinned revision above |
| Default checklist with no facts yields 10/10 even for empty text | 1, scoring logic | [Default](https://github.com/togcoder/skill-for-pptx/blob/35ef7907bac3376696a0973fd9fb5d81f65fc07d/experiments/T113-20261225-workbench-cinema-v3/v3_engine/arena_judge.py#L50-L51) and [formula](https://github.com/togcoder/skill-for-pptx/blob/35ef7907bac3376696a0973fd9fb5d81f65fc07d/experiments/T113-20261225-workbench-cinema-v3/v3_engine/arena_judge.py#L745-L755) |
| Repair, motion comparison, human outcomes and transfer to new briefs | 0, planned | [Research plan](../../docs/CSW_RESEARCH.md) |
| Synthetic reversal arithmetic | 1, calculated | [Challenge table](../../docs/CSW_RESEARCH.md#challenge). Add the two subgroup counts per team and divide by 5,000. The totals are 87% and 68%. Weight each subgroup equally instead to obtain 75% and 80%. |
| Standout presentation, direct owner response and comparison with capable single AI systems | 0, planned | [Owner challenge](../../docs/CSW_RESEARCH.md#challenge). Trial counts and targets are proposed by Codex. No ranking has been measured. |

## Negative results and limitations

The simplified probe cannot establish visibility in an exported file or the settings used in
the original five-way contest. It is a reproduction target for independent tests.
The cited Google Labs, Google Research and visualization references were consulted on
2026-12-26. The academic links in the brief support background hypotheses at abstract
level. No external media or reference decks are included.

## Next

The next researcher should repeat the four-item test end to end and compare a layout that
fits with an overflowing one. A precise rejection or preservation of all four visible items
in the full pipeline would narrow the finding. See the [contribution record](../../research/ideas/T114.md).

## Review response

Independent review requested. No review findings yet.
