# Photo-to-CAD Mechanism & Multi-Scale Factory Digital Twin Engineering Guide

> **Protocol Governance (D011):** This guide is authored and SHA-256 locked *before* running the two unseen holdout transfer proofs (`H1` Rotary Indexing Table & Eccentric Cam Clamp; `H2` 4-Station Packaging & Checkweigher Line with NG Rework Loop). Every step below is mechanism-agnostic and factory-topology-agnostic.

---

## 1. Core Architectural Law: Separate Scale Anchoring, Pose/Geometry Optimization, B-Rep COTS Synthesis, and Event-Conservation DES

AI pipelines fail at industrial digital twins when they ask a vision model to guess 3D `(x, y, z)` coordinates directly from pixels and assemble 12-triangle sharp boxes. Replace that failure mode with a strict 4-stage physical pipeline:

### Stage 1 — Single-Anchor Metric Bootstrap (OpenCV Vision, Zero Ground-Truth Leakage)
1. Require **exactly one physical scale anchor** visible in the public photos (e.g., an extruded `40.0 mm` 4040 T-slot rail, a machined flange diameter `D_flange`, or a standard fastener pitch).
2. Extract edge gradients (Sobel/Canny), color-material masks (HSV segmentation for translucent elastomers, painted housings, anodized metals, matte polymers), and planar homography / ellipse foreshortening from the **public training views only**.
3. Never read sealed ground-truth JSONs or held-out camera viewpoints during reconstruction.

### Stage 2 — Hierarchical Variable-Projection Exact-CAD Inverse Rendering
1. **Global Hemisphere Lock:** Run a coarse spherical camera search over `(azimuth, elevation, distance)` at low resolution (`120x90`) to enter the correct basin of attraction for every public camera.
2. **Eliminate Proxy Bias Early:** Transition quickly from fast primitive proxies (`160x120`) to **Exact B-Rep CAD Rendering** (`320x240` -> `480x360`, temporary `shadowsize="512"` for 5x EGL speed) using a **foreground-union loss** combining RGB L1, Sobel gradient L1, material-mask IoU, and bidirectional Canny Chamfer distance.
3. **Hierarchical Variable-Projection (VarProj) Ordering — Critical Lesson:**
   - **Rule 3a (Full-Frame First):** Calibrate macro structural frame/base dimensions strictly on **full-frame overview views** (`view_01`, `view_03`) with inner camera re-locking. Never let zoomed close-up views (which cannot observe the base datum `z = 0`) veto global height or scale.
   - **Rule 3b (Coupled Vertical Datum):** Whenever adjusting global structural height, proportionally scale internal subassembly elevations above the base datum, then run a dedicated **VarProj collective Z-datum shift** so cameras re-lock against the base datum and upper structure simultaneously.
   - **Rule 3c (Post-Convergence High-Res Scale Gauge Lock):** Because the global similarity scale mode `s` (scaling all unknown dimensions + all camera rays while holding ONLY the known physical anchor fixed) is weak when internal parts have coarse errors, **ALWAYS execute a final high-resolution (`480x360`) 1-DOF isotropic anchor-scale gauge scan AFTER internal proportions converge**, followed by a final sub-millimeter coordinate polish on locating keypoints (pins, bores, contact pads, strokes).

### Stage 3 — Anti-LEGO Industrial B-Rep CAD & Coaxial Contact Closure (`1 unit = 1 mm`)
1. **Zero 12-Triangle Sharp Boxes:** Every machined plate, extrusion, bracket, arm, and pedestal must be a watertight B-Rep mesh with real `0.2–0.5 mm` micro-chamfers/bevels, rounded corners, recessed pockets/bores, real concave T-slot profiles (solid fill ratio `0.55–0.75`), and COTS hardware (SHCS bolts, flanged bushings, tie-rod pneumatic cylinders, helical springs).
2. **Strict PBR Separation (`domains/3d/DOMAIN.md`):**
   - Metals (anodized aluminum, machined CNC plate, chrome steel, stainless pins, brass/bronze): `metallicFactor = 1.0`, roughness `0.14–0.38`.
   - Dielectrics (POM polymer, matte black foam, painted housings, pneumatic tubing, translucent PU elastomers): `metallicFactor = 0.0`, roughness `0.28–0.85`. Translucent PU contact pads use `alphaMode = "BLEND"` (`alpha ~ 0.72`).
   - Coordinate conventions: MuJoCo MJCF uses Z-up (`m`), glTF 2.0 `.glb` uses Y-up (`m`) with `min(Y) = 0.0 mm` grounded cleanly on the floor.
3. **Coaxial Kinematic Contact Closure:** Derive moving subassembly coordinates directly from mating datum surfaces (`ear_top + stroke`, `cam_base_r + cam_eccentricity`, pin-to-ear radial clearance `>= 0.10 mm`) and validate across `>= 60–100` discrete kinematic steps in MuJoCo (`0.0%` solid penetration, `0` floating parts `<= 0.25 mm`, contact closure error `<= 0.20 mm`).

### Stage 4 — Conservation-Verified Discrete-Event Factory Twin (`SimPy`) & Zero-CDN Interactive Viewer
1. **Material Conservation Law (Hard Invariant):** Track every part with discrete state transitions in `SimPy` and verify at every event timestamp:
   `Entered == WIP + Pass_Out + NG_Out` (or `+ Scrap_Out` in rework loops) with **error = 0**.
2. **Stress-Test Regimes:** Always evaluate at least 3 regimes — Nominal, Bottleneck Shift (proving throughput converges toward `60 / T_bottleneck`, upstream WIP queue multiplies `>= 2x`, and utilization saturates `>= 92%`), and Quality / Rework Shock (capturing effective good-unit throughput loss and rework congestion that static Little's-Law spreadsheets miss).
3. **Multi-Scale Offline Delivery:** Package the validated B-Rep CAD meshes (quantized `uint16`/`int8` buffers), kinematic solver, section cutaway plane, photo overlay verification, and real-time DES engine into a single **100% offline standalone HTML file (`0` external CDN calls)** plus a Rung-5b editable PowerPoint briefing (`<a:custGeom>` native vectors, zero layout defects).
