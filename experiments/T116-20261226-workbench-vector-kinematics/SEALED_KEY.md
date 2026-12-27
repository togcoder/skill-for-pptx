# T116 Blind Duel & 3-Domain Holdout Sealed Key (Rung-5b Upgraded)

- **Locked Evaluator v2 SHA-256 (`scripts/immutable_evaluator.py`):** `721132aaef0362232225b04fdee72f4d7a57f1ddfd61ca4866c2cf1356b6dee5`
- **Locked Craft Guide v2 SHA-256 (`CRAFT_AND_MECHANISM_GUIDE.md`):** `1a0a19edbf4d4e84f80b0c5fa2b8e8dd4d0007d8b9a2d2357ba3554e483ef12d`
- **Judging Protocol:** Swapped-order A/B and B/A Skia 2x HiDPI side-by-side contact sheets + locked Rung-5b PowerPoint 16.0 XML/kinematics/contrast gates.

## 1. Main Blind Duel Matchups (`blind_pair/`)

| Matchup ID | Deck Alpha | Deck Beta | Alpha Bytes | Beta Bytes | Alpha Rung-5b | Beta Rung-5b | Winner (A/B & B/A) | Order Invariant |
| :--- | :--- | :--- | ---: | ---: | :---: | :---: | :--- | :---: |
| `M1_Editorial_vs_Wireframe` | `T115_Candidate_X` | `T116_Flagship_1_Rung5b` | 67,938 | 62,982 | FAIL | PASS | **Deck_Beta (T116_Flagship_1_Rung5b)** | Yes |
| `M2_Editorial_vs_BakedMedia` | `T116_Flagship_1_Rung5b` | `T113_CinemaV3` | 62,982 | 1,527,743 | PASS | FAIL | **Deck_Alpha (T116_Flagship_1_Rung5b)** | Yes |
| `M3_DeviceSim_vs_FakeGeneva` | `T115_Exp5A_Geneva` | `T116_Flagship_2_Rung5b` | 37,254 | 189,847 | PASS | PASS | **Deck_Beta (T116_Flagship_2_Rung5b)** | Yes |

### Metric Breakdown for Blind Matchups (Locked Evaluator v2)

| Deck | Slides | Editable Vector (%) | Baked Media (%) | `<a:custGeom>` | Font Sizes | VN Overflows | Unpaired Morph `<a:custGeom>` | Raster Contrast / Busy-BG Fails | All Rung-5b |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | :---: |
| `T115_Candidate_X` | 9 | 100.00% | 0.00% | 0 | 16 | 3 | 0 | 1 / 0 | FAIL |
| `T116_Flagship_1_Rung5b` | 10 | 100.00% | 0.00% | 98 | 6 | 0 | 0 | 0 / 0 | PASS |
| `T113_CinemaV3` | 9 | 94.89% | 36.75% | 0 | 24 | 6 | 0 | 14 / 1 | FAIL |
| `T115_Exp5A_Geneva` | 5 | 100.00% | 0.00% | 0 | 3 | 0 | 0 | 0 / 0 | PASS |
| `T116_Flagship_2_Rung5b` | 11 | 100.00% | 0.00% | 218 | 5 | 0 | 0 | 0 / 0 | PASS |

## 2. 3-Domain Unseen Holdout Transfer Key (`holdout_3domain/`)

| Domain | Deck Alpha | Deck Beta | Treatment Font Sizes | Treatment `<a:custGeom>` | Treatment Clicks/Effects | Treatment All Rung-5b | Physics / Gate Result |
| :--- | :--- | :--- | :--- | ---: | :---: | :---: | :--- |
| `H1_Static_Grid_Storage` | `Control` | `Treatment` | 5 (11, 13, 15, 18, 26) | 54 | 0 / 0 | PASS | N/A (static domain) |
| `H2_MixEffect_Hospital_Triage` | `Treatment` | `Control` | 6 (11, 13, 15, 18, 26, 44) | 19 | 0 / 0 | PASS | N/A (static domain) |
| `H3_Unseen_Scotch_Yoke` | `Control` | `Treatment` | 5 (11, 13, 15, 18, 26) | 72 | 1 / 48 | PASS | PASS: 120-step overlap=0.0%, max_x_err=4e-05 pt (Control: physics_veto) |
