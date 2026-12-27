#!/usr/bin/env python3
"""
Parametric Industrial COTS & Chamfered B-Rep CAD Mesh Library (T117).
- Mechanical units: 1.0 unit = 1.0 mm, right-handed Z-up during assembly construction.
- glTF 2.0 (.glb) export: converted to right-handed Y-up with pivot at bottom center (min(Y) == 0.0),
  strict PBR metalness in {0.0, 1.0} (domains/3d/DOMAIN.md), and alphaMode='BLEND' for translucent PU pads.
- MuJoCo MJCF (.xml) export: Z-up in SI meters (meshes scaled by 0.001) so dynamics & contact run in real SI units.
- Zero 12-triangle sharp boxes on machined/extruded parts (No-Sharp-Edge micro-bevel 0.2-0.5 mm).
"""

from __future__ import annotations

import json
import math
import struct
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import mapbox_earcut
import numpy as np
import shapely.geometry as sg
import shapely.ops as sops
import trimesh


# ---------------------------------------------------------------------------
# Strict PBR Material Library (domains/3d/DOMAIN.md: M in {0.0, 1.0} ONLY)
# ---------------------------------------------------------------------------
PBR_MATERIALS: Dict[str, Dict] = {
    "anodized_alu_tslot": {
        "baseColorFactor": [0.78, 0.80, 0.83, 1.0],
        "metallicFactor": 1.0,
        "roughnessFactor": 0.34,
        "alphaMode": "OPAQUE",
        "mj_rgba": [0.76, 0.79, 0.83, 1.0],
        "mj_spec": 0.65,
        "mj_shin": 0.55,
        "mj_refl": 0.18,
    },
    "cnc_alu_plate": {
        "baseColorFactor": [0.84, 0.86, 0.88, 1.0],
        "metallicFactor": 1.0,
        "roughnessFactor": 0.28,
        "alphaMode": "OPAQUE",
        "mj_rgba": [0.83, 0.85, 0.88, 1.0],
        "mj_spec": 0.72,
        "mj_shin": 0.65,
        "mj_refl": 0.22,
    },
    "dark_anodized_alu": {
        "baseColorFactor": [0.22, 0.25, 0.30, 1.0],
        "metallicFactor": 1.0,
        "roughnessFactor": 0.38,
        "alphaMode": "OPAQUE",
        "mj_rgba": [0.20, 0.24, 0.30, 1.0],
        "mj_spec": 0.55,
        "mj_shin": 0.50,
        "mj_refl": 0.12,
    },
    "chrome_steel": {
        "baseColorFactor": [0.88, 0.90, 0.92, 1.0],
        "metallicFactor": 1.0,
        "roughnessFactor": 0.14,
        "alphaMode": "OPAQUE",
        "mj_rgba": [0.88, 0.90, 0.93, 1.0],
        "mj_spec": 0.90,
        "mj_shin": 0.85,
        "mj_refl": 0.32,
    },
    "stainless_pin": {
        "baseColorFactor": [0.82, 0.84, 0.87, 1.0],
        "metallicFactor": 1.0,
        "roughnessFactor": 0.18,
        "alphaMode": "OPAQUE",
        "mj_rgba": [0.84, 0.86, 0.89, 1.0],
        "mj_spec": 0.85,
        "mj_shin": 0.80,
        "mj_refl": 0.25,
    },
    "black_oxide_steel": {
        "baseColorFactor": [0.14, 0.15, 0.17, 1.0],
        "metallicFactor": 1.0,
        "roughnessFactor": 0.42,
        "alphaMode": "OPAQUE",
        "mj_rgba": [0.14, 0.15, 0.18, 1.0],
        "mj_spec": 0.45,
        "mj_shin": 0.40,
        "mj_refl": 0.08,
    },
    "brass_fitting": {
        "baseColorFactor": [0.82, 0.66, 0.28, 1.0],
        "metallicFactor": 1.0,
        "roughnessFactor": 0.26,
        "alphaMode": "OPAQUE",
        "mj_rgba": [0.82, 0.66, 0.28, 1.0],
        "mj_spec": 0.78,
        "mj_shin": 0.70,
        "mj_refl": 0.22,
    },
    "pneumatic_blue_collar": {
        "baseColorFactor": [0.09, 0.38, 0.78, 1.0],
        "metallicFactor": 0.0,
        "roughnessFactor": 0.36,
        "alphaMode": "OPAQUE",
        "mj_rgba": [0.09, 0.38, 0.78, 1.0],
        "mj_spec": 0.35,
        "mj_shin": 0.40,
        "mj_refl": 0.0,
    },
    "pom_white": {
        "baseColorFactor": [0.92, 0.91, 0.88, 1.0],
        "metallicFactor": 0.0,
        "roughnessFactor": 0.38,
        "alphaMode": "OPAQUE",
        "mj_rgba": [0.93, 0.92, 0.89, 1.0],
        "mj_spec": 0.35,
        "mj_shin": 0.35,
        "mj_refl": 0.0,
    },
    "pu_yellow_translucent": {
        "baseColorFactor": [0.96, 0.74, 0.08, 0.72],
        "metallicFactor": 0.0,
        "roughnessFactor": 0.26,
        "alphaMode": "BLEND",
        "mj_rgba": [0.96, 0.74, 0.08, 0.72],
        "mj_spec": 0.55,
        "mj_shin": 0.60,
        "mj_refl": 0.05,
    },
    "acoustic_foam_dark": {
        "baseColorFactor": [0.09, 0.10, 0.12, 1.0],
        "metallicFactor": 0.0,
        "roughnessFactor": 0.92,
        "alphaMode": "OPAQUE",
        "mj_rgba": [0.08, 0.09, 0.11, 1.0],
        "mj_spec": 0.05,
        "mj_shin": 0.05,
        "mj_refl": 0.0,
    },
    "workpiece_polymer_slate": {
        "baseColorFactor": [0.16, 0.34, 0.46, 1.0],
        "metallicFactor": 0.0,
        "roughnessFactor": 0.42,
        "alphaMode": "OPAQUE",
        "mj_rgba": [0.16, 0.36, 0.48, 1.0],
        "mj_spec": 0.32,
        "mj_shin": 0.35,
        "mj_refl": 0.0,
    },
    "cast_gusset_gray": {
        "baseColorFactor": [0.58, 0.61, 0.65, 1.0],
        "metallicFactor": 1.0,
        "roughnessFactor": 0.46,
        "alphaMode": "OPAQUE",
        "mj_rgba": [0.56, 0.59, 0.63, 1.0],
        "mj_spec": 0.45,
        "mj_shin": 0.35,
        "mj_refl": 0.10,
    },
}


@dataclass
class AssemblyPart:
    name: str
    mesh: trimesh.Trimesh
    material: str
    group: str  # "frame_cylinder" | "press_head_feet" | "baffle_table_pins" | "workpiece"
    body: str   # "world_static" | "press_head" | "workpiece"
    parent: Optional[str] = None
    is_machined_or_extruded: bool = True
    metadata: Dict = field(default_factory=dict)


# ---------------------------------------------------------------------------
# Low-level watertight B-Rep / chamfered extrusion utilities
# ---------------------------------------------------------------------------
def _triangulate_polygon(poly: sg.Polygon) -> Tuple[np.ndarray, np.ndarray]:
    """Triangulate a 2D Shapely polygon (with holes) via mapbox_earcut."""
    if not poly.is_valid:
        poly = poly.buffer(0)
    if isinstance(poly, sg.MultiPolygon):
        poly = max(poly.geoms, key=lambda g: g.area)
    ext = np.asarray(poly.exterior.coords, dtype=np.float64)[:-1]
    rings = [ext]
    for hole in poly.interiors:
        h = np.asarray(hole.coords, dtype=np.float64)[:-1]
        if len(h) >= 3:
            rings.append(h)
    verts = np.vstack(rings)
    ring_ends = np.cumsum([len(r) for r in rings], dtype=np.uint32)
    tris = mapbox_earcut.triangulate_float64(verts, ring_ends).reshape(-1, 3)
    return verts, tris


def extrude_polygon_beveled(
    poly: sg.Polygon,
    z0: float,
    z1: float,
    bevel: float = 0.4,
) -> trimesh.Trimesh:
    """
    Extrude a 2D Shapely polygon (with optional holes) from z0 to z1 with real
    45-degree micro-bevel chamfers at top and bottom caps (No-Sharp-Edge Law).
    Guaranteed watertight, outward-oriented normals.
    """
    h = float(z1 - z0)
    assert h > 0, f"Invalid extrusion height z0={z0}, z1={z1}"
    b = min(float(bevel), 0.25 * h)

    if not poly.is_valid:
        poly = poly.buffer(0)
    if isinstance(poly, sg.MultiPolygon):
        poly = max(poly.geoms, key=lambda g: g.area)

    # Check if inner offset preserves topology cleanly; fall back to smaller bevel if needed
    cap_poly = None
    for scale in (1.0, 0.5, 0.25):
        bt = b * scale
        cand = poly.buffer(-bt, join_style=2, mitre_limit=2.5)
        if not cand.is_empty and isinstance(cand, sg.Polygon) and len(cand.interiors) == len(poly.interiors):
            if cand.area > 0.1 * poly.area:
                cap_poly = cand
                b = bt
                break

    if cap_poly is None or b < 0.05:
        # Clean planar extrusion (still multi-ring if holes/curved)
        return _extrude_flat(poly, z0, z1)

    # Build clean 4-level loft along identical ring topology OR exact cap+chamfer stitch:
    # Because shapely buffer(-b) can change vertex counts on sharp corners, we build:
    # (1) exact outer/inner straight wall from z0+b to z1-b using poly rings,
    # (2) exact top & bottom caps from cap_poly at z1 and z0,
    # (3) lofted 45° bevel strips connecting each poly ring at z1-b to corresponding inset ring at z1
    #     by computing exact inward unit normals per vertex of each ring!
    all_verts: List[np.ndarray] = []
    all_faces: List[np.ndarray] = []
    v_offset = 0

    # Prepare normalized rings (CCW for exterior, CW for interiors)
    poly_oriented = sg.polygon.orient(poly, sign=1.0)
    rings_2d: List[Tuple[np.ndarray, bool]] = []
    ext_xy = np.asarray(poly_oriented.exterior.coords, dtype=np.float64)[:-1]
    rings_2d.append((ext_xy, True))
    for hole in poly_oriented.interiors:
        h_xy = np.asarray(hole.coords, dtype=np.float64)[:-1]
        if len(h_xy) >= 3:
            rings_2d.append((h_xy, False))

    inset_rings: List[np.ndarray] = []
    for pts, is_ext in rings_2d:
        n = len(pts)
        # Compute inward miter offset for each vertex
        inward = np.zeros_like(pts)
        for i in range(n):
            p_prev = pts[(i - 1) % n]
            p_curr = pts[i]
            p_next = pts[(i + 1) % n]
            e1 = p_curr - p_prev
            e2 = p_next - p_curr
            l1 = np.linalg.norm(e1) + 1e-12
            l2 = np.linalg.norm(e2) + 1e-12
            t1 = e1 / l1
            t2 = e2 / l2
            # Left normal of CCW exterior points inward; left normal of CW hole points outward (into solid!)
            n1 = np.array([-t1[1], t1[0]])
            n2 = np.array([-t2[1], t2[0]])
            bis = n1 + n2
            bl = np.linalg.norm(bis)
            if bl < 1e-8:
                bis = n1
            else:
                bis = bis / bl
            cos_half = max(0.35, float(np.dot(bis, n1)))
            step = min(b / cos_half, 0.35 * min(l1, l2))
            inward[i] = p_curr + bis * step
        inset_rings.append(inward)

    # Validate inset polygon via shapely; if self-intersecting, reduce bevel slightly
    inset_poly = sg.Polygon(inset_rings[0], [r for r in inset_rings[1:]])
    if not inset_poly.is_valid or inset_poly.area <= 0.1 * poly.area:
        return _extrude_flat(poly, z0, z1)

    # Build 4 ring levels for every ring:
    # L0: inset at z0, L1: orig at z0+b, L2: orig at z1-b, L3: inset at z1
    cap_ring_v_start_bot = []
    cap_ring_v_start_top = []
    for pts, ins in zip([r[0] for r in rings_2d], inset_rings):
        n = len(pts)
        L0 = np.column_stack([ins, np.full(n, z0)])
        L1 = np.column_stack([pts, np.full(n, z0 + b)])
        L2 = np.column_stack([pts, np.full(n, z1 - b)])
        L3 = np.column_stack([ins, np.full(n, z1)])
        base = v_offset
        cap_ring_v_start_bot.append(base)
        cap_ring_v_start_top.append(base + 3 * n)
        all_verts.append(np.vstack([L0, L1, L2, L3]))
        v_offset += 4 * n

        # Connect L0->L1, L1->L2, L2->L3 (consistent CCW outward winding for exterior, CW for holes)
        faces = []
        for lvl in range(3):
            a0 = base + lvl * n
            b0 = base + (lvl + 1) * n
            for i in range(n):
                j = (i + 1) % n
                faces.append([a0 + i, a0 + j, b0 + j])
                faces.append([a0 + i, b0 + j, b0 + i])
        all_faces.append(np.asarray(faces, dtype=np.int64))

    # Triangulate the inset polygon once and bind directly to L0 (bottom, reversed) and L3 (top)
    ins_verts_all = np.vstack(inset_rings)
    ring_ends = np.cumsum([len(r) for r in inset_rings], dtype=np.uint32)
    cap_tris = mapbox_earcut.triangulate_float64(ins_verts_all, ring_ends).reshape(-1, 3)

    # Map local cap vertex index -> global vertex index in L0 and L3
    map_bot = np.empty(len(ins_verts_all), dtype=np.int64)
    map_top = np.empty(len(ins_verts_all), dtype=np.int64)
    cur = 0
    for idx_r, ins in enumerate(inset_rings):
        n = len(ins)
        map_bot[cur : cur + n] = np.arange(cap_ring_v_start_bot[idx_r], cap_ring_v_start_bot[idx_r] + n)
        map_top[cur : cur + n] = np.arange(cap_ring_v_start_top[idx_r], cap_ring_v_start_top[idx_r] + n)
        cur += n

    top_f = map_top[cap_tris]
    bot_f = map_bot[cap_tris][:, ::-1]
    all_faces.append(top_f)
    all_faces.append(bot_f)

    mesh = trimesh.Trimesh(vertices=np.vstack(all_verts), faces=np.vstack(all_faces), process=True)
    trimesh.repair.fix_normals(mesh)
    return mesh


def _extrude_flat(poly: sg.Polygon, z0: float, z1: float) -> trimesh.Trimesh:
    poly_o = sg.polygon.orient(poly, sign=1.0)
    verts2d, tris = _triangulate_polygon(poly_o)
    n = len(verts2d)
    bot = np.column_stack([verts2d, np.full(n, z0)])
    top = np.column_stack([verts2d, np.full(n, z1)])
    verts = np.vstack([bot, top])
    faces = [tris[:, ::-1], tris + n]
    # Walls
    rings = [np.asarray(poly_o.exterior.coords, dtype=np.float64)[:-1]]
    for h in poly_o.interiors:
        arr = np.asarray(h.coords, dtype=np.float64)[:-1]
        if len(arr) >= 3:
            rings.append(arr)
    off = 0
    wall_f = []
    for r in rings:
        rn = len(r)
        for i in range(rn):
            j = (i + 1) % rn
            a, b = off + i, off + j
            wall_f.append([a, b, b + n])
            wall_f.append([a, b + n, a + n])
        off += rn
    faces.append(np.asarray(wall_f, dtype=np.int64))
    mesh = trimesh.Trimesh(vertices=verts, faces=np.vstack(faces), process=True)
    trimesh.repair.fix_normals(mesh)
    return mesh


def make_chamfered_cylinder(
    radius: float,
    z0: float,
    z1: float,
    center_xy: Tuple[float, float] = (0.0, 0.0),
    bevel: float = 0.35,
    sections: int = 28,
    inner_radius: float = 0.0,
) -> trimesh.Trimesh:
    """Watertight solid or hollow cylinder with micro-beveled ends."""
    cx, cy = center_xy
    ang = np.linspace(0, 2 * math.pi, sections, endpoint=False)
    ext = np.column_stack([cx + radius * np.cos(ang), cy + radius * np.sin(ang)])
    if inner_radius > 0.2:
        inn = np.column_stack([cx + inner_radius * np.cos(ang[::-1]), cy + inner_radius * np.sin(ang[::-1])])
        poly = sg.Polygon(ext, [inn])
    else:
        poly = sg.Polygon(ext)
    return extrude_polygon_beveled(poly, z0, z1, bevel=bevel)


def make_rounded_rect_poly(
    cx: float, cy: float, w: float, d: float, corner_r: float = 2.0, n_arc: int = 4
) -> sg.Polygon:
    """2D rounded rectangle centered at (cx, cy)."""
    r = min(corner_r, 0.45 * min(w, d))
    hw, hd = w / 2.0, d / 2.0
    if r < 0.1:
        return sg.box(cx - hw, cy - hd, cx + hw, cy + hd)
    corners = [
        (cx + hw - r, cy + hd - r, 0.0, math.pi / 2),
        (cx - hw + r, cy + hd - r, math.pi / 2, math.pi),
        (cx - hw + r, cy - hd + r, math.pi, 3 * math.pi / 2),
        (cx + hw - r, cy - hd + r, 3 * math.pi / 2, 2 * math.pi),
    ]
    pts = []
    for x0, y0, a0, a1 in corners:
        for a in np.linspace(a0, a1, n_arc + 1):
            pts.append((x0 + r * math.cos(a), y0 + r * math.sin(a)))
    return sg.Polygon(pts)


def make_circle_poly(cx: float, cy: float, r: float, sections: int = 28) -> sg.Polygon:
    ang = np.linspace(0, 2 * math.pi, sections, endpoint=False)
    return sg.Polygon(np.column_stack([cx + r * np.cos(ang), cy + r * np.sin(ang)]))


# ---------------------------------------------------------------------------
# Industrial COTS Components (4040 T-slot, Gussets, SHCS Bolts, Cylinders, Bushings)
# ---------------------------------------------------------------------------
def make_tslot_4040_profile_2d(size: float = 40.0) -> sg.Polygon:
    """
    True European 40x40 mm industrial extruded aluminum T-slot profile:
    - Outer 40x40 with 1.5 mm corner chamfers
    - 4 symmetric T-slots (8.2 mm mouth, 15.0 mm inner chamber, 11.5 mm total depth)
    - Central Ø8.4 mm core bore.
    """
    hs = size / 2.0
    outer = make_rounded_rect_poly(0.0, 0.0, size, size, corner_r=1.6, n_arc=2)
    mouth_w = 8.2 * (size / 40.0)
    neck_d = 3.2 * (size / 40.0)
    chamb_w = 15.2 * (size / 40.0)
    chamb_d = 5.4 * (size / 40.0)
    total_d = 11.2 * (size / 40.0)

    # Build one T-slot cutout on +X side and rotate 4 times
    slot_pts = [
        (hs + 1.0, -mouth_w / 2),
        (hs - neck_d, -mouth_w / 2),
        (hs - neck_d - 2.0, -chamb_w / 2),
        (hs - total_d, -chamb_w / 2),
        (hs - total_d, chamb_w / 2),
        (hs - neck_d - 2.0, chamb_w / 2),
        (hs - neck_d, mouth_w / 2),
        (hs + 1.0, mouth_w / 2),
    ]
    slot_base = sg.Polygon(slot_pts)
    profile = outer
    for deg in (0, 90, 180, 270):
        rot = sg.Polygon(
            [
                (
                    x * math.cos(math.radians(deg)) - y * math.sin(math.radians(deg)),
                    x * math.sin(math.radians(deg)) + y * math.cos(math.radians(deg)),
                )
                for x, y in slot_pts
            ]
        )
        profile = profile.difference(rot)
    core_bore = make_circle_poly(0.0, 0.0, 4.2 * (size / 40.0), sections=16)
    profile = profile.difference(core_bore)
    return profile


def make_tslot_4040(
    length_mm: float,
    axis: str = "z",
    center: Tuple[float, float, float] = (0.0, 0.0, 0.0),
    size: float = 40.0,
) -> trimesh.Trimesh:
    """Extrude a real 40x40 T-slot aluminum beam along axis ('x', 'y', or 'z') centered at `center`."""
    prof = make_tslot_4040_profile_2d(size=size)
    mesh = extrude_polygon_beveled(prof, -length_mm / 2.0, length_mm / 2.0, bevel=0.35)
    if axis == "x":
        R = trimesh.transformations.rotation_matrix(math.pi / 2.0, [0, 1, 0])
        mesh.apply_transform(R)
    elif axis == "y":
        R = trimesh.transformations.rotation_matrix(-math.pi / 2.0, [1, 0, 0])
        mesh.apply_transform(R)
    mesh.apply_translation(center)
    return mesh


def make_gusset_40(
    corner_pos: Tuple[float, float, float],
    dir_x: float = 1.0,
    dir_z: float = 1.0,
    leg: float = 36.0,
    width: float = 34.0,
) -> trimesh.Trimesh:
    """
    Die-cast 4040 right-angle corner gusset bracket in the XZ plane with triangular stiffening web.
    Built as a single watertight chamfered extrusion so mesh.is_watertight == True.
    """
    t = 6.0
    pts_outer = [(0.0, 0.0), (leg, 0.0), (leg, t), (t, leg), (0.0, leg)]
    poly_outer = sg.Polygon(pts_outer)
    # Recessed lightweight pocket hole inside triangular gusset web for authentic die-cast silhouette
    pocket = sg.Polygon([(t + 2.5, t + 2.5), (leg - 9.0, t + 2.5), (t + 2.5, leg - 9.0)])
    if pocket.is_valid and pocket.area > 12.0:
        poly_outer = poly_outer.difference(pocket)
    m = extrude_polygon_beveled(poly_outer, -width / 2.0, width / 2.0, bevel=0.4)
    v = m.vertices.copy()
    new_v = np.column_stack([dir_x * v[:, 0], v[:, 2], dir_z * v[:, 1]])
    m = trimesh.Trimesh(vertices=new_v, faces=m.faces.copy(), process=True)
    if dir_x * dir_z < 0:
        m.invert()
    trimesh.repair.fix_normals(m)
    m.apply_translation(corner_pos)
    return m


def make_shcs_bolt(
    pos: Tuple[float, float, float],
    axis: str = "z",
    sign: float = 1.0,
    head_d: float = 10.0,
    head_h: float = 5.5,
    shank_d: float = 6.0,
    shank_l: float = 6.0,
) -> trimesh.Trimesh:
    """ISO 4762 Socket Head Cap Screw (M6 default) with recessed hex socket."""
    outer_head = make_circle_poly(0.0, 0.0, head_d / 2.0, sections=16)
    hex_ang = np.linspace(0, 2 * math.pi, 6, endpoint=False)
    hex_r = head_d * 0.28
    hex_hole = sg.Polygon(np.column_stack([hex_r * np.cos(hex_ang), hex_r * np.sin(hex_ang)]))
    ring_head = extrude_polygon_beveled(outer_head.difference(hex_hole), 1.8, head_h, bevel=0.3)
    base_head = make_chamfered_cylinder(head_d / 2.0, 0.0, 1.9, bevel=0.25, sections=16)
    shank = make_chamfered_cylinder(shank_d / 2.0, -shank_l, 0.1, bevel=0.25, sections=12)
    m = trimesh.util.concatenate([ring_head, base_head, shank])
    if sign < 0:
        m.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0]))
    if axis == "x":
        m.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2.0, [0, 1, 0]))
    elif axis == "y":
        m.apply_transform(trimesh.transformations.rotation_matrix(-math.pi / 2.0, [1, 0, 0]))
    m.apply_translation(pos)
    return m


def make_flange_bushing(
    center_xy: Tuple[float, float],
    z_flange_bot: float,
    flange_od: float = 34.0,
    flange_h: float = 6.5,
    barrel_od: float = 22.0,
    barrel_h: float = 22.0,
    bore_id: float = 14.4,
) -> trimesh.Trimesh:
    """LMF-series circular flanged linear bearing bushing (mounted beneath top crossbar/beam)."""
    cx, cy = center_xy
    flange = make_chamfered_cylinder(
        flange_od / 2.0, z_flange_bot, z_flange_bot + flange_h,
        center_xy=(cx, cy), bevel=0.35, sections=24, inner_radius=bore_id / 2.0,
    )
    barrel = make_chamfered_cylinder(
        barrel_od / 2.0, z_flange_bot - barrel_h, z_flange_bot + 0.2,
        center_xy=(cx, cy), bevel=0.35, sections=24, inner_radius=bore_id / 2.0,
    )
    return trimesh.util.concatenate([flange, barrel])


def make_pneumatic_cylinder(
    center_xy: Tuple[float, float],
    z_mount: float,
    body_w: float = 60.0,
    body_h: float = 78.0,
    rod_bore_r: float = 11.2,
) -> Tuple[trimesh.Trimesh, trimesh.Trimesh, trimesh.Trimesh]:
    """
    ISO 15552 / SC-series tie-rod pneumatic cylinder mounted on top of top crossbeam at z_mount.
    Features real coaxial central piston-rod bore (radius rod_bore_r) through flange, bottom cap,
    and hollow barrel chamber so the chrome piston rod slides cleanly with 0% solid penetration!
    Returns (alu_body_mesh, dark_tie_rods_and_caps_mesh, brass_fittings_mesh).
    """
    cx, cy = center_xy
    rod_hole = make_circle_poly(cx, cy, rod_bore_r, sections=24)
    flange_poly = make_rounded_rect_poly(cx, cy, body_w + 14.0, body_w + 14.0, corner_r=4.0, n_arc=3).difference(rod_hole)
    flange = extrude_polygon_beveled(flange_poly, z_mount, z_mount + 9.0, bevel=0.4)
    bot_cap = extrude_polygon_beveled(
        make_rounded_rect_poly(cx, cy, body_w, body_w, corner_r=4.0, n_arc=3).difference(rod_hole),
        z_mount + 8.8, z_mount + 21.0, bevel=0.4,
    )
    # Hollow cylinder barrel (inner bore = bore_r = 21 mm > 9 mm piston rod -> 0% collision!)
    barrel = make_chamfered_cylinder(
        body_w * 0.45, z_mount + 20.8, z_mount + body_h - 12.0,
        center_xy=(cx, cy), bevel=0.35, sections=28, inner_radius=max(rod_bore_r + 3.0, body_w * 0.34),
    )
    top_cap = extrude_polygon_beveled(
        make_rounded_rect_poly(cx, cy, body_w, body_w, corner_r=4.0, n_arc=3),
        z_mount + body_h - 12.2, z_mount + body_h, bevel=0.4,
    )
    alu_body = trimesh.util.concatenate([flange, barrel])

    # 4 corner tie rods + dark end caps
    tie_parts = [bot_cap, top_cap]
    tr_off = body_w * 0.39
    for sx in (-1, 1):
        for sy in (-1, 1):
            tie_parts.append(
                make_chamfered_cylinder(
                    3.2, z_mount + 8.8, z_mount + body_h + 2.5,
                    center_xy=(cx + sx * tr_off, cy + sy * tr_off), bevel=0.3, sections=10,
                )
            )
    dark_caps = trimesh.util.concatenate(tie_parts)

    # 2 side quick-connect brass air fittings (upper & lower port on +X face)
    fittings = []
    for z_port in (z_mount + 15.0, z_mount + body_h - 6.0):
        hex_body = make_chamfered_cylinder(6.0, 0.0, 11.0, bevel=0.3, sections=6)
        elbow = make_chamfered_cylinder(4.8, 9.0, 18.0, bevel=0.3, sections=12)
        f_m = trimesh.util.concatenate([hex_body, elbow])
        f_m.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2.0, [0, 1, 0]))
        f_m.apply_translation((cx + body_w / 2.0 - 0.5, cy, z_port))
        fittings.append(f_m)
    brass_fittings = trimesh.util.concatenate(fittings)
    return alu_body, dark_caps, brass_fittings


def make_helical_spring_lock(
    center_xy: Tuple[float, float], z0: float, z1: float, outer_r: float = 15.0
) -> trimesh.Trimesh:
    """Central spring-lock floating collar connecting piston rod to press carrier plate."""
    cx, cy = center_xy
    parts = [
        make_chamfered_cylinder(outer_r * 0.85, z0, z0 + 4.5, center_xy=(cx, cy), bevel=0.3, sections=20),
        make_chamfered_cylinder(outer_r * 0.85, z1 - 4.5, z1, center_xy=(cx, cy), bevel=0.3, sections=20),
        make_chamfered_cylinder(outer_r * 0.55, z0 + 4.3, z1 - 4.3, center_xy=(cx, cy), bevel=0.25, sections=16),
    ]
    # Add 4 stacked chamfered spring rings for clear mechanical visual signature
    for zc in np.linspace(z0 + 6.5, z1 - 6.5, 4):
        parts.append(
            make_chamfered_cylinder(
                outer_r, zc - 1.4, zc + 1.4, center_xy=(cx, cy),
                bevel=0.3, sections=20, inner_radius=outer_r * 0.65,
            )
        )
    return trimesh.util.concatenate(parts)


# ---------------------------------------------------------------------------
# glTF 2.0 Binary (.glb) Strict PBR Exporter (Y-up, min(Y)==0.0, 1 unit = 1 mm)
# ---------------------------------------------------------------------------
def _pad4(b: bytes, pad_byte: bytes = b"\x00") -> bytes:
    rem = len(b) % 4
    return b if rem == 0 else b + pad_byte * (4 - rem)


def export_assembly_glb(
    parts: Sequence[AssemblyPart],
    out_path: Path,
    body_offsets_z: Optional[Dict[str, float]] = None,
) -> Dict:
    """
    Export multi-part industrial assembly to a compact, standards-compliant glTF 2.0 .glb:
    - Converts internal Z-up (mm) to Khronos glTF right-handed Y-up: (x, y, z) -> (x, z, -y).
    - Shifts entire assembly so min(Y) == 0.0 and horizontal center is at (0, 0) (domains/3d/DOMAIN.md).
    - Writes explicit pbrMetallicRoughness with metallicFactor strictly in {0.0, 1.0} and alphaMode='BLEND' for PU.
    - Preserves per-part node names & group metadata for auditing and interactive viewer highlighting.
    """
    offsets = body_offsets_z or {}

    # Compute global Z min so min(Y_gltf) == 0.0
    z_mins = []
    for p in parts:
        dz = float(offsets.get(p.body, 0.0))
        z_mins.append(float(p.mesh.vertices[:, 2].min()) + dz)
    z_floor = min(z_mins) if z_mins else 0.0

    # Unique material index table
    mat_names = sorted({p.material for p in parts})
    mat_to_idx = {m: i for i, m in enumerate(mat_names)}
    gltf_materials = []
    for m in mat_names:
        spec = PBR_MATERIALS[m]
        mat_obj = {
            "name": m,
            "pbrMetallicRoughness": {
                "baseColorFactor": spec["baseColorFactor"],
                "metallicFactor": float(spec["metallicFactor"]),
                "roughnessFactor": float(spec["roughnessFactor"]),
            },
            "alphaMode": spec["alphaMode"],
            "doubleSided": spec["alphaMode"] == "BLEND",
        }
        gltf_materials.append(mat_obj)

    bin_chunks: List[bytes] = []
    buffer_views: List[Dict] = []
    accessors: List[Dict] = []
    meshes: List[Dict] = []
    nodes: List[Dict] = []

    byte_cursor = 0

    def append_chunk(arr: np.ndarray, target: int) -> int:
        nonlocal byte_cursor
        raw = arr.tobytes()
        padded = _pad4(raw, b"\x00")
        bv_idx = len(buffer_views)
        buffer_views.append({
            "buffer": 0,
            "byteOffset": byte_cursor,
            "byteLength": len(raw),
            "target": target,
        })
        bin_chunks.append(padded)
        byte_cursor += len(padded)
        return bv_idx

    for idx, part in enumerate(parts):
        dz = float(offsets.get(part.body, 0.0)) - z_floor
        v_zup = part.mesh.vertices.astype(np.float64).copy()
        v_zup[:, 2] += dz
        # Right-handed Z-up -> Y-up: (x, y, z) -> (x, z, -y) (det = +1)
        v_yup = np.column_stack([v_zup[:, 0], v_zup[:, 2], -v_zup[:, 1]]).astype(np.float32)
        n_zup = part.mesh.vertex_normals.astype(np.float64)
        n_yup = np.column_stack([n_zup[:, 0], n_zup[:, 2], -n_zup[:, 1]]).astype(np.float32)
        norms = np.linalg.norm(n_yup, axis=1, keepdims=True)
        n_yup = np.divide(n_yup, np.maximum(norms, 1e-8))
        faces = part.mesh.faces.astype(np.uint32).reshape(-1)

        bv_pos = append_chunk(v_yup, 34962)
        bv_nrm = append_chunk(n_yup, 34962)
        bv_idx = append_chunk(faces, 34963)

        acc_pos = len(accessors)
        accessors.append({
            "bufferView": bv_pos,
            "componentType": 5126,
            "count": int(len(v_yup)),
            "type": "VEC3",
            "min": [float(x) for x in v_yup.min(axis=0)],
            "max": [float(x) for x in v_yup.max(axis=0)],
        })
        acc_nrm = len(accessors)
        accessors.append({
            "bufferView": bv_nrm,
            "componentType": 5126,
            "count": int(len(n_yup)),
            "type": "VEC3",
        })
        acc_idx = len(accessors)
        accessors.append({
            "bufferView": bv_idx,
            "componentType": 5125,
            "count": int(len(faces)),
            "type": "SCALAR",
        })

        mesh_idx = len(meshes)
        meshes.append({
            "name": part.name,
            "primitives": [{
                "attributes": {"POSITION": acc_pos, "NORMAL": acc_nrm},
                "indices": acc_idx,
                "material": mat_to_idx[part.material],
            }],
        })
        nodes.append({
            "name": part.name,
            "mesh": mesh_idx,
            "extras": {
                "group": part.group,
                "body": part.body,
                "parent": part.parent,
                "is_machined_or_extruded": part.is_machined_or_extruded,
                "triangle_count": int(len(part.mesh.faces)),
            },
        })

    bin_blob = b"".join(bin_chunks)
    gltf = {
        "asset": {
            "version": "2.0",
            "generator": "T117 Photo-to-Factory CAD Compiler (domains/3d/DOMAIN.md)",
        },
        "scene": 0,
        "scenes": [{"name": "Station3_Press_Assembly", "nodes": list(range(len(nodes)))}],
        "nodes": nodes,
        "meshes": meshes,
        "materials": gltf_materials,
        "bufferViews": buffer_views,
        "accessors": accessors,
        "buffers": [{"byteLength": len(bin_blob)}],
    }
    json_bytes = _pad4(json.dumps(gltf, separators=(",", ":")).encode("utf-8"), b" ")
    total_len = 12 + 8 + len(json_bytes) + 8 + len(bin_blob)
    header = struct.pack("<III", 0x46546C67, 2, total_len)
    chunk0 = struct.pack("<II", len(json_bytes), 0x4E4F534A) + json_bytes
    chunk1 = struct.pack("<II", len(bin_blob), 0x004E4942) + bin_blob

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(header + chunk0 + chunk1)
    return {
        "glb_path": str(out_path),
        "bytes": out_path.stat().st_size,
        "part_count": len(parts),
        "material_count": len(gltf_materials),
        "z_floor_shifted_mm": z_floor,
    }


# ---------------------------------------------------------------------------
# MuJoCo MJCF (.xml) + Binary STL Mesh Pack Exporter (SI meters via scale 0.001)
# ---------------------------------------------------------------------------
def export_assembly_mjcf(
    parts: Sequence[AssemblyPart],
    xml_path: Path,
    mesh_dir: Path,
    sites: Dict[str, Tuple[float, float, float]],
    press_stroke_mm: float = 46.0,
    workpiece_lift_mm: float = 42.0,
    cameras: Optional[List[Dict]] = None,
    model_name: str = "Station3_Press_Twin",
) -> Dict:
    """
    Export articulated MuJoCo MJCF (.xml) + binary STL meshes (in mm, scaled by 0.001 to SI meters).
    Includes:
      - world_static body (frame, cylinder housing, linear shafts, baffle table, POM pillars, stainless pins)
      - press_head body with <joint name="press_slide" type="slide" axis="0 0 -1" range="0 stroke_m"/>
      - workpiece body with <joint name="workpiece_lift" type="slide" axis="0 0 1" range="0 lift_m"/>
      - <actuator> position servos for both joints
      - <site> inspection probes at key mechanical datums (4 pins, 4 PU feet, bore center)
      - 3-point studio lighting + optional calibrated cameras.
    """
    mesh_dir.mkdir(parents=True, exist_ok=True)
    rel_meshdir = Path(mesh_dir).relative_to(xml_path.parent) if mesh_dir.is_relative_to(xml_path.parent) else mesh_dir

    # Export each part as compact binary STL (fast MuJoCo loading, ~10-40 KB each)
    asset_lines = []
    mat_names = sorted({p.material for p in parts})
    for m in mat_names:
        sp = PBR_MATERIALS[m]
        rgba = " ".join(f"{x:.3f}" for x in sp["mj_rgba"])
        asset_lines.append(
            f'    <material name="mat_{m}" rgba="{rgba}" specular="{sp["mj_spec"]:.2f}" '
            f'shininess="{sp["mj_shin"]:.2f}" reflectance="{sp["mj_refl"]:.2f}"/>'
        )
    for p in parts:
        stl_file = mesh_dir / f"{p.name}.stl"
        p.mesh.export(stl_file, file_type="stl")
        asset_lines.append(
            f'    <mesh name="m_{p.name}" file="{p.name}.stl" scale="0.001 0.001 0.001"/>'
        )

    # Group geoms by kinematic body
    by_body: Dict[str, List[AssemblyPart]] = {"world_static": [], "press_head": [], "workpiece": []}
    for p in parts:
        by_body.setdefault(p.body, []).append(p)

    def geom_xml(p: AssemblyPart, contype: int, conaffinity: int) -> str:
        return (
            f'<geom name="g_{p.name}" type="mesh" mesh="m_{p.name}" material="mat_{p.material}" '
            f'contype="{contype}" conaffinity="{conaffinity}" group="{0 if p.body == "world_static" else 1}"/>'
        )

    static_geoms = "\n      ".join(geom_xml(p, 1, 6) for p in by_body["world_static"])
    press_geoms = "\n        ".join(geom_xml(p, 2, 5) for p in by_body["press_head"])
    work_geoms = "\n        ".join(geom_xml(p, 4, 3) for p in by_body["workpiece"])

    site_lines = []
    for sname, (sx, sy, sz) in sites.items():
        site_lines.append(
            f'      <site name="{sname}" pos="{sx/1000:.6f} {sy/1000:.6f} {sz/1000:.6f}" size="0.002" rgba="0.95 0.25 0.15 0.0"/>'
        )
    sites_xml = "\n".join(site_lines)

    cam_lines = []
    for c in (cameras or []):
        pos = " ".join(f"{v/1000:.6f}" for v in c["pos_mm"])
        xyaxes = " ".join(f"{v:.6f}" for v in c["xyaxes"])
        cam_lines.append(
            f'    <camera name="{c["name"]}" pos="{pos}" xyaxes="{xyaxes}" fovy="{c["fovy_deg"]:.4f}"/>'
        )
    cams_xml = "\n".join(cam_lines)

    xml_text = f"""<mujoco model="{model_name}">
  <compiler angle="degree" coordinate="local" meshdir="{rel_meshdir.as_posix()}" autolimits="true"/>
  <option timestep="0.002" gravity="0 0 -9.81" integrator="implicitfast"/>
  <visual>
    <global offwidth="1280" offheight="960"/>
    <quality shadowsize="4096"/>
    <headlight ambient="0.22 0.22 0.24" diffuse="0.24 0.24 0.24" specular="0.12 0.12 0.12"/>
    <map znear="0.01" zfar="8.0"/>
  </visual>
  <asset>
    <texture name="studio_sky" type="skybox" builtin="gradient" rgb1="0.94 0.96 0.98" rgb2="0.80 0.84 0.89" width="256" height="256"/>
    <texture name="studio_grid" type="2d" builtin="checker" rgb1="0.91 0.93 0.95" rgb2="0.86 0.88 0.91" width="256" height="256"/>
    <material name="mat_studio_floor" texture="studio_grid" texrepeat="14 14" reflectance="0.06" specular="0.10" shininess="0.18"/>
{chr(10).join(asset_lines)}
  </asset>
  <worldbody>
    <!-- Calibrated 3-Point Studio Lighting (domains/3d/DOMAIN.md: Key 1.0, Fill 0.50, Rim 0.55) -->
    <light name="key_light" pos="0.55 -0.65 0.95" dir="-0.55 0.65 -0.85" diffuse="0.62 0.61 0.59" specular="0.45 0.45 0.45" castshadow="true"/>
    <light name="fill_light" pos="-0.70 -0.45 0.60" dir="0.70 0.45 -0.55" diffuse="0.31 0.33 0.36" specular="0.14 0.14 0.14" castshadow="false"/>
    <light name="rim_light" pos="-0.15 0.85 0.75" dir="0.15 -0.85 -0.55" diffuse="0.36 0.38 0.42" specular="0.28 0.28 0.28" castshadow="false"/>
    <geom name="studio_floor" type="plane" pos="0 0 0" size="1.4 1.4 0.01" material="mat_studio_floor" contype="0" conaffinity="0"/>
{cams_xml}
    <body name="world_static" pos="0 0 0">
      {static_geoms}
{sites_xml}
    </body>
    <body name="press_head" pos="0 0 0">
      <joint name="press_slide" type="slide" axis="0 0 -1" range="0 {press_stroke_mm/1000:.6f}" damping="8.0"/>
      {press_geoms}
    </body>
    <body name="workpiece" pos="0 0 0">
      <joint name="workpiece_lift" type="slide" axis="0 0 1" range="0 {workpiece_lift_mm/1000:.6f}" damping="5.0"/>
      {work_geoms}
    </body>
  </worldbody>
  <actuator>
    <position name="act_press_cylinder" joint="press_slide" kp="1200" kv="80" ctrlrange="0 {press_stroke_mm/1000:.6f}"/>
    <position name="act_workpiece_loader" joint="workpiece_lift" kp="800" kv="50" ctrlrange="0 {workpiece_lift_mm/1000:.6f}"/>
  </actuator>
</mujoco>
"""
    xml_path.parent.mkdir(parents=True, exist_ok=True)
    xml_path.write_text(xml_text, encoding="utf-8")
    return {
        "xml_path": str(xml_path),
        "mesh_count": len(parts),
        "mesh_dir": str(mesh_dir),
    }


def make_camera_xyaxes(eye_mm: Sequence[float], target_mm: Sequence[float], up=(0.0, 0.0, 1.0)) -> List[float]:
    """Compute MuJoCo camera xyaxes=[right_x, right_y, right_z, up_x, up_y, up_z] looking from eye to target."""
    eye = np.asarray(eye_mm, dtype=np.float64)
    tgt = np.asarray(target_mm, dtype=np.float64)
    fwd = tgt - eye
    fwd = fwd / np.linalg.norm(fwd)
    up_v = np.asarray(up, dtype=np.float64)
    right = np.cross(fwd, up_v)
    right = right / np.linalg.norm(right)
    cam_up = np.cross(right, fwd)
    cam_up = cam_up / np.linalg.norm(cam_up)
    return [float(x) for x in right] + [float(x) for x in cam_up]
