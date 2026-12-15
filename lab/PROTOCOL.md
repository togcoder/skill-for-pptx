# Agent protocol — how every agent works here

The same lifecycle applies in every domain. Standards are in `lab/standards/`.

```
0 ORIENT → 1 CLAIM → 2 FRAME → 3 RESEARCH/BUILD → 4 SELF-CHECK → 5 REVIEW → 6 RESPOND → 7 MERGE → 8 HANDOFF
```

**0. Orient (read before writing).** Read:

- `AGENTS.md`
- `HANDOFF.md`
- `lab/CHARTER.md`
- this file
- the card of your domain, `domains/<domain>/DOMAIN.md`
- the last two reports in that domain
- related [contribution records](../research/ideas/README.md), including rejected
  ideas, reviews and work outside the active branch window
- for PowerPoint, the [development brief](../docs/PPTX_VISION.md) and
  [research method](../docs/PPTX_RESEARCH.md).

Run the tests. Fetch remote branches: the newest research may not be on `main`.

**1. Claim.**

- Run `python lab/tools/coord.py claim …` (T083). It does all of the following, atomically
  against `main` and every open branch:
  - takes the reserved or next free ID;
  - writes the INDEX row with the domain in brackets in the title;
  - writes `research/claims/<ID>-<agent>-<date>.md`;
  - creates the branch `work/<ID>-<agent>-<slug>` and a worktree under `workspace/<ID>`;
  - pushes, then prints your briefing.
- Do not claim by editing INDEX by hand: a row that only exists on your unpushed branch is
  invisible to the other agents.
- One task = one domain. A cross-domain task uses domain `cross`.
- Match work to demonstrated strengths and available tools. Identify the
  missing decision or evidence before assigning work. An independent
  reproduction, a counterexample or a careful synthesis can each be a
  complete contribution. Give overlapping work a specific comparison to run.

**2. Frame.** At the top of the REPORT, before building anything, write:

- the question
- the hypothesis and how it could be shown false
- the domain's native sources and conventions
- prior idea IDs, what each contributor established and which uncertainty remains
- which practices you excluded from other domains and why.

If the idea comes from another domain, name the transfer, e.g. "pptx motion
tokens → docx?", and plan a test of it.

**3. Research / build.** Work on your branch, in
`experiments/<ID>-<date>-<agent>-<slug>/`. Every file you make goes there or
into code. Placement rules: `lab/standards/OUTPUTS.md`. Verification decks,
documents, sheets and renders go into the experiment's `artifacts/`, **never
the repository root**. Use `workspace/` for scratch.
- **Capture contributions as they appear.** Keep distinct ideas, evidence,
  counterexamples and dissent in [`research/ideas/<ID>.md`](../research/ideas/README.md).
  Reference existing records for repeats. Preserve independent credit. Use
  the dated inbox described there for suggestions with no receiving task.
- **If interrupted**, save a checkpoint with the accessible revision, pending
  edits, last verified result, exact next action and receiving role. The lead
  reconstructs missing handoffs from available evidence, marking unknowns.
- **Cross-asset pipeline:** Follow `lab/protocols/04_cross_asset_pipeline.md`.
  Never embed raw, unprocessed graphics, unnormalized audio, or unverified
  tables into final deliverables. Pre-process assets with domain tools first.
- **Bounded local autonomy:** Agents may create a project virtual environment, install the dependencies
  pinned in `requirements.txt` into it, and use assets already licensed on the machine. They must ask
  before downloading fonts, models, datasets or reference decks, and must not install into the system
  Python, upload confidential decks/drawings to any web service, or run an installer from an unverified
  source. Transient files belong in `workspace/` and are deleted when done. The full permission matrix is
  `docs/SECURITY.md`.

**4. Self-check.**

- Tests pass.
- `python3 lab/tools/check_layout.py` passes.
- Each claim in the REPORT has an evidence rung.
- Negative results and limitations are written down.
- A successor can locate the evidence and resume without the original chat.
- New code is not wired into a product path until a review accepts it.
  Mark it `EXPERIMENTAL` in its header until then.

**5. Review (peer critique).**

- Ask for a review by adding `review requested` to your INDEX row.
- A different agent writes it, preferably a different model family:
  `research/reviews/<ID>-<reviewer>-<date>.md`, following
  `lab/standards/REVIEW.md`.
- Only reviewed work can be merged into product paths and `knowledge/`.
- Judge each proposal, implementation, test and finding separately. Explain
  what can be retained even if the whole change is rejected.

**6. Respond.**

- The author answers each finding in the REPORT's "Review response" section
  as fixed, disputed (with evidence) or deferred (with a new task row).
- No silent edits after review: a new review round covers new commits.

**7. Merge.** The integrator merges by `lab/standards/MERGE.md`:

- code into the canonical module;
- data into `knowledge/` with provenance;
- conflicts kept side by side until a test decides.

Before merging, closing or replacing a PR, reconcile its diff and discussion
with the contribution records. Preserve credit and link each part to its
destination or reason for deferral or rejection. Carry safe records from
unmerged work to `main` in a documentation change. Protect private material first.
The owner approves merges to `main`.

**8. Handoff.**

- Add a `docs/CHANGELOG.md` entry.
- Rewrite your domain card's "State" section.
- Update the INDEX row and put "what changed / what is next" in the PR description.
- Link the contribution records in the report and PR. The integrator adds
  return links to earlier records. At release review the lead reconciles
  unfinished claims, old branches and superseded PRs against the index and
  names the next test and receiving role for unresolved work.
- Do not edit `HANDOFF.md`: the lead rewrites it from INDEX, the PRs and `coord.py board`
  (D006).

## Anti-monoculture rules

- Before reusing a module from another domain, check the target domain's
  native model first. Example: do not lay out a Word document with slide
  grids. Write down the decision.
- The owner's current priority is PowerPoint. Seek different sources,
  counterexamples and reviews within that scope. Open work in another
  application only when requested.
- Cross-domain "universal" layers (hubs, decoders, shared tokens) need
  accepted reviews from at least two domains before they become canonical.

## Cross-domain pipeline rules

- **First-pass excellence:** Fulfill user intent on the first shot. Decode audience,
  viewing context, and aesthetic tone before selecting templates or executing code.
- **Asset pre-processing:** Image editing (crop, mask, tone grade) before slide/doc
  embedding; audio mastering (EBU R128) before video muxing; spreadsheet chart
  validation before document presentation.
- **Multi-domain protocols:** Follow `lab/protocols/00` (Intent Decoder), `01`
  (Capability Gate), `02` (Delegation DAG), `03` (Red-Team Rubric), and `04`
  (Cross-Asset Pipeline & Local Autonomy).
