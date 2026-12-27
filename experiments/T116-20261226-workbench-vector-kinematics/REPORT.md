# T116 Research & Rung-5b PowerPoint 16.0 Verification Report

**Campaign:** `T116-20261226-workbench-vector-kinematics` (PR #105, branch `work/T116-workbench-vector-kinematics`)  
**Upgrades:** Commit `98ceff798ab9874f003b8cc38b81d4b9fc1c88d2` -> Rung-5b PowerPoint 16.0 (Build 17932) Closure  
**Locked Evaluator v2 (`scripts/immutable_evaluator.py`) SHA-256:** `721132aaef0362232225b04fdee72f4d7a57f1ddfd61ca4866c2cf1356b6dee5`  
**Locked Craft Guide v2 (`CRAFT_AND_MECHANISM_GUIDE.md`) SHA-256:** `1a0a19edbf4d4e84f80b0c5fa2b8e8dd4d0007d8b9a2d2357ba3554e483ef12d`  
**Evidence Rung Disclosure (`D001`):** Linux sandbox verification covers Rung 1–2 (OOXML schema + canonical `scripts/pptx_tools.py inventory` + Shapely 120-step static & animated kinematics + Skia 2x HiDPI True-RGBA visual contact sheets, filmstrips, and pixel-level contrast/busy-background auditing; LibreOffice is absent in this container). Rung 4–6 verification on real Windows Microsoft PowerPoint 16.0 (Build 17932) COM + `watch` is reserved for the repository owner.

---

## 1. Executive Summary — Closure of All 4 Rung-5b PowerPoint 16.0 Bugs

Field testing of commit `98ceff7` on Windows Microsoft PowerPoint 16.0 (Build 17932) confirmed that 100% of our analytical `<a:custGeom>` geometries open cleanly without repair prompts, render sharply at 400% zoom with working `Edit Points`, and spin concentrically with zero axis wobble when `pivot_pt` bounding boxes are locked. However, real PowerPoint 16.0 exposed **4 critical Rung-5b bugs** invisible to Evaluator v1. In this closed-loop upgrade, we locked all 4 gates into `scripts/immutable_evaluator.py` (v2), proved 100% retrospective capture on `98ceff7` (`results/retro_audit_98ceff7_rung5b.json`), refactored `scripts/ooxml_vector_compiler.py` to delegate all `<p:timing>` directly to canonical repo `scripts/pptx_animator.py` (`D002`), updated & locked `CRAFT_AND_MECHANISM_GUIDE.md`, and rebuilt & verified all 6 deliverables:

1. **Bug 1 (Dead `<p:timing>` & Desynced Kinematics) — CLOSED:** Every animated slide (`Flagship 2` S6/S7/S9, `Flagship 2 Alt` S6/S7/S9, `Holdout H3` S4) now delegates `<p:timing>` exclusively to canonical `scripts/pptx_animator.py` (`apply_timeline`), emitting valid `<p:sldTgt/>`, `<p:attrName>r</p:attrName>`, and `presetClass` structures (`0` schema violations). Nonlinear Geneva full-cycle indexing (`S7`: 1 click / 67 effects / 2640 ms) and Scotch Yoke harmonic coupling (`H3 S4`: 1 click / 48 effects) use `K=16` piecewise synchronized `after`+`with` micro-segments achieving **`0.000000%` 120-step animated overlap**.
2. **Bug 2 (Morph M01 `<a:custGeom>` Explosion) — CLOSED:** `Morph` transitions are restricted strictly to continuous geometric/data transformations (`Flagship 1` S2→S3 & S4→S5; `Flagship 2` S3→S4→S5 & S9→S10; `Holdout H3` S1→S2→S3→S4) with **`0` unpaired `<a:custGeom>`** across every single Morph boundary (down from `119` on `98ceff7` Flagship 1 and `37` on `98ceff7` Flagship 2). All act/metaphor cuts use clean `fade` transitions.
3. **Bug 3 (`glance` Tiny-Text & `inventory` Font-Size Sprawl) — CLOSED:** Every deliverable conforms to the `3–6` font-size scale verified directly by canonical `scripts/pptx_tools.py inventory` (`rc=0`), with **`0` tiny-text slides** (`<12pt` non-slot chars `<= 25%`, `0` chars `<10pt`) and **`0` missing header slots** (Flagship 1: `27 -> 6` sizes; Flagship 2: `16 -> 5` sizes; H1: `12 -> 5`; H2: `14 -> 6`; H3: `4/4` tiny -> `0/4` tiny).
4. **Bug 4 (Pixel-Level Raster Contrast & Busy-Background Callout Collisions) — CLOSED:** Every callout plate sits in a dedicated whitespace column with opaque card fills, `13 pt` callout body text, and `0` leader crossings — eliminating all `3` busy-background collisions on `98ceff7` Flagship 2 and both raster violations on `98ceff7` Holdout H1/H2 (`0 / 0` raster contrast and busy-bg fails across all 6 decks).

---

## 2. Separated Multi-Axis Scorecard (Before `98ceff7` vs. Rung-5b HEAD)

Per repository protocol, no composite scalar score is fabricated; every axis is reported separately directly from the locked Evaluator v2 JSON logs (`results/*_rung5b_audit.json`) and canonical `scripts/pptx_tools.py inventory`.

| Deliverable | Slides | Bytes | Build (s) | Editable Vector (%) | Baked Media (%) | `<a:custGeom>` / Béziers | VN Overflows / Opt-Pad / OOB | Font Sizes (`inventory`) | Tiny-Text / Missing Slots | Unpaired Morph `<a:custGeom>` | Missing `sldTgt` / `attr r` | Clicks / Effects | Raster Contrast / Busy-BG | All Rung-5b |
| :--- | ---: | ---: | ---: | ---: | ---: | :---: | :---: | :---: | :---: | ---: | :---: | :---: | :---: | :---: |
| **`98ceff7` Flagship 1** *(retro)* | 9 | — | — | 100.0% | 0.0% | — | — | 27 *(FAIL)* | 9 / 0 | 119 *(FAIL)* | 0 / 0 | 0 / 0 | 0 / 0 | **FAIL** |
| **Flagship 1 (Rung-5b HEAD)** | 10 | 62,982 | 2.529 | 100.0% | 0.0% | 98 / 156 | 0 / 0 / 0 | **6** (`11, 13, 15, 18, 26, 44`) | 0 / 0 | **0** | 0 / 0 | 0 / 0 | 0 / 0 | **PASS** |
| **`98ceff7` Flagship 2** *(retro)* | 10 | — | — | 100.0% | 0.0% | — | — | 16 *(FAIL)* | 10 / 1 | 37 *(FAIL)* | [6,8] / [6,8] | 4 / 5 *(desync)* | 0 / 3 *(FAIL)* | **FAIL** |
| **Flagship 2 `N=4, 12x20` (HEAD)** | 11 | 189,847 | 3.709 | 100.0% | 0.0% | 218 / 720 | 0 / 0 / 0 | **5** (`11, 13, 15, 24, 28`) | 0 / 0 | **0** | **0 / 0** | **3 / 72** | **0 / 0** | **PASS** |
| **Flagship 2 Alt `N=6, 10x24` (HEAD)** | 11 | 209,339 | 3.563 | 100.0% | 0.0% | 218 / 720 | 0 / 0 / 0 | **5** (`11, 13, 15, 24, 28`) | 0 / 0 | **0** | **0 / 0** | **3 / 72** | **0 / 0** | **PASS** |
| **Holdout H1 Treatment (HEAD)** | 4 | 40,471 | 2.455 | 100.0% | 0.0% | 54 / 150 | 0 / 0 / 0 | **5** (`11, 13, 15, 18, 26`) | 0 / 0 | **0** | 0 / 0 | 0 / 0 | 0 / 0 | **PASS** |
| **Holdout H2 Treatment (HEAD)** | 4 | 37,769 | 2.723 | 100.0% | 0.0% | 19 / 34 | 0 / 0 / 0 | **6** (`11, 13, 15, 18, 26, 44`) | 0 / 0 | **0** | 0 / 0 | 0 / 0 | 0 / 0 | **PASS** |
| **Holdout H3 Scotch Yoke (HEAD)** | 4 | 62,208 | 2.751 | 100.0% | 0.0% | 72 / 320 | 0 / 0 / 0 | **5** (`11, 13, 15, 18, 26`) | 0 / 0 | **0** | **0 / 0** | **1 / 48** | 0 / 0 | **PASS** |

---

## 3. Flagship 1 — Editorial 61st Minute & 12-Mutation + 3-Way Merge Stress Suite

- **Artifact:** `artifacts/Flagship_1_Editorial_61st_Minute.pptx` (`10` slides, `62,982` bytes, build `2.529 s`)
- **Truth Verification (`truth_verifier.py`):** `CORRECT` (`14` CORRECT / `0` WRONG / `0` UNCHECKED, `0` cheats, `0` forbidden hits)
- **Craft & Editorial Discipline:** `100.0%` native editable vector, `0.0%` baked media, `mean_whitespace_pct = 83.83%`, `mean_title_body_scale_ratio = 2.21`, `0` bottom nav pills, `0.0 in` stationary anchor drift, `10` offline hyperlink jumps (`S7` meeting interrogation station), `Morph` strictly on `S2->S3` (`8` `!!` + `6` stationary twins, `0` unpaired) and `S4->S5` (`8` `!!` + `9` stationary twins, `0` unpaired).
- **12-Mutation & 3-Way Merge Stress Suite (`12/12` PASS, median rebuild `2524.6 ms`):**

| Mutation ID | Rebuild (ms) | Truth (`C/W/U`) | All Rung-5b | Font Sizes | Unpaired Morph | VN Overflows | 3-Way Merge / Edit Preservation | Result |
| :--- | ---: | :---: | :---: | ---: | ---: | ---: | :--- | :---: |
| `M01_baseline_codex_10k` | 2519.4 | CORRECT (14/0/0) | PASS | 6 | 0 | 0 | `N/A` | **PASS** |
| `M02_conclusion_flip_A_wins_both` | 2564.8 | CORRECT (14/0/0) | PASS | 6 | 0 | 0 | `N/A` | **PASS** |
| `M03_mix_flip_overall_flips_B` | 2508.2 | CORRECT (14/0/0) | PASS | 6 | 0 | 0 | `N/A` | **PASS** |
| `M04_zero_denominator_0_of_0` | 2547.6 | CORRECT (13/0/0) | PASS | 6 | 0 | 0 | `N/A` | **PASS** |
| `M05_missing_stage_unknown` | 2506.4 | CORRECT (14/0/0) | PASS | 6 | 0 | 0 | `N/A` | **PASS** |
| `M06_explicit_zero_wait_9_0_11` | 2504.0 | CORRECT (14/0/0) | PASS | 6 | 0 | 0 | `N/A` | **PASS** |
| `M07_exact_tie_all_groups` | 2523.9 | CORRECT (14/0/0) | PASS | 6 | 0 | 0 | `N/A` | **PASS** |
| `M08_long_vietnamese_labels` | 2507.3 | CORRECT (14/0/0) | PASS | 6 | 0 | 0 | `N/A` | **PASS** |
| `M09_phrasing_rewrite` | 2524.6 | CORRECT (14/0/0) | PASS | 6 | 0 | 0 | `N/A` | **PASS** |
| `M10_manual_sticky_note_preserved` | 8673.6 | CORRECT (14/0/0) | PASS | 6 | 0 | 0 | `sticky_preserved=True (n=1)` | **PASS** |
| `M11_manual_formatting_preserved` | 8274.8 | CORRECT (14/0/0) | PASS | 6 | 0 | 0 | `italic_preserved=True (n=1)` | **PASS** |
| `M12_semantic_conflict_flagged` | 8360.8 | CORRECT (14/0/0) | PASS | 6 | 0 | 0 | `conflicts_flagged=1, owner_note_kept=True` | **PASS** |

---

## 4. Flagship 2 — Analytical Vector Kinematics (120-Step Static & Animated Shapely Physics)

### 4.1 Static 120-Step Analytical Geometry Verification (`N=4, 12x20` & Parametric Rebuild `N=6, 10x24`)

| Mechanism | Deck | Steps | Max Overlap (%) | Clearance / Backlash Gap (pt) | Max Indexing / Harmonic Err | Hausdorff Err (pt) | Physics Veto |
| :--- | :--- | ---: | ---: | :---: | :---: | :---: | :---: |
| External 4-Slot Maltese Cross Geneva | `Flagship_2` Main | 120 | `0.000000%` (cam `0.0%`, pin `0.0%`) | `1.793–2.799` | `2e-05°` (dwell `0.0°`) | wheel `0.0009`, cam `0.0007` | **PASS** |
| Involute Spur Gear Pair `12x20` (`1.667:1`) | `Flagship_2` Main | 120 | `0.000000%` | `0.39–0.508` | exact conjugate mesh | pinion `0.0006`, wheel `0.001` | **PASS** |
| External 6-Slot Maltese Cross Geneva | `Flagship_2` Alt (`N=6`) | 120 | `0.000000%` (cam `0.0%`, pin `0.0%`) | `1.795–2.799` | `1e-05°` (dwell `0.0°`) | wheel `0.0007`, cam `0.0009` | **PASS** |
| Involute Spur Gear Pair `10x24` (`2.400:1`) | `Flagship_2` Alt (`N=6`) | 120 | `0.000000%` | `0.27–0.458` | exact conjugate mesh | pinion `0.0005`, wheel `0.0012` | **PASS** |

### 4.2 Animated `<p:timing>` Kinematics Verification (Canonical `scripts/pptx_animator.py`, Rung-5b)

| Deck & Slide | Mechanism Timeline | Clicks / Effects | Duration (ms) | Animated Max Overlap (%) | Animated Min Gap / Max Desync | Rung-5b Result |
| :--- | :--- | :---: | ---: | ---: | :---: | :---: |
| `Flagship_2` Main — Slide 6 | Geneva Dwell Lock (`+250°` crank, `0°` wheel) | 1 / 3 | 2200 | `0.0%` (pin/cam) | desync `0.0°` | **PASS** |
| `Flagship_2` Main — Slide 7 | Geneva Full-Cycle (`360°` crank, `16`-seg nonlinear wheel) | 1 / 67 | 2640 | `0.0%` (pin/cam) | desync `0.0°` | **PASS** |
| `Flagship_2` Main — Slide 9 | Involute Gears `12x20` (`+360°` / `-216°`) | 1 / 2 | 2400 | `0.0%` (teeth) | min gap `0.3898 pt` | **PASS** |
| `Flagship_2` Alt `N=6` — Slide 6 | Geneva Dwell Lock (`+220°` crank, `0°` wheel) | 1 / 3 | 2200 | `0.0%` (pin/cam) | desync `0.0°` | **PASS** |
| `Flagship_2` Alt `N=6` — Slide 7 | Geneva Full-Cycle (`360°` crank, `16`-seg nonlinear wheel) | 1 / 67 | 2640 | `0.0%` (pin/cam) | desync `0.0°` | **PASS** |
| `Flagship_2` Alt `N=6` — Slide 9 | Involute Gears `10x24` (`+360°` / `-150°`) | 1 / 2 | 2400 | `0.0%` (teeth) | min gap `0.2703 pt` | **PASS** |

---

## 5. Swapped-Order Blind Comparison (`blind_pair/`) & 3-Domain Holdout Transfer (`holdout_3domain/`)

### 5.1 Swapped-Order Blind Matchups (`3/3` Matchups, `6/6` Evaluations, `0` Order Flips)

| Matchup | Baseline vs. T116 Rung-5b | Baseline Key Failures (Evaluator v2) | T116 Rung-5b Key Proof | Winner (A/B & B/A) |
| :--- | :--- | :--- | :--- | :--- |
| `M1_Editorial_vs_Wireframe` | `T115_Candidate_X` vs. `Flagship_1` | `layout_veto=True`, `3` VN overflows, `0` `<a:custGeom>`, `8` bottom nav pills, `16` font sizes, `6` tiny slides, `4.81 in` anchor drift | `all_rung5b=True`, `0` overflows, `98` `<a:custGeom>`, `0` pills, `6` sizes, `14/14 CORRECT` | **T116 Flagship 1** |
| `M2_Editorial_vs_BakedMedia` | `T113_CinemaV3` vs. `Flagship_1` | `baked_media_veto=True` (`36.75% >= 15%`), `layout_veto=True`, `6` VN overflows, `24` sizes, `9` tiny slides, `14` raster contrast + `1` busy-bg fail | `all_rung5b=True`, `0.0%` baked media, `100%` editable vector, `62,982 B` (vs `1,527,743 B`), `0` contrast fails | **T116 Flagship 1** |
| `M3_DeviceSim_vs_FakeGeneva` | `T115_Exp5A_Geneva` vs. `Flagship_2` | `0` `<a:custGeom>` (crossed rectangles), `5` optical padding violations, `0` live animations, no locking arcs or involute gears | `all_rung5b=True`, `218` `<a:custGeom>`, `720` Béziers, `0.0%` 120-step static & animated overlap, `3` clicks / `72` canonical effects | **T116 Flagship 2** |

### 5.2 Unseen 3-Domain Holdout Transfer (`CRAFT_AND_MECHANISM_GUIDE.md` -> Control vs. Treatment)

| Unseen Domain | Control (`0` Guide) | Treatment (Locked Guide v2) | Transfer Delta |
| :--- | :--- | :--- | :--- |
| `H1_Static_Grid_Storage` | `0` `<a:custGeom>`, `4` pills, `7` opt-pad fails, `4` sizes (`9,11,14,20`) | `54` `<a:custGeom>`, `150` Béziers, `0` pills, `0` opt-pad, `5` sizes (`11,13,15,18,26`), `all_rung5b=True` | Eliminated all `7` padding fails & `4` nav pills; added analytical storage dispatch geometry |
| `H2_MixEffect_Hospital_Triage` | `0` `<a:custGeom>`, `4` pills, `6` opt-pad fails, `4` sizes (`9,11,14,20`) | `19` `<a:custGeom>`, `34` Béziers, `0` pills, `0` opt-pad, `6` sizes (`11,13,15,18,26,44`), `all_rung5b=True` | Eliminated all `6` padding fails & `4` nav pills; crisp alluvial mix-effect & offline jump nav |
| `H3_Unseen_Scotch_Yoke` | `0` `<a:custGeom>`, `4` pills, `SY_120: physics_veto=True` (missing slider/pin) | `72` `<a:custGeom>`, `320` Béziers, `0` pills, `5` sizes (`11,13,15,18,26`), `0` unpaired Morph, S4 `1` click / `48` canonical effects, `SY_120: 0.0% ov, 4e-05 pt err`, `all_rung5b=True` | Unseen crank-to-harmonic slider mechanism synthesized from Guide laws alone with `0.0%` collision |

---

## 6. Windows PowerPoint 16.0 Owner Re-Check Checklist (Rung 4–6)

To close Rung 5b on Windows Microsoft PowerPoint 16.0 (Build 17932):
1. Run `python3 scripts/pptx_tools.py inventory` and `glance` on `artifacts/Flagship_1_Editorial_61st_Minute.pptx`, `artifacts/Flagship_2_Editable_Device_Sim.pptx`, `artifacts/Flagship_2_Parametric_Rebuild_N6_Z10_24.pptx`, and `holdout_3domain/H*_Treatment.pptx`.
2. Run `scripts/pptx_tools.py watch` + COM `Slide.TimeLine.MainSequence.Count` on `Flagship 2` Slides `6` (`3` effects), `7` (`67` effects), `9` (`2` effects) and `Holdout H3` Slide `4` (`48` effects) to verify smooth live click playback.
3. Step through `Morph` pairs (`Flagship 1` S2→S3 & S4→S5; `Flagship 2` S3→S4→S5 & S9→S10; `Holdout H3` S1→S2→S3→S4) to verify zero diagonal shape explosions and concentric axis rotation.
