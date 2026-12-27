# T117 — Photo-to-CAD Mechanism & Multi-Scale Factory Digital Twin Compiler

**Campaign:** `T117-20261227-workbench-photo-to-factory-twin`  
**Domain:** `3d` / `cross` (connected with `pptx`)  
**Branch:** `work/T117-workbench-photo-to-factory-twin`  
**Locked 4-Gate Evaluator SHA-256:** `dc0a2d80536dd0beceb55d0747ba4faa2e3368f0d97a45380574953d4abf0bb1` (`scripts/immutable_3d_twin_evaluator.py`, permanently locked)  
**Locked Engineering Guide SHA-256 (D011):** `7a982cedb22caeceab3c06102c5feb99416f36874582719463c8b11aff4e817e` (`PHOTO_TO_FACTORY_GUIDE.md`, unchanged across Holdouts H1 & H2)

---

## 1. Open Immediately on Windows (100% Offline Deliverables)

| Deliverable File | Size | How to Open on Windows | What It Proves |
|---|---:|---|---|
| `artifacts/Interactive_Factory_And_Press_Twin.html` | 451,012 B (440.4 KB) | Double-click in Chrome / Edge (**0 CDN / 0 network calls**) | Dual-scale 5-Station Factory DES + LOD 2 Station 3 Press (55 B-Rep parts, 25,796 tris), 4-phase clamping animation, Section Cutaway, Sealed Photo Overlay |
| `artifacts/Station3_Press_Assembly.glb` | 667,952 B (652.3 KB) | Double-click in Windows 3D Viewer / Blender | Watertight PBR B-Rep glTF 2.0 (55 parts, `M in {0.0, 1.0}`, translucent PU `alphaMode=BLEND`, `min(Y)=0.0 mm`, `0%` 12-tri sharp boxes) |
| `artifacts/Station3_Press_Twin.xml` + `artifacts/meshes/*.stl` | 18,415 B + 1264.1 KB (55 STLs) | Open in MuJoCo Simulate / Python `mujoco` | Exact SI-meter MJCF kinematics (`0.0%` penetration across 100 steps, `0.2916 mm` min pin clearance, `0.00 mm` PU closure error) |
| `artifacts/Factory_And_Mechanism_Twin_Briefing.pptx` | 1,152,635 B (1125.6 KB) | Open in Microsoft PowerPoint 16.0 (`F5` Slide Show) | Rung-5b 7-slide briefing: 68 editable `<a:custGeom>` shapes, Slide 3->4 paired `!!` Morph (`0` unpaired), 5 font sizes (`10..32 pt`), canonical `pptx_animator` XML |
| `scripts/photo_to_cad_cli.py` + `PHOTO_TO_FACTORY_GUIDE.md` | Local CLI + Locked Guide | `python3 scripts/photo_to_cad_cli.py --help` | Reusable blind reconstruction, SimPy factory DES, 4-gate audit, and offline HTML export |

---

## 2. Visual Proof: Original Photo vs. Gen 0 (Naive LEGO) vs. Gen 4 (Blind Inverse-CAD)

![Original Photo vs Gen 0 Naive LEGO vs Gen 4 Blind Inverse-CAD](renders/photo_vs_gen0_vs_gen4_comparison.png)

*Figure 1: Side-by-side comparison across Public Training (`view_01_iso_overview`) and Strictly Held-Out viewpoints (`view_05_heldout_rear_iso`, `view_06_heldout_low_side`) never seen by the blind Gen 4 reconstructor. Gen 0 eye-balled primitives fail all 3 physical gates (57.1% sharp 12-tri boxes, floating baffle table, 55.0% kinematic penetration, 14.47 mm keypoint error), while Gen 4 blindly reconstructs all 55 watertight chamfered B-Rep parts from 4 RGB photos + single `40.0 mm` T-slot anchor and passes **4/4 locked gates** (`0.9877` held-out IoU, `0.9575` subgroup IoU, `1.399 mm` max 3D keypoint error, `0.0%` penetration).*

---

## 3. Executive Verdict & Separated Multi-Axis Gate Metrics

**Gen 4 (`Gen4_Full_Submm_Twin_DES`) passes all 4/4 locked gates strictly blindly** (zero access to `.sealed_gt/` or held-out views `view_05` / `view_06`):

1. **Gate 1 — Blind Multi-View Photo Reconstruction (PASS):**
   - Held-out full silhouette IoU: **`0.9877`** (`view_05 = 0.9851`, `view_06 = 0.9903`; threshold `>= 0.88`).
   - Held-out subgroup mean IoU: **`0.9575`** (`frame_cylinder = 0.9850`, `press_head_feet = 0.9436`, `baffle_table_pins = 0.9752`, `workpiece = 0.9262`; threshold `>= 0.82`).
   - 3D keypoint accuracy (13 functional datums): **Max `1.3991 mm`**, **Mean `1.1098 mm`** (threshold `<= 1.50 mm`); press stroke error **`0.02 mm`** (`46.02 mm` vs `46.00 mm`).
2. **Gate 2 — Industrial CAD / B-Rep & PBR Assembly Integrity (PASS):**
   - **`55` watertight B-Rep parts** (`25,796` triangles), **`0.0%`** 12-triangle sharp boxes (vs `57.1%` in Gen 0), real extruded 4040 T-slot profiles (`fill_ratio ~ 0.61–0.65`), **`0` floating parts** (`max_child_parent_gap = 0.0333 mm`), strict PBR `M in {0.0, 1.0}`, translucent PU pads (`alphaMode=BLEND`), bottom-center pivot `min(Y) = 0.0 mm`.
3. **Gate 3 — MuJoCo MJCF Kinematics & Contact Closure (PASS):**
   - **`0.0%` solid penetration** across 100 clamping steps (`max_solid_penetration = 0.000 mm`).
   - Minimum coaxial pin radial clearance: **`0.2916 mm`** (threshold `>= 0.10 mm`).
   - Maximum PU clamp foot contact closure error: **`0.00 mm`** (threshold `<= 0.20 mm`).
4. **Gate 4 — 5-Station Factory Floor SimPy DES & Exact Conservation (PASS):**
   - **`0` maximum material conservation error** (`entered == wip + pass_out + ng_out`) across `3 scenarios x 480 event snapshots` (`N = 240` parts/run, `seed = 42`), capturing non-linear queue explosion under Station 3 bottleneck shock (`avg queue 0.026 -> 58.77 parts`, `pass throughput 13.162 -> 6.793 ppm`, `-48.4%`).

---

## 4. 5-Generation Evolution (`Gen 0 -> Gen 4`) & 3 Controlled Ablations

| Variant / Generation | G1 | HO Full IoU | HO Sub IoU | Max KP (mm) | Mean KP (mm) | G2 | Parts (12-Tri %) | Float | G3 | Pen % (100-step) | Pin Clr (mm) | PU Err (mm) | G4 |
|---|---|---:|---:|---:|---:|---|---:|---:|---|---:|---:|---:|---|
| Gen 0 — Naive Eye-Balled LEGO | FAIL | 0.8279 | 0.6004 | 14.466 | 10.182 | FAIL | 21 (57.1%) | 1 | FAIL | 55.0% | -3.0000 | 10.00 | — |
| Gen 1 — OpenCV Homography + PnP | FAIL | 0.8623 | 0.6800 | 17.307 | 8.324 | PASS | 55 (0.0%) | 0 | FAIL | 15.0% | 0.2916 | 0.00 | — |
| Gen 2 — Coarse Proxy Inverse-CAD | FAIL | 0.9204 | 0.7988 | 5.648 | 5.133 | PASS | 55 (0.0%) | 0 | PASS | 0.0% | 0.2916 | 0.00 | — |
| Gen 3 — Exact B-Rep + 4040 Gauge | FAIL | 0.9860 | 0.9461 | 1.640 | 1.379 | PASS | 55 (0.0%) | 0 | PASS | 0.0% | 0.2916 | 0.00 | — |
| **Gen 4 — Full Sub-mm Twin + DES** | PASS | 0.9877 | 0.9575 | 1.399 | 1.110 | PASS | 55 (0.0%) | 0 | PASS | 0.0% | 0.2916 | 0.00 | PASS |
| Ablation A — No Homography / PnP | FAIL | 0.8638 | 0.6720 | 14.466 | 10.182 | PASS | 55 (0.0%) | 0 | PASS | 0.0% | 0.2916 | 0.00 | — |
| Ablation B — No COTS / Micro-Bevel | FAIL | 0.9249 | 0.7737 | 1.399 | 1.110 | FAIL | 21 (57.1%) | 1 | FAIL | 70.0% | -3.0000 | 999.00 | — |
| Ablation C — No Contact Solver | FAIL | 0.9698 | 0.8979 | 6.880 | 2.674 | PASS | 55 (0.0%) | 0 | FAIL | 100.0% | 0.2916 | 4.50 | — |

*Ground-Truth Self-Audit (`results/gt_self_audit_4gates.json`): `4/4 PASS` (`HO_IoU = 1.0000`, `MaxKP = 0.000 mm`, `55/55` watertight parts, `0.0%` penetration, `0` conservation error).*

**Blind Reconstructed Gen 4 Parameters (`results/gen4_blind_reconstruction.json`):**  
`tslot_size_mm = 40.0` (fixed public anchor), `frame_inner_w_mm = 243.62`, `frame_height_mm = 334.49`, `guide_x_mm = 68.22`, `table = 236.28 x 191.37 x 15.82 mm` (`z_bot = 51.08`), `bore = (4.28, -2.84), R = 43.86 mm, angle = 33.3°`, `press_stroke_mm = 46.02`, `carrier_z_open_bot_mm = 210.7`.

---

## 5. Multi-Scale 5-Station Factory DES Results (`results/factory_des_3scenarios.json`)

| Scenario (`seed = 42`, `inter_arrival = 4.3 s`) | Entered | Pass / NG | Pass Throughput (ppm) | Mean / P95 Lead Time (s) | St3 Queue WIP | St3 Util (%) | Max Conservation Error |
|---|---:|---|---:|---:|---|---:|---|
| Nominal (St3 = 4.0 s, 5% NG) | 240 | 229 / 11 | 13.162 | 16.51 / 17.50 | 0.026 (max 1) | 92.20% | 0 (480 events) |
| Bottleneck Shock (St3 = 8.5 s, 5% NG) | 240 | 232 / 8 | 6.793 | 522.76 / 970.29 | 58.769 (max 119) | 99.40% | 0 (480 events) |
| Quality Shock (St3 = 4.0 s, 22% NG) | 240 | 178 / 62 | 10.232 | 15.12 / 17.43 | 0.030 (max 1) | 92.12% | 0 (480 events) |

---

## 6. Unseen Holdout Transfers (`D011` Locked Guide — `PHOTO_TO_FACTORY_GUIDE.md`)

`PHOTO_TO_FACTORY_GUIDE.md` was SHA-256 locked (`7a982cedb22caeceab3c06102c5feb99416f36874582719463c8b11aff4e817e`) **prior** to executing both unseen holdouts and verified unchanged afterward (`guide_hash_verified_unchanged = true`).

### 6.1 Holdout H1 — Unseen Mechanism: Rotary Indexing Table & Eccentric Cam Clamp

![Holdout H1 Rotary Indexing Table & Eccentric Cam Clamp](renders/holdout_h1_rotary_cam_comparison.png)

*Figure 2: Unseen Holdout H1 (34 watertight B-Rep parts, single public anchor `base_flange_d = 180.0 mm`, 4 public views + 2 strictly held-out rear/low views).*

| Metric (Holdout H1 — 60-Step Rotary/Cam Kinematics) | Control (Naive Box Baseline) | Treatment (Locked Guide Protocol) | Delta / Verdict |
|---|---:|---:|---|
| Watertight B-Rep Part Count | 7 | 34 | Industrial COTS B-Rep |
| Sharp 12-Tri Box Ratio | 100.0% | **0.0%** | Eliminated |
| Held-Out Full Silhouette IoU (`view_05`, `view_06`) | 0.7302 | **0.9721** | **+0.2419** (PASS `>= 0.88`) |
| Mean 3D Keypoint Error (6 datums) | 24.243 mm | **0.940 mm** | **-96.1%** (5/6 dial & clamp pts = `0.531 mm`) |
| Max 3D Keypoint Error (`cam_center`) | 58.069 mm | **2.985 mm** | **-94.9%** (honest gap vs strict `2.0 mm` internal cutoff) |
| 60-Step MuJoCo Solid Penetration | 100.0% (36.52 mm) | **0.0% (0.00 mm)** | **Zero Clash** |

> **Honest Limitation on H1:** While Treatment slashes max 3D keypoint error by **94.9%** (`58.069 -> 2.985 mm`), drives 5/6 dial/clamp datums to `0.531 mm`, hits `0.9721` held-out IoU, `0.0%` 12-tri boxes, and `0.0%` 60-step penetration, the single off-axis `cam_center` datum (`2.985 mm`) sits `0.985 mm` above our internal `2.0 mm` strict cutoff (`passed_all_transfer_criteria = false`) because `run_holdout_transfers.py` runs at `320x240` resolution (~1.4 mm/pixel at 400 mm stand-off) where 4-fold circular dial symmetry weakly couples small Z-azimuth shifts to `cam_pillar_y`. Upgrading H1 VarProj polish to `480x360` (as done in Gen 4 on Station 3 Press) closes that residual ~1 mm quantization gap.

### 6.2 Holdout H2 — Unseen Topology: 4-Station Packaging & Checkweigher Line with NG Rework Loop (**PASS**)

| Metric (`N = 240` parts, `seed = 77`) | Control (Static Spreadsheet) | Treatment Nominal (14% NG) | Treatment Shock (35% NG) |
|---|---:|---:|---:|
| Predicted / Simulated Pass Throughput (ppm) | 15.000 (flat) | 14.476 | **11.795** |
| Throughput Error under 35% Shock vs DES | **27.18%** | — | **0.00% (exact DES)** |
| Pass / Scrap Output (`N = 240`) | Not modeled | 239 / 1 | 237 / 3 |
| Rework Feedback Loops | Ignored (`0`) | 37 | **100** (2.7x surge) |
| Checkweigher Avg Queue WIP / Util | Ignored | 4.35 / 97.54% | **23.87 / 98.96%** (5.5x surge) |
| Max Conservation Error | Unverified | **0** | **0** |

---

## 7. Reproduction Commands

```bash
# 1. Verify locked evaluator & run full 5-generation evolution + 3 ablations
MUJOCO_GL=egl python3 -u scripts/run_t117_evolution.py

# 2. Rebuild 100% offline standalone 3D WebGL Digital Twin HTML (0 CDN calls)
python3 -u scripts/build_offline_twin_html.py

# 3. Run D011 locked-guide unseen holdout transfers (H1 Rotary Cam & H2 Rework Line)
MUJOCO_GL=egl python3 -u scripts/run_holdout_transfers.py

# 4. Rebuild Rung-5b 7-slide PowerPoint briefing deck
python3 -u scripts/build_t117_briefing_pptx.py

# 5. Local CLI entrypoint for new photo directories or factory scenarios
python3 -u scripts/photo_to_cad_cli.py --help
```
