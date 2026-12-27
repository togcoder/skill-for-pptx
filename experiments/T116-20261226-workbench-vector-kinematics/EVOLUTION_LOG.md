# T116 Evolution Log — Vector Kinematics & Rung-5b PowerPoint 16.0 Upgrade

- **Campaign:** `T116-20261226-workbench-vector-kinematics` (PR #105, branch `work/T116-workbench-vector-kinematics`)
- **Locked Evaluator v2 SHA-256:** `721132aaef0362232225b04fdee72f4d7a57f1ddfd61ca4866c2cf1356b6dee5`
- **Locked Craft Guide v2 SHA-256:** `1a0a19edbf4d4e84f80b0c5fa2b8e8dd4d0007d8b9a2d2357ba3554e483ef12d`

## Chronological Generations & Closed-Loop Fixes

### Gen 0 — Baseline Audit (PR #102 `T113 Cinema v3` & PR #104 `T115`)
- Diagnosed 3 bottlenecks: (1) low-fidelity PIL visual eyes causing wireframe degradation (`T115 Candidate X`: `0` `<a:custGeom>`, `8` bottom nav pills, `16` font sizes, `3` VN overflows); (2) baked-media violation (`T113 Cinema v3`: `36.75%` baked raster area violating `D009`, `6` VN overflows, `24` font sizes, `14` raster contrast fails); (3) fake mechanical geometry (`T115 Exp 5A Geneva`: `0` `<a:custGeom>`, crossed rectangles instead of Maltese cross concave locking arcs & crescent cam).

### Gen 1–4 (Commit `98ceff798ab9874f003b8cc38b81d4b9fc1c88d2`) — Skia Eyes + Analytical `<a:custGeom>` + Initial Flagships
- Built Skia 2x HiDPI vector renderer, Shapely 120-step collision engine, exact Maltese Cross Geneva (`N=4/6`), involute spur gears (`12x20`, `10x24`), ISO 45° cross-hatched cutaway, and Bézier editorial Flagship 1.
- **Windows PowerPoint 16.0 (Build 17932) Rung-5b Field Audit Verdict on `98ceff7`:**
  - **Confirmed PASS on real PowerPoint 16.0:** 100% `<a:custGeom>` shapes opened cleanly with zero repair prompts, crisp at 400% zoom, `Edit Points` working, and locked `pivot_pt` concentric rotation with zero axis wobble.
  - **Caught 4 critical Rung-5b bugs that Linux Evaluator v1 missed:**
    1. **Dead `<p:timing>` & desynced kinematics:** Hand-crafted `<p:timing>` omitted `<p:sldTgt/>` on root `<p:cTn>` and `<p:attrName>r</p:attrName>` on `<p:animRot>` -> PowerPoint 16.0 COM reported `MainSequence.Count == 0`. Furthermore, Geneva S6 drove wheel linearly with crank (`100%` pin-slot penetration) and gears S8 had `2.97%` animated tooth overlap.
    2. **Morph M01 explosion (`unpaired_custgeom_on_morph`):** Flagship 1 had `119` unpaired `<a:custGeom>` across 8 Morph transitions; Flagship 2 had `37` unpaired `<a:custGeom>` on non-kinematic Morph transitions -> shapes exploded/stretched diagonally on real PowerPoint 16.0.
    3. **Glance tiny-text & font-size sprawl:** Flagship 1 used `27` distinct font sizes (`9/9` tiny-text slides); Flagship 2 used `16` distinct font sizes (`10/10` tiny-text slides, `1` missing header slot); Holdout H1/H2/H3 had `12`/`14`/`4` sizes with `4/4` tiny-text slides each.
    4. **Pixel-level raster contrast / busy-background readability:** Flagship 2 had `3` busy-background callout violations (callout text overlapping hatched housing / geometry); Holdout H1 had `1` raster contrast fail; Holdout H2 had `1` busy-background fail.

### Gen 5 (Rung-5b Closure — Current HEAD on PR #105)
1. **Evaluator v2 Locked (`scripts/immutable_evaluator.py`, SHA-256 `721132aa...`):** Added 4 hard Rung-5b PowerPoint 16.0 gates (canonical `<p:timing>` schema + 120-step animated kinematics simulator; Morph M01 exact `!!`/stationary `<a:custGeom>` pairing; `glance`/`inventory` `3–6` font-size & `<= 25%` `<12pt` & `>= 10pt` & fixed header-slot gate; Skia pixel-level WCAG `>= 4.5:1` contrast + busy-background std-dev/edge-density gate). Retro-audited all 5 `98ceff7` decks (`results/retro_audit_98ceff7_rung5b.json`) and verified 100% capture of all 4 bugs.
2. **Compiler Upgraded (`scripts/ooxml_vector_compiler.py`):** Removed hand-crafted `<p:timing>` entirely and delegated all slide timelines directly to canonical repo `scripts/pptx_animator.py` (`apply_timeline`, complying with `D002`), guaranteeing `<p:sldTgt/>`, `<p:attrName>r</p:attrName>`, and `presetClass` attributes; added `add_fade_transition` and `13 pt` minimum callout leader plates.
3. **Flagship 2 (`N=4, 12x20` & Alt `N=6, 10x24`) Rebuilt (`11` slides):**
   - Locked 5-size scale `[11, 13, 15, 24, 28]` pt (`0` tiny-text slides, `0` missing slots).
   - Kept `Morph` strictly on `S3->S4->S5` (Geneva indexing) and `S9->S10` (Gear 1-pitch step) with `0` unpaired `<a:custGeom>`; all metaphor/act cuts use `fade`.
   - Split Geneva live animation cleanly into **S6 (Dwell Lock: 1 click / 3 effects / 2200 ms)** and **S7 (Full-Cycle 360° Nonlinear Piecewise Indexing: 1 click / 67 effects / 2640 ms, 16 `after`+`with` micro-segments)** plus **S9 (Involute Gears: 1 click / 2 effects / 2400 ms)** — all powered by canonical `pptx_animator.py` with `0.000000%` 120-step animated overlap.
   - Rebuilt `N=6, 10x24` parametric variant in `3.563 s` (`< 5 s`) passing all Rung-5b gates (`0.000000%` overlap, `min_gap = 0.2703 pt`).
4. **Flagship 1 (`Flagship_1_Editorial_61st_Minute.pptx`) Rebuilt (`10` slides):**
   - Locked 6-size scale `[11, 13, 15, 18, 26, 44]` pt (`mean_title_body_scale_ratio = 2.21`), fixed header slots on all 10 slides, `0` tiny-text slides, `0` raster contrast / busy-bg fails.
   - Kept `Morph` strictly on `S2->S3` (Simpson's Paradox alluvial split, 8 `!!` + 6 stationary twins) and `S4->S5` (Fulcrum 50/50 standardization, 8 `!!` + 9 stationary twins) with `0` unpaired `<a:custGeom>`; all other cuts use `fade`.
   - Fixed initial 12 fulcrum box height overflows and `M04` zero-denominator phrasing (`Không có hồ sơ (chưa xác định)`) -> **`0` VN overflows, `14/14 CORRECT` truth audit, `12/12` mutations PASS** (median rebuild `2524.6 ms`, `3/3` 3-way merges).
5. **Craft Guide v2 Locked (`CRAFT_AND_MECHANISM_GUIDE.md`, SHA-256 `1a0a19ed...`) & 3-Domain Unseen Holdout Transfer Re-Verified:**
   - Documented all 4 Rung-5b PowerPoint 16.0 laws and re-ran `scripts/run_holdout_3domain_transfer.py`.
   - All 3 unseen Holdout Treatments (`H1_Static_Grid_Storage`, `H2_MixEffect_Hospital_Triage`, `H3_Unseen_Scotch_Yoke`) achieved `all_rung5b_passed == True`, `layout_veto == False`, `0` VN overflows, `<= 6` font sizes, `0` unpaired Morph `<a:custGeom>`, and `0` raster contrast / busy-bg fails. `H3` S4 animates synchronized 16-segment crank spin + anchored harmonic yoke path (`1` click / `48` canonical `pptx_animator.py` effects, `0.0%` 120-step overlap, `max_harmonic_x_err = 4e-05 pt`).
6. **Blind Comparison Package Refreshed (`blind_pair/`):** Re-paired updated Rung-5b Flagship 1 & Flagship 2 against `T115 Candidate X`, `T113 Cinema v3`, and `T115 Exp 5A`, regenerated all 6 `_Order_AB/BA.png` panels, audited baselines under Evaluator v2, and verified `3/3` order-invariant wins (`6/6` evaluations, `0` flips).

## Before vs. After (`98ceff7` vs. Rung-5b Upgraded HEAD)

| Deck | `98ceff7` All Rung-5b | `98ceff7` Key Failures | Rung-5b HEAD All Rung-5b | Rung-5b HEAD Verified Metrics |
| :--- | :---: | :--- | :---: | :--- |
| `Flagship 1` | FAIL | `unpaired_morph=119`, `sizes=27`, `tiny=9/9` | **PASS** | `unpaired_morph=0`, `sizes=6` (`11, 13, 15, 18, 26, 44`), `tiny=0/10`, `ovf=0`, `truth=14/14 CORRECT`, `12/12` mutations |
| `Flagship 2 (N=4, 12x20)` | FAIL | `miss_sldTgt=[6, 8]`, `miss_attr_r=[6, 8]`, S6 pin ov=`100.0%`, S8 tooth ov=`2.97%`, `unpaired_morph=37`, `sizes=16`, `tiny=10/10`, `miss_slots=1`, `busy_bg=3` | **PASS** | `miss_sldTgt=[]`, `miss_attr_r=[]`, `clicks=3 / eff=72` (S6/S7/S9 all `0.0%` ov), `unpaired_morph=0`, `sizes=5` (`11, 13, 15, 24, 28`), `tiny=0/11`, `miss_slots=0`, `rc/busy=0/0` |
| `Flagship 2 Alt (N=6, 10x24)` | N/A (same v1 compiler) | Inherited `98ceff7` timing/morph/font/contrast bugs | **PASS** | Rebuild `3.563 s`, `clicks=3 / eff=72` (S6/S7/S9 all `0.0%` ov, `min_gap=0.2703 pt`), `unpaired_morph=0`, `sizes=5`, `tiny=0/11`, `rc/busy=0/0` |
| `Holdout H1` | FAIL | `sizes=12`, `tiny=4/4`, `rc_fail=1` | **PASS** | `sizes=5` (`11, 13, 15, 18, 26`), `tiny=0/4`, `rc/busy=0/0`, `ovf=0`, `opt_pad=0`, `custGeom=54` |
| `Holdout H2` | FAIL | `sizes=14`, `tiny=4/4`, `busy_bg=1` | **PASS** | `sizes=6` (`11, 13, 15, 18, 26, 44`), `tiny=0/4`, `rc/busy=0/0`, `ovf=0`, `opt_pad=0`, `custGeom=19` |
| `Holdout H3 (Scotch Yoke)` | FAIL | `miss_sldTgt=[4]`, `miss_attr_r=[4]`, `tiny=4/4` | **PASS** | `miss_sldTgt=[]`, `miss_attr_r=[]`, `clicks=1 / eff=48`, `unpaired_morph=0`, `sizes=5` (`11, 13, 15, 18, 26`), `tiny=0/4`, `rc/busy=0/0`, `SY_120=0.0% ov / 4e-05 pt err` |
