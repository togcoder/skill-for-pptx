#!/usr/bin/env python3
"""
Parametric Station 3 Pneumatic Acoustic Press & Baffle Fixture Builder (T117).
Constructs either:
  - Full industrial COTS + micro-beveled B-Rep CAD assembly (>= 44 parts, 0% 12-tri boxes, 0 floating parts), OR
  - Optional 'naive_lego' mode (box & cylinder primitives only) used strictly for Gen 0 baseline / ablation.

All coordinates are in millimeters (1.0 unit = 1.0 mm, right-handed Z-up; converted to Y-up on .glb export).
"""

from __future__ import annotations

import math
from typing import Dict, List, Optional, Tuple

import numpy as np
import shapely.geometry as sg
import shapely.ops as sops
import trimesh

from cad_cots_library import (
    AssemblyPart,
    extrude_polygon_beveled,
    make_chamfered_cylinder,
    make_circle_poly,
    make_flange_bushing,
    make_gusset_40,
    make_helical_spring_lock,
    make_pneumatic_cylinder,
    make_rounded_rect_poly,
    make_shcs_bolt,
    make_tslot_4040,
    make_tslot_4040_profile_2d,
)


def make_default_ground_truth_params() -> Dict:
    """
    Canonical Sealed Ground-Truth specification for the Station 3 Pneumatic Acoustic Press.
    NOTE: Kept strictly isolated inside the locked evaluator benchmark generator;
    reconstructors NEVER import or read this function!
    """
    return {
        "tslot_size_mm": 40.0,
        "frame_inner_w_mm": 244.0,     # total gantry width = 324.0 mm
        "frame_height_mm": 336.0,      # top of top crossbeam = 336.0 mm
        "base_depth_mm": 228.0,
        "base_thick_mm": 14.0,
        "cyl_body_w_mm": 60.0,
        "cyl_body_h_mm": 78.0,
        "guide_x_mm": 68.0,
        "table_w_mm": 236.0,
        "table_d_mm": 192.0,
        "table_z_bot_mm": 52.0,
        "table_thick_mm": 16.0,        # table top = 68.0 mm
        "bore_xy_mm": [4.5, -3.0],
        "bore_r_mm": 44.0,
        "pocket_angle_deg": 34.0,
        # 4 asymmetric stepped POM pillars & stainless pins: [x, y, pom_top_z]
        "pins": [
            {"id": "P1", "x": -76.5, "y": 54.0, "pom_top_z": 110.0},
            {"id": "P2", "x": 81.0,  "y": 58.5, "pom_top_z": 110.0},
            {"id": "P3", "x": -69.0, "y": -57.0, "pom_top_z": 98.0},
            {"id": "P4", "x": 74.5,  "y": -52.5, "pom_top_z": 98.0},
        ],
        "pin_radius_mm": 3.0,          # Ø6.0 mm stainless dowel pin
        "pin_protrude_mm": 15.0,       # protrudes 15 mm above POM pillar top
        "ear_hole_radius_mm": 3.32,    # Ø6.64 mm -> radial clearance 0.32 mm (>= 0.10 mm)
        "ear_thick_mm": 6.0,           # tall ear top = 116.0 mm, low ear top = 104.0 mm
        "press_stroke_mm": 46.0,       # exact clamping stroke from open -> flush contact
        "workpiece_lift_mm": 30.0,     # clean vertical loading stroke clearing pin tips
        "carrier_z_open_bot_mm": 212.0,
        "carrier_thick_mm": 14.0,
    }


def _make_top_beam_with_rod_bores(
    total_len: float,
    z_bot: float,
    size: float,
    guide_x: float,
    piston_bore_r: float = 11.2,
    guide_bore_r: float = 7.8,
) -> trimesh.Trimesh:
    """
    Build the horizontal 40x40 T-slot top crossbeam in 4 cleanly spliced T-slot segments
    bridged by chamfered machined bearing boss plates around x=-guide_x, x=0, and x=+guide_x
    so the chrome piston rod and 2 linear guide shafts slide through REAL coaxial bores
    with zero solid mesh intersection!
    """
    # Segment intervals along X leaving exact 28mm wide machined bore blocks at -guide_x, 0, +guide_x
    hx = total_len / 2.0
    bw = 26.0  # width of machined through-bore block
    blocks_x = [(-guide_x, guide_bore_r), (0.0, piston_bore_r), (guide_x, guide_bore_r)]
    z_mid = z_bot + size / 2.0

    # Extrude T-slot segments strictly outside the 3 bore blocks (with 0.2 mm overlap into boss wall)
    cuts = [
        (-hx, -guide_x - bw / 2.0),
        (-guide_x + bw / 2.0, -bw / 2.0),
        (bw / 2.0, guide_x - bw / 2.0),
        (guide_x + bw / 2.0, hx),
    ]
    meshes = []
    for x0, x1 in cuts:
        seg_len = x1 - x0
        if seg_len > 2.0:
            meshes.append(make_tslot_4040(seg_len + 0.2, axis="x", center=((x0 + x1) / 2.0, 0.0, z_mid), size=size))

    # Machined chamfered aluminum boss blocks with exact vertical through-bores at -guide_x, 0, +guide_x
    for bx, br in blocks_x:
        outer = make_rounded_rect_poly(bx, 0.0, bw + 0.4, size, corner_r=1.6, n_arc=2)
        hole = make_circle_poly(bx, 0.0, br, sections=24)
        poly = outer.difference(hole)
        meshes.append(extrude_polygon_beveled(poly, z_bot, z_bot + size, bevel=0.35))

    return trimesh.util.concatenate(meshes)


def _make_workpiece_frame_mesh(
    pins: List[Dict],
    bore_xy: Tuple[float, float],
    bore_r: float,
    ear_hole_r: float,
    ear_thick: float,
    bevel: float = 0.35,
) -> Tuple[trimesh.Trimesh, trimesh.Trimesh]:
    """
    Construct the stepped acoustic speaker/transducer frame workpiece:
    - 4 mounting ear lugs at their exact stepped POM pillar heights (z_bot = pom_top_z, z_top = pom_top_z + ear_thick),
      each with an exact drilled through-hole of radius `ear_hole_r`.
    - Sloped structural spoke arms bridging all 4 ears to the central polygonal funnel ring.
    - Central stepped acoustic funnel + stiffening ribs + cylindrical magnet pot clearing the baffle bore.
    Returns (polymer_frame_mesh, steel_magnet_pot_mesh).
    """
    bx, by = float(bore_xy[0]), float(bore_xy[1])
    funnel_r_out = max(24.0, bore_r - 3.0)
    funnel_r_in = max(14.0, funnel_r_out - 9.0)
    z_low = min(float(p["pom_top_z"]) for p in pins)
    z_high = max(float(p["pom_top_z"]) for p in pins)
    z_ring_bot = z_low - 14.0   # e.g. 84.0 mm (well above table top 68.0 mm!)
    z_ring_top = z_low + 4.0    # e.g. 102.0 mm

    sub_meshes = []

    # 1. Central octagonal-rounded funnel collar & lower funnel neck
    outer_ring = make_circle_poly(bx, by, funnel_r_out, sections=28)
    inner_ring = make_circle_poly(bx, by, funnel_r_in, sections=28)
    sub_meshes.append(extrude_polygon_beveled(outer_ring.difference(inner_ring), z_ring_bot, z_ring_top, bevel=bevel))

    # Tapered mid-cone web connecting ring bottom to magnet cup collar (Z in [z_ring_bot - 10, z_ring_bot + 1])
    cone_r = min(funnel_r_out - 4.0, 34.0)
    cone_poly = make_circle_poly(bx, by, cone_r, sections=24).difference(make_circle_poly(bx, by, 14.0, sections=20))
    sub_meshes.append(extrude_polygon_beveled(cone_poly, z_ring_bot - 8.0, z_ring_bot + 0.5, bevel=bevel))

    # 2. 4 Mounting Ear Lugs + Radial Stiffening Spoke Arms (strictly avoiding the pin holes!)
    for p in pins:
        px, py, pz = float(p["x"]), float(p["y"]), float(p["pom_top_z"])
        ear_outer = make_circle_poly(px, py, 11.8, sections=24)
        ear_hole = make_circle_poly(px, py, ear_hole_r, sections=24)
        ear_poly = ear_outer.difference(ear_hole)
        sub_meshes.append(extrude_polygon_beveled(ear_poly, pz, pz + ear_thick, bevel=bevel))

        # Build spoke rib connecting ear outer wall (starting at radius 10.5 from pin, so NEVER blocking ear hole!)
        # straight into the central funnel collar at (bx, by)
        dx, dy = bx - px, by - py
        dist = math.hypot(dx, dy)
        ux, uy = dx / dist, dy / dist
        nx, ny = -uy, ux
        # Start outside the ear hole safely (offset 9.2 mm from pin center -> > ear_hole_r + 5.8 mm)
        s0 = 9.2
        s1 = max(s0 + 8.0, dist - funnel_r_out + 4.5)
        w_half = 5.5
        arm_pts = [
            (px + ux * s0 + nx * w_half, py + uy * s0 + ny * w_half),
            (px + ux * s1 + nx * (w_half + 1.5), py + uy * s1 + ny * (w_half + 1.5)),
            (px + ux * s1 - nx * (w_half + 1.5), py + uy * s1 - ny * (w_half + 1.5)),
            (px + ux * s0 - nx * w_half, py + uy * s0 - ny * w_half),
        ]
        arm_poly = sg.Polygon(arm_pts).difference(make_circle_poly(px, py, ear_hole_r + 3.0, sections=16))
        # Horizontal gusset arm aligned to ear level, plus stepped vertical web down to funnel ring
        sub_meshes.append(extrude_polygon_beveled(arm_poly, pz, pz + ear_thick, bevel=0.3))
        if pz > z_ring_bot + 1.0:
            # Stepped inner rib starting at s0+14 mm (well clear of the 18mm POM pillar!) down to z_ring_bot
            s_rib0 = min(s1 - 4.0, 14.5)
            rib_pts = [
                (px + ux * s_rib0 + nx * 3.2, py + uy * s_rib0 + ny * 3.2),
                (px + ux * s1 + nx * 4.2, py + uy * s1 + ny * 4.2),
                (px + ux * s1 - nx * 4.2, py + uy * s1 - ny * 4.2),
                (px + ux * s_rib0 - nx * 3.2, py + uy * s_rib0 - ny * 3.2),
            ]
            sub_meshes.append(extrude_polygon_beveled(sg.Polygon(rib_pts), z_ring_bot + 1.0, pz + 0.5, bevel=0.3))

    frame_mesh = trimesh.util.concatenate(sub_meshes)

    # 3. Stepped Cylindrical Steel Magnet Pot below the cone (clears acoustic foam at Z=62 by >= 5 mm!)
    z_mag_top = z_ring_bot - 7.8
    z_mag_mid = z_mag_top - 6.0
    z_mag_bot = max(66.5, z_mag_mid - 5.5)
    mag_upper = make_chamfered_cylinder(25.0, z_mag_mid, z_mag_top, center_xy=(bx, by), bevel=0.4, sections=28)
    mag_lower = make_chamfered_cylinder(19.5, z_mag_bot, z_mag_mid + 0.3, center_xy=(bx, by), bevel=0.4, sections=28)
    magnet_mesh = trimesh.util.concatenate([mag_upper, mag_lower])
    return frame_mesh, magnet_mesh


def build_press_assembly(params: Dict, mode: str = "cad_cots") -> Tuple[List[AssemblyPart], Dict[str, Tuple[float, float, float]]]:
    """
    Build the complete Station 3 Pneumatic Press & Fixture Assembly.
    mode:
      - 'cad_cots': Full 46-part industrial COTS + micro-beveled B-Rep CAD assembly (0% 12-tri boxes).
      - 'naive_lego': Deliberate Gen 0 / Ablation baseline using sharp 12-triangle boxes & plain cylinders.
    Returns (parts_list, datum_sites_mm).
    """
    ts = float(params["tslot_size_mm"])
    inner_w = float(params["frame_inner_w_mm"])
    total_w = inner_w + 2.0 * ts
    frame_h = float(params["frame_height_mm"])
    base_d = float(params["base_depth_mm"])
    base_t = float(params["base_thick_mm"])
    cyl_w = float(params["cyl_body_w_mm"])
    cyl_h = float(params["cyl_body_h_mm"])
    guide_x = float(params["guide_x_mm"])
    table_w = float(params["table_w_mm"])
    table_d = float(params["table_d_mm"])
    table_z0 = float(params["table_z_bot_mm"])
    table_t = float(params["table_thick_mm"])
    table_z1 = table_z0 + table_t
    bx, by = float(params["bore_xy_mm"][0]), float(params["bore_xy_mm"][1])
    bore_r = float(params["bore_r_mm"])
    pocket_deg = float(params["pocket_angle_deg"])
    pins = params["pins"]
    pin_r = float(params["pin_radius_mm"])
    pin_prot = float(params["pin_protrude_mm"])
    ear_hole_r = float(params["ear_hole_radius_mm"])
    ear_t = float(params["ear_thick_mm"])
    stroke = float(params["press_stroke_mm"])
    carrier_z0 = float(params["carrier_z_open_bot_mm"])
    carrier_t = float(params["carrier_thick_mm"])
    carrier_z1 = carrier_z0 + carrier_t

    parts: List[AssemblyPart] = []

    if mode == "naive_lego":
        return _build_naive_lego_assembly(params)

    # ------------------------------------------------------------------
    # 1. WORLD STATIC: Base Plate + 4040 T-Slot Portal + Gussets + Bolts
    # ------------------------------------------------------------------
    base_poly = make_rounded_rect_poly(0.0, 0.0, total_w + 16.0, base_d, corner_r=6.0, n_arc=4)
    parts.append(AssemblyPart(
        "base_plate",
        extrude_polygon_beveled(base_poly, 0.0, base_t, bevel=0.45),
        "dark_anodized_alu", "frame_cylinder", "world_static", parent=None,
    ))

    col_h = frame_h - ts - base_t
    col_z_mid = base_t + col_h / 2.0
    col_x = inner_w / 2.0 + ts / 2.0
    parts.append(AssemblyPart(
        "tslot_col_left",
        make_tslot_4040(col_h, axis="z", center=(-col_x, 0.0, col_z_mid), size=ts),
        "anodized_alu_tslot", "frame_cylinder", "world_static", parent="base_plate",
    ))
    parts.append(AssemblyPart(
        "tslot_col_right",
        make_tslot_4040(col_h, axis="z", center=(col_x, 0.0, col_z_mid), size=ts),
        "anodized_alu_tslot", "frame_cylinder", "world_static", parent="base_plate",
    ))
    parts.append(AssemblyPart(
        "tslot_top_beam",
        _make_top_beam_with_rod_bores(total_w, frame_h - ts, ts, guide_x),
        "anodized_alu_tslot", "frame_cylinder", "world_static", parent="tslot_col_left",
    ))
    parts.append(AssemblyPart(
        "tslot_rear_brace",
        make_tslot_4040(total_w, axis="x", center=(0.0, base_d / 2.0 - 26.0, base_t + ts / 2.0), size=ts),
        "anodized_alu_tslot", "frame_cylinder", "world_static", parent="base_plate",
    ))

    # 4 Die-cast 4040 corner gusset brackets + 8 M6 SHCS bolts
    gusset_specs = [
        ("gusset_bl", (-inner_w / 2.0, 0.0, base_t), +1.0, +1.0, "tslot_col_left"),
        ("gusset_br", (+inner_w / 2.0, 0.0, base_t), -1.0, +1.0, "tslot_col_right"),
        ("gusset_tl", (-inner_w / 2.0, 0.0, frame_h - ts), +1.0, -1.0, "tslot_col_left"),
        ("gusset_tr", (+inner_w / 2.0, 0.0, frame_h - ts), -1.0, -1.0, "tslot_col_right"),
    ]
    for gname, gpos, dx, dz, par in gusset_specs:
        parts.append(AssemblyPart(
            gname,
            make_gusset_40(gpos, dir_x=dx, dir_z=dz, leg=34.0, width=32.0),
            "cast_gusset_gray", "frame_cylinder", "world_static", parent=par,
        ))
        # Add 2 M6 SHCS bolts per gusset (one on horizontal leg, one on vertical leg)
        bx_h = gpos[0] + dx * 20.0
        bz_h = gpos[2] + dz * 5.2
        parts.append(AssemblyPart(
            f"bolt_{gname}_h",
            make_shcs_bolt((bx_h, 0.0, bz_h), axis="z", sign=dz),
            "black_oxide_steel", "frame_cylinder", "world_static", parent=gname,
        ))
        bx_v = gpos[0] + dx * 5.2
        bz_v = gpos[2] + dz * 20.0
        parts.append(AssemblyPart(
            f"bolt_{gname}_v",
            make_shcs_bolt((bx_v, 0.0, bz_v), axis="x", sign=dx),
            "black_oxide_steel", "frame_cylinder", "world_static", parent=gname,
        ))

    # ------------------------------------------------------------------
    # 2. WORLD STATIC: Pneumatic Cylinder + Flanged Linear Bushings
    # ------------------------------------------------------------------
    cyl_alu, cyl_dark, cyl_brass = make_pneumatic_cylinder((0.0, 0.0), frame_h, body_w=cyl_w, body_h=cyl_h)
    parts.append(AssemblyPart("cyl_alu_body", cyl_alu, "cnc_alu_plate", "frame_cylinder", "world_static", parent="tslot_top_beam"))
    parts.append(AssemblyPart("cyl_dark_caps", cyl_dark, "dark_anodized_alu", "frame_cylinder", "world_static", parent="cyl_alu_body"))
    parts.append(AssemblyPart("cyl_brass_fittings", cyl_brass, "brass_fitting", "frame_cylinder", "world_static", parent="cyl_alu_body"))
    # Blue pneumatic release collars on the 2 brass fittings
    for idx_f, zp in enumerate((frame_h + 15.0, frame_h + cyl_h - 6.0), start=1):
        collar = make_chamfered_cylinder(5.4, 0.0, 3.6, bevel=0.25, sections=14)
        collar.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2.0, [0, 1, 0]))
        collar.apply_translation((cyl_w / 2.0 + 17.5, 0.0, zp))
        parts.append(AssemblyPart(
            f"air_collar_{idx_f}", collar, "pneumatic_blue_collar",
            "frame_cylinder", "world_static", parent="cyl_brass_fittings",
        ))

    # 2 Stationary Flanged Linear Bushings mounted flush under top crossbeam (bore Ø14.8 mm for Ø14 mm shaft!)
    for side, sx in (("left", -guide_x), ("right", +guide_x)):
        parts.append(AssemblyPart(
            f"linear_bushing_{side}",
            make_flange_bushing((sx, 0.0), frame_h - ts - 6.5, flange_od=34.0, flange_h=6.5, barrel_od=22.0, barrel_h=20.0, bore_id=14.8),
            "dark_anodized_alu", "frame_cylinder", "world_static", parent="tslot_top_beam",
        ))

    # ------------------------------------------------------------------
    # 3. WORLD STATIC: Baffle Fixture Table + Acoustic Foam + 4 POM Pillars + 4 Stainless Pins
    # ------------------------------------------------------------------
    riser_w = 24.0
    riser_d = table_d - 24.0
    riser_x = table_w / 2.0 - 22.0
    for side, sx in (("left", -riser_x), ("right", +riser_x)):
        rpoly = make_rounded_rect_poly(sx, 0.0, riser_w, riser_d, corner_r=3.0, n_arc=3)
        parts.append(AssemblyPart(
            f"table_riser_{side}",
            extrude_polygon_beveled(rpoly, base_t, table_z0, bevel=0.35),
            "dark_anodized_alu", "baffle_table_pins", "world_static", parent="base_plate",
        ))

    # CNC Baffle Table Plate with central circular acoustic bore & angled connector pocket
    table_outer = make_rounded_rect_poly(0.0, 0.0, table_w, table_d, corner_r=6.0, n_arc=4)
    table_bore = make_circle_poly(bx, by, bore_r, sections=36)
    # Angled cable connector slot pocket extending radially from bore at pocket_deg
    ang_rad = math.radians(pocket_deg)
    ca, sa = math.cos(ang_rad), math.sin(ang_rad)
    # Rectangular notch rotated at pocket_deg extending from r=bore_r-8 to r=bore_r+26, width 18mm
    notch_local = [
        (bore_r - 8.0, -9.0),
        (bore_r + 24.0, -9.0),
        (bore_r + 24.0, +9.0),
        (bore_r - 8.0, +9.0),
    ]
    notch_rot = sg.Polygon([(bx + u * ca - v * sa, by + u * sa + v * ca) for u, v in notch_local])
    table_poly = table_outer.difference(table_bore.union(notch_rot))
    parts.append(AssemblyPart(
        "baffle_table_plate",
        extrude_polygon_beveled(table_poly, table_z0, table_z1, bevel=0.45),
        "cnc_alu_plate", "baffle_table_pins", "world_static", parent="table_riser_left",
    ))

    # Stepped lower backing ring holding the dark acoustic damping disc flush inside the bore
    seat_ring = make_circle_poly(bx, by, bore_r + 10.0, sections=32).difference(make_circle_poly(bx, by, bore_r - 8.0, sections=28))
    parts.append(AssemblyPart(
        "acoustic_foam_retainer",
        extrude_polygon_beveled(seat_ring, table_z0 - 4.0, table_z0 + 0.1, bevel=0.3),
        "dark_anodized_alu", "baffle_table_pins", "world_static", parent="baffle_table_plate",
    ))
    foam_disc = make_chamfered_cylinder(bore_r - 0.3, table_z0, table_z0 + 10.0, center_xy=(bx, by), bevel=0.35, sections=32)
    parts.append(AssemblyPart(
        "acoustic_foam_pad", foam_disc, "acoustic_foam_dark",
        "baffle_table_pins", "world_static", parent="acoustic_foam_retainer",
    ))

    # 4 Stepped POM Engineering Plastic Pillars + 4 Stainless Locating Dowel Pins
    for p in pins:
        pid = p["id"]
        px, py, pz = float(p["x"]), float(p["y"]), float(p["pom_top_z"])
        # Stepped POM pillar: wide base flange + main column with coaxial bore for stainless pin
        pom_base = make_chamfered_cylinder(12.0, table_z1, table_z1 + 5.0, center_xy=(px, py), bevel=0.35, sections=24)
        pom_col = make_chamfered_cylinder(9.0, table_z1 + 4.8, pz, center_xy=(px, py), bevel=0.35, sections=24, inner_radius=pin_r + 0.05)
        parts.append(AssemblyPart(
            f"pom_pillar_{pid}",
            trimesh.util.concatenate([pom_base, pom_col]),
            "pom_white", "baffle_table_pins", "world_static", parent="baffle_table_plate",
        ))
        # Stainless steel locating dowel pin seated inside POM pillar & protruding pin_prot mm above pz
        pin_cyl = make_chamfered_cylinder(pin_r, pz - 8.0, pz + pin_prot - 1.5, center_xy=(px, py), bevel=0.35, sections=20)
        # Conical lead-in tip on top of stainless pin
        pin_tip = make_chamfered_cylinder(pin_r * 0.72, pz + pin_prot - 1.6, pz + pin_prot, center_xy=(px, py), bevel=0.35, sections=20)
        parts.append(AssemblyPart(
            f"loc_pin_{pid}",
            trimesh.util.concatenate([pin_cyl, pin_tip]),
            "stainless_pin", "baffle_table_pins", "world_static", parent=f"pom_pillar_{pid}",
        ))

    # ------------------------------------------------------------------
    # 4. MOVING PRESS HEAD (body="press_head"): Piston Rod, Guide Shafts,
    #    Crossbar, Spring Lock, Asymmetric CNC Carrier Plate, 4 PU Feet
    # ------------------------------------------------------------------
    # Transmission Crossbar sits above carrier plate via central spring lock
    cross_z0 = carrier_z1 + 22.0
    cross_z1 = cross_z0 + 16.0
    # Ensure crossbar stays below bushing barrel bottom even at open (z_open_cross_top < frame_h - ts - 26.5)
    bushing_bot_z = frame_h - ts - 26.5
    if cross_z1 > bushing_bot_z - 2.0:
        shift = cross_z1 - (bushing_bot_z - 2.0)
        cross_z0 -= shift
        cross_z1 -= shift

    cross_poly = make_rounded_rect_poly(0.0, 0.0, 2.0 * guide_x + 36.0, 44.0, corner_r=5.0, n_arc=3)
    parts.append(AssemblyPart(
        "press_crossbar",
        extrude_polygon_beveled(cross_poly, cross_z0, cross_z1, bevel=0.4),
        "cnc_alu_plate", "press_head_feet", "press_head", parent=None,
    ))

    # Central chrome piston rod attached to press_crossbar top, extending cleanly through top beam Ø22.4 bore into cylinder
    rod_top_z = frame_h + cyl_h - 14.0
    parts.append(AssemblyPart(
        "piston_rod",
        make_chamfered_cylinder(9.0, cross_z1 - 0.2, rod_top_z, center_xy=(0.0, 0.0), bevel=0.35, sections=24),
        "chrome_steel", "press_head_feet", "press_head", parent="press_crossbar",
    ))

    # 2 Linear guide shafts attached to press_crossbar + top stroke-stop collars above top beam!
    shaft_top_z = frame_h + 62.0
    for side, sx in (("left", -guide_x), ("right", +guide_x)):
        parts.append(AssemblyPart(
            f"guide_shaft_{side}",
            make_chamfered_cylinder(7.0, cross_z1 - 0.2, shaft_top_z, center_xy=(sx, 0.0), bevel=0.35, sections=22),
            "chrome_steel", "press_head_feet", "press_head", parent="press_crossbar",
        ))
        # Stroke-stop collar sits at frame_h + stroke + 2.0 so at full stroke it lands 2mm above top beam (0 collision!)
        stop_z0 = frame_h + stroke + 2.0
        parts.append(AssemblyPart(
            f"stroke_stop_{side}",
            make_chamfered_cylinder(13.5, stop_z0, stop_z0 + 10.0, center_xy=(sx, 0.0), bevel=0.35, sections=22, inner_radius=7.0),
            "black_oxide_steel", "press_head_feet", "press_head", parent=f"guide_shaft_{side}",
        ))

    # Central Spring-Lock Floating Collar bridging press_crossbar to press_carrier_plate
    parts.append(AssemblyPart(
        "spring_lock_collar",
        make_helical_spring_lock((0.0, 0.0), carrier_z1 - 0.1, cross_z0 + 0.1, outer_r=15.0),
        "black_oxide_steel", "press_head_feet", "press_head", parent="press_crossbar",
    ))

    # Asymmetric CNC Press Carrier Plate with weight-relief pocket & chamfered perimeter
    xs = [float(p["x"]) for p in pins]
    ys = [float(p["y"]) for p in pins]
    cx_p = 0.5 * (min(xs) + max(xs))
    cy_p = 0.5 * (min(ys) + max(ys))
    pw = (max(xs) - min(xs)) + 34.0
    pd = (max(ys) - min(ys)) + 34.0
    carrier_outer = make_rounded_rect_poly(cx_p, cy_p, pw, pd, corner_r=8.0, n_arc=4)
    # Asymmetric CNC weight-relief cutouts (offset oval + trapezoidal pocket)
    relief_1 = make_rounded_rect_poly(cx_p - 34.0, cy_p + 2.0, 44.0, 48.0, corner_r=10.0, n_arc=4)
    relief_2 = make_rounded_rect_poly(cx_p + 38.0, cy_p - 4.0, 38.0, 42.0, corner_r=9.0, n_arc=4)
    carrier_poly = carrier_outer.difference(relief_1.union(relief_2))
    parts.append(AssemblyPart(
        "press_carrier_plate",
        extrude_polygon_beveled(carrier_poly, carrier_z0, carrier_z1, bevel=0.45),
        "cnc_alu_plate", "press_head_feet", "press_head", parent="spring_lock_collar",
    ))

    # 4 Stepped Pressing Feet (Steel Stem + Translucent Yellow PU Elastomer Sleeve) with coaxial Ø8.6 mm pin-clearance bore!
    for p in pins:
        pid = p["id"]
        px, py, pz = float(p["x"]), float(p["y"]), float(p["pom_top_z"])
        ear_top_z = pz + ear_t
        foot_bot_open = ear_top_z + stroke
        pu_h = 22.0
        pu_top_open = foot_bot_open + pu_h
        # Steel stem bridges carrier_z0 down into the top 4mm of the PU sleeve (coaxial bore Ø8.6 mm clears Ø6.0 mm pin!)
        stem_mesh = make_chamfered_cylinder(
            8.2, pu_top_open - 4.0, carrier_z0 + 0.2,
            center_xy=(px, py), bevel=0.35, sections=22, inner_radius=4.3,
        )
        parts.append(AssemblyPart(
            f"press_stem_{pid}", stem_mesh, "stainless_pin",
            "press_head_feet", "press_head", parent="press_carrier_plate",
        ))
        # Translucent yellow PU cushion sleeve with coaxial Ø8.6 mm bore -> presses flush on ear top around pin!
        pu_mesh = make_chamfered_cylinder(
            10.2, foot_bot_open, pu_top_open,
            center_xy=(px, py), bevel=0.4, sections=24, inner_radius=4.3,
        )
        parts.append(AssemblyPart(
            f"pu_pad_{pid}", pu_mesh, "pu_yellow_translucent",
            "press_head_feet", "press_head", parent=f"press_stem_{pid}",
            metadata={"pin_id": pid, "open_bot_z": foot_bot_open, "closed_bot_z": ear_top_z},
        ))

    # ------------------------------------------------------------------
    # 5. WORKPIECE (body="workpiece"): Acoustic Frame + Magnet Pot
    # ------------------------------------------------------------------
    wp_frame, wp_mag = _make_workpiece_frame_mesh(pins, (bx, by), bore_r, ear_hole_r, ear_t, bevel=0.35)
    parts.append(AssemblyPart(
        "workpiece_frame", wp_frame, "workpiece_polymer_slate",
        "workpiece", "workpiece", parent=None,
    ))
    parts.append(AssemblyPart(
        "workpiece_magnet_pot", wp_mag, "black_oxide_steel",
        "workpiece", "workpiece", parent="workpiece_frame",
    ))

    # Key 3D Datum Sites (in mm) for MuJoCo & Evaluator verification
    sites: Dict[str, Tuple[float, float, float]] = {
        "bore_center": (bx, by, table_z1),
    }
    for p in pins:
        pid = p["id"]
        px, py, pz = float(p["x"]), float(p["y"]), float(p["pom_top_z"])
        sites[f"pin_top_{pid}"] = (px, py, pz + pin_prot)
        sites[f"pom_seat_{pid}"] = (px, py, pz)
        sites[f"pu_foot_open_{pid}"] = (px, py, pz + ear_t + stroke)
        sites[f"pu_foot_closed_{pid}"] = (px, py, pz + ear_t)

    return parts, sites


def _build_naive_lego_assembly(params: Dict) -> Tuple[List[AssemblyPart], Dict[str, Tuple[float, float, float]]]:
    """
    Deliberate Gen 0 / Ablation baseline: sharp 12-triangle boxes & plain cylinders only,
    no T-slots, no gussets/bolts, no chamfer/micro-bevel, solid pins/feet with no coaxial bore.
    """
    ts = float(params["tslot_size_mm"])
    inner_w = float(params["frame_inner_w_mm"])
    total_w = inner_w + 2.0 * ts
    frame_h = float(params["frame_height_mm"])
    base_d = float(params["base_depth_mm"])
    base_t = float(params["base_thick_mm"])
    cyl_w = float(params["cyl_body_w_mm"])
    cyl_h = float(params["cyl_body_h_mm"])
    table_w = float(params["table_w_mm"])
    table_d = float(params["table_d_mm"])
    table_z0 = float(params["table_z_bot_mm"])
    table_t = float(params["table_thick_mm"])
    table_z1 = table_z0 + table_t
    bx, by = float(params["bore_xy_mm"][0]), float(params["bore_xy_mm"][1])
    pins = params["pins"]
    ear_t = float(params["ear_thick_mm"])
    stroke = float(params["press_stroke_mm"])
    carrier_z0 = float(params["carrier_z_open_bot_mm"])
    carrier_t = float(params["carrier_thick_mm"])

    def sharp_box(w, d, h, cx, cy, z0):
        m = trimesh.creation.box(extents=[w, d, h])
        m.apply_translation([cx, cy, z0 + h / 2.0])
        return m

    parts: List[AssemblyPart] = []
    parts.append(AssemblyPart("base_plate", sharp_box(total_w, base_d, base_t, 0, 0, 0), "dark_anodized_alu", "frame_cylinder", "world_static"))
    col_x = inner_w / 2.0 + ts / 2.0
    parts.append(AssemblyPart("col_left", sharp_box(ts, ts, frame_h - ts - base_t, -col_x, 0, base_t), "anodized_alu_tslot", "frame_cylinder", "world_static", parent="base_plate"))
    parts.append(AssemblyPart("col_right", sharp_box(ts, ts, frame_h - ts - base_t, col_x, 0, base_t), "anodized_alu_tslot", "frame_cylinder", "world_static", parent="base_plate"))
    parts.append(AssemblyPart("top_beam", sharp_box(total_w, ts, ts, 0, 0, frame_h - ts), "anodized_alu_tslot", "frame_cylinder", "world_static", parent="col_left"))
    parts.append(AssemblyPart("cyl_box", sharp_box(cyl_w, cyl_w, cyl_h, 0, 0, frame_h), "cnc_alu_plate", "frame_cylinder", "world_static", parent="top_beam"))

    # Floating / simplified table plate (no hole, sharp 12-tri box)
    parts.append(AssemblyPart("table_plate", sharp_box(table_w, table_d, table_t, 0, 0, table_z0), "cnc_alu_plate", "baffle_table_pins", "world_static", parent="base_plate"))
    for p in pins:
        pid = p["id"]
        px, py, pz = float(p["x"]), float(p["y"]), float(p["pom_top_z"])
        parts.append(AssemblyPart(f"pom_{pid}", sharp_box(16, 16, pz - table_z1, px, py, table_z1), "pom_white", "baffle_table_pins", "world_static", parent="table_plate"))
        pin_m = trimesh.creation.cylinder(radius=3.0, height=15.0, sections=12)
        pin_m.apply_translation([px, py, pz + 7.5])
        parts.append(AssemblyPart(f"pin_{pid}", pin_m, "stainless_pin", "baffle_table_pins", "world_static", parent=f"pom_{pid}"))

    # Moving press head (sharp box + solid cylinders colliding with pins!)
    parts.append(AssemblyPart("carrier_plate", sharp_box(190, 145, carrier_t, 0, 0, carrier_z0), "cnc_alu_plate", "press_head_feet", "press_head"))
    rod = trimesh.creation.cylinder(radius=9.0, height=frame_h - carrier_z0, sections=12)
    rod.apply_translation([0, 0, carrier_z0 + (frame_h - carrier_z0) / 2.0])
    parts.append(AssemblyPart("piston_rod", rod, "chrome_steel", "press_head_feet", "press_head", parent="carrier_plate"))
    for p in pins:
        pid = p["id"]
        px, py, pz = float(p["x"]), float(p["y"]), float(p["pom_top_z"])
        foot_bot = pz + ear_t + stroke
        f_h = max(10.0, carrier_z0 - foot_bot)
        foot = trimesh.creation.cylinder(radius=9.0, height=f_h, sections=12)
        foot.apply_translation([px, py, foot_bot + f_h / 2.0])
        parts.append(AssemblyPart(f"pu_pad_{pid}", foot, "pu_yellow_translucent", "press_head_feet", "press_head", parent="carrier_plate"))

    # Workpiece as a single sharp box (no holes -> penetrates all 4 pins!)
    z_low = min(float(p["pom_top_z"]) for p in pins)
    parts.append(AssemblyPart("workpiece_box", sharp_box(160, 125, 16.0, bx, by, z_low), "workpiece_polymer_slate", "workpiece", "workpiece"))

    sites = {"bore_center": (bx, by, table_z1)}
    for p in pins:
        pid = p["id"]
        px, py, pz = float(p["x"]), float(p["y"]), float(p["pom_top_z"])
        sites[f"pin_top_{pid}"] = (px, py, pz + 15.0)
        sites[f"pom_seat_{pid}"] = (px, py, pz)
        sites[f"pu_foot_open_{pid}"] = (px, py, pz + ear_t + stroke)
        sites[f"pu_foot_closed_{pid}"] = (px, py, pz + ear_t)
    return parts, sites
