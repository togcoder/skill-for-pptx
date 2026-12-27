# T117 Evolution Log — Gen 0 -> Gen 4 + Controlled Ablations

**Locked Immutable Evaluator:** `scripts/immutable_3d_twin_evaluator.py`  
**SHA-256:** `dc0a2d80536dd0beceb55d0747ba4faa2e3368f0d97a45380574953d4abf0bb1`  
**Sealed Benchmark:** `sealed_benchmark/` (4 public training RGB PNGs + single public scale anchor `tslot_size_mm = 40.0 mm`; 2 strictly held-out viewpoints `view_05_heldout_rear_iso`, `view_06_heldout_low_side`).

---

## Generation-by-Generation Engineering Trajectory

| Stage | Core Technical Change | G1 (Photo) | HO IoU | Sub IoU | Max KP (mm) | G2 (CAD) | G3 (Phys) | Diagnosis / Next Pivot |
|---|---|---|---:|---:|---:|---|---|---|
| **Gen 0** | Eye-balled sharp box primitives (`naive_lego`), no homography, no contact closure | FAIL | 0.8279 | 0.6004 | 14.466 | FAIL (`57.1%` 12-tri, `1` float) | FAIL (`55.0%` pen, `10.0 mm` PU gap) | Classic AI "LEGO + floating + guessing" failure across all 3 gates. |
| **Gen 1** | OpenCV planar homography (`view_02`) + rough PnP + real 55-part chamfered COTS B-Rep | FAIL | 0.8623 | 0.6800 | 17.307 | **PASS** (`0.0%` 12-tri, `0` float) | FAIL (`15.0%` pen) | Gate 2 passes completely, but planar-only homography leaves `17.3 mm` bore/Z-datum drift and clamping collision. |
| **Gen 2** | Multi-view coarse proxy Inverse-CAD + coaxial pin/PU contact closure solver | FAIL | 0.9204 | 0.7988 | 5.648 | **PASS** | **PASS** (`0.0%` pen, `0.00 mm` PU err) | Gate 3 passes cleanly, but coarse geometric proxy leaves `5.65 mm` 3D keypoint drift vs true B-Rep contours. |
| **Gen 3** | Exact B-Rep multi-view rendering + post-convergence `480x360` 1-DOF 4040-anchor scale gauge VarProj | FAIL | 0.9860 | 0.9461 | 1.640 | **PASS** | **PASS** | Massive leap (`HO_IoU 0.9860`, `stroke_err 0.02 mm`), just `0.14 mm` shy of the strict `<= 1.50 mm` Gate 1 max-KP cutoff due to coupled subassembly Z-datum drift. |
| **Gen 4** | High-res `480x360` collective Z-datum VarProj + per-pin/bore sub-mm polish + 5-station SimPy Factory DES | **PASS** | **0.9877** | **0.9575** | **1.399** | **PASS** | **PASS** | **4/4 LOCKED GATES PASS** (`G4 = PASS`, `0` conservation error across 3 regimes x 480 events). |

---

## Controlled Ablations (Causal Necessity Proof)

| Ablation | Removed Component | Failed Gate(s) | Exact Failure Mechanism Observed |
|---|---|---|---|
| **Ablation A** (`No_Homography_PnP`) | Blind OpenCV Homography + VarProj scale lock | **Gate 1 FAIL** | Held-out IoU collapses `0.9877 -> 0.8638`, subgroup IoU `0.9575 -> 0.6720`, max KP `1.399 -> 14.466 mm` (+10.3x error). |
| **Ablation B** (`No_COTS_Chamfer`) | Industrial COTS B-Rep + micro-bevel chamfers | **Gate 1, 2, 3 FAIL** | Reverts to `21` parts (`57.1%` 12-tri sharp boxes), `1` floating table, `70.0%` kinematic penetration, `-3.0 mm` pin interference, `999.0 mm` missing PU closure. |
| **Ablation C** (`No_Contact_Solver`) | Coaxial 4-pin / PU contact closure solver | **Gate 1, 3 FAIL** | Solid penetration jumps `0.0% -> 100.0%`, PU contact closure error jumps `0.00 -> 4.50 mm`, max KP degrades to `6.880 mm`. |

---

## Key Diagnostic Breakthroughs Recorded During Search

1. **Breaking the Scale-Distance Valley (Gen 2 -> Gen 3):** Optimizing internal part dimensions with frozen cameras traps global scale ~1.8% off (`mean_480 = 0.7394`). Running a post-convergence 1-DOF isotropic similarity scale scan (`_scale_scene_isotropic`) keeping **only** the single public anchor `tslot_size_mm = 40.0 mm` fixed while re-fitting camera extrinsics dropped `mean_480` to `0.5629` and cut keypoint error from `5.65 mm` to `1.64 mm`.
2. **Coupled Collective Z-Datum VarProj (Gen 3 -> Gen 4):** Shifting individual pin Z elevations with frozen cameras failed because camera pitch compensated for Z height. Moving the entire subassembly Z datum jointly (`table_z_bot_mm`, `pin_top_z`, `carrier_z_open_bot_mm`) with inner camera re-projection at `480x360` plus per-pin/bore polish pushed `MaxKP` to **`1.3991 mm` (`<= 1.50 mm` PASS)** and `Subgroup IoU` to **`0.9575`**.
3. **Transfer Discovery on Holdout H1 (Symmetry Azimuth Coupling):** Applying the locked guide to an unseen 4-fold circular Rotary Indexing Table revealed rotational azimuth coupling on the asymmetric cam pillar (`cam_pillar_y`), which azimuth-decoupled VarProj slashed from `18.00 mm -> 6.77 mm -> 2.985 mm` (`-94.9%` vs `58.07 mm` Control, with 5/6 keypoints at `0.531 mm` and `0.0%` 60-step penetration).
