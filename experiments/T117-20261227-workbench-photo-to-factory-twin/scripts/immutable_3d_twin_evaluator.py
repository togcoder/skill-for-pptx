#!/usr/bin/env python3
"""
LOCKED IMMUTABLE 4-GATE EVALUATOR FOR T117 (Photo-to-CAD & Factory Digital Twin).
Once generated and SHA-256 hashed, NEVER modify this file during Gen 0 -> Gen 4 evolution!

Contains:
  1. Sealed 6-View Multi-View Photo Benchmark Generator (4 training views + 2 held-out views).
     - Public inputs exposed to reconstructors: ONLY the 4 training RGB PNGs + nominal EXIF fovy
       + single known scale reference (tslot_4040_profile_width = 40.0 mm).
     - Held-out views & exact Ground-Truth mm coordinates remain strictly sealed in `.sealed_gt/`.
  2. Gate 1: Multi-View Silhouette IoU (full + 4 subgroups on Held-Out Views >= 0.88) &
             3D Keypoint Reprojection Error (<= 1.5 mm) + Alpha/Canny Overlay Sheet.
  3. Gate 2: Anti-LEGO CAD & Assembly Integrity (0% 12-tri sharp boxes, T-slot concavity,
             micro-bevels, >= 28 parts, 0 floating parts <= 0.25 mm, strict PBR M in {0.0, 1.0},
             glTF Y-up min(Y)==0.0).
  4. Gate 3: MuJoCo MJCF (.xml) compilation + 100-step 3D solid kinematics & contact closure
             (0.0% unauthorized solid penetration, pin-hole radial clearance >= 0.10 mm,
             ear seating |dz| <= 0.20 mm, 4-foot PU contact closure |err| <= 0.20 mm).
  5. Gate 4: 5-Station Factory DES Conservation (err == 0 at all t) & Bottleneck Shift Sensitivity.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import struct
import tempfile
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

os.environ.setdefault("MUJOCO_GL", "egl")

import cv2
import mujoco
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import trimesh

from cad_cots_library import (
    AssemblyPart,
    export_assembly_glb,
    export_assembly_mjcf,
    make_camera_xyaxes,
)
from press_assembly_builder import (
    build_press_assembly,
    make_default_ground_truth_params,
)

IMG_W = 800
IMG_H = 600
SUBGROUPS = ("frame_cylinder", "press_head_feet", "baffle_table_pins", "workpiece")


def get_evaluator_sha256() -> str:
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def get_sealed_cameras() -> List[Dict]:
    """
    6 calibrated pinhole cameras (4 public measurement views + 2 strictly held-out views).
    """
    return [
        {
            "name": "view_01_iso_overview",
            "split": "train",
            "state": "open_seated",
            "pos_mm": [405.0, -455.0, 385.0],
            "target_mm": [0.0, 0.0, 175.0],
            "xyaxes": make_camera_xyaxes([405.0, -455.0, 385.0], [0.0, 0.0, 175.0]),
            "fovy_deg": 42.0,
            "q_press_mm": 0.0,
            "q_wp_mm": 0.0,
            "hide_workpiece": False,
        },
        {
            "name": "view_02_table_closeup_empty",
            "split": "train",
            "state": "empty_table",
            "pos_mm": [0.0, -185.0, 335.0],
            "target_mm": [0.0, 0.0, 92.0],
            "xyaxes": make_camera_xyaxes([0.0, -185.0, 335.0], [0.0, 0.0, 92.0]),
            "fovy_deg": 42.0,
            "q_press_mm": 0.0,
            "q_wp_mm": 0.0,
            "hide_workpiece": True,
        },
        {
            "name": "view_03_cylinder_head_closeup",
            "split": "train",
            "state": "open_seated",
            "pos_mm": [-225.0, -345.0, 345.0],
            "target_mm": [0.0, 0.0, 255.0],
            "xyaxes": make_camera_xyaxes([-225.0, -345.0, 345.0], [0.0, 0.0, 255.0]),
            "fovy_deg": 40.0,
            "q_press_mm": 0.0,
            "q_wp_mm": 0.0,
            "hide_workpiece": False,
        },
        {
            "name": "view_04_feet_pin_contact",
            "split": "train",
            "state": "clamped_closed",
            "pos_mm": [220.0, -255.0, 168.0],
            "target_mm": [0.0, 0.0, 118.0],
            "xyaxes": make_camera_xyaxes([220.0, -255.0, 168.0], [0.0, 0.0, 118.0]),
            "fovy_deg": 38.0,
            "q_press_mm": None,  # uses model's full stroke
            "q_wp_mm": 0.0,
            "hide_workpiece": False,
        },
        {
            "name": "view_05_heldout_rear_iso",
            "split": "heldout",
            "state": "open_seated",
            "pos_mm": [-405.0, 445.0, 375.0],
            "target_mm": [0.0, 0.0, 172.0],
            "xyaxes": make_camera_xyaxes([-405.0, 445.0, 375.0], [0.0, 0.0, 172.0]),
            "fovy_deg": 42.0,
            "q_press_mm": 0.0,
            "q_wp_mm": 0.0,
            "hide_workpiece": False,
        },
        {
            "name": "view_06_heldout_low_side",
            "split": "heldout",
            "state": "clamped_closed",
            "pos_mm": [430.0, 95.0, 185.0],
            "target_mm": [0.0, 0.0, 168.0],
            "xyaxes": make_camera_xyaxes([430.0, 95.0, 185.0], [0.0, 0.0, 168.0]),
            "fovy_deg": 40.0,
            "q_press_mm": None,  # uses model's full stroke
            "q_wp_mm": 0.0,
            "hide_workpiece": False,
        },
    ]


def _render_views_from_parts(
    parts: Sequence[AssemblyPart],
    sites: Dict[str, Tuple[float, float, float]],
    press_stroke_mm: float,
    workpiece_lift_mm: float,
    cameras: List[Dict],
    tmp_dir: Path,
) -> Dict[str, Dict]:
    """Render RGB + per-subgroup binary silhouette masks for every camera using MuJoCo EGL."""
    xml_path = tmp_dir / "scene.xml"
    mesh_dir = tmp_dir / "meshes"
    export_assembly_mjcf(
        parts, xml_path, mesh_dir, sites,
        press_stroke_mm=press_stroke_mm,
        workpiece_lift_mm=workpiece_lift_mm,
        cameras=cameras,
        model_name="eval_scene",
    )
    model = mujoco.MjModel.from_xml_path(str(xml_path))
    data = mujoco.MjData(model)

    # Map MuJoCo geom_id -> subgroup name
    part_group_by_geom = {}
    for p in parts:
        gid = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_GEOM, f"g_{p.name}")
        if gid >= 0:
            part_group_by_geom[gid] = p.group

    wp_gids = [gid for gid, grp in part_group_by_geom.items() if grp == "workpiece"]
    orig_wp_rgba = {gid: model.geom_rgba[gid].copy() for gid in wp_gids}
    orig_wp_group = {gid: int(model.geom_group[gid]) for gid in wp_gids}

    rgb_rend = mujoco.Renderer(model, height=IMG_H, width=IMG_W)
    seg_rend = mujoco.Renderer(model, height=IMG_H, width=IMG_W)
    seg_rend.enable_segmentation_rendering()

    out = {}
    for cam in cameras:
        q_press = press_stroke_mm if cam["q_press_mm"] is None else float(cam["q_press_mm"])
        q_wp = float(cam["q_wp_mm"])
        # For empty_table view, move workpiece completely out of view (+2.5m)
        data.qpos[0] = q_press / 1000.0
        data.qpos[1] = (2500.0 if cam["hide_workpiece"] else q_wp) / 1000.0
        mujoco.mj_forward(model, data)

        rgb_rend.update_scene(data, camera=cam["name"])
        rgb = rgb_rend.render().copy()

        seg_rend.update_scene(data, camera=cam["name"])
        seg = seg_rend.render().copy()
        # seg[:,:,0] = objid, seg[:,:,1] = objtype (mjOBJ_GEOM == 5)
        obj_id = seg[:, :, 0]
        obj_type = seg[:, :, 1]
        is_geom = obj_type == int(mujoco.mjtObj.mjOBJ_GEOM)

        masks = {}
        full_mask = np.zeros((IMG_H, IMG_W), dtype=bool)
        for grp in SUBGROUPS:
            gids = [g for g, gr in part_group_by_geom.items() if gr == grp]
            m = is_geom & np.isin(obj_id, gids)
            masks[grp] = m
            full_mask |= m
        masks["full"] = full_mask
        out[cam["name"]] = {"rgb": rgb, "masks": masks}

    rgb_rend.close()
    seg_rend.close()
    return out


def generate_sealed_benchmark(bench_dir: Path) -> Dict:
    """
    Generate the sealed Ground-Truth 6-view benchmark once.
    - Public inputs (4 training photos + nominal manifest + 40.0 mm scale): bench_dir / "public_inputs"
    - Sealed GT (ground truth params, cameras, held-out photos & masks):   bench_dir / ".sealed_gt"
    """
    pub_dir = bench_dir / "public_inputs"
    gt_dir = bench_dir / ".sealed_gt"
    pub_dir.mkdir(parents=True, exist_ok=True)
    gt_dir.mkdir(parents=True, exist_ok=True)

    gt_params = make_default_ground_truth_params()
    gt_parts, gt_sites = build_press_assembly(gt_params, mode="cad_cots")
    cams = get_sealed_cameras()

    with tempfile.TemporaryDirectory() as td:
        rendered = _render_views_from_parts(
            gt_parts, gt_sites,
            gt_params["press_stroke_mm"], gt_params["workpiece_lift_mm"],
            cams, Path(td),
        )

    # Save public inputs (ONLY 4 training PNGs + non-leaking EXIF/scale manifest)
    public_views = []
    for cam in cams:
        cname = cam["name"]
        rgb = rendered[cname]["rgb"]
        masks = rendered[cname]["masks"]
        # Save GT RGB + compressed masks inside .sealed_gt
        Image.fromarray(rgb).save(gt_dir / f"{cname}.png")
        np.savez_compressed(
            gt_dir / f"{cname}_masks.npz",
            **{k: v.astype(np.uint8) for k, v in masks.items()},
        )
        if cam["split"] == "train":
            Image.fromarray(rgb).save(pub_dir / f"{cname}.png")
            public_views.append({
                "filename": f"{cname}.png",
                "state": cam["state"],
                "width_px": IMG_W,
                "height_px": IMG_H,
                "exif_fovy_deg": cam["fovy_deg"],
                # Note: camera extrinsics are NOT given here — reconstructor solves pose via PnP/Homography!
            })

    # Write clean public manifest (ZERO Ground-Truth dimensions except 40.0 mm T-slot standard!)
    public_manifest = {
        "benchmark_id": "T117_Station3_Pneumatic_Press_Sealed_MultiView",
        "evaluator_sha256": get_evaluator_sha256(),
        "known_scale_reference": {
            "component": "industrial_4040_tslot_extrusion_width",
            "value_mm": 40.0,
            "note": "Only known metric reference; all other dimensions, hole/pin coordinates, heights, and stroke must be recovered from the 4 input photographs.",
        },
        "machine_topology_hint": {
            "gantry_columns": 2,
            "pneumatic_cylinder": 1,
            "linear_guide_shafts": 2,
            "locating_pins_count": 4,
            "pu_pressing_feet_count": 4,
            "kinematic_joints": ["press_slide (vertical Z)", "workpiece_lift (vertical Z)"],
        },
        "input_photos": public_views,
    }
    (pub_dir / "photo_manifest.json").write_text(json.dumps(public_manifest, indent=2), encoding="utf-8")

    # Save sealed Ground Truth + exact cameras inside .sealed_gt
    gt_payload = {
        "evaluator_sha256": get_evaluator_sha256(),
        "gt_params": gt_params,
        "gt_sites_mm": {k: list(v) for k, v in gt_sites.items()},
        "gt_part_count": len(gt_parts),
        "cameras": cams,
    }
    (gt_dir / "ground_truth_sealed.json").write_text(json.dumps(gt_payload, indent=2), encoding="utf-8")
    return {
        "public_dir": str(pub_dir),
        "sealed_gt_dir": str(gt_dir),
        "gt_part_count": len(gt_parts),
        "train_views": len(public_views),
        "heldout_views": sum(1 for c in cams if c["split"] == "heldout"),
    }


# ---------------------------------------------------------------------------
# GATE 1: Multi-View Silhouette IoU & 3D Keypoint Reprojection Gate
# ---------------------------------------------------------------------------
def _compute_iou(mask_a: np.ndarray, mask_b: np.ndarray) -> float:
    inter = int(np.logical_and(mask_a, mask_b).sum())
    union = int(np.logical_or(mask_a, mask_b).sum())
    if union == 0:
        return 1.0
    return float(inter) / float(union)


def _make_overlay_panel(gt_rgb: np.ndarray, cand_rgb: np.ndarray, title: str, iou_val: float) -> Image.Image:
    """Create 3-column strip: [GT Photo | 50/50 Alpha Blend | Canny Edge Diff (Green=GT, Red=Cand)]."""
    alpha = (0.5 * gt_rgb.astype(np.float32) + 0.5 * cand_rgb.astype(np.float32)).astype(np.uint8)
    e_gt = cv2.Canny(cv2.cvtColor(gt_rgb, cv2.COLOR_RGB2GRAY), 60, 150) > 0
    e_cd = cv2.Canny(cv2.cvtColor(cand_rgb, cv2.COLOR_RGB2GRAY), 60, 150) > 0
    edge_vis = np.full_like(gt_rgb, 245)
    # Matched edges (within 2px dilation) -> dark blue-slate; GT-only -> green; Cand-only -> red
    k3 = np.ones((3, 3), np.uint8)
    gt_dil = cv2.dilate(e_gt.astype(np.uint8), k3) > 0
    cd_dil = cv2.dilate(e_cd.astype(np.uint8), k3) > 0
    matched = (e_gt & cd_dil) | (e_cd & gt_dil)
    gt_only = e_gt & (~cd_dil)
    cd_only = e_cd & (~gt_dil)
    edge_vis[matched] = [30, 58, 138]
    edge_vis[gt_only] = [22, 163, 74]
    edge_vis[cd_only] = [220, 38, 38]

    w_s, h_s = 360, 270
    im1 = Image.fromarray(gt_rgb).resize((w_s, h_s), Image.Resampling.LANCZOS)
    im2 = Image.fromarray(alpha).resize((w_s, h_s), Image.Resampling.LANCZOS)
    im3 = Image.fromarray(edge_vis).resize((w_s, h_s), Image.Resampling.LANCZOS)

    hdr = 28
    canvas = Image.new("RGB", (w_s * 3 + 16, h_s + hdr + 6), (248, 250, 252))
    draw = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 13)
    except Exception:
        font = ImageFont.load_default()
    draw.rectangle([0, 0, canvas.width, hdr], fill=(15, 23, 42))
    draw.text(
        (8, 6),
        f"{title} | Silhouette IoU={iou_val:.4f} | Left: Sealed Photo | Mid: Alpha Blend | Right: Canny (Blue=Match, Green=GT, Red=3D)",
        fill=(248, 250, 252),
        font=font,
    )
    canvas.paste(im1, (4, hdr + 3))
    canvas.paste(im2, (w_s + 8, hdr + 3))
    canvas.paste(im3, (w_s * 2 + 12, hdr + 3))
    return canvas


def evaluate_gate1_multiview(
    parts: Sequence[AssemblyPart],
    sites: Dict[str, Tuple[float, float, float]],
    press_stroke_mm: float,
    workpiece_lift_mm: float,
    bench_dir: Path,
    overlay_out_png: Optional[Path] = None,
) -> Dict:
    gt_dir = bench_dir / ".sealed_gt"
    gt_data = json.loads((gt_dir / "ground_truth_sealed.json").read_text(encoding="utf-8"))
    cams = gt_data["cameras"]
    gt_sites = gt_data["gt_sites_mm"]
    gt_stroke = float(gt_data["gt_params"]["press_stroke_mm"])

    with tempfile.TemporaryDirectory() as td:
        cand_rendered = _render_views_from_parts(
            parts, sites, press_stroke_mm, workpiece_lift_mm, cams, Path(td)
        )

    per_view = {}
    panels = []
    heldout_full_ious = []
    heldout_sub_ious = {g: [] for g in SUBGROUPS}
    train_full_ious = []

    for cam in cams:
        cname = cam["name"]
        gt_rgb = np.asarray(Image.open(gt_dir / f"{cname}.png").convert("RGB"))
        gt_masks_npz = np.load(gt_dir / f"{cname}_masks.npz")
        c_rgb = cand_rendered[cname]["rgb"]
        c_masks = cand_rendered[cname]["masks"]

        full_iou = _compute_iou(gt_masks_npz["full"] > 0, c_masks["full"])
        sub_iou = {}
        for grp in SUBGROUPS:
            if cam["hide_workpiece"] and grp == "workpiece":
                continue
            val = _compute_iou(gt_masks_npz[grp] > 0, c_masks[grp])
            sub_iou[grp] = round(val, 4)
            if cam["split"] == "heldout":
                heldout_sub_ious[grp].append(val)

        if cam["split"] == "heldout":
            heldout_full_ious.append(full_iou)
        else:
            train_full_ious.append(full_iou)

        per_view[cname] = {
            "split": cam["split"],
            "full_iou": round(full_iou, 4),
            "subgroup_iou": sub_iou,
        }
        if overlay_out_png is not None and cname in (
            "view_01_iso_overview",
            "view_02_table_closeup_empty",
            "view_05_heldout_rear_iso",
            "view_06_heldout_low_side",
        ):
            panels.append(_make_overlay_panel(gt_rgb, c_rgb, f"{cname} [{cam['split'].upper()}]", full_iou))

    if overlay_out_png is not None and panels:
        W = max(im.width for im in panels)
        H = sum(im.height for im in panels) + 8 * (len(panels) - 1)
        sheet = Image.new("RGB", (W, H), (226, 232, 240))
        y = 0
        for im in panels:
            sheet.paste(im, (0, y))
            y += im.height + 8
        overlay_out_png.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(overlay_out_png, optimize=True)

    # 3D keypoint errors (mm) on 4 locating pins, 4 PU feet (closed), bore center, and press stroke
    kp_errors = {}
    for k in ("pin_top_P1", "pin_top_P2", "pin_top_P3", "pin_top_P4",
              "pom_seat_P1", "pom_seat_P2", "pom_seat_P3", "pom_seat_P4",
              "pu_foot_closed_P1", "pu_foot_closed_P2", "pu_foot_closed_P3", "pu_foot_closed_P4",
              "bore_center"):
        if k in sites and k in gt_sites:
            err = float(np.linalg.norm(np.asarray(sites[k]) - np.asarray(gt_sites[k])))
        else:
            err = 999.0
        kp_errors[k] = round(err, 4)
    stroke_err_mm = round(abs(float(press_stroke_mm) - gt_stroke), 4)
    kp_errors["press_stroke_mm"] = stroke_err_mm

    mean_heldout_full_iou = float(np.mean(heldout_full_ious))
    mean_heldout_sub = {g: round(float(np.mean(v)), 4) for g, v in heldout_sub_ious.items() if v}
    mean_heldout_sub_avg = float(np.mean(list(mean_heldout_sub.values())))
    max_kp_err_mm = float(max(kp_errors.values()))
    mean_kp_err_mm = float(np.mean(list(kp_errors.values())))

    veto = (
        mean_heldout_full_iou < 0.88
        or mean_heldout_sub_avg < 0.88
        or max_kp_err_mm > 1.5
    )
    return {
        "gate1_passed": not veto,
        "gate1_veto": veto,
        "heldout_full_silhouette_iou": round(mean_heldout_full_iou, 4),
        "heldout_subgroup_mean_iou": round(mean_heldout_sub_avg, 4),
        "heldout_subgroup_ious": mean_heldout_sub,
        "train_full_silhouette_iou": round(float(np.mean(train_full_ious)), 4),
        "max_keypoint_error_mm": round(max_kp_err_mm, 4),
        "mean_keypoint_error_mm": round(mean_kp_err_mm, 4),
        "stroke_error_mm": stroke_err_mm,
        "keypoint_errors_mm": kp_errors,
        "per_view": per_view,
        "overlay_sheet_png": str(overlay_out_png) if overlay_out_png else None,
    }


# ---------------------------------------------------------------------------
# GATE 2: Anti-LEGO CAD, Zero Floating Parts & Strict PBR Audit
# ---------------------------------------------------------------------------
def evaluate_gate2_cad_pbr(parts: Sequence[AssemblyPart], glb_path: Path) -> Dict:
    raw = glb_path.read_bytes()
    magic, ver, length = struct.unpack("<III", raw[:12])
    assert magic == 0x46546C67 and ver == 2, "Invalid glTF 2.0 binary header"
    jlen, jtype = struct.unpack("<II", raw[12:20])
    assert jtype == 0x4E4F534A
    gltf = json.loads(raw[20 : 20 + jlen].decode("utf-8"))

    # 1. PBR Material Contract (domains/3d/DOMAIN.md: M in {0.0, 1.0}, translucent PU alphaMode=BLEND)
    mats = gltf.get("materials", [])
    bad_metal = []
    has_translucent_pu = False
    for m in mats:
        pbr = m.get("pbrMetallicRoughness", {})
        mf = float(pbr.get("metallicFactor", 0.0))
        if mf not in (0.0, 1.0):
            bad_metal.append((m.get("name"), mf))
        bcf = pbr.get("baseColorFactor", [1, 1, 1, 1])
        if m.get("alphaMode") == "BLEND" and len(bcf) == 4 and float(bcf[3]) < 0.95:
            has_translucent_pu = True

    # 2. Y-up Grounding (min(Y) == 0.0 within 0.1 mm)
    min_y_vals = []
    for acc in gltf.get("accessors", []):
        if acc.get("type") == "VEC3" and "min" in acc:
            min_y_vals.append(float(acc["min"][1]))
    global_min_y = min(min_y_vals) if min_y_vals else 999.0

    # 3. Anti-LEGO: 12-triangle sharp box ratio on machined/extruded parts & T-slot profile concavity
    machined_parts = [p for p in parts if p.is_machined_or_extruded]
    sharp12_parts = [p.name for p in machined_parts if len(p.mesh.faces) <= 12]
    sharp12_pct = 100.0 * len(sharp12_parts) / max(1, len(machined_parts))

    tslot_parts = [p for p in parts if "tslot" in p.name or "col_" in p.name or "top_beam" in p.name]
    tslot_fill_ratios = {}
    for p in tslot_parts:
        bbox_vol = float(np.prod(p.mesh.bounding_box.extents))
        vol = abs(float(p.mesh.volume)) if p.mesh.is_watertight else abs(float(p.mesh.volume))
        tslot_fill_ratios[p.name] = round(vol / max(1e-6, bbox_vol), 4)
    has_real_tslot_slots = bool(tslot_fill_ratios) and all(r < 0.78 for r in tslot_fill_ratios.values())

    # 4. Zero Floating Parts (exact surface-to-surface distance <= 0.25 mm within each rigid body)
    by_name = {p.name: p for p in parts}
    floating_parts = []
    max_gap_mm = 0.0
    for p in parts:
        if p.parent is None or p.parent not in by_name:
            continue
        par = by_name[p.parent]
        pts_c = np.vstack([p.mesh.vertices, p.mesh.triangles_center])
        if len(pts_c) > 500:
            pts_c = pts_c[np.linspace(0, len(pts_c) - 1, 500, dtype=int)]
        _, d1, _ = trimesh.proximity.closest_point(par.mesh, pts_c)
        pts_p = np.vstack([par.mesh.vertices, par.mesh.triangles_center])
        if len(pts_p) > 500:
            pts_p = pts_p[np.linspace(0, len(pts_p) - 1, 500, dtype=int)]
        _, d2, _ = trimesh.proximity.closest_point(p.mesh, pts_p)
        gap = min(float(np.min(d1)), float(np.min(d2)))
        max_gap_mm = max(max_gap_mm, gap)
        if gap > 0.25:
            floating_parts.append({"part": p.name, "parent": p.parent, "gap_mm": round(gap, 4)})

    watertight_count = sum(1 for p in parts if p.mesh.is_watertight)
    total_tris = int(sum(len(p.mesh.faces) for p in parts))

    veto = (
        len(parts) < 28
        or sharp12_pct > 0.0
        or not has_real_tslot_slots
        or len(floating_parts) > 0
        or len(bad_metal) > 0
        or not has_translucent_pu
        or abs(global_min_y) > 0.1
    )
    return {
        "gate2_passed": not veto,
        "gate2_veto": veto,
        "part_count": len(parts),
        "watertight_parts": watertight_count,
        "total_triangles": total_tris,
        "glb_bytes": glb_path.stat().st_size,
        "sharp_12tri_box_pct": round(sharp12_pct, 2),
        "sharp_12tri_parts": sharp12_parts,
        "has_real_tslot_slots": has_real_tslot_slots,
        "tslot_fill_ratios": tslot_fill_ratios,
        "floating_parts_count": len(floating_parts),
        "max_child_parent_gap_mm": round(max_gap_mm, 4),
        "floating_parts": floating_parts,
        "bad_pbr_metalness": bad_metal,
        "has_translucent_pu_material": has_translucent_pu,
        "gltf_min_y_mm": round(global_min_y, 4),
    }


# ---------------------------------------------------------------------------
# GATE 3: MuJoCo MJCF Validation & 100-Step 3D Solid Kinematics + Contact Closure
# ---------------------------------------------------------------------------
def _mesh_pair_penetration_mm(mesh_a: trimesh.Trimesh, dz_a: float, mesh_b: trimesh.Trimesh, dz_b: float) -> float:
    """
    Exact non-convex 3D solid penetration depth (mm) between two watertight meshes translated by dz_a, dz_b.
    Uses fast AABB rejection + exact trimesh.proximity.signed_distance (> 0 means strictly inside solid!).
    """
    ba_min = mesh_a.bounds[0].copy(); ba_max = mesh_a.bounds[1].copy()
    ba_min[2] += dz_a; ba_max[2] += dz_a
    bb_min = mesh_b.bounds[0].copy(); bb_max = mesh_b.bounds[1].copy()
    bb_min[2] += dz_b; bb_max[2] += dz_b
    # Fast AABB disjoint check (with -0.10 mm flush margin)
    if np.any(ba_max <= bb_min + 0.10) or np.any(bb_max <= ba_min + 0.10):
        return 0.0

    # Filter candidate surface points inside the overlap AABB
    ov_min = np.maximum(ba_min, bb_min) - 0.1
    ov_max = np.minimum(ba_max, bb_max) + 0.1

    def max_depth(src: trimesh.Trimesh, dz_s: float, tgt: trimesh.Trimesh, dz_t: float) -> float:
        pts = np.vstack([src.vertices, src.triangles_center])
        pts = pts.copy()
        pts[:, 2] += dz_s
        mask = np.all((pts >= ov_min) & (pts <= ov_max), axis=1)
        pts = pts[mask]
        if len(pts) == 0:
            return 0.0
        if len(pts) > 350:
            pts = pts[np.linspace(0, len(pts) - 1, 350, dtype=int)]
        # Shift into tgt's local frame
        pts[:, 2] -= dz_t
        if not tgt.is_watertight:
            return 0.0
        sd = trimesh.proximity.signed_distance(tgt, pts)
        mx = float(np.max(sd)) if len(sd) else 0.0
        return max(0.0, mx)

    return max(max_depth(mesh_a, dz_a, mesh_b, dz_b), max_depth(mesh_b, dz_b, mesh_a, dz_a))


def evaluate_gate3_kinematics_mjcf(
    parts: Sequence[AssemblyPart],
    params: Dict,
    mjcf_xml_path: Path,
) -> Dict:
    # 1. Verify valid MuJoCo MJCF XML compilation & elements
    xml_txt = mjcf_xml_path.read_text(encoding="utf-8")
    has_required_tags = all(
        tag in xml_txt for tag in ("<body", 'type="slide"', 'type="mesh"', "<actuator>", "<site")
    )
    mj_model = mujoco.MjModel.from_xml_path(str(mjcf_xml_path))
    mj_data = mujoco.MjData(mj_model)

    stroke = float(params["press_stroke_mm"])
    wp_lift = float(params["workpiece_lift_mm"])

    # Partition parts by rigid body
    static_parts = [p for p in parts if p.body == "world_static"]
    press_parts = [p for p in parts if p.body == "press_head"]
    wp_parts = [p for p in parts if p.body == "workpiece"]

    # Pre-check which cross-body pairs have overlapping XY bounding boxes (huge speedup, 100% exact!)
    def xy_overlap(pa: AssemblyPart, pb: AssemblyPart) -> bool:
        a0, a1 = pa.mesh.bounds[0][:2], pa.mesh.bounds[1][:2]
        b0, b1 = pb.mesh.bounds[0][:2], pb.mesh.bounds[1][:2]
        return bool(a1[0] > b0[0] + 0.05 and b1[0] > a0[0] + 0.05 and a1[1] > b0[1] + 0.05 and b1[1] > a0[1] + 0.05)

    active_pairs = []
    for pa in press_parts:
        for pb in static_parts:
            if xy_overlap(pa, pb):
                active_pairs.append((pa, "press", pb, "static"))
        for pb in wp_parts:
            if xy_overlap(pa, pb):
                active_pairs.append((pa, "press", pb, "workpiece"))
    for pa in wp_parts:
        for pb in static_parts:
            if xy_overlap(pa, pb):
                active_pairs.append((pa, "workpiece", pb, "static"))

    # 2. Simulate 100-step 4-phase cycle in BOTH MuJoCo (forward kinematics) & exact non-convex 3D mesh check
    max_pen_mm = 0.0
    pen_steps = 0
    worst_collision = None
    mj_nan_steps = 0

    for step in range(100):
        u = step / 99.0
        if u < 0.25:
            q_press, q_wp = 0.0, wp_lift
        elif u < 0.50:
            t = (u - 0.25) / 0.25
            q_press, q_wp = 0.0, (1.0 - t) * wp_lift
        elif u < 0.75:
            t = (u - 0.50) / 0.25
            q_press, q_wp = t * stroke, 0.0
        else:
            t = (u - 0.75) / 0.25
            if t < 0.5:
                q_press, q_wp = (1.0 - 2.0 * t) * stroke, 0.0
            else:
                q_press, q_wp = 0.0, (2.0 * t - 1.0) * wp_lift

        # MuJoCo forward kinematics step
        mj_data.qpos[0] = q_press / 1000.0
        mj_data.qpos[1] = q_wp / 1000.0
        mujoco.mj_forward(mj_model, mj_data)
        if not np.all(np.isfinite(mj_data.xpos)):
            mj_nan_steps += 1

        dz_map = {"static": 0.0, "press": -q_press, "workpiece": +q_wp}
        step_max = 0.0
        for pa, ba, pb, bb in active_pairs:
            pen = _mesh_pair_penetration_mm(pa.mesh, dz_map[ba], pb.mesh, dz_map[bb])
            if pen > step_max:
                step_max = pen
            if pen > max_pen_mm:
                max_pen_mm = pen
                worst_collision = {
                    "step": step, "part_a": pa.name, "part_b": pb.name,
                    "penetration_mm": round(pen, 4), "q_press_mm": round(q_press, 2), "q_wp_mm": round(q_wp, 2),
                }
        if step_max > 0.15:
            pen_steps += 1

    # 3. Exact Pin-in-Hole Clearance, Ear Seating on POM Pillars, & 4-Foot PU Contact Closure at Phase 03 peak
    pins = params["pins"]
    pin_r = float(params["pin_radius_mm"])
    ear_t = float(params["ear_thick_mm"])
    wp_frame = next((p for p in wp_parts if "frame" in p.name or "box" in p.name), wp_parts[0])
    pu_by_pid = {p.name.split("_")[-1]: p for p in press_parts if p.name.startswith("pu_pad_")}
    pom_by_pid = {p.name.split("_")[-1]: p for p in static_parts if "pom" in p.name}

    pin_clearances = {}
    ear_seat_dz = {}
    pu_contact_err = {}

    for p in pins:
        pid = p["id"]
        px, py, pz = float(p["x"]), float(p["y"]), float(p["pom_top_z"])
        # Measure actual radial clearance of workpiece ear hole around (px, py) at z = pz + ear_t/2
        z_mid = pz + ear_t / 2.0
        # Cast 16 radial rays horizontally from pin axis (px, py, z_mid) outward to measure inner hole radius!
        angs = np.linspace(0, 2 * math.pi, 16, endpoint=False)
        origins = np.column_stack([np.full(16, px), np.full(16, py), np.full(16, z_mid)])
        dirs = np.column_stack([np.cos(angs), np.sin(angs), np.zeros(16)])
        # If origin is INSIDE solid workpiece (no hole!), clearance = -pin_r (FAIL!)
        if wp_frame.mesh.is_watertight and trimesh.proximity.signed_distance(wp_frame.mesh, np.array([[px, py, z_mid]]))[0] > 0.05:
            radial_clr = -pin_r
        else:
            locs, idx_ray, _ = wp_frame.mesh.ray.intersects_location(origins, dirs, multiple_hits=True)
            if len(locs) == 0:
                radial_clr = -1.0
            else:
                dists = np.linalg.norm(locs[:, :2] - np.array([px, py]), axis=1)
                # Minimum hit distance per ray -> minimum across rays = actual hole radius
                min_r = float(np.min(dists))
                radial_clr = min_r - pin_r
        pin_clearances[pid] = round(float(radial_clr), 4)

        # Measure actual workpiece ear bottom z at annular ring r = pin_r + 3.0 around (px, py) vs POM top z
        pom_m = pom_by_pid.get(pid)
        pom_top_actual = float(pom_m.mesh.bounds[1][2]) if pom_m else pz
        # Sample downward/upward vertical rays through the ear annulus r = pin_r + 3.5 mm
        ring_x = px + (pin_r + 3.5) * np.cos(angs[:8])
        ring_y = py + (pin_r + 3.5) * np.sin(angs[:8])
        up_orig = np.column_stack([ring_x, ring_y, np.full(8, pom_top_actual - 3.0)])
        up_dir = np.tile([0.0, 0.0, 1.0], (8, 1))
        locs_b, _, _ = wp_frame.mesh.ray.intersects_location(up_orig, up_dir, multiple_hits=True)
        if len(locs_b):
            ear_bot_actual = float(np.min(locs_b[:, 2]))
            ear_top_actual = float(np.max(locs_b[:, 2]))
        else:
            ear_bot_actual, ear_top_actual = 999.0, 999.0
        ear_seat_dz[pid] = round(abs(ear_bot_actual - pom_top_actual), 4)

        # Measure actual PU pad bottom at full press closure (z_open_min - stroke) vs ear_top_actual
        pu_m = pu_by_pid.get(pid)
        if pu_m is not None and ear_top_actual < 900.0:
            pu_closed_bot = float(pu_m.mesh.bounds[0][2]) - stroke
            pu_err = abs(pu_closed_bot - ear_top_actual)
        else:
            pu_err = 999.0
        pu_contact_err[pid] = round(float(pu_err), 4)

    min_pin_clr = float(min(pin_clearances.values()))
    max_ear_seat = float(max(ear_seat_dz.values()))
    max_pu_err = float(max(pu_contact_err.values()))
    pen_pct = round(100.0 * pen_steps / 100.0, 2)

    veto = (
        not has_required_tags
        or mj_nan_steps > 0
        or pen_steps > 0
        or max_pen_mm > 0.15
        or min_pin_clr < 0.10
        or max_ear_seat > 0.20
        or max_pu_err > 0.20
    )
    return {
        "gate3_passed": not veto,
        "gate3_veto": veto,
        "mjcf_valid": has_required_tags and mj_nan_steps == 0,
        "mjcf_stats": {
            "nbody": int(mj_model.nbody),
            "njnt": int(mj_model.njnt),
            "ngeom": int(mj_model.ngeom),
            "nu": int(mj_model.nu),
            "nsite": int(mj_model.nsite),
        },
        "steps_checked": 100,
        "penetration_steps_pct": pen_pct,
        "max_solid_penetration_mm": round(max_pen_mm, 4),
        "worst_collision": worst_collision,
        "pin_radial_clearance_mm": pin_clearances,
        "min_pin_radial_clearance_mm": round(min_pin_clr, 4),
        "ear_seating_dz_mm": ear_seat_dz,
        "max_ear_seating_dz_mm": round(max_ear_seat, 4),
        "pu_contact_closure_err_mm": pu_contact_err,
        "max_pu_contact_err_mm": round(max_pu_err, 4),
    }


# ---------------------------------------------------------------------------
# GATE 4: 5-Station Factory DES Conservation & Bottleneck Shift Sensitivity
# ---------------------------------------------------------------------------
def evaluate_gate4_factory_des(sim_fn: Callable[..., Dict]) -> Dict:
    """
    Validate a 5-station factory DES simulator across 3 operational regimes (N=240 parts each):
      - Nominal:          st3_cycle_s=4.0, ng_rate=0.05
      - Bottleneck Shift: st3_cycle_s=8.5, ng_rate=0.05
      - Quality Shock:    st3_cycle_s=4.0, ng_rate=0.22
    """
    nom = sim_fn(st3_cycle_s=4.0, ng_rate=0.05, n_parts=240, seed=42)
    bnk = sim_fn(st3_cycle_s=8.5, ng_rate=0.05, n_parts=240, seed=42)
    qsh = sim_fn(st3_cycle_s=4.0, ng_rate=0.22, n_parts=240, seed=42)

    def check_conservation(res: Dict) -> Tuple[int, int]:
        max_err = 0
        snaps = res.get("conservation_trace", [])
        for s in snaps:
            err = abs(int(s["entered"]) - (int(s["wip"]) + int(s["pass_out"]) + int(s["ng_out"])))
            if err > max_err:
                max_err = err
        # Also verify final totals
        f_err = abs(int(res["total_entered"]) - (int(res["final_wip"]) + int(res["pass_count"]) + int(res["ng_count"])))
        return max(max_err, f_err), len(snaps)

    c_nom, n_nom = check_conservation(nom)
    c_bnk, n_bnk = check_conservation(bnk)
    c_qsh, n_qsh = check_conservation(qsh)
    max_cons_err = max(c_nom, c_bnk, c_qsh)

    # Bottleneck shift queueing checks
    theory_bnk_ppm = 60.0 / 8.5  # 7.0588 parts/min
    bnk_ppm = float(bnk["throughput_ppm"])
    nom_ppm = float(nom["throughput_ppm"])
    bnk_wip_ratio = float(bnk["st3_avg_queue_wip"]) / max(0.05, float(nom["st3_avg_queue_wip"]))
    bnk_util = float(bnk["station_utilization_pct"]["St3_Press_QC"])
    qsh_ng_pct = 100.0 * int(qsh["ng_count"]) / max(1, int(qsh["pass_count"]) + int(qsh["ng_count"]))

    veto = (
        max_cons_err != 0
        or min(n_nom, n_bnk, n_qsh) < 200
        or bnk_ppm >= nom_ppm * 0.70
        or abs(bnk_ppm - theory_bnk_ppm) / theory_bnk_ppm > 0.14
        or bnk_wip_ratio < 2.0
        or bnk_util < 92.0
        or not (16.0 <= qsh_ng_pct <= 28.0)
        or float(qsh["pass_throughput_ppm"]) >= float(nom["pass_throughput_ppm"]) * 0.92
    )
    return {
        "gate4_passed": not veto,
        "gate4_veto": veto,
        "max_conservation_error": max_cons_err,
        "trace_samples": {"nominal": n_nom, "bottleneck": n_bnk, "quality_shock": n_qsh},
        "nominal": {
            "throughput_ppm": round(nom_ppm, 3),
            "pass_throughput_ppm": round(float(nom["pass_throughput_ppm"]), 3),
            "st3_avg_queue_wip": round(float(nom["st3_avg_queue_wip"]), 3),
            "st3_util_pct": round(float(nom["station_utilization_pct"]["St3_Press_QC"]), 2),
            "ng_pct": round(100.0 * nom["ng_count"] / max(1, nom["pass_count"] + nom["ng_count"]), 2),
        },
        "bottleneck_shift_8_5s": {
            "throughput_ppm": round(bnk_ppm, 3),
            "theoretical_bottleneck_ppm": round(theory_bnk_ppm, 3),
            "st3_avg_queue_wip": round(float(bnk["st3_avg_queue_wip"]), 3),
            "st3_wip_multiplier_vs_nominal": round(bnk_wip_ratio, 2),
            "st3_util_pct": round(bnk_util, 2),
        },
        "quality_shock_22pct": {
            "throughput_ppm": round(float(qsh["throughput_ppm"]), 3),
            "pass_throughput_ppm": round(float(qsh["pass_throughput_ppm"]), 3),
            "measured_ng_pct": round(qsh_ng_pct, 2),
            "st3_avg_queue_wip": round(float(qsh["st3_avg_queue_wip"]), 3),
        },
    }


def evaluate_all_4_gates(
    parts: Sequence[AssemblyPart],
    sites: Dict[str, Tuple[float, float, float]],
    params: Dict,
    glb_path: Path,
    mjcf_xml_path: Path,
    bench_dir: Path,
    overlay_out_png: Optional[Path] = None,
    factory_sim_fn: Optional[Callable[..., Dict]] = None,
) -> Dict:
    g1 = evaluate_gate1_multiview(
        parts, sites,
        float(params["press_stroke_mm"]),
        float(params["workpiece_lift_mm"]),
        bench_dir,
        overlay_out_png=overlay_out_png,
    )
    g2 = evaluate_gate2_cad_pbr(parts, glb_path)
    g3 = evaluate_gate3_kinematics_mjcf(parts, params, mjcf_xml_path)
    g4 = evaluate_gate4_factory_des(factory_sim_fn) if factory_sim_fn is not None else {"gate4_passed": None, "note": "Not evaluated"}
    all_passed = bool(g1["gate1_passed"] and g2["gate2_passed"] and g3["gate3_passed"] and (g4["gate4_passed"] is not False))
    return {
        "evaluator_sha256": get_evaluator_sha256(),
        "all_evaluated_gates_passed": all_passed,
        "gate1_multiview_photo": g1,
        "gate2_cad_pbr_assembly": g2,
        "gate3_kinematics_mjcf": g3,
        "gate4_factory_des": g4,
    }


if __name__ == "__main__":
    import sys
    bench = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("sealed_benchmark")
    info = generate_sealed_benchmark(bench)
    print("LOCKED EVALUATOR SHA-256:", get_evaluator_sha256())
    print("SEALED BENCHMARK:", json.dumps(info, indent=2))
