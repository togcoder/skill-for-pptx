# `scripts/` — what to call, and what not to call

**The skill uses one entry point: `python scripts/pptx_tools.py <command>`.** Full command reference:
[docs/CLI.md](../docs/CLI.md). Everything else here is a library, a bridge, a fixture tool, or a frozen
research writer. Calling an old writer directly is how a deck gets corrupted and how two agents disagree
about which tool is "the" tool.

The registry of who owns which file is `lab/capabilities.json`; the tier of a module is also recorded in
[docs/ARCHITECTURE.md](../docs/ARCHITECTURE.md) and [domains/pptx/DOMAIN.md](../domains/pptx/DOMAIN.md).
This page is a reading aid, not the registry: if the two disagree, `lab/capabilities.json` wins and this
page is the bug.

## 1. Skill entry point (use this)

| File | Role |
|---|---|
| `pptx_tools.py` | The only CLI the skill calls: look, glance, watch, compare, seen, shell, fit, arrange, inventory, extract, check, retable, rechart, cutout, unstretch, scale, numbers, sample, motion, components/ungroup/component/place. |

## 2. Library used by the entry point

| File | Role |
|---|---|
| `pptx_animator.py` | Canonical writer/reader for PowerPoint timing, presets, loops, triggers and Morph. `pptx_tools.py` imports it; do not call it as a CLI. |

## 3. Product tools with their own entry points (not reached from the skill)

These are canonical in their own workflow; a task may name one explicitly, with a guide and a report.
Do not substitute them for a `pptx_tools.py` command.

| Group | Files |
|---|---|
| Existing-deck direction | `motion_director.py`, `motion_engine.py`, `motion_components.py`, `motion_script.py`, `validate_director_plan.py`, `motion_preview.py`, `inspect_existing_deck.py` |
| New decks (Forge) | `slide_forge.py`, `forge_qa.py`, `forge_assets.py` |
| Morph | `morph_studio.py` |
| Design / critique | `design_system.py`, `design_critic.py`, `motion_tokens.py`, `brand_palette.py` |
| Interaction | `slide_navigator.py` |
| Native evidence | `powerpoint_render.ps1`, `powerpoint_native_probe.ps1`, `verify_powerpoint_qa.py`, `lo_timing_crosscheck.py`, `render_identity.py` |

`forge_critique.py` is a compatibility shim for `design_critic.py`; do not build on it.

## 4. Bridges and cross-domain tools (experimental)

`deckcraft_bridge.py`, `deckcraft_fidelity.py`, `office_link_bridge.py`, `cross_pipeline.py`,
`artcraft_hub.py`, `intent_decoder.py`, `multi_domain_canons.py`, `validate_handoff.py`, and the
`*craft_bridge.py` files (vector, word, grid, solid, film, sound, cad). They are not stable product paths;
a transfer needs a test in the receiving domain (`lab/standards/RESEARCH.md`).

**Do not confuse domains:** `chart_forge.py`, `chart_patch.py`, `chart_audit.py`, `sheet_forge.py`,
`dashboard_forge.py`, `vba_forge.py` belong to the Excel domain; `document_*.py`, `word_*.py`,
`docx_profiles.py` belong to Word; `vector_reconstruct.py`, `photo_vector.py` to vector. They are not
PowerPoint tools even though they sit in the same folder.

## 5. Knowledge builders and fixtures

- Knowledge: `deck_dna.py`, `corpus_scan.py`, `knowledge_build.py`, `phrase_scan.py`,
  `extract_presets.py`, `office_design_dna.py`, `harvest_presets.ps1`. They regenerate `knowledge/`; the
  sources and licences are in [docs/SOURCES.md](../docs/SOURCES.md).
- Fixtures: `make_*_fixture.py`, `build_powerpoint_qa_fixture.py`, `make_powerpoint_qa_manifest.py`,
  `inspect_pptx.py`, `check_environment.py`. Tests only.
- Cross-domain tooling: `sync_artcraft_capabilities.py` (tool, not a bridge).

## 6. Frozen research writers — do not call

`add_morph.py`, `add_timeline.py`, `pack_timeline.py`, `validate_timeline.py`,
`patch_existing_timeline.py`, `compile_director_patch.py`, `compile_data_motion_patch.py`,
`validate_plan.py`, `render_plan.mjs`, `render_timeline.mjs`, `run_experiment.sh`,
`run_timeline_experiment.sh`, `normalize_textboxes.py`, `normalize_timeline_textboxes.py`,
`choreography.py`, `layer_separation.py`, `cyclic_label_clearance.py`,
`make_motion_semantics_matrix.py`, `audit_motion_semantics_matrix.py`,
`finalize_motion_semantics_matrix.mjs`, `audit_packed_candidate.py`, plus the E001–T018 experiment inputs.

They reproduce old experiments. Several are known to be defective (after-previous steps run
concurrently); building on them is a regression. Git history keeps them; the skill must not.

## 7. Experimental, quarantined

`morph_playbook.py`, `cognitive_pacing.py`, `interactive_triggers.py` (a shim over `pptx_animator`),
`advanced_interactivity.py`, `deck_state_critic.py`, `interactive_show_harness.py`, `add_morph.py`.
No product path imports them and a test enforces this. Do not base a new task on them without the lead's
decision.

## If you are not sure

1. `python scripts/pptx_tools.py --help` — is the job a subcommand?
2. Otherwise read `lab/capabilities.json` for the owner/tier, or ask the lead.
3. Never write a second CLI or a private checker: the skill's rule is one entry point, and a new script
   must be registered in `lab/capabilities.json` in the same PR (CI fails otherwise).
