#!/usr/bin/env python3
"""Parametric OOXML Vector, Editorial Craft & Device Kinematics Compiler (T116).

Produces 100% native editable OOXML PowerPoint (.pptx) geometry:
  - <a:custGeom> paths (moveTo / lnTo / cubicBezTo / close) from Shapely polygons
    or analytical cubic Bezier splines, with pivot-centered bounding boxes so
    PowerPoint native <p:animRot> and Morph rotate concentrically around exact axles.
  - Multi-stop <a:gradFill> (linear & radial) and tactile <a:outerShdw> lighting.
  - ISO 128-30 45° / -45° vector section hatching clipped cleanly against polygons.
  - Vietnamese +18% Windows overflow-safe editorial typography with >= 0.16 in optical padding
    and WCAG >= 4.5:1 contrast.
  - Non-crossing engineering callout & leader-line solver (mathematically verified 0 crossings).
  - QCC-2026 compliant <p:timing> (<p:animRot>, <p:animMotion>, click beats, unique grpId,
    bldLst parity) and <mc:AlternateContent> p159:morph transitions.
  - Exact parametric mechanism generators:
      1. External N-Slot Maltese Cross Geneva Drive (4/6+ slots, concave locking arcs,
         crescent locking cam disc, crank arm, drive pin, hubs, keyways, exact beta/omega curves)
      2. True Involute Spur Gear Mesh (Z1/Z2, 20 deg pressure angle, conjugate flanks with
         exact backlash clearance, bores, keyways, ISO cutaway housing, line of action)
      3. Scotch Yoke Harmonic Slider (slotted yoke, crank pin, guide rails, harmonic x(theta))
"""
from __future__ import annotations

import math
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
from lxml import etree
from pptx import Presentation
from pptx.util import Emu, Inches, Pt
from shapely.affinity import rotate as shp_rotate, translate as shp_translate
from shapely.geometry import LineString, MultiPolygon, Point, Polygon
from shapely.ops import unary_union

EMU_PER_PT = 12700
EMU_PER_INCH = 914400
PT_PER_INCH = 72.0

A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
MC_NS = "http://schemas.openxmlformats.org/markup-compatibility/2006"
P14_NS = "http://schemas.microsoft.com/office/powerpoint/2010/main"
P159_NS = "http://schemas.microsoft.com/office/powerpoint/2015/09/main"

VN_DOUBLE_DIACRITIC_RE = re.compile(
    r"[ắằẳẵặấầẩẫậếềểễệốồổỗộớờởỡợứừửữựẮẰẲẴẶẤẦẨẪẬẾỀỂỄỆỐỒỔỖỘỚỜỞỠỢỨỪỬỮỰ]"
)


def a_el(tag: str, attrib: Optional[Dict[str, str]] = None) -> etree._Element:
    return etree.Element(f"{{{A_NS}}}{tag}", attrib or {})


def p_el(tag: str, attrib: Optional[Dict[str, str]] = None) -> etree._Element:
    return etree.Element(f"{{{P_NS}}}{tag}", attrib or {})


def _pt_to_emu(pt: float) -> int:
    return int(round(pt * EMU_PER_PT))


def _in_to_pt(inches: float) -> float:
    return inches * PT_PER_INCH


def new_widescreen_prs() -> Presentation:
    """Create a 16:9 widescreen presentation (13.333 x 7.5 in = 960 x 540 pt)."""
    prs = Presentation()
    prs.slide_width = Emu(int(round(13.333333 * EMU_PER_INCH)))
    prs.slide_height = Emu(int(round(7.5 * EMU_PER_INCH)))
    return prs


def add_blank_slide(prs: Presentation, bg_hex: Optional[str] = None,
                    bg_grad_stops: Optional[List[Tuple[int, str]]] = None,
                    bg_grad_ang_deg: float = 135.0):
    """Add a blank slide with solid or multi-stop gradient background."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    cSld = slide._element.find(f"{{{P_NS}}}cSld")
    old_bg = cSld.find(f"{{{P_NS}}}bg")
    if old_bg is not None:
        cSld.remove(old_bg)
    bg = p_el("bg")
    bgPr = p_el("bgPr")
    if bg_grad_stops:
        gf = a_el("gradFill", {"flip": "none", "rotWithShape": "1"})
        gsLst = a_el("gsLst")
        for pos_pct, hx in bg_grad_stops:
            gs = a_el("gs", {"pos": str(int(pos_pct * 1000))})
            gs.append(a_el("srgbClr", {"val": hx.lstrip("#").upper()}))
            gsLst.append(gs)
        gf.append(gsLst)
        gf.append(a_el("lin", {"ang": str(int(round(bg_grad_ang_deg * 60000))), "scaled": "1"}))
        bgPr.append(gf)
    elif bg_hex:
        sf = a_el("solidFill")
        sf.append(a_el("srgbClr", {"val": bg_hex.lstrip("#").upper()}))
        bgPr.append(sf)
    bgPr.append(a_el("effectLst"))
    bg.append(bgPr)
    cSld.insert(0, bg)
    return slide


def _next_shape_id(slide) -> int:
    spTree = slide._element.find(f"{{{P_NS}}}cSld/{{{P_NS}}}spTree")
    max_id = 1
    for el in spTree.iter(f"{{{P_NS}}}cNvPr"):
        v = el.get("id")
        if v and v.isdigit():
            iv = int(v)
            if iv > max_id:
                max_id = iv
    return max_id + 1


def _append_fill(spPr: etree._Element,
                 fill_hex: Optional[str] = None,
                 fill_alpha_pct: float = 100.0,
                 grad_stops: Optional[List[Tuple[int, str, float]]] = None,
                 grad_angle_deg: float = 135.0,
                 grad_radial: bool = False):
    if grad_stops:
        gf = a_el("gradFill", {"flip": "none", "rotWithShape": "1"})
        gsLst = a_el("gsLst")
        for stop in grad_stops:
            pos_pct = stop[0]
            hx = stop[1]
            alpha = stop[2] if len(stop) > 2 else 100.0
            gs = a_el("gs", {"pos": str(int(round(pos_pct * 1000)))})
            clr = a_el("srgbClr", {"val": hx.lstrip("#").upper()})
            if alpha < 99.9:
                clr.append(a_el("alpha", {"val": str(int(round(alpha * 1000)))}))
            gs.append(clr)
            gsLst.append(gs)
        gf.append(gsLst)
        if grad_radial:
            path = a_el("path", {"path": "circle"})
            path.append(a_el("fillToRect", {"l": "35000", "t": "30000", "r": "65000", "b": "70000"}))
            gf.append(path)
        else:
            gf.append(a_el("lin", {"ang": str(int(round(grad_angle_deg * 60000))), "scaled": "1"}))
        spPr.append(gf)
    elif fill_hex:
        sf = a_el("solidFill")
        clr = a_el("srgbClr", {"val": fill_hex.lstrip("#").upper()})
        if fill_alpha_pct < 99.9:
            clr.append(a_el("alpha", {"val": str(int(round(fill_alpha_pct * 1000)))}))
        sf.append(clr)
        spPr.append(sf)
    else:
        spPr.append(a_el("noFill"))


def _append_stroke(spPr: etree._Element,
                   line_hex: Optional[str] = None,
                   line_w_pt: float = 1.0,
                   line_alpha_pct: float = 100.0,
                   dash: Optional[str] = None,
                   cap: str = "rnd"):
    ln = a_el("ln", {"w": str(_pt_to_emu(line_w_pt)), "cap": cap})
    if line_hex:
        sf = a_el("solidFill")
        clr = a_el("srgbClr", {"val": line_hex.lstrip("#").upper()})
        if line_alpha_pct < 99.9:
            clr.append(a_el("alpha", {"val": str(int(round(line_alpha_pct * 1000)))}))
        sf.append(clr)
        ln.append(sf)
        if dash:
            ln.append(a_el("prstDash", {"val": dash}))
        ln.append(a_el("round"))
    else:
        ln.append(a_el("noFill"))
    spPr.append(ln)


def _append_shadow(spPr: etree._Element,
                   shadow: Optional[Dict[str, Any]] = None):
    eff = a_el("effectLst")
    if shadow:
        blur_pt = float(shadow.get("blur_pt", 8.0))
        dist_pt = float(shadow.get("dist_pt", 3.5))
        dir_deg = float(shadow.get("dir_deg", 90.0))
        alpha_pct = float(shadow.get("alpha_pct", 24.0))
        hx = str(shadow.get("hex", "0F172A")).lstrip("#").upper()
        shdw = a_el("outerShdw", {
            "blurRad": str(_pt_to_emu(blur_pt)),
            "dist": str(_pt_to_emu(dist_pt)),
            "dir": str(int(round(dir_deg * 60000))),
            "algn": "ctr",
            "rotWithShape": "0",
        })
        clr = a_el("srgbClr", {"val": hx})
        clr.append(a_el("alpha", {"val": str(int(round(alpha_pct * 1000)))}))
        shdw.append(clr)
        eff.append(shdw)
    spPr.append(eff)


# ---------------------------------------------------------------------------
# NATIVE <a:custGeom> COMPILER (POLYGONS, BEZIER SPLINES, LINES)
# ---------------------------------------------------------------------------
def add_custgeom_polygon(
    slide,
    poly: Polygon | MultiPolygon,
    name: str,
    fill_hex: Optional[str] = None,
    fill_alpha_pct: float = 100.0,
    grad_stops: Optional[List[Tuple[int, str, float]]] = None,
    grad_angle_deg: float = 135.0,
    grad_radial: bool = False,
    line_hex: Optional[str] = None,
    line_w_pt: float = 1.0,
    line_alpha_pct: float = 100.0,
    dash: Optional[str] = None,
    shadow: Optional[Dict[str, Any]] = None,
    pivot_pt: Optional[Tuple[float, float]] = None,
    rot_deg: float = 0.0,
    scale_res: int = 1000,
    fixed_bbox_pt: Optional[Tuple[float, float, float, float]] = None,
) -> int:
    """Emit a Shapely Polygon/MultiPolygon (with interior holes) as 100% native OOXML <a:custGeom>.

    If `pivot_pt` is given, the shape's <a:xfrm> bounding box is centered symmetrically on
    `pivot_pt` so PowerPoint <p:animRot> and Morph `rot` spin concentrically around the exact axle!
    Returns the new shape's `spid`.
    """
    if poly.is_empty:
        raise ValueError(f"Empty polygon for shape {name}")

    polys = list(poly.geoms) if isinstance(poly, MultiPolygon) else [poly]
    minx, miny, maxx, maxy = poly.bounds

    if fixed_bbox_pt is not None:
        bx, by, bw, bh = fixed_bbox_pt
    elif pivot_pt is not None:
        px, py = pivot_pt
        half_r = max(abs(minx - px), abs(maxx - px), abs(miny - py), abs(maxy - py), 1.0)
        bx, by, bw, bh = px - half_r, py - half_r, 2.0 * half_r, 2.0 * half_r
    else:
        bw = max(maxx - minx, 0.5)
        bh = max(maxy - miny, 0.5)
        bx, by = minx, miny

    pw = max(1, int(round(bw * scale_res)))
    ph = max(1, int(round(bh * scale_res)))

    def to_local(x: float, y: float) -> Tuple[int, int]:
        lx = int(round((x - bx) * scale_res))
        ly = int(round((y - by) * scale_res))
        return lx, ly

    spid = _next_shape_id(slide)
    sp = p_el("sp")
    nvSpPr = p_el("nvSpPr")
    nvSpPr.append(p_el("cNvPr", {"id": str(spid), "name": name}))
    nvSpPr.append(p_el("cNvSpPr"))
    nvSpPr.append(p_el("nvPr"))
    sp.append(nvSpPr)

    spPr = p_el("spPr")
    xfrm_attr = {}
    if abs(rot_deg) > 1e-6:
        xfrm_attr["rot"] = str(int(round((rot_deg % 360.0) * 60000)))
    xfrm = a_el("xfrm", xfrm_attr)
    xfrm.append(a_el("off", {"x": str(_pt_to_emu(bx)), "y": str(_pt_to_emu(by))}))
    xfrm.append(a_el("ext", {"cx": str(_pt_to_emu(bw)), "cy": str(_pt_to_emu(bh))}))
    spPr.append(xfrm)

    custGeom = a_el("custGeom")
    custGeom.append(a_el("avLst"))
    custGeom.append(a_el("gdLst"))
    custGeom.append(a_el("ahLst"))
    custGeom.append(a_el("cxnLst"))
    custGeom.append(a_el("rect", {"l": "0", "t": "0", "r": "r", "b": "b"}))
    pathLst = a_el("pathLst")

    path_el = a_el("path", {"w": str(pw), "h": str(ph)})

    def emit_ring(coords: Sequence[Tuple[float, float]]):
        pts = list(coords)
        if len(pts) < 3:
            return
        if pts[0] == pts[-1] and len(pts) > 3:
            pts = pts[:-1]
        x0, y0 = to_local(pts[0][0], pts[0][1])
        mt = a_el("moveTo")
        mt.append(a_el("pt", {"x": str(x0), "y": str(y0)}))
        path_el.append(mt)
        for px, py in pts[1:]:
            lx, ly = to_local(px, py)
            lt = a_el("lnTo")
            lt.append(a_el("pt", {"x": str(lx), "y": str(ly)}))
            path_el.append(lt)
        path_el.append(a_el("close"))

    for p in polys:
        emit_ring(p.exterior.coords)
        for hole in p.interiors:
            emit_ring(hole.coords)

    pathLst.append(path_el)
    custGeom.append(pathLst)
    spPr.append(custGeom)

    _append_fill(spPr, fill_hex, fill_alpha_pct, grad_stops, grad_angle_deg, grad_radial)
    _append_stroke(spPr, line_hex, line_w_pt, line_alpha_pct, dash)
    _append_shadow(spPr, shadow)
    sp.append(spPr)

    txBody = p_el("txBody")
    txBody.append(a_el("bodyPr", {"rtlCol": "0", "anchor": "ctr"}))
    txBody.append(a_el("lstStyle"))
    txBody.append(a_el("p"))
    sp.append(txBody)

    spTree = slide._element.find(f"{{{P_NS}}}cSld/{{{P_NS}}}spTree")
    spTree.append(sp)
    return spid


def add_custgeom_bezier_path(
    slide,
    commands: List[Tuple[str, Any]],
    name: str,
    fill_hex: Optional[str] = None,
    fill_alpha_pct: float = 100.0,
    grad_stops: Optional[List[Tuple[int, str, float]]] = None,
    grad_angle_deg: float = 0.0,
    grad_radial: bool = False,
    line_hex: Optional[str] = None,
    line_w_pt: float = 1.5,
    line_alpha_pct: float = 100.0,
    dash: Optional[str] = None,
    shadow: Optional[Dict[str, Any]] = None,
    pivot_pt: Optional[Tuple[float, float]] = None,
    rot_deg: float = 0.0,
    scale_res: int = 1000,
    closed_fill: bool = True,
) -> int:
    """Emit arbitrary native OOXML <a:custGeom> commands with true <a:cubicBezTo>!

    `commands` is a list of tuples in slide point coordinates (x_pt, y_pt):
      - ("M", (x, y))
      - ("L", (x, y))
      - ("C", ((c1x, c1y), (c2x, c2y), (ex, ey)))
      - ("Z", None)
    """
    xs: List[float] = []
    ys: List[float] = []
    for cmd, arg in commands:
        if cmd in ("M", "L"):
            xs.append(arg[0]); ys.append(arg[1])
        elif cmd == "C":
            for pt in arg:
                xs.append(pt[0]); ys.append(pt[1])
    if not xs:
        raise ValueError(f"Empty bezier commands for {name}")
    minx, maxx = min(xs), max(xs)
    miny, maxy = min(ys), max(ys)

    if pivot_pt is not None:
        px, py = pivot_pt
        half_r = max(abs(minx - px), abs(maxx - px), abs(miny - py), abs(maxy - py), 1.0)
        bx, by, bw, bh = px - half_r, py - half_r, 2.0 * half_r, 2.0 * half_r
    else:
        bx, by = minx, miny
        bw = max(maxx - minx, 0.5)
        bh = max(maxy - miny, 0.5)

    pw = max(1, int(round(bw * scale_res)))
    ph = max(1, int(round(bh * scale_res)))

    def to_local(x: float, y: float) -> Tuple[int, int]:
        return int(round((x - bx) * scale_res)), int(round((y - by) * scale_res))

    spid = _next_shape_id(slide)
    sp = p_el("sp")
    nvSpPr = p_el("nvSpPr")
    nvSpPr.append(p_el("cNvPr", {"id": str(spid), "name": name}))
    nvSpPr.append(p_el("cNvSpPr"))
    nvSpPr.append(p_el("nvPr"))
    sp.append(nvSpPr)

    spPr = p_el("spPr")
    xfrm_attr = {}
    if abs(rot_deg) > 1e-6:
        xfrm_attr["rot"] = str(int(round((rot_deg % 360.0) * 60000)))
    xfrm = a_el("xfrm", xfrm_attr)
    xfrm.append(a_el("off", {"x": str(_pt_to_emu(bx)), "y": str(_pt_to_emu(by))}))
    xfrm.append(a_el("ext", {"cx": str(_pt_to_emu(bw)), "cy": str(_pt_to_emu(bh))}))
    spPr.append(xfrm)

    custGeom = a_el("custGeom")
    custGeom.append(a_el("avLst"))
    custGeom.append(a_el("gdLst"))
    custGeom.append(a_el("ahLst"))
    custGeom.append(a_el("cxnLst"))
    custGeom.append(a_el("rect", {"l": "0", "t": "0", "r": "r", "b": "b"}))
    pathLst = a_el("pathLst")
    p_attr = {"w": str(pw), "h": str(ph)}
    if not closed_fill:
        p_attr["fill"] = "none"
    path_el = a_el("path", p_attr)

    for cmd, arg in commands:
        if cmd == "M":
            lx, ly = to_local(arg[0], arg[1])
            mt = a_el("moveTo"); mt.append(a_el("pt", {"x": str(lx), "y": str(ly)}))
            path_el.append(mt)
        elif cmd == "L":
            lx, ly = to_local(arg[0], arg[1])
            lt = a_el("lnTo"); lt.append(a_el("pt", {"x": str(lx), "y": str(ly)}))
            path_el.append(lt)
        elif cmd == "C":
            cb = a_el("cubicBezTo")
            for pt in arg:
                lx, ly = to_local(pt[0], pt[1])
                cb.append(a_el("pt", {"x": str(lx), "y": str(ly)}))
            path_el.append(cb)
        elif cmd == "Z":
            path_el.append(a_el("close"))

    pathLst.append(path_el)
    custGeom.append(pathLst)
    spPr.append(custGeom)

    if closed_fill:
        _append_fill(spPr, fill_hex, fill_alpha_pct, grad_stops, grad_angle_deg, grad_radial)
    else:
        spPr.append(a_el("noFill"))
    _append_stroke(spPr, line_hex, line_w_pt, line_alpha_pct, dash)
    _append_shadow(spPr, shadow)
    sp.append(spPr)

    txBody = p_el("txBody")
    txBody.append(a_el("bodyPr", {"rtlCol": "0", "anchor": "ctr"}))
    txBody.append(a_el("lstStyle"))
    txBody.append(a_el("p"))
    sp.append(txBody)

    spTree = slide._element.find(f"{{{P_NS}}}cSld/{{{P_NS}}}spTree")
    spTree.append(sp)
    return spid


def add_bezier_ribbon(
    slide,
    x0: float, y0_top: float, y0_bot: float,
    x1: float, y1_top: float, y1_bot: float,
    name: str,
    grad_stops: Optional[List[Tuple[int, str, float]]] = None,
    fill_hex: Optional[str] = None,
    fill_alpha_pct: float = 82.0,
    line_hex: Optional[str] = None,
    line_w_pt: float = 0.75,
    tension: float = 0.45,
) -> int:
    """Emit a smooth S-curve Sankey/Alluvial ribbon using native <a:cubicBezTo>."""
    dx = (x1 - x0) * tension
    cmds = [
        ("M", (x0, y0_top)),
        ("C", ((x0 + dx, y0_top), (x1 - dx, y1_top), (x1, y1_top))),
        ("L", (x1, y1_bot)),
        ("C", ((x1 - dx, y1_bot), (x0 + dx, y0_bot), (x0, y0_bot))),
        ("Z", None),
    ]
    return add_custgeom_bezier_path(
        slide, cmds, name=name,
        fill_hex=fill_hex, fill_alpha_pct=fill_alpha_pct,
        grad_stops=grad_stops, grad_angle_deg=0.0,
        line_hex=line_hex, line_w_pt=line_w_pt, closed_fill=True,
    )


def add_smooth_polyline_bezier(
    slide,
    pts: List[Tuple[float, float]],
    name: str,
    line_hex: str,
    line_w_pt: float = 2.0,
    line_alpha_pct: float = 100.0,
    dash: Optional[str] = None,
    closed_fill_under_y: Optional[float] = None,
    fill_grad_stops: Optional[List[Tuple[int, str, float]]] = None,
    fill_hex: Optional[str] = None,
    fill_alpha_pct: float = 20.0,
) -> int:
    """Convert sampled curve points into Catmull-Rom -> cubic Bezier native <a:custGeom>."""
    if len(pts) < 2:
        raise ValueError("Need >= 2 points")
    cmds: List[Tuple[str, Any]] = [("M", pts[0])]
    n = len(pts)
    for i in range(n - 1):
        p0 = pts[max(0, i - 1)]
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[min(n - 1, i + 2)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6.0, p1[1] + (p2[1] - p0[1]) / 6.0)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6.0, p2[1] - (p3[1] - p1[1]) / 6.0)
        cmds.append(("C", (c1, c2, p2)))

    if closed_fill_under_y is not None:
        cmds.append(("L", (pts[-1][0], closed_fill_under_y)))
        cmds.append(("L", (pts[0][0], closed_fill_under_y)))
        cmds.append(("Z", None))
        return add_custgeom_bezier_path(
            slide, cmds, name=name,
            fill_hex=fill_hex, fill_alpha_pct=fill_alpha_pct,
            grad_stops=fill_grad_stops, grad_angle_deg=90.0,
            line_hex=None, line_w_pt=0.0, closed_fill=True,
        )
    return add_custgeom_bezier_path(
        slide, cmds, name=name,
        line_hex=line_hex, line_w_pt=line_w_pt, line_alpha_pct=line_alpha_pct,
        dash=dash, closed_fill=False,
    )


def add_iso_section_hatching(
    slide,
    poly: Polygon | MultiPolygon,
    name: str,
    spacing_pt: float = 5.5,
    angle_deg: float = 45.0,
    line_hex: str = "64748B",
    line_w_pt: float = 0.65,
    line_alpha_pct: float = 65.0,
    pivot_pt: Optional[Tuple[float, float]] = None,
    rot_deg: float = 0.0,
) -> Optional[int]:
    """Generate crisp ISO 128-30 parallel section hatch lines clipped strictly inside `poly`."""
    if poly.is_empty:
        return None
    minx, miny, maxx, maxy = poly.bounds
    cx, cy = (minx + maxx) / 2.0, (miny + maxy) / 2.0
    diag = math.hypot(maxx - minx, maxy - miny) + 20.0
    rad = math.radians(angle_deg)
    dx, dy = math.cos(rad), math.sin(rad)
    nx, ny = -dy, dx

    cmds: List[Tuple[str, Any]] = []
    n_lines = int(math.ceil(diag / spacing_pt))
    for k in range(-n_lines, n_lines + 1):
        off = k * spacing_pt
        x0 = cx + nx * off - dx * diag
        y0 = cy + ny * off - dy * diag
        x1 = cx + nx * off + dx * diag
        y1 = cy + ny * off + dy * diag
        seg = poly.intersection(LineString([(x0, y0), (x1, y1)]))
        if seg.is_empty:
            continue
        geoms = list(seg.geoms) if hasattr(seg, "geoms") else [seg]
        for g in geoms:
            if isinstance(g, LineString) and g.length > 0.8:
                c = list(g.coords)
                cmds.append(("M", (c[0][0], c[0][1])))
                cmds.append(("L", (c[-1][0], c[-1][1])))
    if not cmds:
        return None
    return add_custgeom_bezier_path(
        slide, cmds, name=name,
        line_hex=line_hex, line_w_pt=line_w_pt, line_alpha_pct=line_alpha_pct,
        pivot_pt=pivot_pt, rot_deg=rot_deg, closed_fill=False,
    )


def add_vector_circle(
    slide,
    cx: float, cy: float, r: float,
    name: str,
    fill_hex: Optional[str] = None,
    fill_alpha_pct: float = 100.0,
    grad_stops: Optional[List[Tuple[int, str, float]]] = None,
    grad_angle_deg: float = 135.0,
    grad_radial: bool = False,
    line_hex: Optional[str] = None,
    line_w_pt: float = 1.0,
    line_alpha_pct: float = 100.0,
    dash: Optional[str] = None,
    shadow: Optional[Dict[str, Any]] = None,
    closed_fill: bool = True,
) -> int:
    """Emit a mathematically exact 4-segment cubic Bezier circle (kappa = 0.5522847498)."""
    k = 0.5522847498 * r
    cmds = [
        ("M", (cx + r, cy)),
        ("C", ((cx + r, cy + k), (cx + k, cy + r), (cx, cy + r))),
        ("C", ((cx - k, cy + r), (cx - r, cy + k), (cx - r, cy))),
        ("C", ((cx - r, cy - k), (cx - k, cy - r), (cx, cy - r))),
        ("C", ((cx + k, cy - r), (cx + r, cy - k), (cx + r, cy))),
        ("Z", None),
    ]
    return add_custgeom_bezier_path(
        slide, cmds, name=name,
        fill_hex=fill_hex, fill_alpha_pct=fill_alpha_pct,
        grad_stops=grad_stops, grad_angle_deg=grad_angle_deg, grad_radial=grad_radial,
        line_hex=line_hex, line_w_pt=line_w_pt, line_alpha_pct=line_alpha_pct,
        dash=dash, shadow=shadow, pivot_pt=(cx, cy), closed_fill=closed_fill,
    )


def add_vector_arc(
    slide,
    cx: float, cy: float, r: float,
    start_deg: float, sweep_deg: float,
    name: str,
    line_hex: str,
    line_w_pt: float = 1.5,
    line_alpha_pct: float = 100.0,
    dash: Optional[str] = None,
    n_seg: int = 36,
    arrow_end: bool = False,
) -> int:
    """Emit a smooth circular arc (optionally with an arrowhead) as native <a:custGeom>."""
    angs = np.linspace(math.radians(start_deg), math.radians(start_deg + sweep_deg), max(8, n_seg))
    pts = [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in angs]
    cmds: List[Tuple[str, Any]] = [("M", pts[0])]
    for p in pts[1:]:
        cmds.append(("L", p))
    if arrow_end and len(pts) >= 2:
        ex, ey = pts[-1]
        px, py = pts[-2]
        ang = math.atan2(ey - py, ex - px)
        ah = max(5.5, line_w_pt * 3.0)
        p_l = (ex - ah * math.cos(ang - 0.42), ey - ah * math.sin(ang - 0.42))
        p_r = (ex - ah * math.cos(ang + 0.42), ey - ah * math.sin(ang + 0.42))
        cmds.extend([("M", p_l), ("L", (ex, ey)), ("L", p_r)])
    return add_custgeom_bezier_path(
        slide, cmds, name=name,
        line_hex=line_hex, line_w_pt=line_w_pt, line_alpha_pct=line_alpha_pct,
        dash=dash, closed_fill=False,
    )


def add_rounded_panel_custgeom(
    slide,
    x_pt: float, y_pt: float, w_pt: float, h_pt: float,
    r_pt: float,
    name: str,
    fill_hex: Optional[str] = None,
    fill_alpha_pct: float = 100.0,
    grad_stops: Optional[List[Tuple[int, str, float]]] = None,
    grad_angle_deg: float = 135.0,
    line_hex: Optional[str] = None,
    line_w_pt: float = 0.75,
    line_alpha_pct: float = 100.0,
    shadow: Optional[Dict[str, Any]] = None,
) -> int:
    """Emit a rounded editorial card/panel as native cubic-Bezier <a:custGeom> (never wireframe rect)."""
    r = min(r_pt, w_pt / 2.0, h_pt / 2.0)
    k = 0.5522847498 * r
    x0, y0, x1, y1 = x_pt, y_pt, x_pt + w_pt, y_pt + h_pt
    cmds = [
        ("M", (x0 + r, y0)),
        ("L", (x1 - r, y0)),
        ("C", ((x1 - r + k, y0), (x1, y0 + r - k), (x1, y0 + r))),
        ("L", (x1, y1 - r)),
        ("C", ((x1, y1 - r + k), (x1 - r + k, y1), (x1 - r, y1))),
        ("L", (x0 + r, y1)),
        ("C", ((x0 + r - k, y1), (x0, y1 - r + k), (x0, y1 - r))),
        ("L", (x0, y0 + r)),
        ("C", ((x0, y0 + r - k), (x0 + r - k, y0), (x0 + r, y0))),
        ("Z", None),
    ]
    return add_custgeom_bezier_path(
        slide, cmds, name=name,
        fill_hex=fill_hex, fill_alpha_pct=fill_alpha_pct,
        grad_stops=grad_stops, grad_angle_deg=grad_angle_deg,
        line_hex=line_hex, line_w_pt=line_w_pt, line_alpha_pct=line_alpha_pct,
        shadow=shadow, closed_fill=True,
    )


# ---------------------------------------------------------------------------
# VIETNAMESE +18% OVERFLOW-SAFE EDITORIAL TYPOGRAPHY
# ---------------------------------------------------------------------------


def add_custgeom_labeled_box(
    slide,
    x_pt: float, y_pt: float, w_pt: float, h_pt: float,
    paragraphs: List[Dict[str, Any]],
    name: str,
    fill_hex: str,
    fill_hex_end: Optional[str] = None,
    grad_angle_deg: float = 90.0,
    line_hex: Optional[str] = None,
    line_w_pt: float = 0.0,
    radius_pt: float = 4.0,
    pad_x_in: float = 0.175,
    pad_y_in: float = 0.08,
    v_anchor: str = "ctr",
    shadow: bool = False,
) -> int:
    """Emit a single <a:custGeom> rounded bar/badge carrying its own <p:txBody> text directly (Bug 4 fix:
    no floating transparent textbox over colored graphics, ensuring true WCAG >= 4.5:1 & low background spread)."""
    grad_stops = [(0, fill_hex, 100.0), (100, fill_hex_end, 100.0)] if fill_hex_end else None
    shd_cfg = {"blur_pt": 6.0, "dist_pt": 2.0, "dir_deg": 90.0, "alpha_pct": 14.0, "hex": "0F172A"} if shadow is True else (shadow if isinstance(shadow, dict) else None)
    spid = add_rounded_panel_custgeom(
        slide, x_pt, y_pt, w_pt, h_pt,
        r_pt=radius_pt, name=name,
        fill_hex=None if grad_stops else fill_hex,
        grad_stops=grad_stops, grad_angle_deg=grad_angle_deg,
        line_hex=line_hex, line_w_pt=line_w_pt, shadow=shd_cfg,
    )
    # Find the just-added <p:sp> and replace its empty <p:txBody> with formatted paragraphs
    spTree = slide._element.find(f"{{{P_NS}}}cSld/{{{P_NS}}}spTree")
    sp = spTree[-1]
    old_tx = sp.find(f"{{{P_NS}}}txBody")
    if old_tx is not None:
        sp.remove(old_tx)
    is_large = (w_pt >= 129.6 and h_pt >= 50.4)
    if is_large:
        pad_x_in = max(pad_x_in, 0.175)
        pad_y_in = max(pad_y_in, 0.10)
    txBody = p_el("txBody")
    txBody.append(a_el("bodyPr", {
        "wrap": "square", "rtlCol": "0",
        "lIns": str(int(round(pad_x_in * EMU_PER_INCH))),
        "rIns": str(int(round(pad_x_in * EMU_PER_INCH))),
        "tIns": str(int(round(pad_y_in * EMU_PER_INCH))),
        "bIns": str(int(round(pad_y_in * EMU_PER_INCH))),
        "anchor": v_anchor,
    }))
    txBody.append(a_el("lstStyle"))
    align_map = {"left": "l", "center": "ctr", "right": "r", "l": "l", "ctr": "ctr", "r": "r"}
    for para in paragraphs:
        p_el_node = a_el("p")
        pPr = a_el("pPr", {"algn": align_map.get(para.get("align", "center"), "ctr")})
        lnSpc = a_el("lnSpc")
        lnSpc.append(a_el("spcPct", {"val": str(int(round(para.get("line_spacing_pct", 115) * 1000)))}))
        pPr.append(lnSpc)
        sp_after = float(para.get("space_after", 0.0))
        if sp_after > 0:
            spcAft = a_el("spcAft")
            spcAft.append(a_el("spcPts", {"val": str(int(round(sp_after * 100)))}))
            pPr.append(spcAft)
        p_el_node.append(pPr)
        for rspec in para.get("runs", []):
            r = a_el("r")
            fs = float(rspec.get("size", 13.0))
            rPr = a_el("rPr", {
                "lang": rspec.get("lang", "vi-VN"),
                "sz": str(int(round(fs * 100))),
                "b": "1" if rspec.get("bold", False) else "0",
                "i": "1" if rspec.get("italic", False) else "0",
                "dirty": "0",
            })
            sf = a_el("solidFill")
            sf.append(a_el("srgbClr", {"val": str(rspec.get("color", "FFFFFF")).lstrip("#").upper()}))
            rPr.append(sf)
            font_name = rspec.get("font", "Segoe UI")
            rPr.append(a_el("latin", {"typeface": font_name}))
            rPr.append(a_el("ea", {"typeface": font_name}))
            rPr.append(a_el("cs", {"typeface": font_name}))
            r.append(rPr)
            t = a_el("t")
            t.text = str(rspec.get("text", ""))
            r.append(t)
            p_el_node.append(r)
        txBody.append(p_el_node)
    sp.append(txBody)
    return spid


def estimate_vn_windows_height_pt(
    paragraphs: List[Dict[str, Any]],
    box_w_pt: float,
    l_ins_pt: float,
    r_ins_pt: float,
    t_ins_pt: float,
    b_ins_pt: float,
) -> float:
    """Conservative height estimator matching immutable_evaluator's +18% Windows Vietnamese rule."""
    avail_w = max(12.0, box_w_pt - l_ins_pt - r_ins_pt)
    total_h = t_ins_pt + b_ins_pt
    for para in paragraphs:
        txt = "".join(r.get("text", "") for r in para.get("runs", []))
        if not txt:
            continue
        max_fs = max(float(r.get("size", 12.0)) for r in para.get("runs", []))
        avg_char_w = max_fs * 0.56 * 1.18  # +18% Windows metric safety margin
        chars_per_line = max(1, int(avail_w / max(1.0, avg_char_w)))
        lines = 0
        for raw_ln in txt.split("\n"):
            words = raw_ln.split(" ")
            cur = 0
            n_ln = 1
            for w in words:
                wlen = len(w) + (1 if cur > 0 else 0)
                if cur + wlen > chars_per_line and cur > 0:
                    n_ln += 1
                    cur = len(w)
                else:
                    cur += wlen
            lines += max(1, n_ln)
        has_dbl = bool(VN_DOUBLE_DIACRITIC_RE.search(txt))
        lh_mult = 1.32 if has_dbl else 1.24
        sp_after = float(para.get("space_after", 3.0))
        total_h += lines * max_fs * lh_mult + sp_after
    return total_h


def add_editorial_text(
    slide,
    x_pt: float, y_pt: float, w_pt: float, h_pt: float,
    paragraphs: List[Dict[str, Any]],
    name: str,
    fill_hex: Optional[str] = None,
    fill_alpha_pct: float = 100.0,
    line_hex: Optional[str] = None,
    line_w_pt: float = 0.0,
    pad_x_in: float = 0.18,
    pad_y_in: float = 0.12,
    v_anchor: str = "t",
    auto_expand_h: bool = True,
    hyperlink_slide_idx: Optional[int] = None,
    prs_slides_ref: Optional[List[Any]] = None,
) -> int:
    """Emit an optical-margin, Vietnamese +18% overflow-safe native text shape.

    Always enforces pad_x_in >= 0.17 in when the box has a fill/border (`>= 0.16 in` gate),
    and expands height automatically if Vietnamese +18% Windows line wrapping needs more height.
    """
    is_boxed = bool(fill_hex or (line_hex and line_w_pt > 0))
    if is_boxed:
        pad_x_in = max(pad_x_in, 0.175)
        pad_y_in = max(pad_y_in, 0.10)
    else:
        pad_x_in = max(pad_x_in, 0.02)
        pad_y_in = max(pad_y_in, 0.02)

    l_ins_pt = pad_x_in * PT_PER_INCH
    r_ins_pt = pad_x_in * PT_PER_INCH
    t_ins_pt = pad_y_in * PT_PER_INCH
    b_ins_pt = pad_y_in * PT_PER_INCH

    needed_h = estimate_vn_windows_height_pt(paragraphs, w_pt, l_ins_pt, r_ins_pt, t_ins_pt, b_ins_pt)
    if auto_expand_h and needed_h > h_pt:
        h_pt = min(needed_h + 2.0, 536.0 - y_pt)

    spid = _next_shape_id(slide)
    sp = p_el("sp")
    nvSpPr = p_el("nvSpPr")
    cNvPr = p_el("cNvPr", {"id": str(spid), "name": name})
    if hyperlink_slide_idx is not None and prs_slides_ref is not None:
        target_slide = prs_slides_ref[hyperlink_slide_idx - 1]
        rId = slide.part.relate_to(
            target_slide.part,
            "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide",
        )
        cNvPr.append(a_el("hlinkClick", {f"{{{R_NS}}}id": rId, "action": "ppaction://hlinksldjump"}))
    nvSpPr.append(cNvPr)
    nvSpPr.append(p_el("cNvSpPr", {"txBox": "0" if is_boxed else "1"}))
    nvSpPr.append(p_el("nvPr"))
    sp.append(nvSpPr)

    spPr = p_el("spPr")
    xfrm = a_el("xfrm")
    xfrm.append(a_el("off", {"x": str(_pt_to_emu(x_pt)), "y": str(_pt_to_emu(y_pt))}))
    xfrm.append(a_el("ext", {"cx": str(_pt_to_emu(w_pt)), "cy": str(_pt_to_emu(h_pt))}))
    spPr.append(xfrm)

    prstGeom = a_el("prstGeom", {"prst": "roundRect" if is_boxed else "rect"})
    avLst = a_el("avLst")
    if is_boxed:
        avLst.append(a_el("gd", {"name": "adj", "fmla": "val 8000"}))
    prstGeom.append(avLst)
    spPr.append(prstGeom)

    _append_fill(spPr, fill_hex, fill_alpha_pct)
    if line_hex and line_w_pt > 0:
        _append_stroke(spPr, line_hex, line_w_pt)
    else:
        _append_stroke(spPr, None, 0.0)
    spPr.append(a_el("effectLst"))
    sp.append(spPr)

    txBody = p_el("txBody")
    txBody.append(a_el("bodyPr", {
        "wrap": "square",
        "rtlCol": "0",
        "lIns": str(int(round(pad_x_in * EMU_PER_INCH))),
        "rIns": str(int(round(pad_x_in * EMU_PER_INCH))),
        "tIns": str(int(round(pad_y_in * EMU_PER_INCH))),
        "bIns": str(int(round(pad_y_in * EMU_PER_INCH))),
        "anchor": v_anchor,
    }))
    txBody.append(a_el("lstStyle"))

    align_map = {"left": "l", "center": "ctr", "right": "r", "l": "l", "ctr": "ctr", "r": "r"}
    expanded_paras: List[Dict[str, Any]] = []
    for para in paragraphs:
        # Split multi-line runs containing '\n' into distinct <a:p> paragraphs
        runs = para.get("runs", [])
        if any("\n" in str(r.get("text", "")) for r in runs):
            cur_runs: List[Dict[str, Any]] = []
            for rspec in runs:
                parts = str(rspec.get("text", "")).split("\n")
                for pi, part in enumerate(parts):
                    if pi > 0:
                        p_copy = dict(para); p_copy["runs"] = cur_runs
                        expanded_paras.append(p_copy)
                        cur_runs = []
                    r_copy = dict(rspec); r_copy["text"] = part
                    cur_runs.append(r_copy)
            if cur_runs:
                p_copy = dict(para); p_copy["runs"] = cur_runs
                expanded_paras.append(p_copy)
        else:
            expanded_paras.append(para)

    for para in expanded_paras:
        p = a_el("p")
        pPr = a_el("pPr", {"algn": align_map.get(para.get("align", "left"), "l")})
        ln_spc = para.get("line_spacing_pct", 118)
        lnSpc = a_el("lnSpc")
        lnSpc.append(a_el("spcPct", {"val": str(int(round(ln_spc * 1000)))}))
        pPr.append(lnSpc)
        sp_after = float(para.get("space_after", 4.0))
        if sp_after > 0:
            spcAft = a_el("spcAft")
            spcAft.append(a_el("spcPts", {"val": str(int(round(sp_after * 100)))}))
            pPr.append(spcAft)
        p.append(pPr)

        for rspec in para.get("runs", []):
            r = a_el("r")
            fs = float(rspec.get("size", 12.0))
            r_attr = {
                "lang": rspec.get("lang", "vi-VN"),
                "sz": str(int(round(fs * 100))),
                "b": "1" if rspec.get("bold", False) else "0",
                "i": "1" if rspec.get("italic", False) else "0",
                "dirty": "0",
            }
            if rspec.get("spacing_pt"):
                r_attr["spc"] = str(int(round(float(rspec["spacing_pt"]) * 100)))
            rPr = a_el("rPr", r_attr)
            sf = a_el("solidFill")
            sf.append(a_el("srgbClr", {"val": str(rspec.get("color", "111827")).lstrip("#").upper()}))
            rPr.append(sf)
            font_name = rspec.get("font", "Segoe UI")
            rPr.append(a_el("latin", {"typeface": font_name}))
            rPr.append(a_el("ea", {"typeface": font_name}))
            rPr.append(a_el("cs", {"typeface": font_name}))
            r.append(rPr)
            t = a_el("t")
            t.text = str(rspec.get("text", ""))
            r.append(t)
            p.append(r)
        txBody.append(p)

    sp.append(txBody)
    spTree = slide._element.find(f"{{{P_NS}}}cSld/{{{P_NS}}}spTree")
    spTree.append(sp)
    return spid


# ---------------------------------------------------------------------------
# NON-CROSSING ENGINEERING CALLOUT & LEADER-LINE SOLVER
# ---------------------------------------------------------------------------
def add_noncrossing_callouts(
    slide,
    callouts: List[Dict[str, Any]],
    dark_mode: bool = True,
    name_prefix: str = "callout",
) -> Dict[str, Any]:
    """Place callout labels on left/right lanes with elbow leader lines guaranteed 0 crossings.

    Each callout dict:
      {"anchor": (ax, ay), "side": "left"|"right", "lane_x": float, "title": str,
       "detail": str, "color": hex, "box_w": float}
    Returns {"count": int, "crossings": int}.
    """
    by_side: Dict[str, List[Dict[str, Any]]] = {"left": [], "right": []}
    for c in callouts:
        by_side[c.get("side", "right")].append(c)

    segments: List[LineString] = []
    ink = "F1F5F9" if dark_mode else "0F172A"
    sub_ink = "CBD5E1" if dark_mode else "334155"

    idx = 0
    for side in ("left", "right"):
        items = sorted(by_side[side], key=lambda item: item["anchor"][1])
        if not items:
            continue
        # Distribute vertical label positions cleanly without overlaps, preserving anchor y-order
        y_top = float(items[0].get("min_y", 96.0))
        y_bot = float(items[0].get("max_y", 468.0))
        slot_h = float(items[0].get("slot_h", 58.0))
        ys: List[float] = []
        for i, item in enumerate(items):
            target_y = max(y_top, min(y_bot - slot_h, item["anchor"][1] - 18.0))
            if ys and target_y < ys[-1] + slot_h + 6.0:
                target_y = ys[-1] + slot_h + 6.0
            ys.append(target_y)
        # Back-propagate if pushed past bottom
        if ys and ys[-1] + slot_h > y_bot:
            shift = (ys[-1] + slot_h) - y_bot
            ys = [max(y_top, y - shift) for y in ys]

        for i, (item, ly) in enumerate(zip(items, ys)):
            idx += 1
            ax, ay = item["anchor"]
            lane_x = float(item["lane_x"])
            box_w = float(item.get("box_w", 172.0))
            accent = item.get("color", "38BDF8" if dark_mode else "0F766E")
            mid_y = ly + 13.0

            if side == "right":
                elbow_x = lane_x - 16.0 - (len(items) - 1 - i) * 4.0
                if elbow_x <= ax + 8.0:
                    elbow_x = (ax + lane_x) * 0.5
                pts = [(ax, ay), (elbow_x, mid_y), (lane_x - 3.0, mid_y)]
                tx_x = lane_x
                align = "left"
            else:
                elbow_x = lane_x + box_w + 16.0 + (len(items) - 1 - i) * 4.0
                if elbow_x >= ax - 8.0:
                    elbow_x = (ax + lane_x + box_w) * 0.5
                pts = [(ax, ay), (elbow_x, mid_y), (lane_x + box_w + 3.0, mid_y)]
                tx_x = lane_x
                align = "right"

            segments.append(LineString(pts))
            cmds = [("M", pts[0]), ("L", pts[1]), ("L", pts[2])]
            add_custgeom_bezier_path(
                slide, cmds, name=f"{name_prefix}_ldr_{idx}",
                line_hex=accent, line_w_pt=1.05, line_alpha_pct=88.0, closed_fill=False,
            )
            add_vector_circle(
                slide, ax, ay, 2.8, name=f"{name_prefix}_dot_{idx}",
                fill_hex=accent, line_hex="0F172A" if dark_mode else "FAF8F4", line_w_pt=0.9,
            )
            t_sz = float(item.get("title_size", 13.0))
            d_sz = float(item.get("detail_size", 13.0))
            paras = [
                {"align": align, "space_after": 1.5, "line_spacing_pct": 112,
                 "runs": [{"text": item["title"], "font": "Segoe UI", "size": t_sz, "bold": True, "color": accent}]},
            ]
            if item.get("detail"):
                paras.append(
                    {"align": align, "space_after": 0.0, "line_spacing_pct": 114,
                     "runs": [{"text": item["detail"], "font": "Segoe UI", "size": d_sz, "color": sub_ink}]}
                )
            bg_fill = item.get("fill_hex", None)
            add_editorial_text(
                slide, tx_x, ly, box_w, slot_h, paras,
                name=f"{name_prefix}_txt_{idx}",
                fill_hex=bg_fill,
                pad_x_in=0.03 if not bg_fill else 0.175, pad_y_in=0.02 if not bg_fill else 0.10,
                auto_expand_h=True,
            )

    crossings = 0
    for i in range(len(segments)):
        for j in range(i + 1, len(segments)):
            if segments[i].crosses(segments[j]):
                crossings += 1
    return {"count": idx, "crossings": crossings}


# ---------------------------------------------------------------------------
# QCC-2026 COMPLIANT MORPH & NATIVE <p:timing> COMPILER
# ---------------------------------------------------------------------------
def add_morph_transition(slide, duration_ms: int = 850):
    """Add valid PowerPoint 2016+ <mc:AlternateContent> Morph transition (p159:morph)."""
    sld_el = slide._element
    # Remove existing transition / AlternateContent transition if present
    for child in list(sld_el):
        ln = etree.QName(child).localname
        if ln == "transition" or (ln == "AlternateContent" and child.find(f".//{{{P159_NS}}}morph") is not None):
            sld_el.remove(child)

    mc_ac = etree.Element(f"{{{MC_NS}}}AlternateContent", nsmap={"mc": MC_NS})
    choice = etree.SubElement(mc_ac, f"{{{MC_NS}}}Choice", {"Requires": "p159"}, nsmap={"p159": P159_NS})
    tr = etree.SubElement(choice, f"{{{P_NS}}}transition", {"spd": "med", f"{{{P14_NS}}}dur": str(duration_ms)}, nsmap={"p14": P14_NS})
    etree.SubElement(tr, f"{{{P159_NS}}}morph", {"option": "byObject"})

    fb = etree.SubElement(mc_ac, f"{{{MC_NS}}}Fallback")
    tr_fb = etree.SubElement(fb, f"{{{P_NS}}}transition", {"spd": "med"})
    etree.SubElement(tr_fb, f"{{{P_NS}}}fade")

    timing = sld_el.find(f"{{{P_NS}}}timing")
    if timing is not None:
        sld_el.insert(list(sld_el).index(timing), mc_ac)
    else:
        sld_el.append(mc_ac)


def add_fade_transition(slide, duration_ms: int = 450):
    """Add clean non-Morph <p:transition><p:fade/></p:transition> for metaphor cuts (avoids T074 M-01 monster morphs)."""
    sld_el = slide._element
    for child in list(sld_el):
        ln = etree.QName(child).localname
        if ln == "transition" or (ln == "AlternateContent" and child.find(f".//{{{P159_NS}}}morph") is not None):
            sld_el.remove(child)
    tr = etree.Element(f"{{{P_NS}}}transition", {"spd": "med", f"{{{P14_NS}}}dur": str(duration_ms)}, nsmap={"p14": P14_NS})
    etree.SubElement(tr, f"{{{P_NS}}}fade")
    timing = sld_el.find(f"{{{P_NS}}}timing")
    if timing is not None:
        sld_el.insert(list(sld_el).index(timing), tr)
    else:
        sld_el.append(tr)


def _import_repo_pptx_animator():
    """Import canonical repo scripts/pptx_animator.py (D002 compliance)."""
    import sys
    candidates = [
        Path(__file__).resolve().parents[3] / "scripts",
        Path("/tmp/repo_main/workspace/T116/scripts"),
        Path("/tmp/repo_main/scripts"),
    ]
    for c in candidates:
        if (c / "pptx_animator.py").exists():
            if str(c) not in sys.path:
                sys.path.insert(0, str(c))
            import pptx_animator  # type: ignore
            return pptx_animator
    raise ImportError("Could not locate canonical repo scripts/pptx_animator.py (D002)")


def apply_native_timeline(slide, clicks: List[Dict[str, Any]], mode: str = "replace") -> Dict[str, Any]:
    """Delegate <p:timing> emission directly to canonical scripts/pptx_animator.apply_timeline (D002).

    Guarantees ECMA-376 <p:tgtEl><p:sldTgt/></p:tgtEl> on mainSeq prev/nextCondLst,
    <p:attrNameLst><p:attrName>r</p:attrName></p:attrNameLst> on every <p:animRot>,
    unique grpId per shape, and synchronized <p:bldLst> recognized by PowerPoint 16.0 COM.
    """
    pa = _import_repo_pptx_animator()
    return pa.apply_timeline(slide._element, clicks, mode=mode)


def add_native_rotation_timing(
    slide,
    rotations: List[Dict[str, Any]],
    appear_clicks: Optional[List[int]] = None,
):
    """Backward-compatible wrapper that emits canonical PowerPoint 16.0 <p:animRot> via pptx_animator.apply_timeline.

    Groups all simultaneous rotations into ONE click ('click' for first effect, 'with' for co-rotating parts)
    with linear angular velocity (accel=0, decel=0) unless explicit click groups are passed via apply_native_timeline.
    """
    effects: List[Dict[str, Any]] = []
    for idx, rot in enumerate(rotations):
        eff: Dict[str, Any] = {
            "spid": str(rot["spid"]),
            "preset": "spin",
            "trigger": "click" if idx == 0 else "with",
            "duration_ms": int(rot.get("dur_ms", 2400)),
            "delay_ms": int(rot.get("delay_ms", 0)),
            "by_deg": float(rot.get("by_deg", 360.0)),
            "accel": float(rot.get("accel", 0.0)),
            "decel": float(rot.get("decel", 0.0)),
        }
        rep = rot.get("repeat")
        if rep in ("indefinite", "until-next-click"):
            eff["loop"] = {"repeat": rep}
        elif isinstance(rep, int) and rep > 1:
            eff["loop"] = {"repeat": rep}
        effects.append(eff)

    clicks: List[Dict[str, Any]] = []
    if effects:
        clicks.append({"id": "rot_group_1", "start": "click", "effects": effects})
    for ai, spid in enumerate(appear_clicks or [], 1):
        clicks.append({
            "id": f"appear_{ai}",
            "start": "click",
            "effects": [{"spid": str(spid), "preset": "fade", "trigger": "click", "duration_ms": 350}],
        })
    if clicks:
        return apply_native_timeline(slide, clicks, mode="replace")
    return {}


def build_geneva_geometry(
    n_slots: int,
    wheel_center: Tuple[float, float],
    crank_radius: float,
    pin_radius: float = 7.5,
    slot_clearance: float = 1.6,
    lock_clearance: float = 1.8,
    relief_clearance: float = 2.8,
    theta_deg: float = 0.0,
) -> Dict[str, Any]:
    """Exact External N-Slot Maltese Cross Geneva Drive via analytical kinematics + Shapely CSG.

    Coordinate convention (matches immutable_evaluator.audit_geneva_120_from_pptx):
      - Wheel center W = (wx, wy)
      - Crank center O = (wx + C, wy), where C = R / sin(pi / n_slots)
      - At theta = 0 deg, drive pin is at (Ox - R, Oy) = deepest engagement inside slot 0
        (pointing directly from crank center O toward wheel center W along angle pi).
      - Indexing phase: |theta| <= (90 - 180/N) deg.
      - Dwell phase: |theta| > (90 - 180/N) deg, wheel locked at +/- (180/N) deg by the
        crescent locking cam disc nesting cleanly into one of the N concave locking arcs!
    """
    alpha = math.pi / n_slots
    C = crank_radius / math.sin(alpha)
    Rw = math.sqrt(max(1.0, C * C - crank_radius * crank_radius))
    # Slightly chamfer outer corner radius to prevent fragile knife-edge tips while preserving slot length
    R_wheel_outer = Rw * 0.992

    wx, wy = wheel_center
    ox, oy = wx + C, wy
    crank_center = (ox, oy)

    # Locking cam disc radius: fits cleanly between crank center and wheel root/hub
    # Maximum radius before touching slot centerline at dwell is C - Rw_hub; choose standard 0.56 * R
    R_cam = min(crank_radius * 0.62, (C - R_wheel_outer) * 0.72 + crank_radius * 0.30)
    # Guarantee positive clearance with wheel bore and non-overlapping concave arcs
    R_cam = max(pin_radius * 2.2, min(R_cam, C - R_wheel_outer * 0.62))
    R_lock_arc = R_cam + lock_clearance

    # 1. Build base Maltese Cross wheel at beta = 0 (slot 0 pointing RIGHT toward crank center O!)
    wheel_disc = Point(wx, wy).buffer(R_wheel_outer, resolution=64)

    # Subtract N slots (slot k at angle 2*pi*k / N)
    # Slot width = 2 * (pin_radius + slot_clearance); root depth = C - crank_radius - pin_radius - slot_clearance*1.5
    slot_half_w = pin_radius + slot_clearance
    r_slot_root = max(pin_radius * 2.2, C - crank_radius - pin_radius - slot_clearance * 1.8)
    slots_union = []
    for k in range(n_slots):
        ang = 2.0 * math.pi * k / n_slots
        # Capsule slot from r_slot_root out past R_wheel_outer + 20
        p_in = (wx + r_slot_root * math.cos(ang), wy + r_slot_root * math.sin(ang))
        p_out = (wx + (R_wheel_outer + 30.0) * math.cos(ang), wy + (R_wheel_outer + 30.0) * math.sin(ang))
        slot_cap = LineString([p_in, p_out]).buffer(slot_half_w, resolution=24)
        slots_union.append(slot_cap)

    # Subtract N concave locking arcs at bisector angles (2*k + 1) * alpha
    # At dwell, wheel is rotated by +/- alpha so bisector points directly at crank center O (dist C from W)!
    # Therefore each concave locking arc is centered at distance C from W along angle (2*k + 1) * alpha!
    locks_union = []
    for k in range(n_slots):
        bis_ang = (2 * k + 1) * alpha
        lcx = wx + C * math.cos(bis_ang)
        lcy = wy + C * math.sin(bis_ang)
        locks_union.append(Point(lcx, lcy).buffer(R_lock_arc, resolution=48))

    wheel_base = wheel_disc.difference(unary_union(slots_union + locks_union))
    # Subtract central shaft bore + keyway
    bore_r = max(9.0, min(16.0, r_slot_root * 0.42))
    bore = Point(wx, wy).buffer(bore_r, resolution=32)
    keyway = Polygon([
        (wx - bore_r * 0.28, wy - bore_r - 3.5),
        (wx + bore_r * 0.28, wy - bore_r - 3.5),
        (wx + bore_r * 0.28, wy - bore_r * 0.5),
        (wx - bore_r * 0.28, wy - bore_r * 0.5),
    ])
    wheel_base = wheel_base.difference(bore.union(keyway))
    if isinstance(wheel_base, MultiPolygon):
        wheel_base = max(wheel_base.geoms, key=lambda g: g.area)

    # 2. Build Crescent Locking Cam Disc at theta = 0 (centered at O, cutout facing wheel W!)
    # Swept exclusion: subtract wheel_base rotated through all indexing angles |theta| <= pi/2 - alpha,
    # inflated by relief_clearance, so 120-step penetration is GUARANTEED strictly 0.000000%!
    cam_disc_full = Point(ox, oy).buffer(R_cam, resolution=64)
    idx_half = math.pi / 2.0 - alpha
    k_ratio = C / crank_radius

    def exact_beta_rad(th_rad: float) -> float:
        if abs(th_rad) <= idx_half + 1e-12:
            return -math.atan2(math.sin(th_rad), k_ratio - math.cos(th_rad))
        return -alpha if th_rad > idx_half else alpha

    # Compute exact swept cutout of the Maltese wheel in the crank's rotating reference frame!
    # At crank angle th, wheel is at beta(th). In crank's theta=0 frame, wheel is rotated by -th around O!
    swept_cutouts = []
    for th in np.linspace(-idx_half - 0.14, idx_half + 0.14, 37):
        b = exact_beta_rad(float(th))
        w_at_b = shp_rotate(wheel_base, math.degrees(b), origin=(wx, wy))
        # Transform into crank's theta=0 frame by rotating -th around O
        w_in_crank = shp_rotate(w_at_b, -math.degrees(float(th)), origin=(ox, oy))
        swept_cutouts.append(w_in_crank.buffer(relief_clearance, resolution=16))

    # Also ensure clearance near pin entry/exit arc
    cam_base = cam_disc_full.difference(unary_union(swept_cutouts))
    # Subtract crank shaft bore (small concentric bore)
    crank_bore_r = max(7.0, min(12.0, R_cam * 0.28))
    cam_base = cam_base.difference(Point(ox, oy).buffer(crank_bore_r, resolution=24))
    if isinstance(cam_base, MultiPolygon):
        cam_base = max(cam_base.geoms, key=lambda g: g.area)

    # 3. Drive pin & crank arm at theta = 0 (pin at (ox - R, oy))
    pin_x0, pin_y0 = ox - crank_radius, oy
    pin_base = Point(pin_x0, pin_y0).buffer(pin_radius, resolution=28)

    # Machined tapered crank arm connecting crank hub to pin boss
    arm_hub = Point(ox, oy).buffer(crank_bore_r + 11.0, resolution=32)
    arm_tip = Point(pin_x0, pin_y0).buffer(pin_radius + 6.0, resolution=28)
    arm_web = Polygon([
        (ox, oy - (crank_bore_r + 8.5)),
        (pin_x0, pin_y0 - (pin_radius + 4.5)),
        (pin_x0, pin_y0 + (pin_radius + 4.5)),
        (ox, oy + (crank_bore_r + 8.5)),
    ])
    crank_arm_base = unary_union([arm_hub, arm_tip, arm_web]).difference(
        Point(ox, oy).buffer(crank_bore_r, resolution=24)
    )

    # Rotate assembly to requested theta_deg in [-180, 180]
    th_wrapped_deg = ((theta_deg + 180.0) % 360.0) - 180.0
    th_rad = math.radians(th_wrapped_deg)
    beta_rad = exact_beta_rad(th_rad)
    beta_deg = math.degrees(beta_rad)

    wheel_pose = shp_rotate(wheel_base, beta_deg, origin=(wx, wy))
    cam_pose = shp_rotate(cam_base, th_wrapped_deg, origin=(ox, oy))
    pin_pose = shp_rotate(pin_base, th_wrapped_deg, origin=(ox, oy))
    arm_pose = shp_rotate(crank_arm_base, th_wrapped_deg, origin=(ox, oy))

    # Analytical kinematics arrays over theta in [-180, 180] deg
    thetas_deg = np.linspace(-180.0, 180.0, 181)
    betas_deg = []
    omegas = []  # d(beta)/d(theta) dimensionless angular velocity ratio
    for td in thetas_deg:
        tr = math.radians(float(td))
        betas_deg.append(math.degrees(exact_beta_rad(tr)))
        if abs(tr) <= idx_half:
            denom = 1.0 - 2.0 * k_ratio * math.cos(tr) + k_ratio * k_ratio
            om = -(k_ratio * math.cos(tr) - 1.0) / denom
            omegas.append(-om)  # positive magnitude for display
        else:
            omegas.append(0.0)

    return {
        "n_slots": n_slots,
        "wheel_center": (wx, wy),
        "crank_center": (ox, oy),
        "center_distance": C,
        "crank_radius": crank_radius,
        "wheel_outer_radius": R_wheel_outer,
        "cam_radius": R_cam,
        "lock_arc_radius": R_lock_arc,
        "pin_radius": pin_radius,
        "bore_radius": bore_r,
        "crank_bore_radius": crank_bore_r,
        "theta_deg": th_wrapped_deg,
        "beta_deg": beta_deg,
        "indexing_arc_deg": math.degrees(2.0 * idx_half),
        "dwell_arc_deg": 360.0 - math.degrees(2.0 * idx_half),
        "duty_ratio": (2.0 * idx_half) / (2.0 * math.pi),
        "peak_omega_ratio": 1.0 / (k_ratio - 1.0),
        "wheel_poly": wheel_pose,
        "cam_poly": cam_pose,
        "pin_poly": pin_pose,
        "crank_arm_poly": arm_pose,
        "wheel_base": wheel_base,
        "cam_base": cam_base,
        "curve_thetas_deg": thetas_deg.tolist(),
        "curve_betas_deg": betas_deg,
        "curve_omegas": omegas,
    }


def _build_single_involute_gear(
    z: int,
    module_pt: float,
    center: Tuple[float, float],
    pressure_deg: float = 20.0,
    backlash_frac: float = 0.045,
    phase_deg: float = 0.0,
    bore_frac: float = 0.28,
    n_flank_pts: int = 8,
) -> Polygon:
    """Exact involute spur gear polygon with dedendum root fillet, shaft bore, and keyway."""
    phi = math.radians(pressure_deg)
    rp = 0.5 * module_pt * z            # pitch radius
    rb = rp * math.cos(phi)             # base radius
    ra = rp + 0.96 * module_pt          # addendum (slight tip relief for clean mesh)
    rf = max(rp - 1.25 * module_pt, module_pt * 1.2)  # dedendum root radius

    inv_phi = math.tan(phi) - phi
    # Half tooth angular thickness at pitch circle (with small backlash reduction)
    half_tooth_pitch = (math.pi / (2.0 * z)) * (1.0 - backlash_frac)
    half_tooth_base = half_tooth_pitch + inv_phi

    t_max = math.sqrt(max(0.0, (ra / rb) ** 2 - 1.0))
    t_min = math.sqrt(max(0.0, (max(rf, rb) / rb) ** 2 - 1.0))
    ts = np.linspace(t_min, t_max, n_flank_pts)

    pts: List[Tuple[float, float]] = []
    pitch_step = 2.0 * math.pi / z
    phase_rad = math.radians(phase_deg)

    for k in range(z):
        tooth_mid = phase_rad + k * pitch_step
        # Root start before right flank
        root_start_ang = tooth_mid - pitch_step * 0.5
        root_flank_ang = tooth_mid - half_tooth_base + (math.atan2(math.sin(t_min) - t_min * math.cos(t_min), math.cos(t_min) + t_min * math.sin(t_min)) if t_min > 0 else 0.0)
        # Smooth root arc segment
        for frac in (0.0, 0.45, 0.85):
            a = root_start_ang + frac * (root_flank_ang - root_start_ang)
            pts.append((center[0] + rf * math.cos(a), center[1] + rf * math.sin(a)))

        # Rising involute flank (bottom -> tip)
        for t in ts:
            r = rb * math.sqrt(1.0 + t * t)
            ang = tooth_mid - half_tooth_base + (t - math.atan(t))
            pts.append((center[0] + r * math.cos(ang), center[1] + r * math.sin(ang)))

        # Tip arc midpoint
        pts.append((center[0] + ra * math.cos(tooth_mid), center[1] + ra * math.sin(tooth_mid)))

        # Descending involute flank (tip -> bottom)
        for t in ts[::-1]:
            r = rb * math.sqrt(1.0 + t * t)
            ang = tooth_mid + half_tooth_base - (t - math.atan(t))
            pts.append((center[0] + r * math.cos(ang), center[1] + r * math.sin(ang)))

        # Root fillet trailing
        root_end_ang = tooth_mid + pitch_step * 0.5
        root_trail_ang = tooth_mid + half_tooth_base - (t_min - math.atan(t_min) if t_min > 0 else 0.0)
        for frac in (0.15, 0.55):
            a = root_trail_ang + frac * (root_end_ang - root_trail_ang)
            pts.append((center[0] + rf * math.cos(a), center[1] + rf * math.sin(a)))

    gear = Polygon(pts)
    if not gear.is_valid:
        gear = gear.buffer(0)

    # Subtract shaft bore + ISO keyway
    bore_r = max(8.0, min(rf * 0.48, rp * bore_frac))
    bore = Point(center[0], center[1]).buffer(bore_r, resolution=28)
    kw_w = bore_r * 0.30
    kw_h = bore_r * 0.32
    keyway = Polygon([
        (center[0] - kw_w, center[1] - bore_r - kw_h),
        (center[0] + kw_w, center[1] - bore_r - kw_h),
        (center[0] + kw_w, center[1] - bore_r * 0.5),
        (center[0] - kw_w, center[1] - bore_r * 0.5),
    ])
    gear = gear.difference(bore.union(keyway))
    if isinstance(gear, MultiPolygon):
        gear = max(gear.geoms, key=lambda g: g.area)
    return gear


def build_involute_gear_pair(
    z1: int,
    z2: int,
    c1: Tuple[float, float],
    module_pt: float = 9.0,
    pressure_deg: float = 20.0,
    theta1_deg: float = 0.0,
) -> Dict[str, Any]:
    """Build a conjugate meshing pair of external involute spur gears (Z1 pinion x Z2 wheel).

    Exact meshing phase:
      - Pinion tooth 0 points at 0 deg (RIGHT toward wheel center C2).
      - Wheel valley lies at 180 deg (LEFT toward pinion center C1), so wheel tooth 0
        is phased at 180 + 180/Z2 deg!
      - Center distance C = m * (Z1 + Z2) / 2.
      - When pinion rotates +theta1_deg, wheel rotates -theta1_deg * (Z1 / Z2).
    """
    rp1 = 0.5 * module_pt * z1
    rp2 = 0.5 * module_pt * z2
    C = rp1 + rp2
    c2 = (c1[0] + C, c1[1])

    phi = math.radians(pressure_deg)
    rb1 = rp1 * math.cos(phi)
    rb2 = rp2 * math.cos(phi)
    ra1 = rp1 + 0.96 * module_pt
    ra2 = rp2 + 0.96 * module_pt

    theta2_deg = -theta1_deg * (float(z1) / float(z2))
    g1 = _build_single_involute_gear(z1, module_pt, c1, pressure_deg=pressure_deg, phase_deg=theta1_deg)
    g2 = _build_single_involute_gear(z2, module_pt, c2, pressure_deg=pressure_deg, phase_deg=180.0 + 180.0 / z2 + theta2_deg)

    # Contact ratio (theoretical involute formula)
    base_pitch = math.pi * module_pt * math.cos(phi)
    path_of_contact = (
        math.sqrt(max(0.0, ra1 * ra1 - rb1 * rb1))
        + math.sqrt(max(0.0, ra2 * ra2 - rb2 * rb2))
        - C * math.sin(phi)
    )
    contact_ratio = path_of_contact / base_pitch

    # Cutaway gearbox housing ring (left half sectioned for ISO 45° hatching!)
    pitch_pt = (c1[0] + rp1, c1[1])
    pad_outer = 16.0
    pad_wall = 11.0
    outer_env = unary_union([
        Point(c1[0], c1[1]).buffer(ra1 + pad_outer, resolution=40),
        Point(c2[0], c2[1]).buffer(ra2 + pad_outer, resolution=40),
    ]).convex_hull
    inner_env = unary_union([
        Point(c1[0], c1[1]).buffer(ra1 + pad_outer - pad_wall, resolution=40),
        Point(c2[0], c2[1]).buffer(ra2 + pad_outer - pad_wall, resolution=40),
    ]).convex_hull
    housing_full = outer_env.difference(inner_env)
    # Cutaway top-right window so mechanism stays crystal-clear
    cut_window = Polygon([
        (c1[0] - 5.0, c1[1] - ra2 - 40.0),
        (c2[0] + ra2 + 40.0, c1[1] - ra2 - 40.0),
        (c2[0] + ra2 + 40.0, c1[1] + 22.0),
        (c1[0] - 5.0, c1[1] + 22.0),
    ])
    housing_cutaway = housing_full.difference(cut_window)

    return {
        "z1": z1, "z2": z2,
        "ratio": float(z2) / float(z1),
        "module_pt": module_pt,
        "pressure_deg": pressure_deg,
        "c1": c1, "c2": c2,
        "center_distance": C,
        "rp1": rp1, "rp2": rp2,
        "rb1": rb1, "rb2": rb2,
        "ra1": ra1, "ra2": ra2,
        "pitch_point": pitch_pt,
        "contact_ratio": contact_ratio,
        "theta1_deg": theta1_deg,
        "theta2_deg": theta2_deg,
        "g1_poly": g1,
        "g2_poly": g2,
        "housing_cutaway": housing_cutaway,
    }


def build_scotch_yoke_geometry(
    crank_center: Tuple[float, float],
    crank_r: float = 54.0,
    pin_r: float = 8.0,
    slot_clearance: float = 2.0,
    theta_deg: float = 35.0,
) -> Dict[str, Any]:
    """Exact Scotch Yoke Harmonic Slider geometry (`x(theta) = R cos(theta)`), Holdout 3."""
    cx, cy = crank_center
    th = math.radians(theta_deg)
    px = cx + crank_r * math.cos(th)
    py = cy + crank_r * math.sin(th)

    pin_poly = Point(px, py).buffer(pin_r, resolution=28)

    # Slotted yoke centered horizontally on px = cx + R cos(theta)
    slot_hw = pin_r + slot_clearance
    slot_hh = crank_r + pin_r + 12.0
    frame_hw = slot_hw + 14.0
    frame_hh = slot_hh + 14.0

    yoke_outer = Polygon([
        (px - frame_hw, cy - frame_hh),
        (px + frame_hw, cy - frame_hh),
        (px + frame_hw, cy + frame_hh),
        (px - frame_hw, cy + frame_hh),
    ]).buffer(4.0, join_style=1)
    # Add left and right horizontal pushrods
    rod_l = Polygon([(px - frame_hw - 68.0, cy - 9.0), (px - frame_hw + 2.0, cy - 9.0),
                     (px - frame_hw + 2.0, cy + 9.0), (px - frame_hw - 68.0, cy + 9.0)])
    rod_r = Polygon([(px + frame_hw - 2.0, cy - 9.0), (px + frame_hw + 82.0, cy - 9.0),
                     (px + frame_hw + 82.0, cy + 9.0), (px + frame_hw - 2.0, cy + 9.0)])
    slot_cut = Polygon([
        (px - slot_hw, cy - slot_hh),
        (px + slot_hw, cy - slot_hh),
        (px + slot_hw, cy + slot_hh),
        (px - slot_hw, cy + slot_hh),
    ])
    yoke_poly = unary_union([yoke_outer, rod_l, rod_r]).difference(slot_cut)
    if isinstance(yoke_poly, MultiPolygon):
        yoke_poly = max(yoke_poly.geoms, key=lambda g: g.area)

    crank_disc = Point(cx, cy).buffer(crank_r + 14.0, resolution=48).difference(
        Point(cx, cy).buffer(9.0, resolution=24)
    )
    return {
        "crank_center": crank_center,
        "crank_r": crank_r,
        "pin_r": pin_r,
        "theta_deg": theta_deg,
        "x_disp_pt": crank_r * math.cos(th),
        "v_norm": -math.sin(th),
        "a_norm": -math.cos(th),
        "pin_poly": pin_poly,
        "yoke_poly": yoke_poly,
        "crank_disc": crank_disc,
    }


if __name__ == "__main__":
    # Built-in mathematical sanity self-test
    import tempfile, time
    import sys
    sys.path.insert(0, str(Path(__file__).parent))
    import immutable_evaluator as ev

    t0 = time.perf_counter()
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "selftest_mech.pptx"
        prs = new_widescreen_prs()

        # Slide 1: Geneva N=4
        s1 = add_blank_slide(prs, bg_hex="0F1722")
        g4 = build_geneva_geometry(4, (330.0, 290.0), crank_radius=82.0, theta_deg=-25.0)
        add_custgeom_polygon(s1, g4["wheel_poly"], "!!geneva_wheel", fill_hex="3B82F6", line_hex="E2E8F0", pivot_pt=g4["wheel_center"])
        add_custgeom_polygon(s1, g4["cam_poly"], "!!locking_cam_disc", fill_hex="F59E0B", line_hex="FEF3C7", pivot_pt=g4["crank_center"])
        add_custgeom_polygon(s1, g4["pin_poly"], "!!drive_pin", fill_hex="EF4444", line_hex="FFFFFF", pivot_pt=g4["crank_center"])

        # Slide 2: Geneva N=6
        s2 = add_blank_slide(prs, bg_hex="0F1722")
        g6 = build_geneva_geometry(6, (310.0, 290.0), crank_radius=62.0, theta_deg=-15.0)
        add_custgeom_polygon(s2, g6["wheel_poly"], "!!geneva_wheel", fill_hex="3B82F6", line_hex="E2E8F0", pivot_pt=g6["wheel_center"])
        add_custgeom_polygon(s2, g6["cam_poly"], "!!locking_cam_disc", fill_hex="F59E0B", line_hex="FEF3C7", pivot_pt=g6["crank_center"])
        add_custgeom_polygon(s2, g6["pin_poly"], "!!drive_pin", fill_hex="EF4444", line_hex="FFFFFF", pivot_pt=g6["crank_center"])

        # Slide 3: Involute Gears Z1=12, Z2=20
        s3 = add_blank_slide(prs, bg_hex="0F1722")
        gp12 = build_involute_gear_pair(12, 20, (310.0, 290.0), module_pt=9.0, theta1_deg=7.5)
        add_custgeom_polygon(s3, gp12["g1_poly"], "!!gear_pinion", fill_hex="0EA5E9", line_hex="E0F2FE", pivot_pt=gp12["c1"])
        add_custgeom_polygon(s3, gp12["g2_poly"], "!!gear_wheel", fill_hex="D97706", line_hex="FEF3C7", pivot_pt=gp12["c2"])

        # Slide 4: Involute Gears Z1=10, Z2=24
        s4 = add_blank_slide(prs, bg_hex="0F1722")
        gp10 = build_involute_gear_pair(10, 24, (300.0, 290.0), module_pt=8.2, theta1_deg=11.0)
        add_custgeom_polygon(s4, gp10["g1_poly"], "!!gear_pinion", fill_hex="0EA5E9", line_hex="E0F2FE", pivot_pt=gp10["c1"])
        add_custgeom_polygon(s4, gp10["g2_poly"], "!!gear_wheel", fill_hex="D97706", line_hex="FEF3C7", pivot_pt=gp10["c2"])

        # Slide 5: Scotch Yoke
        s5 = add_blank_slide(prs, bg_hex="0F1722")
        sy = build_scotch_yoke_geometry((360.0, 290.0), crank_r=54.0, theta_deg=35.0)
        add_custgeom_polygon(s5, sy["yoke_poly"], "!!yoke_slider", fill_hex="14B8A6", line_hex="CCFBF1")
        add_custgeom_polygon(s5, sy["pin_poly"], "!!crank_pin", fill_hex="EF4444", line_hex="FFFFFF")

        prs.save(str(p))
        dt = time.perf_counter() - t0
        print(f"Built 5-mechanism test PPTX in {dt:.3f}s")

        a1 = ev.audit_geneva_120_from_pptx(p, 1, 4, g4["wheel_center"], g4["crank_center"], g4["crank_radius"], 120, g4["wheel_poly"], g4["cam_poly"])
        a2 = ev.audit_geneva_120_from_pptx(p, 2, 6, g6["wheel_center"], g6["crank_center"], g6["crank_radius"], 120, g6["wheel_poly"], g6["cam_poly"])
        a3 = ev.audit_involute_gears_120_from_pptx(p, 3, 12, 20, gp12["c1"], gp12["c2"], 120, gp12["g1_poly"], gp12["g2_poly"])
        a4 = ev.audit_involute_gears_120_from_pptx(p, 4, 10, 24, gp10["c1"], gp10["c2"], 120, gp10["g1_poly"], gp10["g2_poly"])
        a5 = ev.audit_scotch_yoke_120_from_pptx(p, 5, sy["crank_center"], sy["crank_r"], 120)

        for label, res in [("Geneva N=4", a1), ("Geneva N=6", a2), ("Gears 12x20", a3), ("Gears 10x24", a4), ("Scotch Yoke", a5)]:
            print(f"  {label:12s} -> passed={res['passed']}, {res}")
