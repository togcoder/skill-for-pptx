# T113 [pptx]: PPTX Cinema v3 Architecture — Declarative 60fps Engine, True-RGBA Shaders, Closed-Loop Visual Critic & Unmuted AAC Audio (`EXPERIMENTAL`)

## 1. Frame

- **Question:** How can an ordinary AI agent reliably produce native Microsoft PowerPoint
  (`.pptx`) decks that combine cinema-grade 60 fps motion, multi-act visual variety, zero
  text overlap across Windows font metrics, and quantitative visual accuracy — without writing
  thousands of fragile lines of hand-rolled OOXML?
- **Hypothesis & Falsification:** Separating declarative narrative (`story_spec.json` with
  strict schema preflight), executable Style Packs, compact dual-contract Skia shaders
  (`60 fps` video + `2x HiDPI` static diagrams), and a closed-loop multimodal visual critic
  will outperform both raw Python/OOXML authoring and rigid parametric templates on blind
  visual preference while cutting authoring code by `>= 40%`. Falsified if raw Python
  (`Arm A`) or 1-shot shaders without critic (`Arm C`) win blind pairwise comparisons or if
  strict compilation introduces border seams, color shifts, or layout overflows.
- **Native Conventions & Prior Ideas:** Builds on `docs/PPTX_VISION.md` (`T109`), respects
  `D001` (critic checks are technical gates, not substitutes for PowerPoint Desktop viewing),
  `D005` (never fabricate placeholder text/numbers), and `D006` (zero edits to single-writer
  lab documents). Extends the Repo's static/Morph compiler line with a true-RGBA 60 fps
  motion stage, Unicode/Vietnamese glyph verification, and optional synchronized 48 kHz AAC
  audio embedding.
- **Scope Discipline:** Subject topics used during benchmarking (semiconductor history,
  mechanical blueprints, multi-domain acoustic systems) were strictly **unseen stress tests**
  to diagnose failure modes of the slide-making engine. Every module committed under
  `v3_engine/` is 100% domain-agnostic.

---

## 2. Empirical Arena Results (5 Competing Slide Architectures)

Five isolated agents (identical base model, zero cross-arm leakage) authored the same unseen
9-slide, 3-Act Vietnamese benchmark brief and were scored by two independent layers:
(1) a neutral raw-OOXML + OpenCV/ffmpeg objective judge (`80` pts), and
(2) an isolated swapped-order blind visual judge (`20` pts, `10/10 = 100%` reversal consistency
across all 20 pairwise comparisons).

| Rank | Architecture | Total (`/100`) | Objective (`/80`) | Blind Visual (`/20`) | Blind Wins (`/8`) | Authoring LOC | Seam MAE (RGB) | Act RGB Separation |
|---:|:---|---:|---:|---:|---:|---:|---:|---:|
| **#1** | **Arm E — v3-Synthesized (`Strict + Dual Shader + Critic`)** | **98.33** | 79.33 | **19.0** | **8 / 8** | **1,061** | **1.255** | **98.2** |
| #2 | Arm D — Hybrid Shaders + Closed-Loop Critic | 95.16 | 78.16 | 17.0 | 6 / 8 | 780 | 1.343 | 48.3 |
| #3 | Arm A — Prose Playbook + Raw Python/OOXML | 94.67 | 79.67 | 15.0 | 4 / 8 | 2,206 | 1.296 | 92.8 |
| #4 | Arm B — Declarative JSON + Parametric 60fps | 90.16 | 78.16 | 12.0 | 2 / 8 | 455 | 1.292 | 48.3 |
| #5 | Arm C — 1-Shot Hybrid Shaders (No Critic) | 86.50 | 77.50 | 9.0 | 0 / 8 | 666 | 1.330 | 48.3 |

![Figure 1: 5-Architecture Arena Scoreboard](preview/fig1_v3_arena_scoreboard.png)

![Figure 2: Authoring Cost vs. Quality Pareto Frontier](preview/fig2_v3_pareto_frontier.png)

### Four Generalizable Design Laws Proven by the Arena

1. **Declarative Compilation Eliminates Raw-OOXML Fragility:** Raw Python (`Arm A`) required
   `2,206` LOC (`2.1x` more than `Arm E`), hit 6 compile/XML/overlap repair cycles, missed
   Morph video start delays, and leaked an unsupported title glyph.
2. **Freedom Without Strict Schema + Critic Backfires (`Arm C < Arm B`):** Without strict
   schema validation, 1-shot shaders invented unrecognized JSON keys (`bullets`, `heading`),
   silently rendering sparse slides (`Hierarchy 1.5/5`, `0/8` blind wins).
3. **Closed-Loop Multimodal Critic Creates a Step-Change (`Arm C -> Arm D`, `+8.66` pts):**
   Running automated hard vetoes + visually inspecting the rendered Contact Sheet and 4-frame
   Motion Filmstrip lifted blind score from `9.0` to `17.0/20` while cutting LOC nearly 3x
   relative to raw Python.
4. **Dual Shader Contract (`shader` + `static_shader`) Eliminates Placeholder Slop (`Arm D -> Arm E`, `98.33/100`, `8/8` undefeated):**
   Replacing generic placeholder diagrams on non-video slides with `2x HiDPI` custom Skia
   schematics raised domain visual fidelity to `5.0/5` and multi-act tonal contrast to `98.2`
   RGB distance.

---

## 3. Critical Infrastructure Bugs Caught & Fixed

1. **Linux Skia BGRA -> RGBA Double-Inversion Bug:** On Linux, `skia.Surface(w, h)` defaults
   to `kBGRA_8888_ColorType`. Exporting `img.tobytes()` straight into `ffmpeg -pix_fmt rgba`
   silently swapped red and blue channels (`border_seam_mae` jumped to `25–31` RGB when audited
   correctly, turning cream parchment backgrounds blue and cyanotype navy brown). Enforcing
   `img.toarray(colorType=skia.ColorType.kRGBA_8888_ColorType)` across `shader_harness.py`,
   `parametric_cinema.py`, and `arena_judge.py` dropped `border_seam_mae` to `1.25–1.34` RGB
   and is locked down by a permanent unit test in `tests/test_t113_cinema_v3.py`.
2. **Vietnamese Monospace Glyph Tofu (`DejaVu Sans Mono`):** A new Unicode Glyph Gate
   (`textToGlyphs`) revealed 36 missing double-diacritic Vietnamese characters in
   `DejaVu Sans Mono` on Linux. Switching monospace priority to `Liberation Mono` reduced
   missing glyphs to `0` across all slides.

---

## 4. Generalizable Upgrades Validated Under High-Complexity Stress Tests

Stress-testing the v3 engine on high-density engineering decks (CAD drawings, ODE/PDE
multi-physics simulations, and synchronized signal demonstrations) surfaced three reusable
capabilities now integrated into `v3_engine/`:

1. **Backward-Compatible Unmuted 48 kHz AAC Audio (`ooxml_core.py`, `declarative_compiler.py`, `audio_mux.py`):**
   Adds optional `"audio_wav"` muxing into 60 fps H.264 MP4s and emits OOXML
   `<p:cMediaNode mute="0" vol="80000">` while keeping ambient clips silent (`mute="1"`) by
   default.
2. **Decoupled Data-to-Visual Contract:** When slide charts and animations depict quantitative
   processes, decoupling computation into an audited telemetry file before rendering prevented
   visual-physics collapse (`+24.69` pts over direct shader approximation in our 5-domain
   stress-test arena, `91.99` vs `67.30/100`, `2/2` swapped-order blind wins).
3. **Transparent Assumption Card:** Explicitly stating modeling/statistical conventions on a
   dedicated methodology slide makes convention differences (e.g. normalization or boundary
   definitions) immediately auditable rather than hidden errors.

![Figure 3: High-Complexity Stress Test Confirming Decoupled Data-to-Visual + AAC Audio Architecture](preview/fig3_stress_test_5domain_scoreboard.png)

---

## 5. Deliverables & Verification (`D001` Boundary)

- **Reusable Engine (`experiments/T113-20261225-workbench-cinema-v3/v3_engine/`):**
  `SKILL_CINEMA_V3.md`, `ooxml_core.py`, `declarative_compiler.py`, `style_packs.py`,
  `parametric_cinema.py`, `shader_harness.py`, `audio_mux.py`, `arena_judge.py`,
  `critic_audit.py`.
- **Runnable Topic-Agnostic Demo:** `examples/quickstart_cinema_demo.py`.
- **Automated Verification:** `tests/test_t113_cinema_v3.py` (true-RGBA regression, strict
  schema rejection, Vietnamese glyph gate, end-to-end 60fps+Morph compile + zero-veto critic,
  and unmuted AAC OOXML emission) + `lab/tools/check_layout.py`.
- **Evidence Boundary (`D001`):** All OOXML XML schemas, H.264 `yuv420p` 60 fps codecs,
  48 kHz AAC audio streams, dual-scale `+22%` font metrics, and rendered previews are verified
  on Linux. Final slideshow playback and synchronized AAC audio verification in Microsoft
  PowerPoint Desktop (Windows 16+/365) remains with the project owner before promoting
  `v3_engine/` into canonical `scripts/` and `skills/pptx/`.
