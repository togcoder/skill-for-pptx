#!/usr/bin/env python3
"""
Local CLI for the T117 Photo-to-CAD Mechanism & Multi-Scale Factory Digital Twin Compiler.

Subcommands:
  reconstruct       Run blind multi-view Photo-to-CAD reconstruction from public photos + 1 scale anchor.
  simulate-factory  Run 5-Station Factory DES (nominal / bottleneck / quality_shock) or H2 Rework Line DES.
  verify-4gates     Run the permanently locked 4-Gate Immutable Evaluator on an existing parameter JSON.
  export-html       Build the 100% offline zero-CDN Interactive_Factory_And_Press_Twin.html viewer.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("MUJOCO_GL", "egl")

SCRIPTS_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPTS_DIR.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))


def cmd_reconstruct(args: argparse.Namespace) -> None:
    from inverse_cad_reconstructor import (
        opencv_homography_pnp_bootstrap,
        refine_gen4_highres_submm,
        refine_multiview_inverse_cad,
    )
    from cad_cots_library import export_assembly_glb, export_assembly_mjcf
    from press_assembly_builder import build_press_assembly

    pub_dir = Path(args.public_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    g1_params, diag = opencv_homography_pnp_bootstrap(pub_dir)
    g3_params, g3_cams, g3_hist = refine_multiview_inverse_cad(pub_dir, g1_params, verbose=True)
    if args.highres_gen4:
        final_params, final_cams, g4_info = refine_gen4_highres_submm(pub_dir, g3_params, g3_cams, verbose=True)
    else:
        final_params, final_cams, g4_info = g3_params, g3_cams, {"skipped": True}

    parts, sites = build_press_assembly(final_params, mode="cad_cots")
    xml_path = out_dir / "Station3_Press_Twin.xml"
    glb_path = out_dir / "Station3_Press_Assembly.glb"
    export_assembly_mjcf(
        parts, xml_path, out_dir / "meshes", sites,
        press_stroke_mm=float(final_params["press_stroke_mm"]),
        workpiece_lift_mm=float(final_params["workpiece_lift_mm"]),
        model_name="Station3_Press_Twin",
    )
    export_assembly_glb(parts, glb_path)
    out_json = out_dir / "reconstructed_params.json"
    out_json.write_text(json.dumps({
        "gen1_diagnostics": diag,
        "final_params": final_params,
        "estimated_cameras": final_cams,
        "stage3_history": g3_hist,
        "stage4_info": g4_info,
    }, indent=2), encoding="utf-8")
    print(f"Reconstructed CAD exported -> {xml_path}, {glb_path}, {out_json}")


def cmd_simulate_factory(args: argparse.Namespace) -> None:
    from factory_des_simulator import run_5station_factory_des, run_h2_packaging_rework_des

    if args.topology == "h2_rework":
        res = run_h2_packaging_rework_des(
            reject_rate=args.rework_rate,
            n_parts=args.n_parts,
            seed=args.seed,
        )
    else:
        res = run_5station_factory_des(
            st3_cycle_s=args.st3_cycle_s,
            ng_rate=args.ng_rate,
            n_parts=args.n_parts,
            seed=args.seed,
        )
    # Strip verbose trace when printing summary
    summary = {k: v for k, v in res.items() if k != "conservation_trace"}
    summary["trace_samples"] = len(res.get("conservation_trace", []))
    print(json.dumps(summary, indent=2))
    if args.out_json:
        Path(args.out_json).write_text(json.dumps(res, indent=2), encoding="utf-8")


def cmd_verify_4gates(args: argparse.Namespace) -> None:
    from cad_cots_library import export_assembly_glb, export_assembly_mjcf
    from factory_des_simulator import run_5station_factory_des
    from immutable_3d_twin_evaluator import evaluate_all_4_gates, get_evaluator_sha256
    from press_assembly_builder import build_press_assembly

    payload = json.loads(Path(args.params_json).read_text(encoding="utf-8"))
    params = payload.get("gen4_params", payload.get("final_params", payload))
    parts, sites = build_press_assembly(params, mode="cad_cots")
    tmp = Path("/tmp/t117_cli_verify")
    tmp.mkdir(parents=True, exist_ok=True)
    xml_p = tmp / "verify.xml"
    glb_p = tmp / "verify.glb"
    export_assembly_mjcf(parts, xml_p, tmp / "meshes", sites, float(params["press_stroke_mm"]), float(params["workpiece_lift_mm"]))
    export_assembly_glb(parts, glb_p)
    audit = evaluate_all_4_gates(
        parts=parts, sites=sites, params=params,
        glb_path=glb_p, mjcf_xml_path=xml_p,
        bench_dir=Path(args.bench_dir),
        factory_sim_fn=run_5station_factory_des,
    )
    print(f"Locked Evaluator SHA-256: {get_evaluator_sha256()}")
    print(json.dumps({
        "all_evaluated_gates_passed": audit["all_evaluated_gates_passed"],
        "gate1_passed": audit["gate1_multiview_photo"]["gate1_passed"],
        "heldout_full_iou": audit["gate1_multiview_photo"]["heldout_full_silhouette_iou"],
        "heldout_sub_iou": audit["gate1_multiview_photo"]["heldout_subgroup_mean_iou"],
        "max_keypoint_error_mm": audit["gate1_multiview_photo"]["max_keypoint_error_mm"],
        "gate2_passed": audit["gate2_cad_pbr_assembly"]["gate2_passed"],
        "gate3_passed": audit["gate3_kinematics_mjcf"]["gate3_passed"],
        "gate4_passed": audit["gate4_factory_des"]["gate4_passed"],
    }, indent=2))


def cmd_export_html(args: argparse.Namespace) -> None:
    from build_offline_twin_html import build_offline_html
    info = build_offline_html(Path(args.out_html))
    print(json.dumps(info, indent=2))


def main() -> None:
    p = argparse.ArgumentParser(description="T117 Photo-to-CAD & Multi-Scale Factory Digital Twin CLI")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_rec = sub.add_parser("reconstruct", help="Blind multi-view Photo-to-CAD reconstruction")
    p_rec.add_argument("--public-dir", default=str(ROOT_DIR / "sealed_benchmark/public_inputs"))
    p_rec.add_argument("--out-dir", default=str(ROOT_DIR / "artifacts"))
    p_rec.add_argument("--highres-gen4", action="store_true", default=True)
    p_rec.set_defaults(func=cmd_reconstruct)

    p_sim = sub.add_parser("simulate-factory", help="Run SimPy Factory DES simulation")
    p_sim.add_argument("--topology", choices=["5station", "h2_rework"], default="5station")
    p_sim.add_argument("--st3-cycle-s", type=float, default=4.0)
    p_sim.add_argument("--ng-rate", type=float, default=0.05)
    p_sim.add_argument("--rework-rate", type=float, default=0.10)
    p_sim.add_argument("--n-parts", type=int, default=240)
    p_sim.add_argument("--seed", type=int, default=42)
    p_sim.add_argument("--out-json", default=None)
    p_sim.set_defaults(func=cmd_simulate_factory)

    p_ver = sub.add_parser("verify-4gates", help="Verify parameters against the permanently locked 4-Gate Evaluator")
    p_ver.add_argument("--params-json", default=str(ROOT_DIR / "results/gen4_blind_reconstruction.json"))
    p_ver.add_argument("--bench-dir", default=str(ROOT_DIR / "sealed_benchmark"))
    p_ver.set_defaults(func=cmd_verify_4gates)

    p_html = sub.add_parser("export-html", help="Export 100% offline zero-CDN HTML 3D digital twin")
    p_html.add_argument("--out-html", default=str(ROOT_DIR / "artifacts/Interactive_Factory_And_Press_Twin.html"))
    p_html.set_defaults(func=cmd_export_html)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
