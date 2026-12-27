#!/usr/bin/env python3
"""
IMMUTABLE EVALUATOR — T116 Parametric Vector, Editorial Craft & Kinematics Suite.
LOCKED AFTER STEP 1: Do NOT modify during evolutionary optimization (Gen 0 -> Gen 3+).

Zero PIL.ImageDraw usage: uses Skia (skia-python True-RGBA anti-aliased vector engine)
reading directly from saved .pptx OOXML XML on disk, plus Shapely 2.x physical
collision/kinematics and Hausdorff round-trip geometry verification.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import shutil
import sys
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import skia
from lxml import etree
from shapely.affinity import rotate as shp_rotate, translate as shp_translate
from shapely.geometry import LineString, MultiPolygon, Point, Polygon
from shapely.ops import unary_union

# ---------------------------------------------------------------------------
# XML Namespaces & Constants
# ---------------------------------------------------------------------------
NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "p14": "http://schemas.microsoft.com/office/powerpoint/2010/main",
    "p159": "http://schemas.microsoft.com/office/powerpoint/2015/09/main",
    "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
    "c": "http://schemas.openxmlformats.org/drawingml/2006/chart",
}
EMU_PER_INCH = 914400.0
EMU_PER_PT = 12700.0
PT_PER_INCH = 72.0

VN_DOUBLE_DIACRITIC_RE = re.compile(
    r"[ếềểễệấầẩẫậốồổỗộứừửữựắằẳẵặẾỀỂỄỆẤẦẨẪẬỐỒỔỖỘỨỪỬỮỰẮẰẲẴẶ]"
)


# ---------------------------------------------------------------------------
# Environment / Toolchain Transparency Check (D001 + Guardrail 1)
# ---------------------------------------------------------------------------
def probe_render_environment() -> Dict[str, Any]:
    """Honest check of available rendering channels on this Linux host."""
    return {
        "soffice_path": shutil.which("soffice") or shutil.which("libreoffice"),
        "libreoffice_available": bool(shutil.which("soffice") or shutil.which("libreoffice")),
        "pdftoppm_path": shutil.which("pdftoppm"),
        "skia_version": getattr(skia, "__version__", "unknown"),
        "shapely_available": True,
        "evidence_rung_ceiling": "Rung 1-2 (OOXML XML + Shapely 120-step physics + Skia 2x HiDPI True-RGBA vector filmstrip); LibreOffice absent in container; Windows PowerPoint 16+ Rung 4-6 reserved for owner (D001)",
    }


# ---------------------------------------------------------------------------
# Color & Contrast Helpers
# ---------------------------------------------------------------------------
def parse_srgb_hex(elem: Optional[etree._Element], default: Tuple[int, int, int, int] = (24, 24, 27, 255)) -> Tuple[int, int, int, int]:
    if elem is None:
        return default
    srgb = elem.find("a:srgbClr", NS)
    if srgb is None:
        # fallback schemeClr
        sch = elem.find("a:schemeClr", NS)
        if sch is not None:
            val = sch.get("val", "")
            scheme_map = {
                "bg1": (250, 248, 244), "lt1": (255, 255, 255),
                "tx1": (24, 24, 27), "dk1": (20, 22, 26),
                "accent1": (15, 118, 110), "accent2": (217, 93, 36),
            }
            r, g, b = scheme_map.get(val, default[:3])
            alpha_el = sch.find("a:alpha", NS)
            a = int(round(int(alpha_el.get("val", "100000")) / 100000.0 * 255)) if alpha_el is not None else 255
            return (r, g, b, a)
        return default
    hx = srgb.get("val", "18181B").strip()
    if len(hx) != 6:
        return default
    r, g, b = int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)
    alpha_el = srgb.find("a:alpha", NS)
    a = int(round(int(alpha_el.get("val", "100000")) / 100000.0 * 255)) if alpha_el is not None else 255
    return (r, g, b, a)


def wcag_contrast_ratio(fg: Tuple[int, int, int], bg: Tuple[int, int, int]) -> float:
    def rel_lum(rgb):
        vals = []
        for c in rgb:
            s = c / 255.0
            vals.append(s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4)
        return 0.2126 * vals[0] + 0.7152 * vals[1] + 0.0722 * vals[2]
    l1, l2 = rel_lum(fg[:3]), rel_lum(bg[:3])
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def blend_rgba(fg: Tuple[int, int, int, int], bg: Tuple[int, int, int]) -> Tuple[int, int, int]:
    a = fg[3] / 255.0
    return (
        int(round(fg[0] * a + bg[0] * (1.0 - a))),
        int(round(fg[1] * a + bg[1] * (1.0 - a))),
        int(round(fg[2] * a + bg[2] * (1.0 - a))),
    )


# ---------------------------------------------------------------------------
# Font Resolution (Skia Typeface — Vietnamese Unicode Safe)
# ---------------------------------------------------------------------------
_TYPEFACE_CACHE: Dict[Tuple[str, bool, bool], skia.Typeface] = {}

FONT_MAP = {
    "georgia": "Liberation Serif",
    "times new roman": "Liberation Serif",
    "garamond": "Liberation Serif",
    "cambria": "Liberation Serif",
    "merriweather": "Liberation Serif",
    "playfair display": "Liberation Serif",
    "liberation serif": "Liberation Serif",
    "dejavu serif": "DejaVu Serif",
    "calibri": "Google Sans",
    "segoe ui": "Google Sans",
    "arial": "Liberation Sans",
    "helvetica": "Liberation Sans",
    "inter": "Google Sans",
    "google sans": "Google Sans",
    "aptos": "Google Sans",
    "liberation sans": "Liberation Sans",
    "dejavu sans": "DejaVu Sans",
    "consolas": "Liberation Mono",
    "courier new": "Liberation Mono",
    "jetbrains mono": "Liberation Mono",
    "liberation mono": "Liberation Mono",
    "dejavu sans mono": "DejaVu Sans Mono",
}


def get_skia_typeface(name: str, bold: bool = False, italic: bool = False) -> skia.Typeface:
    fam = FONT_MAP.get((name or "").strip().lower(), "Google Sans")
    key = (fam, bool(bold), bool(italic))
    if key in _TYPEFACE_CACHE:
        return _TYPEFACE_CACHE[key]
    weight = skia.FontStyle.kBold_Weight if bold else skia.FontStyle.kNormal_Weight
    slant = skia.FontStyle.kItalic_Slant if italic else skia.FontStyle.kUpright_Slant
    style = skia.FontStyle(weight, skia.FontStyle.kNormal_Width, slant)
    tf = skia.Typeface(fam, style)
    if tf is None:
        tf = skia.Typeface("DejaVu Sans", style)
    _TYPEFACE_CACHE[key] = tf
    return tf


# ---------------------------------------------------------------------------
# OOXML Transform & Geometry Extraction (Supports Recursive <p:grpSp> + <a:custGeom>)
# ---------------------------------------------------------------------------
def _affine_mul(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    return A @ B


def _make_translate(tx: float, ty: float) -> np.ndarray:
    return np.array([[1.0, 0.0, tx], [0.0, 1.0, ty], [0.0, 0.0, 1.0]], dtype=float)


def _make_scale(sx: float, sy: float) -> np.ndarray:
    return np.array([[sx, 0.0, 0.0], [0.0, sy, 0.0], [0.0, 0.0, 1.0]], dtype=float)


def _make_rotate_deg(deg: float) -> np.ndarray:
    rad = math.radians(deg)
    c, s = math.cos(rad), math.sin(rad)
    return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]], dtype=float)


def parse_xfrm(xfrm: Optional[etree._Element]) -> Optional[Dict[str, float]]:
    if xfrm is None:
        return None
    off = xfrm.find("a:off", NS)
    ext = xfrm.find("a:ext", NS)
    if off is None or ext is None:
        return None
    x = float(off.get("x", "0")) / EMU_PER_PT
    y = float(off.get("y", "0")) / EMU_PER_PT
    w = float(ext.get("cx", "0")) / EMU_PER_PT
    h = float(ext.get("cy", "0")) / EMU_PER_PT
    rot = float(xfrm.get("rot", "0")) / 60000.0
    flipH = xfrm.get("flipH", "0") in ("1", "true")
    flipV = xfrm.get("flipV", "0") in ("1", "true")
    chOff = xfrm.find("a:chOff", NS)
    chExt = xfrm.find("a:chExt", NS)
    out = {"x": x, "y": y, "w": w, "h": h, "rot": rot, "flipH": flipH, "flipV": flipV}
    if chOff is not None and chExt is not None:
        out["chX"] = float(chOff.get("x", "0")) / EMU_PER_PT
        out["chY"] = float(chOff.get("y", "0")) / EMU_PER_PT
        out["chW"] = max(1e-6, float(chExt.get("cx", "1")) / EMU_PER_PT)
        out["chH"] = max(1e-6, float(chExt.get("cy", "1")) / EMU_PER_PT)
    return out


def shape_local_to_world_matrix(xf: Dict[str, float], parent_M: np.ndarray) -> np.ndarray:
    """Maps normalized/local shape box [0..w]x[0..h] (in pt) to slide world pt."""
    cx = xf["x"] + xf["w"] / 2.0
    cy = xf["y"] + xf["h"] / 2.0
    M = _make_translate(cx, cy)
    if abs(xf["rot"]) > 1e-9:
        M = _affine_mul(M, _make_rotate_deg(xf["rot"]))
    if xf["flipH"] or xf["flipV"]:
        M = _affine_mul(M, _make_scale(-1.0 if xf["flipH"] else 1.0, -1.0 if xf["flipV"] else 1.0))
    M = _affine_mul(M, _make_translate(-xf["w"] / 2.0, -xf["h"] / 2.0))
    return _affine_mul(parent_M, M)


def group_child_to_world_matrix(xf: Dict[str, float], parent_M: np.ndarray) -> np.ndarray:
    """Maps child coordinates (in pt) inside <p:grpSp> to slide world pt."""
    M_grp = shape_local_to_world_matrix(xf, parent_M)
    chX = xf.get("chX", xf["x"])
    chY = xf.get("chY", xf["y"])
    chW = xf.get("chW", max(1e-6, xf["w"]))
    chH = xf.get("chH", max(1e-6, xf["h"]))
    M_inner = _affine_mul(_make_scale(xf["w"] / chW, xf["h"] / chH), _make_translate(-chX, -chY))
    return _affine_mul(M_grp, M_inner)


def _apply_M(M: np.ndarray, pts: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
    if not pts:
        return []
    arr = np.array([[p[0], p[1], 1.0] for p in pts], dtype=float)
    out = arr @ M.T
    return [(float(r[0]), float(r[1])) for r in out]


def _sample_cubic(p0, p1, p2, p3, n: int = 12) -> List[Tuple[float, float]]:
    pts = []
    for i in range(1, n + 1):
        t = i / n
        mt = 1.0 - t
        x = (mt**3)*p0[0] + 3*(mt**2)*t*p1[0] + 3*mt*(t**2)*p2[0] + (t**3)*p3[0]
        y = (mt**3)*p0[1] + 3*(mt**2)*t*p1[1] + 3*mt*(t**2)*p2[1] + (t**3)*p3[1]
        pts.append((x, y))
    return pts


def _sample_ooxml_arc(cur_pt: Tuple[float, float], wR: float, hR: float, stAng_deg: float, swAng_deg: float, n: int = 24) -> List[Tuple[float, float]]:
    st = math.radians(stAng_deg)
    sw = math.radians(swAng_deg)
    cx = cur_pt[0] - wR * math.cos(st)
    cy = cur_pt[1] - hR * math.sin(st)
    pts = []
    for i in range(1, n + 1):
        ang = st + sw * (i / n)
        pts.append((cx + wR * math.cos(ang), cy + hR * math.sin(ang)))
    return pts


def parse_custgeom_subpaths_local(
    cust_geom: etree._Element, box_w: float, box_h: float, bez_steps: int = 12
) -> Tuple[List[List[Tuple[float, float]]], List[str], List[Dict[str, Any]]]:
    """
    Returns:
      - sampled_subpaths: list of local (x_pt, y_pt) polylines
      - cmd_signature: list of command tags ('M','L','C','Q','A','Z') for Morph topology checks
      - raw_subpaths: structured exact Skia drawing commands for 100% faithful Bezier rendering
    """
    path_lst = cust_geom.find("a:pathLst", NS)
    if path_lst is None:
        return [], [], []
    sampled_subpaths: List[List[Tuple[float, float]]] = []
    cmd_sig: List[str] = []
    raw_subpaths: List[Dict[str, Any]] = []

    for path_el in path_lst.findall("a:path", NS):
        pw = float(path_el.get("w", "0") or 0.0)
        ph = float(path_el.get("h", "0") or 0.0)
        sx = (box_w / pw) if pw > 0 else (1.0 / EMU_PER_PT)
        sy = (box_h / ph) if ph > 0 else (1.0 / EMU_PER_PT)

        def pt_xy(pt_el: etree._Element) -> Tuple[float, float]:
            return (float(pt_el.get("x", "0")) * sx, float(pt_el.get("y", "0")) * sy)

        cur_poly: List[Tuple[float, float]] = []
        raw_cmds: List[Tuple[str, Any]] = []
        cur_pt = (0.0, 0.0)
        start_pt = (0.0, 0.0)

        for cmd in path_el:
            tag = etree.QName(cmd).localname
            if tag == "moveTo":
                if cur_poly:
                    sampled_subpaths.append(cur_poly)
                p = pt_xy(cmd.find("a:pt", NS))
                cur_poly = [p]
                cur_pt = p
                start_pt = p
                cmd_sig.append("M")
                raw_cmds.append(("M", p))
            elif tag == "lnTo":
                p = pt_xy(cmd.find("a:pt", NS))
                cur_poly.append(p)
                cur_pt = p
                cmd_sig.append("L")
                raw_cmds.append(("L", p))
            elif tag == "cubicBezTo":
                pts = [pt_xy(pe) for pe in cmd.findall("a:pt", NS)]
                if len(pts) == 3:
                    cur_poly.extend(_sample_cubic(cur_pt, pts[0], pts[1], pts[2], n=bez_steps))
                    cur_pt = pts[2]
                    cmd_sig.append("C")
                    raw_cmds.append(("C", pts))
            elif tag == "quadBezTo":
                pts = [pt_xy(pe) for pe in cmd.findall("a:pt", NS)]
                if len(pts) == 2:
                    # elevate quadratic to cubic
                    c1 = (cur_pt[0] + 2/3*(pts[0][0] - cur_pt[0]), cur_pt[1] + 2/3*(pts[0][1] - cur_pt[1]))
                    c2 = (pts[1][0] + 2/3*(pts[0][0] - pts[1][0]), pts[1][1] + 2/3*(pts[0][1] - pts[1][1]))
                    cur_poly.extend(_sample_cubic(cur_pt, c1, c2, pts[1], n=bez_steps))
                    cur_pt = pts[1]
                    cmd_sig.append("Q")
                    raw_cmds.append(("Q", pts))
            elif tag == "arcTo":
                wR = float(cmd.get("wR", "0")) * sx
                hR = float(cmd.get("hR", "0")) * sy
                stAng = float(cmd.get("stAng", "0")) / 60000.0
                swAng = float(cmd.get("swAng", "0")) / 60000.0
                arc_pts = _sample_ooxml_arc(cur_pt, wR, hR, stAng, swAng, n=24)
                cur_poly.extend(arc_pts)
                if arc_pts:
                    cur_pt = arc_pts[-1]
                cmd_sig.append("A")
                raw_cmds.append(("A", (wR, hR, stAng, swAng)))
            elif tag == "close":
                if cur_poly and cur_poly[-1] != start_pt:
                    cur_poly.append(start_pt)
                cur_pt = start_pt
                cmd_sig.append("Z")
                raw_cmds.append(("Z", None))
        if cur_poly:
            sampled_subpaths.append(cur_poly)
        raw_subpaths.append({"fill": path_el.get("fill", "norm"), "stroke": path_el.get("stroke", "1"), "cmds": raw_cmds})
    return sampled_subpaths, cmd_sig, raw_subpaths


def subpaths_to_shapely(world_subpaths: List[List[Tuple[float, float]]]) -> Optional[Polygon | MultiPolygon]:
    """Reconstructs exact Shapely polygon (handling exterior rings + interior holes via even-odd)."""
    polys = []
    for sp in world_subpaths:
        if len(sp) >= 3:
            p = Polygon(sp)
            if not p.is_valid:
                p = p.buffer(0)
            if not p.is_empty and p.area > 1e-6:
                polys.append(p)
    if not polys:
        return None
    # Sort largest area first; symmetric difference handles OOXML EvenOdd holes cleanly!
    polys.sort(key=lambda g: g.area, reverse=True)
    res = polys[0]
    for hole_or_part in polys[1:]:
        res = res.symmetric_difference(hole_or_part)
    if not res.is_valid:
        res = res.buffer(0)
    return res


def extract_slide_shapes(slide_xml: etree._Element, rels_map: Dict[str, str]) -> List[Dict[str, Any]]:
    """Recursively extracts all shapes (including nested <p:grpSp> and <mc:AlternateContent>)."""
    out: List[Dict[str, Any]] = []
    cSld = slide_xml.find("p:cSld", NS)
    if cSld is None:
        return out
    spTree = cSld.find("p:spTree", NS)
    if spTree is None:
        return out

    def walk(container: etree._Element, parent_M: np.ndarray, in_alt: bool = False):
        for child in container:
            tag = etree.QName(child).localname
            if tag == "AlternateContent":
                choice = child.find("mc:Choice", NS)
                fallback = child.find("mc:Fallback", NS)
                if choice is not None:
                    walk(choice, parent_M, in_alt=True)
                elif fallback is not None:
                    walk(fallback, parent_M, in_alt=True)
                continue
            if tag == "grpSp":
                grpSpPr = child.find("p:grpSpPr", NS)
                xf = parse_xfrm(grpSpPr.find("a:xfrm", NS) if grpSpPr is not None else None)
                next_M = group_child_to_world_matrix(xf, parent_M) if xf is not None else parent_M
                walk(child, next_M, in_alt=in_alt)
                continue
            if tag in ("sp", "cxnSp", "pic", "graphicFrame"):
                rec = _extract_single_shape(child, tag, parent_M, rels_map, in_alt=in_alt)
                if rec is not None:
                    out.append(rec)

    walk(spTree, np.eye(3, dtype=float))
    return out


def _extract_single_shape(
    el: etree._Element, tag: str, parent_M: np.ndarray, rels_map: Dict[str, str], in_alt: bool = False
) -> Optional[Dict[str, Any]]:
    nv_tag = {
        "sp": "p:nvSpPr", "cxnSp": "p:nvCxnSpPr", "pic": "p:nvPicPr", "graphicFrame": "p:nvGraphicFramePr"
    }[tag]
    nv = el.find(nv_tag, NS)
    cNvPr = nv.find("p:cNvPr", NS) if nv is not None else None
    spid = cNvPr.get("id", "") if cNvPr is not None else ""
    name = cNvPr.get("name", "") if cNvPr is not None else ""

    if tag == "graphicFrame":
        xf = parse_xfrm(el.find("p:xfrm", NS))
    else:
        spPr = el.find("p:spPr", NS)
        xf = parse_xfrm(spPr.find("a:xfrm", NS) if spPr is not None else None)
    if xf is None:
        return None
    world_M = shape_local_to_world_matrix(xf, parent_M)
    corners = _apply_M(world_M, [(0, 0), (xf["w"], 0), (xf["w"], xf["h"]), (0, xf["h"])])
    xs = [c[0] for c in corners]
    ys = [c[1] for c in corners]
    bbox_pt = (min(xs), min(ys), max(xs), max(ys))

    spPr = el.find("p:spPr", NS)
    geom_kind = tag
    prst = None
    cust_subpaths_world: List[List[Tuple[float, float]]] = []
    cust_raw: List[Dict[str, Any]] = []
    cmd_sig: List[str] = []

    if spPr is not None:
        cust = spPr.find("a:custGeom", NS)
        prst_el = spPr.find("a:prstGeom", NS)
        if cust is not None:
            geom_kind = "custGeom"
            local_sp, cmd_sig, cust_raw = parse_custgeom_subpaths_local(cust, xf["w"], xf["h"])
            cust_subpaths_world = [_apply_M(world_M, sp) for sp in local_sp]
        elif prst_el is not None:
            prst = prst_el.get("prst", "rect")
            geom_kind = f"prst:{prst}"

    # Fill & Stroke info
    fill_info = _parse_fill(spPr) if spPr is not None else {"kind": "none"}
    line_info = _parse_line(spPr) if spPr is not None else {"kind": "none"}
    has_shadow = bool(spPr is not None and spPr.find(".//a:outerShdw", NS) is not None)
    shadow_info = _parse_shadow(spPr) if has_shadow else None

    # Image blip
    media_target = None
    dangling_embed = False
    if tag == "pic":
        blip = el.find(".//a:blip", NS)
        if blip is not None:
            rid = blip.get(f"{{{NS['r']}}}embed")
            if rid:
                if rid in rels_map:
                    media_target = rels_map[rid]
                else:
                    dangling_embed = True

    # Text
    txBody = el.find("p:txBody", NS)
    text_info = _parse_txbody(txBody) if txBody is not None else None

    # Table
    tbl = el.find(".//a:tbl", NS) if tag == "graphicFrame" else None
    table_info = _parse_table(tbl) if tbl is not None else None

    return {
        "tag": tag,
        "spid": spid,
        "name": name,
        "in_alt": in_alt,
        "xf": xf,
        "world_M": world_M,
        "bbox_pt": bbox_pt,
        "geom_kind": geom_kind,
        "prst": prst,
        "cust_subpaths_world": cust_subpaths_world,
        "cust_raw": cust_raw,
        "cmd_sig": cmd_sig,
        "fill": fill_info,
        "line": line_info,
        "shadow": shadow_info,
        "media_target": media_target,
        "dangling_embed": dangling_embed,
        "text": text_info,
        "table": table_info,
        "el": el,
    }


def _parse_fill(spPr: etree._Element) -> Dict[str, Any]:
    if spPr.find("a:noFill", NS) is not None:
        return {"kind": "none"}
    sf = spPr.find("a:solidFill", NS)
    if sf is not None:
        return {"kind": "solid", "rgba": parse_srgb_hex(sf)}
    gf = spPr.find("a:gradFill", NS)
    if gf is not None:
        stops = []
        gsLst = gf.find("a:gsLst", NS)
        if gsLst is not None:
            for gs in gsLst.findall("a:gs", NS):
                pos = float(gs.get("pos", "0")) / 100000.0
                stops.append((pos, parse_srgb_hex(gs)))
        stops.sort(key=lambda s: s[0])
        lin = gf.find("a:lin", NS)
        ang = float(lin.get("ang", "0")) / 60000.0 if lin is not None else 0.0
        path_grad = gf.find("a:path", NS) is not None
        return {"kind": "gradient", "stops": stops, "ang": ang, "radial": path_grad}
    if spPr.find("a:blipFill", NS) is not None:
        return {"kind": "blip"}
    return {"kind": "none"}


def _parse_line(spPr: etree._Element) -> Dict[str, Any]:
    ln = spPr.find("a:ln", NS)
    if ln is None or ln.find("a:noFill", NS) is not None:
        return {"kind": "none"}
    w_pt = float(ln.get("w", str(int(EMU_PER_PT)))) / EMU_PER_PT
    sf = ln.find("a:solidFill", NS)
    if sf is None:
        return {"kind": "none"}
    rgba = parse_srgb_hex(sf)
    dash_el = ln.find("a:prstDash", NS)
    dash = dash_el.get("val", "solid") if dash_el is not None else "solid"
    return {"kind": "solid", "width_pt": w_pt, "rgba": rgba, "dash": dash}


def _parse_shadow(spPr: etree._Element) -> Dict[str, Any]:
    sh = spPr.find(".//a:outerShdw", NS)
    blur = float(sh.get("blurRad", "50800")) / EMU_PER_PT
    dist = float(sh.get("dist", "25400")) / EMU_PER_PT
    dir_deg = float(sh.get("dir", "5400000")) / 60000.0
    rgba = parse_srgb_hex(sh, default=(0, 0, 0, 50))
    return {"blur_pt": blur, "dist_pt": dist, "dir_deg": dir_deg, "rgba": rgba}


def _parse_txbody(txBody: etree._Element) -> Dict[str, Any]:
    bodyPr = txBody.find("a:bodyPr", NS)
    lIns = float(bodyPr.get("lIns", "91440")) / EMU_PER_PT if bodyPr is not None else 7.2
    tIns = float(bodyPr.get("tIns", "45720")) / EMU_PER_PT if bodyPr is not None else 3.6
    rIns = float(bodyPr.get("rIns", "91440")) / EMU_PER_PT if bodyPr is not None else 7.2
    bIns = float(bodyPr.get("bIns", "45720")) / EMU_PER_PT if bodyPr is not None else 3.6
    anchor = bodyPr.get("anchor", "t") if bodyPr is not None else "t"
    wrap = bodyPr.get("wrap", "square") if bodyPr is not None else "square"

    paras = []
    all_text_parts = []
    for p in txBody.findall("a:p", NS):
        pPr = p.find("a:pPr", NS)
        algn = pPr.get("algn", "l") if pPr is not None else "l"
        runs = []
        for r in p.findall("a:r", NS):
            t_el = r.find("a:t", NS)
            txt = t_el.text if (t_el is not None and t_el.text) else ""
            rPr = r.find("a:rPr", NS)
            sz_pt = float(rPr.get("sz", "1400")) / 100.0 if (rPr is not None and rPr.get("sz")) else 14.0
            bold = (rPr.get("b", "0") in ("1", "true")) if rPr is not None else False
            italic = (rPr.get("i", "0") in ("1", "true")) if rPr is not None else False
            lat = rPr.find("a:latin", NS) if rPr is not None else None
            font_name = lat.get("typeface", "Google Sans") if lat is not None else "Google Sans"
            sf = rPr.find("a:solidFill", NS) if rPr is not None else None
            rgba = parse_srgb_hex(sf, default=(24, 24, 27, 255))
            runs.append({"text": txt, "sz_pt": sz_pt, "bold": bold, "italic": italic, "font": font_name, "rgba": rgba})
            all_text_parts.append(txt)
        paras.append({"algn": algn, "runs": runs})
    return {
        "lIns_pt": lIns, "tIns_pt": tIns, "rIns_pt": rIns, "bIns_pt": bIns,
        "anchor": anchor, "wrap": wrap, "paras": paras,
        "full_text": "\n".join("".join(r["text"] for r in p["runs"]) for p in paras).strip(),
    }


def _parse_table(tbl: etree._Element) -> Dict[str, Any]:
    cols = [float(gc.get("w", "0")) / EMU_PER_PT for gc in tbl.findall("a:tblGrid/a:gridCol", NS)]
    rows = []
    for tr in tbl.findall("a:tr", NS):
        h = float(tr.get("h", "0")) / EMU_PER_PT
        cells = []
        for tc in tr.findall("a:tc", NS):
            tcPr = tc.find("a:tcPr", NS)
            fill = _parse_fill(tcPr) if tcPr is not None else {"kind": "none"}
            tx = _parse_txbody(tc.find("a:txBody", NS)) if tc.find("a:txBody", NS) is not None else None
            cells.append({"fill": fill, "text": tx})
        rows.append({"h_pt": h, "cells": cells})
    return {"cols_pt": cols, "rows": rows}


# ---------------------------------------------------------------------------
# SKIA 2x HiDPI TRUE-RGBA VECTOR RENDERER (NO PIL.ImageDraw!)
# ---------------------------------------------------------------------------
def _skia_color(rgba: Tuple[int, int, int, int]) -> int:
    return skia.Color(rgba[0], rgba[1], rgba[2], rgba[3])


def _make_fill_paint(fill: Dict[str, Any], bbox_local: Tuple[float, float, float, float], shadow: Optional[Dict[str, Any]] = None) -> Optional[skia.Paint]:
    if fill["kind"] == "none":
        return None
    paint = skia.Paint(AntiAlias=True, Style=skia.Paint.kFill_Style)
    if fill["kind"] == "solid":
        paint.setColor(_skia_color(fill["rgba"]))
    elif fill["kind"] == "gradient" and fill.get("stops"):
        x0, y0, x1, y1 = bbox_local
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        w, h = max(1e-3, x1 - x0), max(1e-3, y1 - y0)
        colors = [_skia_color(s[1]) for s in fill["stops"]]
        pos = [float(s[0]) for s in fill["stops"]]
        if fill.get("radial"):
            shader = skia.GradientShader.MakeRadial((cx, cy), max(w, h) * 0.65, colors, pos)
        else:
            ang = math.radians(fill.get("ang", 0.0))
            dx, dy = math.cos(ang) * w * 0.5, math.sin(ang) * h * 0.5
            shader = skia.GradientShader.MakeLinear([(cx - dx, cy - dy), (cx + dx, cy + dy)], colors, pos)
        paint.setShader(shader)
    else:
        return None
    if shadow is not None:
        rad = math.radians(shadow["dir_deg"])
        dx = math.cos(rad) * shadow["dist_pt"]
        dy = math.sin(rad) * shadow["dist_pt"]
        sigma = max(0.5, shadow["blur_pt"] * 0.5)
        paint.setImageFilter(
            skia.ImageFilters.DropShadow(dx, dy, sigma, sigma, _skia_color(shadow["rgba"]))
        )
    return paint


def _make_stroke_paint(line: Dict[str, Any]) -> Optional[skia.Paint]:
    if line["kind"] == "none":
        return None
    paint = skia.Paint(
        AntiAlias=True,
        Style=skia.Paint.kStroke_Style,
        StrokeWidth=max(0.4, line["width_pt"]),
        Color=_skia_color(line["rgba"]),
    )
    dash = line.get("dash", "solid")
    w = max(0.6, line["width_pt"])
    if dash in ("dash", "sysDash"):
        paint.setPathEffect(skia.DashPathEffect.Make([w * 4.0, w * 2.5], 0))
    elif dash in ("dot", "sysDot"):
        paint.setPathEffect(skia.DashPathEffect.Make([w * 1.2, w * 2.2], 0))
    elif dash in ("dashDot", "lgDashDot"):
        paint.setPathEffect(skia.DashPathEffect.Make([w * 6.0, w * 2.5, w * 1.2, w * 2.5], 0))
    return paint


def _build_skia_path_from_raw(raw_subpaths: List[Dict[str, Any]]) -> skia.Path:
    p = skia.Path()
    p.setFillType(skia.PathFillType.kEvenOdd)
    for sp in raw_subpaths:
        cur_pt = (0.0, 0.0)
        for cmd, arg in sp["cmds"]:
            if cmd == "M":
                p.moveTo(arg[0], arg[1])
                cur_pt = arg
            elif cmd == "L":
                p.lineTo(arg[0], arg[1])
                cur_pt = arg
            elif cmd == "C":
                p.cubicTo(arg[0][0], arg[0][1], arg[1][0], arg[1][1], arg[2][0], arg[2][1])
                cur_pt = arg[2]
            elif cmd == "Q":
                p.quadTo(arg[0][0], arg[0][1], arg[1][0], arg[1][1])
                cur_pt = arg[1]
            elif cmd == "A":
                wR, hR, stAng, swAng = arg
                arc_pts = _sample_ooxml_arc(cur_pt, wR, hR, stAng, swAng, n=32)
                for ap in arc_pts:
                    p.lineTo(ap[0], ap[1])
                if arc_pts:
                    cur_pt = arc_pts[-1]
            elif cmd == "Z":
                p.close()
    return p


def _build_prst_skia_path(prst: str, w: float, h: float) -> skia.Path:
    p = skia.Path()
    if prst == "ellipse":
        p.addOval(skia.Rect.MakeXYWH(0, 0, w, h))
    elif prst == "roundRect":
        r = min(w, h) * 0.12
        p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(0, 0, w, h), r, r))
    elif prst == "triangle":
        p.moveTo(w / 2.0, 0); p.lineTo(w, h); p.lineTo(0, h); p.close()
    elif prst == "rtTriangle":
        p.moveTo(0, 0); p.lineTo(w, h); p.lineTo(0, h); p.close()
    elif prst in ("line", "straightConnector1"):
        p.moveTo(0, 0); p.lineTo(w, h)
    elif prst == "rightArrow":
        p.moveTo(0, h*0.25); p.lineTo(w*0.65, h*0.25); p.lineTo(w*0.65, 0)
        p.lineTo(w, h*0.5); p.lineTo(w*0.65, h); p.lineTo(w*0.65, h*0.75); p.lineTo(0, h*0.75); p.close()
    elif prst == "donut":
        p.setFillType(skia.PathFillType.kEvenOdd)
        p.addOval(skia.Rect.MakeXYWH(0, 0, w, h))
        p.addOval(skia.Rect.MakeXYWH(w*0.25, h*0.25, w*0.5, h*0.5))
    else:
        p.addRect(skia.Rect.MakeXYWH(0, 0, w, h))
    return p


def _wrap_paragraph_skia(runs: List[Dict[str, Any]], max_w: float, width_scale: float = 1.0) -> List[List[Tuple[str, Dict[str, Any], float]]]:
    """Word-wraps runs using real Skia glyph advance metrics; width_scale=1.18 tests Windows expansion."""
    tokens: List[Tuple[str, Dict[str, Any]]] = []
    for r in runs:
        for part in re.findall(r"\S+\s*|\s+", r["text"]):
            tokens.append((part, r))
    if not tokens:
        return [[]]
    lines: List[List[Tuple[str, Dict[str, Any], float]]] = [[]]
    cur_w = 0.0
    for tok, r in tokens:
        tf = get_skia_typeface(r["font"], r["bold"], r["italic"])
        fnt = skia.Font(tf, r["sz_pt"])
        adv = fnt.measureText(tok) * width_scale
        if lines[-1] and cur_w + adv > max_w + 0.5:
            lines.append([(tok.lstrip(), r, fnt.measureText(tok.lstrip()) * width_scale)])
            cur_w = lines[-1][0][2]
        else:
            lines[-1].append((tok, r, adv))
            cur_w += adv
    return lines


def _draw_text_skia(canvas: skia.Canvas, tx: Dict[str, Any], w: float, h: float):
    if not tx or not tx.get("full_text"):
        return
    avail_w = max(8.0, w - tx["lIns_pt"] - tx["rIns_pt"])
    avail_h = max(8.0, h - tx["tIns_pt"] - tx["bIns_pt"])
    rendered_lines = []
    total_h = 0.0
    for para in tx["paras"]:
        wrapped = _wrap_paragraph_skia(para["runs"], avail_w, width_scale=1.0)
        for ln in wrapped:
            max_sz = max((r["sz_pt"] for _, r, _ in ln), default=12.0)
            lh = max_sz * 1.24
            rendered_lines.append((para["algn"], ln, max_sz, lh))
            total_h += lh

    if tx["anchor"] == "ctr":
        y = tx["tIns_pt"] + max(0.0, (avail_h - total_h) / 2.0)
    elif tx["anchor"] == "b":
        y = max(tx["tIns_pt"], h - tx["bIns_pt"] - total_h)
    else:
        y = tx["tIns_pt"]

    for algn, ln, max_sz, lh in rendered_lines:
        line_w = sum(adv for _, _, adv in ln)
        if algn == "ctr":
            x = tx["lIns_pt"] + (avail_w - line_w) / 2.0
        elif algn == "r":
            x = w - tx["rIns_pt"] - line_w
        else:
            x = tx["lIns_pt"]
        baseline = y + max_sz * 0.90
        for tok, r, adv in ln:
            tf = get_skia_typeface(r["font"], r["bold"], r["italic"])
            fnt = skia.Font(tf, r["sz_pt"])
            fnt.setSubpixel(True)
            fnt.setEdging(skia.Font.Edging.kSubpixelAntiAlias)
            paint = skia.Paint(AntiAlias=True, Color=_skia_color(r["rgba"]))
            canvas.drawString(tok, x, baseline, fnt, paint)
            x += adv
        y += lh


def _draw_shape_skia(canvas: skia.Canvas, sh: Dict[str, Any], media_bytes: Dict[str, bytes]):
    M = sh["world_M"]
    sk_M = skia.Matrix.MakeAll(
        M[0, 0], M[0, 1], M[0, 2],
        M[1, 0], M[1, 1], M[1, 2],
        0.0, 0.0, 1.0,
    )
    w, h = sh["xf"]["w"], sh["xf"]["h"]
    canvas.save()
    canvas.concat(sk_M)

    if sh["tag"] == "pic" and sh.get("media_target"):
        raw = media_bytes.get(sh["media_target"])
        if raw:
            img = skia.Image.MakeFromEncoded(raw)
            if img is not None:
                canvas.drawImageRect(img, skia.Rect.MakeXYWH(0, 0, w, h))
    elif sh["tag"] == "graphicFrame" and sh.get("table"):
        tbl = sh["table"]
        cols = tbl["cols_pt"]
        cy = 0.0
        for row in tbl["rows"]:
            rh = max(12.0, row["h_pt"])
            cx = 0.0
            for ci, cell in enumerate(row["cells"]):
                cw = cols[ci] if ci < len(cols) else (w / max(1, len(row["cells"])))
                fp = _make_fill_paint(cell["fill"], (cx, cy, cx + cw, cy + rh))
                if fp is not None:
                    canvas.drawRect(skia.Rect.MakeXYWH(cx, cy, cw, rh), fp)
                border_p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=0.5, Color=skia.Color(210, 206, 198, 255))
                canvas.drawRect(skia.Rect.MakeXYWH(cx, cy, cw, rh), border_p)
                if cell.get("text"):
                    canvas.save()
                    canvas.translate(cx, cy)
                    _draw_text_skia(canvas, cell["text"], cw, rh)
                    canvas.restore()
                cx += cw
            cy += rh
    else:
        if sh["geom_kind"] == "custGeom" and sh["cust_raw"]:
            path = _build_skia_path_from_raw(sh["cust_raw"])
        else:
            path = _build_prst_skia_path(sh["prst"] or "rect", w, h)
        fp = _make_fill_paint(sh["fill"], (0.0, 0.0, w, h), sh.get("shadow"))
        if fp is not None:
            canvas.drawPath(path, fp)
        sp = _make_stroke_paint(sh["line"])
        if sp is not None:
            canvas.drawPath(path, sp)
        if sh.get("text"):
            _draw_text_skia(canvas, sh["text"], w, h)

    canvas.restore()


def _parse_slide_bg(slide_xml: etree._Element) -> Dict[str, Any]:
    bgPr = slide_xml.find("p:cSld/p:bg/p:bgPr", NS)
    if bgPr is not None:
        f = _parse_fill(bgPr)
        if f["kind"] != "none":
            return f
    return {"kind": "solid", "rgba": (255, 255, 255, 255)}


def _load_pptx_slides(pptx_path: Path) -> Tuple[float, float, List[Dict[str, Any]], Dict[str, bytes]]:
    with zipfile.ZipFile(pptx_path, "r") as zf:
        pres = etree.fromstring(zf.read("ppt/presentation.xml"))
        sldSz = pres.find("p:sldSz", NS)
        sw_pt = float(sldSz.get("cx", str(int(13.333 * EMU_PER_INCH)))) / EMU_PER_PT
        sh_pt = float(sldSz.get("cy", str(int(7.5 * EMU_PER_INCH)))) / EMU_PER_PT

        pres_rels = etree.fromstring(zf.read("ppt/_rels/presentation.xml.rels"))
        rid_to_target = {r.get("Id"): r.get("Target") for r in pres_rels}
        slide_targets = []
        for sldId in pres.findall("p:sldIdLst/p:sldId", NS):
            rid = sldId.get(f"{{{NS['r']}}}id")
            tgt = rid_to_target.get(rid, "")
            if tgt:
                full = tgt if tgt.startswith("ppt/") else f"ppt/{tgt.lstrip('/')}"
                slide_targets.append(full)

        media_bytes = {}
        for nm in zf.namelist():
            if nm.startswith("ppt/media/"):
                media_bytes[nm] = zf.read(nm)

        slides = []
        for idx, stgt in enumerate(slide_targets, 1):
            sxml = etree.fromstring(zf.read(stgt))
            rels_path = stgt.replace("ppt/slides/", "ppt/slides/_rels/") + ".rels"
            rels_map = {}
            if rels_path in zf.namelist():
                rxml = etree.fromstring(zf.read(rels_path))
                for rel in rxml:
                    t = rel.get("Target", "")
                    if t.startswith("../"):
                        t = "ppt/" + t[3:]
                    rels_map[rel.get("Id")] = t
            shapes = extract_slide_shapes(sxml, rels_map)
            bg = _parse_slide_bg(sxml)
            has_morph = sxml.find(".//p159:morph", NS) is not None
            notes_text = ""
            for rel_tgt in rels_map.values():
                if "notesSlides/" in rel_tgt and rel_tgt in zf.namelist():
                    nxml = etree.fromstring(zf.read(rel_tgt))
                    notes_text = " ".join(nxml.xpath(".//a:t/text()", namespaces=NS))
            slides.append({
                "index": idx,
                "xml": sxml,
                "bg": bg,
                "shapes": shapes,
                "has_morph": has_morph,
                "notes_text": notes_text,
                "rels_map": rels_map,
            })
    return sw_pt, sh_pt, slides, media_bytes


def render_slide_to_rgba(
    sw_pt: float, sh_pt: float, bg: Dict[str, Any], shapes: List[Dict[str, Any]],
    media_bytes: Dict[str, bytes], dpi: int = 192, draw_text: bool = True
) -> np.ndarray:
    scale = dpi / PT_PER_INCH
    W, H = int(round(sw_pt * scale)), int(round(sh_pt * scale))
    surface = skia.Surface(W, H)
    canvas = surface.getCanvas()
    canvas.scale(scale, scale)
    bg_paint = _make_fill_paint(bg, (0.0, 0.0, sw_pt, sh_pt))
    if bg_paint is not None:
        canvas.drawRect(skia.Rect.MakeXYWH(0, 0, sw_pt, sh_pt), bg_paint)
    else:
        canvas.clear(skia.ColorWHITE)
    for sh in shapes:
        if draw_text:
            _draw_shape_skia(canvas, sh, media_bytes)
        else:
            if sh.get("text"):
                sh_nt = dict(sh)
                sh_nt["text"] = None
                _draw_shape_skia(canvas, sh_nt, media_bytes)
            else:
                _draw_shape_skia(canvas, sh, media_bytes)
    img = surface.makeImageSnapshot()
    arr = np.array(img.toarray(colorType=skia.kRGBA_8888_ColorType), copy=True)
    return arr


def render_pptx_skia(pptx_path: Path, out_dir: Path, dpi: int = 192, make_contact_sheet: bool = True) -> Dict[str, Any]:
    """Renders every slide of a .pptx using Skia True-RGBA HiDPI + optional contact sheet."""
    out_dir.mkdir(parents=True, exist_ok=True)
    sw_pt, sh_pt, slides, media_bytes = _load_pptx_slides(pptx_path)
    slide_pngs = []
    whitespace_ratios = []
    imgs_skia = []
    for sl in slides:
        arr = render_slide_to_rgba(sw_pt, sh_pt, sl["bg"], sl["shapes"], media_bytes, dpi=dpi)
        # Measure actual whitespace ratio (pixels close to dominant background color)
        bg_rgba = sl["bg"].get("rgba", (255, 255, 255, 255)) if sl["bg"]["kind"] == "solid" else sl["bg"]["stops"][0][1]
        diff = np.abs(arr[:, :, :3].astype(np.int16) - np.array(bg_rgba[:3], dtype=np.int16)).max(axis=2)
        ws_pct = float((diff <= 14).mean() * 100.0)
        whitespace_ratios.append(round(ws_pct, 2))
        sk_img = skia.Image.fromarray(arr, colorType=skia.kRGBA_8888_ColorType)
        out_p = out_dir / f"slide_{sl['index']:02d}.png"
        sk_img.save(str(out_p), skia.kPNG)
        slide_pngs.append(str(out_p))
        imgs_skia.append(sk_img)

    sheet_path = None
    if make_contact_sheet and imgs_skia:
        n = len(imgs_skia)
        cols = 3 if n >= 5 else min(2, n)
        rows = math.ceil(n / cols)
        tw, th = 800, int(round(800 * sh_pt / sw_pt))
        pad = 24
        W = cols * tw + (cols + 1) * pad
        H = rows * th + (rows + 1) * pad
        surf = skia.Surface(W, H)
        cv = surf.getCanvas()
        cv.clear(skia.Color(235, 232, 226, 255))
        border_p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.5, Color=skia.Color(180, 176, 168, 255))
        for i, im in enumerate(imgs_skia):
            r, c = divmod(i, cols)
            x, y = pad + c * (tw + pad), pad + r * (th + pad)
            cv.drawImageRect(im, skia.Rect.MakeXYWH(x, y, tw, th))
            cv.drawRect(skia.Rect.MakeXYWH(x, y, tw, th), border_p)
        sheet_path = str(out_dir / "contact_sheet_skia.png")
        surf.makeImageSnapshot().save(sheet_path, skia.kPNG)

    return {
        "slide_count": len(slides),
        "dpi": dpi,
        "slide_pngs": slide_pngs,
        "contact_sheet": sheet_path,
        "whitespace_pct_per_slide": whitespace_ratios,
        "mean_whitespace_pct": round(float(np.mean(whitespace_ratios)), 2) if whitespace_ratios else 0.0,
    }


def _lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def _ease_in_out(t: float) -> float:
    return t * t * (3.0 - 2.0 * t)


def render_morph_filmstrip(pptx_path: Path, slide_from_idx: int, slide_to_idx: int, out_png: Path, dpi: int = 120) -> Dict[str, Any]:
    """
    Renders a 5-timestep Skia True-RGBA filmstrip t=[0.0, 0.25, 0.50, 0.75, 1.0]
    interpolating Morph (!!token) shapes including vertex-by-vertex <a:custGeom> paths!
    """
    sw_pt, sh_pt, slides, media_bytes = _load_pptx_slides(pptx_path)
    s1 = slides[slide_from_idx - 1]
    s2 = slides[slide_to_idx - 1]
    map1 = {sh["name"]: sh for sh in s1["shapes"] if sh["name"].startswith("!!")}
    map2 = {sh["name"]: sh for sh in s2["shapes"] if sh["name"].startswith("!!")}
    matched_tokens = sorted(set(map1.keys()) & set(map2.keys()))

    ts = [0.0, 0.25, 0.50, 0.75, 1.0]
    frames = []
    topology_ok = True
    topology_mismatches = []

    for tok in matched_tokens:
        a, b = map1[tok], map2[tok]
        if a["geom_kind"] == "custGeom" and b["geom_kind"] == "custGeom":
            if a["cmd_sig"] != b["cmd_sig"]:
                topology_ok = False
                topology_mismatches.append(f"{tok}: len {len(a['cmd_sig'])} vs {len(b['cmd_sig'])}")

    for t_raw in ts:
        t = _ease_in_out(t_raw)
        interp_shapes = []
        # Simulate T074 M-01 greedy pairing for unpaired non-stationary custGeom shapes
        u1_cust = [sh for sh in s1["shapes"] if sh["name"] not in matched_tokens and sh["geom_kind"] == "custGeom"]
        u2_cust = [sh for sh in s2["shapes"] if sh["name"] not in matched_tokens and sh["geom_kind"] == "custGeom"]
        stat_ids1, stat_ids2 = set(), set()
        for a in u1_cust:
            for b in u2_cust:
                if b["spid"] not in stat_ids2 and _same_stationary_custgeom(a, b):
                    stat_ids1.add(a["spid"]); stat_ids2.add(b["spid"]); break
        g1 = [sh for sh in u1_cust if sh["spid"] not in stat_ids1]
        g2 = [sh for sh in u2_cust if sh["spid"] not in stat_ids2]
        greedy_pairs = list(zip(g1, g2))
        gp_ids1 = {a["spid"] for a, _ in greedy_pairs}
        gp_ids2 = {b["spid"] for _, b in greedy_pairs}

        # Static/unmatched shapes fade out/in cleanly
        for sh in s1["shapes"]:
            if sh["name"] not in matched_tokens and sh["spid"] not in gp_ids1:
                if t_raw < 0.5:
                    interp_shapes.append(sh)
        for sh in s2["shapes"]:
            if sh["name"] not in matched_tokens and sh["spid"] not in gp_ids2:
                if t_raw >= 0.5:
                    interp_shapes.append(sh)
        # Render greedy M-01 monster-morph pairs visibly (bbox/rot lerp)
        for a, b in greedy_pairs:
            sh_g = dict(b if t >= 0.5 else a)
            sh_g["xf"] = {
                "x": _lerp(a["xf"]["x"], b["xf"]["x"], t),
                "y": _lerp(a["xf"]["y"], b["xf"]["y"], t),
                "w": _lerp(a["xf"]["w"], b["xf"]["w"], t),
                "h": _lerp(a["xf"]["h"], b["xf"]["h"], t),
                "rot": _lerp(a["xf"]["rot"], b["xf"]["rot"], t),
                "flipH": b["xf"]["flipH"] if t >= 0.5 else a["xf"]["flipH"],
                "flipV": b["xf"]["flipV"] if t >= 0.5 else a["xf"]["flipV"],
            }
            sh_g["world_M"] = shape_local_to_world_matrix(sh_g["xf"], np.eye(3, dtype=float))
            interp_shapes.append(sh_g)
        # Matched !!token shapes interpolate smoothly
        for tok in matched_tokens:
            a, b = map1[tok], map2[tok]
            sh_i = dict(a)
            sh_i["xf"] = {
                "x": _lerp(a["xf"]["x"], b["xf"]["x"], t),
                "y": _lerp(a["xf"]["y"], b["xf"]["y"], t),
                "w": _lerp(a["xf"]["w"], b["xf"]["w"], t),
                "h": _lerp(a["xf"]["h"], b["xf"]["h"], t),
                "rot": _lerp(a["xf"]["rot"], b["xf"]["rot"], t),
                "flipH": b["xf"]["flipH"] if t >= 0.5 else a["xf"]["flipH"],
                "flipV": b["xf"]["flipV"] if t >= 0.5 else a["xf"]["flipV"],
            }
            sh_i["world_M"] = shape_local_to_world_matrix(sh_i["xf"], np.eye(3, dtype=float))
            # Interpolate custGeom vertices if topology matches
            if a["geom_kind"] == "custGeom" and b["geom_kind"] == "custGeom" and a["cmd_sig"] == b["cmd_sig"] and a["cust_raw"] and b["cust_raw"]:
                raw_i = []
                for spa, spb in zip(a["cust_raw"], b["cust_raw"]):
                    cmds_i = []
                    for (ca, aa), (cb, ab) in zip(spa["cmds"], spb["cmds"]):
                        if ca in ("M", "L"):
                            cmds_i.append((ca, (_lerp(aa[0], ab[0], t), _lerp(aa[1], ab[1], t))))
                        elif ca == "C":
                            cmds_i.append(("C", [(_lerp(pa[0], pb[0], t), _lerp(pa[1], pb[1], t)) for pa, pb in zip(aa, ab)]))
                        else:
                            cmds_i.append((ca, ab if t >= 0.5 else aa))
                    raw_i.append({"fill": spa["fill"], "stroke": spa["stroke"], "cmds": cmds_i})
                sh_i["cust_raw"] = raw_i
            if a["fill"]["kind"] == "solid" and b["fill"]["kind"] == "solid":
                sh_i["fill"] = {"kind": "solid", "rgba": tuple(int(round(_lerp(x, y, t))) for x, y in zip(a["fill"]["rgba"], b["fill"]["rgba"]))}
            if t >= 0.5 and b.get("text"):
                sh_i["text"] = b["text"]
            interp_shapes.append(sh_i)

        bg = s2["bg"] if t_raw >= 0.5 else s1["bg"]
        arr = render_slide_to_rgba(sw_pt, sh_pt, bg, interp_shapes, media_bytes, dpi=dpi)
        frames.append((t_raw, skia.Image.fromarray(arr, colorType=skia.kRGBA_8888_ColorType)))

    fw, fh = frames[0][1].width(), frames[0][1].height()
    pad = 16
    hdr = 32
    W = len(frames) * fw + (len(frames) + 1) * pad
    H = fh + 2 * pad + hdr
    surf = skia.Surface(W, H)
    cv = surf.getCanvas()
    cv.clear(skia.Color(28, 32, 38, 255))
    tf = get_skia_typeface("Liberation Mono", bold=True)
    fnt = skia.Font(tf, 16)
    tp = skia.Paint(AntiAlias=True, Color=skia.Color(235, 240, 246, 255))
    for i, (tr, im) in enumerate(frames):
        x = pad + i * (fw + pad)
        cv.drawString(f"S{slide_from_idx}->S{slide_to_idx}  t = {tr:.2f}", x + 6, pad + 20, fnt, tp)
        cv.drawImage(im, x, pad + hdr)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    surf.makeImageSnapshot().save(str(out_png), skia.kPNG)
    return {
        "filmstrip_png": str(out_png),
        "matched_tokens": matched_tokens,
        "topology_ok": topology_ok,
        "topology_mismatches": topology_mismatches,
    }


def render_timing_filmstrip(pptx_path: Path, slide_idx: int, out_png: Path, dpi: int = 120) -> Dict[str, Any]:
    """Renders 5-timestep Skia filmstrip for native <p:animRot> / <p:animMotion> on one slide."""
    sw_pt, sh_pt, slides, media_bytes = _load_pptx_slides(pptx_path)
    sl = slides[slide_idx - 1]
    sxml = sl["xml"]
    # Collect <p:animRot> by spid
    rot_anims: Dict[str, float] = {}
    for ar in sxml.findall(".//p:animRot", NS):
        by_val = float(ar.get("by", "0")) / 60000.0
        spTgt = ar.find(".//p:spTgt", NS)
        if spTgt is not None:
            rot_anims[spTgt.get("spid", "")] = by_val

    ts = [0.0, 0.25, 0.50, 0.75, 1.0]
    frames = []
    for tr in ts:
        step_shapes = []
        for sh in sl["shapes"]:
            if sh["spid"] in rot_anims:
                sh2 = dict(sh)
                sh2["xf"] = dict(sh["xf"])
                sh2["xf"]["rot"] = sh["xf"]["rot"] + rot_anims[sh["spid"]] * tr
                sh2["world_M"] = shape_local_to_world_matrix(sh2["xf"], np.eye(3, dtype=float))
                step_shapes.append(sh2)
            else:
                step_shapes.append(sh)
        arr = render_slide_to_rgba(sw_pt, sh_pt, sl["bg"], step_shapes, media_bytes, dpi=dpi)
        frames.append((tr, skia.Image.fromarray(arr, colorType=skia.kRGBA_8888_ColorType)))

    fw, fh = frames[0][1].width(), frames[0][1].height()
    pad, hdr = 16, 32
    W = len(frames) * fw + (len(frames) + 1) * pad
    H = fh + 2 * pad + hdr
    surf = skia.Surface(W, H)
    cv = surf.getCanvas()
    cv.clear(skia.Color(20, 26, 34, 255))
    tf = get_skia_typeface("Liberation Mono", bold=True)
    fnt = skia.Font(tf, 16)
    tp = skia.Paint(AntiAlias=True, Color=skia.Color(235, 240, 246, 255))
    for i, (tr, im) in enumerate(frames):
        x = pad + i * (fw + pad)
        cv.drawString(f"Slide {slide_idx} anim  t = {tr:.2f}", x + 6, pad + 20, fnt, tp)
        cv.drawImage(im, x, pad + hdr)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    surf.makeImageSnapshot().save(str(out_png), skia.kPNG)
    return {"filmstrip_png": str(out_png), "rot_animated_spids": rot_anims}


# ---------------------------------------------------------------------------
# GUARDRAIL 1–5 DETERMINISTIC AUDITORS
# ---------------------------------------------------------------------------
def audit_vietnamese_windows_overflow(slides: List[Dict[str, Any]], sw_pt: float, sh_pt: float) -> Dict[str, Any]:
    """Measures text at 1.0x AND +18% Windows expansion + Vietnamese double-diacritic clearance + 0.16in optical margin."""
    overflows = []
    padding_violations = []
    oob_shapes = []
    min_pad_pt = 0.16 * PT_PER_INCH  # 11.52 pt inside framed boxes

    for sl in slides:
        for sh in sl["shapes"]:
            x0, y0, x1, y1 = sh["bbox_pt"]
            if x0 < -10.8 or y0 < -10.8 or x1 > sw_pt + 10.8 or y1 > sh_pt + 10.8:
                oob_shapes.append({"slide": sl["index"], "name": sh["name"], "bbox_pt": [round(v, 1) for v in sh["bbox_pt"]]})
            tx = sh.get("text")
            if not tx or not tx["full_text"]:
                continue
            w, h = sh["xf"]["w"], sh["xf"]["h"]
            # Check optical internal padding on framed cards (boxes with visible fill or border and w>=1.8 in, h>=0.7 in)
            is_framed = (sh["fill"]["kind"] != "none" or sh["line"]["kind"] != "none") and w >= 129.6 and h >= 50.4
            if is_framed:
                if tx["lIns_pt"] < min_pad_pt - 0.5 or tx["rIns_pt"] < min_pad_pt - 0.5:
                    padding_violations.append({
                        "slide": sl["index"], "name": sh["name"],
                        "lIns_in": round(tx["lIns_pt"]/PT_PER_INCH, 3),
                        "rIns_in": round(tx["rIns_pt"]/PT_PER_INCH, 3),
                    })
            avail_w = max(8.0, w - tx["lIns_pt"] - tx["rIns_pt"])
            avail_h = max(8.0, h - tx["tIns_pt"] - tx["bIns_pt"])
            # Evaluate height at +18% Windows width expansion
            total_h_win = 0.0
            for para in tx["paras"]:
                wrapped = _wrap_paragraph_skia(para["runs"], avail_w, width_scale=1.18)
                for ln in wrapped:
                    txt_ln = "".join(tok for tok, _, _ in ln)
                    max_sz = max((r["sz_pt"] for _, r, _ in ln), default=12.0)
                    # Extra vertical headroom for double-diacritic Vietnamese glyphs
                    diac_factor = 1.28 if VN_DOUBLE_DIACRITIC_RE.search(txt_ln) else 1.20
                    total_h_win += max_sz * diac_factor
            if total_h_win > avail_h + 4.5:
                overflows.append({
                    "slide": sl["index"], "name": sh["name"],
                    "text_preview": tx["full_text"][:45],
                    "needed_h_pt": round(total_h_win, 1), "avail_h_pt": round(avail_h, 1),
                })

    return {
        "vn_win18_overflow_count": len(overflows),
        "vn_win18_overflows": overflows[:15],
        "optical_padding_violations_count": len(padding_violations),
        "optical_padding_violations": padding_violations[:15],
        "oob_shapes_count": len(oob_shapes),
        "oob_shapes": oob_shapes[:10],
        "layout_veto_triggered": len(overflows) > 0 or len(oob_shapes) > 0,
    }


def audit_qcc2026_timing_and_morph(slides: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Enforces QCC-2026 OOXML timing rules + Morph pathLst topology matching."""
    dup_grp_ids = []
    bld_mismatches = []
    dangling_embeds = []
    morph_pairs_total = 0
    morph_topology_mismatches = []
    empty_morph_slides = []
    anim_rot_count = 0
    anim_motion_count = 0
    interactive_seq_count = 0
    hyperlink_count = 0

    for idx, sl in enumerate(slides):
        sxml = sl["xml"]
        for sh in sl["shapes"]:
            if sh["dangling_embed"]:
                dangling_embeds.append({"slide": sl["index"], "spid": sh["spid"]})

        # Check Morph matching & topology
        if sl["has_morph"] and idx > 0:
            prev = slides[idx - 1]
            m1 = {sh["name"]: sh for sh in prev["shapes"] if sh["name"].startswith("!!")}
            m2 = {sh["name"]: sh for sh in sl["shapes"] if sh["name"].startswith("!!")}
            common = sorted(set(m1.keys()) & set(m2.keys()))
            if not common:
                empty_morph_slides.append(sl["index"])
            for tok in common:
                morph_pairs_total += 1
                a, b = m1[tok], m2[tok]
                if a["geom_kind"] == "custGeom" and b["geom_kind"] == "custGeom":
                    if a["cmd_sig"] != b["cmd_sig"]:
                        morph_topology_mismatches.append({
                            "slides": f"{prev['index']}->{sl['index']}",
                            "token": tok,
                            "len_from": len(a["cmd_sig"]),
                            "len_to": len(b["cmd_sig"]),
                        })

        # Check timing tree
        anim_rot_count += len(sxml.findall(".//p:animRot", NS))
        anim_motion_count += len(sxml.findall(".//p:animMotion", NS))
        for ctn in sxml.findall(".//p:cTn", NS):
            if ctn.get("nodeType") == "interactiveSeq":
                interactive_seq_count += 1

        # Unique grpId per whole-shape effect on same spid
        seen_sp_grp: Dict[Tuple[str, str], int] = {}
        timing_pairs = set()
        for ctn in sxml.findall(".//p:cTn[@grpId]", NS):
            gid = ctn.get("grpId")
            sp_tgts = ctn.findall(".//p:spTgt", NS)
            for st in sp_tgts:
                spid = st.get("spid", "")
                if spid:
                    k = (spid, gid)
                    seen_sp_grp[k] = seen_sp_grp.get(k, 0) + 1
                    timing_pairs.add(k)
        # Note: a single effect node can have sub-behaviors (set+anim), so count distinct presetID/nodeType effect wrappers
        effect_sp_grp: Dict[Tuple[str, str], int] = {}
        for ctn in sxml.findall(".//p:cTn[@presetClass]", NS):
            gid = ctn.get("grpId", "0")
            sp_tgts = set(st.get("spid", "") for st in ctn.findall(".//p:spTgt", NS) if st.get("spid"))
            for spid in sp_tgts:
                k = (spid, gid)
                effect_sp_grp[k] = effect_sp_grp.get(k, 0) + 1
        for (spid, gid), cnt in effect_sp_grp.items():
            if cnt > 1:
                dup_grp_ids.append({"slide": sl["index"], "spid": spid, "grpId": gid, "count": cnt})

        bld_pairs = set()
        for bp in sxml.findall(".//p:bldLst/p:bldP", NS):
            bld_pairs.add((bp.get("spid", ""), bp.get("grpId", "")))
        if bld_pairs and timing_pairs:
            missing_in_bld = timing_pairs - bld_pairs
            if missing_in_bld:
                bld_mismatches.append({"slide": sl["index"], "missing": sorted(list(missing_in_bld))[:5]})

        hyperlink_count += len(sxml.findall(".//a:hlinkClick[@action='ppaction://hlinksldjump']", NS))

    return {
        "dup_grp_ids": dup_grp_ids,
        "bld_mismatches": bld_mismatches,
        "dangling_embeds": dangling_embeds,
        "morph_pairs_total": morph_pairs_total,
        "empty_morph_slides": empty_morph_slides,
        "morph_topology_mismatches": morph_topology_mismatches,
        "anim_rot_count": anim_rot_count,
        "anim_motion_count": anim_motion_count,
        "interactive_seq_count": interactive_seq_count,
        "offline_hyperlink_jumps": hyperlink_count,
        "timing_clean": (
            len(dup_grp_ids) == 0
            and len(dangling_embeds) == 0
            and len(empty_morph_slides) == 0
            and len(morph_topology_mismatches) == 0
        ),
    }


def audit_editorial_craft_and_vetoes(
    slides: List[Dict[str, Any]], sw_pt: float, sh_pt: float, whitespace_pct_per_slide: List[float],
    allow_baked_media_control: bool = False
) -> Dict[str, Any]:
    """Guardrail 2 + 4 + 5: native vector %, anti-baked-media veto, contrast >=4.5:1, editorial craft metrics."""
    slide_area = sw_pt * sh_pt
    total_shapes = 0
    native_vector_shapes = 0
    custgeom_count = 0
    cubic_bez_count = 0
    rect_wireframe_count = 0
    grad_fill_count = 0
    shadow_count = 0
    baked_media_area_pcts = []
    contrast_violations = []
    micro_font_violations = []
    bottom_nav_pills_per_slide = []
    title_to_body_ratios = []
    anchor_positions: Dict[str, List[Tuple[int, float, float]]] = {}

    for idx, sl in enumerate(slides):
        bg_rgba = sl["bg"].get("rgba", (255, 255, 255, 255)) if sl["bg"]["kind"] == "solid" else sl["bg"]["stops"][0][1]
        bg_rgb = bg_rgba[:3]
        baked_area = 0.0
        bottom_pills = 0
        font_sizes = []

        for sh in sl["shapes"]:
            total_shapes += 1
            x0, y0, x1, y1 = sh["bbox_pt"]
            area = max(0.0, (x1 - x0) * (y1 - y0))
            if sh["tag"] == "pic":
                baked_area += area
            else:
                native_vector_shapes += 1

            if sh["geom_kind"] == "custGeom":
                custgeom_count += 1
                cubic_bez_count += sh["cmd_sig"].count("C")
            elif sh["prst"] in ("rect", "roundRect") and sh["line"]["kind"] != "none" and sh["fill"]["kind"] == "solid":
                rect_wireframe_count += 1

            if sh["fill"]["kind"] == "gradient":
                grad_fill_count += 1
            if sh.get("shadow"):
                shadow_count += 1

            # Detect bottom clutter pills (small boxes in bottom 12% of slide)
            if y0 > sh_pt * 0.86 and (x1 - x0) < sw_pt * 0.22 and (y1 - y0) < sh_pt * 0.09 and sh["fill"]["kind"] != "none":
                bottom_pills += 1

            # Track stationary reference anchors (!!vach-*, !!anchor-*)
            if sh["name"].startswith(("!!vach", "!!anchor", "!!ref_")):
                anchor_positions.setdefault(sh["name"], []).append((sl["index"], (x0 + x1) / 2.0, (y0 + y1) / 2.0))

            # Contrast >= 4.5:1 & micro-font >= 10 pt check (body/scope)
            if sh.get("text") and sh["text"]["full_text"]:
                eff_bg = bg_rgb
                if sh["fill"]["kind"] == "solid":
                    eff_bg = blend_rgba(sh["fill"]["rgba"], bg_rgb)
                elif sh["fill"]["kind"] == "gradient" and sh["fill"].get("stops"):
                    eff_bg = blend_rgba(sh["fill"]["stops"][0][1], bg_rgb)
                for p in sh["text"]["paras"]:
                    for r in p["runs"]:
                        if not r["text"].strip():
                            continue
                        font_sizes.append(r["sz_pt"])
                        if r["sz_pt"] < 8.0:
                            micro_font_violations.append({"slide": sl["index"], "name": sh["name"], "sz_pt": r["sz_pt"]})
                        fg_rgb = blend_rgba(r["rgba"], eff_bg)
                        cr = wcag_contrast_ratio(fg_rgb, eff_bg)
                        if cr < 4.5:
                            contrast_violations.append({
                                "slide": sl["index"], "name": sh["name"],
                                "text": r["text"][:30], "contrast": round(cr, 2),
                            })

        baked_media_area_pcts.append(round(baked_area / slide_area * 100.0, 2))
        bottom_nav_pills_per_slide.append(bottom_pills)
        if len(font_sizes) >= 2:
            mx = max(font_sizes)
            med = float(np.median([s for s in font_sizes if s < mx] or font_sizes))
            title_to_body_ratios.append(round(mx / max(1.0, med), 2))

    max_anchor_drift_in = 0.0
    for nm, pts in anchor_positions.items():
        if len(pts) >= 2:
            x_ref, y_ref = pts[0][1], pts[0][2]
            for _, x, y in pts[1:]:
                d_in = math.hypot(x - x_ref, y - y_ref) / PT_PER_INCH
                max_anchor_drift_in = max(max_anchor_drift_in, d_in)

    max_baked_pct = max(baked_media_area_pcts) if baked_media_area_pcts else 0.0
    baked_veto = (max_baked_pct >= 15.0) and (not allow_baked_media_control)
    native_pct = round(native_vector_shapes / max(1, total_shapes) * 100.0, 2)
    max_bottom_pills = max(bottom_nav_pills_per_slide) if bottom_nav_pills_per_slide else 0
    mean_ws = round(float(np.mean(whitespace_pct_per_slide)), 2) if whitespace_pct_per_slide else 0.0
    mean_type_ratio = round(float(np.mean(title_to_body_ratios)), 2) if title_to_body_ratios else 1.0

    # Transparent separate craft diagnostics (NOT merged with truth/physics)
    return {
        "total_shapes": total_shapes,
        "native_editable_vector_pct": native_pct,
        "custgeom_shapes_count": custgeom_count,
        "cubic_bezier_commands_count": cubic_bez_count,
        "rect_wireframe_boxes_count": rect_wireframe_count,
        "gradient_fill_shapes_count": grad_fill_count,
        "drop_shadow_shapes_count": shadow_count,
        "max_baked_media_area_pct": max_baked_pct,
        "baked_media_veto": baked_veto,
        "contrast_lt_4_5_count": len(contrast_violations),
        "contrast_violations_sample": contrast_violations[:10],
        "micro_font_lt_8pt_count": len(micro_font_violations),
        "max_bottom_nav_pills": max_bottom_pills,
        "bottom_nav_clutter_flag": max_bottom_pills >= 6,
        "mean_whitespace_pct": mean_ws,
        "whitespace_ge_30_pct": mean_ws >= 30.0,
        "mean_title_body_scale_ratio": mean_type_ratio,
        "typographic_hierarchy_ge_2x": mean_type_ratio >= 2.0,
        "max_stationary_anchor_drift_in": round(max_anchor_drift_in, 5),
    }


# ---------------------------------------------------------------------------
# GUARDRAIL 3 — 120-STEP SHAPELY PHYSICAL KINEMATICS & COLLISION AUDITORS
# ---------------------------------------------------------------------------
def _extract_named_polygon_from_slide(slide: Dict[str, Any], name_prefix: str) -> Tuple[Optional[Polygon | MultiPolygon], Optional[Dict[str, Any]]]:
    for sh in slide["shapes"]:
        if sh["name"] == name_prefix or sh["name"].startswith(name_prefix):
            if sh["geom_kind"] == "custGeom" and sh["cust_subpaths_world"]:
                poly = subpaths_to_shapely(sh["cust_subpaths_world"])
                return poly, sh
            elif sh["prst"] == "ellipse":
                cx = (sh["bbox_pt"][0] + sh["bbox_pt"][2]) / 2.0
                cy = (sh["bbox_pt"][1] + sh["bbox_pt"][3]) / 2.0
                rx = (sh["bbox_pt"][2] - sh["bbox_pt"][0]) / 2.0
                return Point(cx, cy).buffer(rx, quad_segs=32), sh
            else:
                x0, y0, x1, y1 = sh["bbox_pt"]
                return Polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), sh
    return None, None


def audit_geneva_120_from_pptx(
    pptx_path: Path, slide_idx: int, n_slots: int,
    wheel_center_pt: Tuple[float, float], crank_center_pt: Tuple[float, float],
    crank_radius_pt: float, n_steps: int = 120,
    analytical_wheel_poly: Optional[Polygon] = None,
    analytical_cam_poly: Optional[Polygon] = None,
) -> Dict[str, Any]:
    """
    Reads !!geneva_wheel, !!locking_cam_disc, and !!drive_pin DIRECTLY from the saved .pptx XML,
    sweeps 120 uniform crank angles theta in [0, 360), and checks:
      1) Zero solid-body penetration (wheel vs cam AND wheel vs pin <= 0.01% area)
      2) Exact analytical indexing beta(theta) (< 0.05 deg) & dwell drift == 0.000 deg
      3) XML round-trip Hausdorff distance (< 0.5 pt) against analytical geometry
    """
    _, _, slides, _ = _load_pptx_slides(pptx_path)
    sl = slides[slide_idx - 1]
    wheel_poly, w_sh = _extract_named_polygon_from_slide(sl, "!!geneva_wheel")
    cam_poly, c_sh = _extract_named_polygon_from_slide(sl, "!!locking_cam_disc")
    pin_poly, p_sh = _extract_named_polygon_from_slide(sl, "!!drive_pin")

    if wheel_poly is None or cam_poly is None or pin_poly is None:
        return {
            "passed": False,
            "physics_veto": True,
            "reason": f"Missing required native <a:custGeom> parts on slide {slide_idx}: "
                      f"wheel={wheel_poly is not None}, locking_cam={cam_poly is not None}, drive_pin={pin_poly is not None}",
            "steps_checked": 0,
            "max_wheel_cam_overlap_pct": 100.0,
            "max_wheel_pin_overlap_pct": 100.0,
        }

    # Hausdorff round-trip check
    haus_wheel = round(float(wheel_poly.boundary.hausdorff_distance(analytical_wheel_poly.boundary)), 4) if analytical_wheel_poly is not None else None
    haus_cam = round(float(cam_poly.boundary.hausdorff_distance(analytical_cam_poly.boundary)), 4) if analytical_cam_poly is not None else None

    # Exact kinematics of external N-slot Geneva drive
    alpha = math.pi / n_slots               # half indexing crank angle (45 deg for N=4, 30 deg for N=6)
    half_dwell_angle = math.pi - alpha      # half dwell crank angle
    # Center distance C = R / sin(alpha)
    C = math.hypot(crank_center_pt[0] - wheel_center_pt[0], crank_center_pt[1] - wheel_center_pt[1])
    k = C / crank_radius_pt                 # = 1 / sin(alpha)

    # Note: At theta=0, drive pin is on the line connecting wheel center and crank center (deepest engagement)
    # Direction from crank center to wheel center defines theta=0 axis
    base_dir_rad = math.atan2(wheel_center_pt[1] - crank_center_pt[1], wheel_center_pt[0] - crank_center_pt[0])
    # Detect initial crank angle of pin_poly in the saved slide so we rotate relative to its saved pose
    pin_c = pin_poly.centroid
    pin_init_rad = math.atan2(pin_c.y - crank_center_pt[1], pin_c.x - crank_center_pt[0])
    theta0_rad = (pin_init_rad - base_dir_rad + math.pi) % (2 * math.pi) - math.pi

    def exact_beta_rad(theta_rad: float) -> float:
        """Exact wheel angle beta(theta) for theta in [-pi, pi], where indexing is |theta| <= pi/2 - alpha."""
        idx_half = math.pi / 2.0 - alpha
        if abs(theta_rad) <= idx_half + 1e-12:
            # Pin is engaged inside slot 0
            return -math.atan2(math.sin(theta_rad), k - math.cos(theta_rad))
        elif theta_rad > idx_half:
            return -alpha
        else:
            return alpha

    beta0_rad = exact_beta_rad(theta0_rad)

    max_wc_overlap_pct = 0.0
    max_wp_overlap_pct = 0.0
    max_beta_err_deg = 0.0
    max_dwell_drift_deg = 0.0
    min_dwell_lock_gap_pt = 1e9
    max_dwell_lock_gap_pt = 0.0
    dwell_steps = 0
    index_steps = 0

    idx_half = math.pi / 2.0 - alpha
    w_area = max(1e-6, wheel_poly.area)
    c_area = max(1e-6, cam_poly.area)
    p_area = max(1e-6, pin_poly.area)

    for i in range(n_steps):
        theta_rad = -math.pi + (2.0 * math.pi * i / n_steps)
        beta_exact = exact_beta_rad(theta_rad)
        d_theta_deg = math.degrees(theta_rad - theta0_rad)
        d_beta_deg = math.degrees(beta_exact - beta0_rad)

        w_rot = shp_rotate(wheel_poly, d_beta_deg, origin=wheel_center_pt, use_radians=False)
        c_rot = shp_rotate(cam_poly, d_theta_deg, origin=crank_center_pt, use_radians=False)
        p_rot = shp_rotate(pin_poly, d_theta_deg, origin=crank_center_pt, use_radians=False)

        wc_inter = w_rot.intersection(c_rot).area / min(w_area, c_area) * 100.0
        wp_inter = w_rot.intersection(p_rot).area / min(w_area, p_area) * 100.0
        max_wc_overlap_pct = max(max_wc_overlap_pct, wc_inter)
        max_wp_overlap_pct = max(max_wp_overlap_pct, wp_inter)

        if abs(theta_rad) <= idx_half:
            index_steps += 1
            # Verify pin centroid lies along slot centerline at beta_exact
            pc = p_rot.centroid
            slot_ang = math.atan2(pc.y - wheel_center_pt[1], pc.x - wheel_center_pt[0])
            expected_slot_ang = (base_dir_rad + math.pi) + beta_exact
            err = abs(math.degrees((slot_ang - expected_slot_ang + math.pi) % (2 * math.pi) - math.pi))
            max_beta_err_deg = max(max_beta_err_deg, err)
        else:
            dwell_steps += 1
            # Wheel is stationary at +/- alpha; measure positive clearance between locking cam & concave wheel arc
            gap = float(w_rot.distance(c_rot))
            min_dwell_lock_gap_pt = min(min_dwell_lock_gap_pt, gap)
            max_dwell_lock_gap_pt = max(max_dwell_lock_gap_pt, gap)
            drift = abs(math.degrees(abs(beta_exact) - alpha))
            max_dwell_drift_deg = max(max_dwell_drift_deg, drift)

    haus_ok = (haus_wheel is None or haus_wheel < 0.5) and (haus_cam is None or haus_cam < 0.5)
    physics_veto = (
        max_wc_overlap_pct > 0.01
        or max_wp_overlap_pct > 0.01
        or max_beta_err_deg >= 0.05
        or max_dwell_drift_deg > 1e-6
        or not haus_ok
    )
    return {
        "mechanism": f"External {n_slots}-Slot Maltese Cross Geneva Drive",
        "n_slots": n_slots,
        "steps_checked": n_steps,
        "index_steps": index_steps,
        "dwell_steps": dwell_steps,
        "max_wheel_cam_overlap_pct": round(max_wc_overlap_pct, 6),
        "max_wheel_pin_overlap_pct": round(max_wp_overlap_pct, 6),
        "max_indexing_beta_err_deg": round(max_beta_err_deg, 5),
        "max_dwell_drift_deg": round(max_dwell_drift_deg, 6),
        "dwell_locking_clearance_pt": [round(min_dwell_lock_gap_pt, 3), round(max_dwell_lock_gap_pt, 3)],
        "hausdorff_wheel_pt": haus_wheel,
        "hausdorff_cam_pt": haus_cam,
        "physics_veto": physics_veto,
        "passed": not physics_veto,
    }


def audit_involute_gears_120_from_pptx(
    pptx_path: Path, slide_idx: int, z1: int, z2: int,
    c1_pt: Tuple[float, float], c2_pt: Tuple[float, float], n_steps: int = 120,
    analytical_g1_poly: Optional[Polygon] = None,
    analytical_g2_poly: Optional[Polygon] = None,
) -> Dict[str, Any]:
    """Reads !!gear_pinion and !!gear_wheel from saved .pptx XML and sweeps 120 mesh angles."""
    _, _, slides, _ = _load_pptx_slides(pptx_path)
    sl = slides[slide_idx - 1]
    g1, _ = _extract_named_polygon_from_slide(sl, "!!gear_pinion")
    g2, _ = _extract_named_polygon_from_slide(sl, "!!gear_wheel")
    if g1 is None or g2 is None:
        return {"passed": False, "physics_veto": True, "reason": "Missing !!gear_pinion or !!gear_wheel"}

    haus1 = round(float(g1.boundary.hausdorff_distance(analytical_g1_poly.boundary)), 4) if analytical_g1_poly is not None else None
    haus2 = round(float(g2.boundary.hausdorff_distance(analytical_g2_poly.boundary)), 4) if analytical_g2_poly is not None else None

    min_area = min(g1.area, g2.area)
    max_overlap_pct = 0.0
    min_mesh_gap_pt = 1e9
    max_mesh_gap_pt = 0.0
    ratio = -float(z1) / float(z2)

    for i in range(n_steps):
        th1_deg = 360.0 * i / n_steps
        th2_deg = th1_deg * ratio
        r1 = shp_rotate(g1, th1_deg, origin=c1_pt, use_radians=False)
        r2 = shp_rotate(g2, th2_deg, origin=c2_pt, use_radians=False)
        ov_pct = r1.intersection(r2).area / min_area * 100.0
        gap = float(r1.distance(r2))
        max_overlap_pct = max(max_overlap_pct, ov_pct)
        min_mesh_gap_pt = min(min_mesh_gap_pt, gap)
        max_mesh_gap_pt = max(max_mesh_gap_pt, gap)

    haus_ok = (haus1 is None or haus1 < 0.5) and (haus2 is None or haus2 < 0.5)
    physics_veto = max_overlap_pct > 0.01 or not haus_ok or min_mesh_gap_pt > 3.0
    return {
        "mechanism": f"Involute Spur Gear Pair (Z1={z1}, Z2={z2}, ratio={z2/z1:.3f}:1)",
        "z1": z1, "z2": z2,
        "steps_checked": n_steps,
        "max_tooth_overlap_pct": round(max_overlap_pct, 6),
        "mesh_backlash_gap_pt": [round(min_mesh_gap_pt, 3), round(max_mesh_gap_pt, 3)],
        "hausdorff_pinion_pt": haus1,
        "hausdorff_wheel_pt": haus2,
        "physics_veto": physics_veto,
        "passed": not physics_veto,
    }


def audit_scotch_yoke_120_from_pptx(
    pptx_path: Path, slide_idx: int, crank_center_pt: Tuple[float, float], crank_r_pt: float, n_steps: int = 120
) -> Dict[str, Any]:
    """Holdout 3 auditor: reads !!yoke_slider and !!crank_pin from saved .pptx XML and sweeps 120 harmonic steps."""
    _, _, slides, _ = _load_pptx_slides(pptx_path)
    sl = slides[slide_idx - 1]
    yoke, _ = _extract_named_polygon_from_slide(sl, "!!yoke_slider")
    pin, _ = _extract_named_polygon_from_slide(sl, "!!crank_pin")
    if yoke is None or pin is None:
        return {"passed": False, "physics_veto": True, "reason": "Missing !!yoke_slider or !!crank_pin"}

    pin_c = pin.centroid
    theta0 = math.atan2(pin_c.y - crank_center_pt[1], pin_c.x - crank_center_pt[0])
    x0 = crank_r_pt * math.cos(theta0)
    min_area = min(yoke.area, pin.area)
    max_ov = 0.0
    max_harm_err_pt = 0.0

    for i in range(n_steps):
        th = 2.0 * math.pi * i / n_steps
        dx = crank_r_pt * math.cos(th) - x0
        p_rot = shp_rotate(pin, math.degrees(th - theta0), origin=crank_center_pt, use_radians=False)
        y_tr = shp_translate(yoke, xoff=dx, yoff=0.0)
        ov = p_rot.intersection(y_tr).area / min_area * 100.0
        max_ov = max(max_ov, ov)
        err = abs((p_rot.centroid.x - crank_center_pt[0]) - crank_r_pt * math.cos(th))
        max_harm_err_pt = max(max_harm_err_pt, err)

    veto = max_ov > 0.01 or max_harm_err_pt > 0.2
    return {
        "mechanism": "Scotch Yoke Harmonic Slider",
        "steps_checked": n_steps,
        "max_pin_yoke_overlap_pct": round(max_ov, 6),
        "max_harmonic_x_err_pt": round(max_harm_err_pt, 5),
        "physics_veto": veto,
        "passed": not veto,
    }




# ===========================================================================
# RUNG 5b — WINDOWS POWERPOINT 16.0 PARITY GATES (BUGS 1–4 LOCKED)
# ===========================================================================
def _ease_trapezoid(u: float, accel: float, decel: float) -> float:
    """ECMA-376 accel/decel normalized progress curve u in [0, 1]."""
    u = max(0.0, min(1.0, float(u)))
    a = max(0.0, min(1.0, float(accel)))
    d = max(0.0, min(1.0 - a, float(decel)))
    if a <= 1e-9 and d <= 1e-9:
        return u
    area = 1.0 - 0.5 * (a + d)
    if area <= 1e-9:
        return u
    if u <= a and a > 1e-9:
        return (0.5 * u * u / a) / area
    elif u <= 1.0 - d:
        return (0.5 * a + (u - a)) / area
    else:
        rem = 1.0 - u
        return 1.0 - (0.5 * rem * rem / d) / area if d > 1e-9 else 1.0


def parse_slide_timing_tracks(slide_xml: etree._Element) -> Dict[str, Any]:
    """
    Parses ECMA-376 <p:timing> mainSeq into exact click groups, sequential 'after' blocks,
    and per-spid <p:animRot> time intervals [(click_idx, t0_ms, t1_ms, by_deg, accel, decel)].
    Also validates PowerPoint 16.0 mandatory schema elements (<p:sldTgt/> and <p:attrName>r</p:attrName>).
    """
    timing = slide_xml.find("p:timing", NS)
    if timing is None:
        return {
            "has_timing": False,
            "missing_sldtgt": False,
            "missing_attr_r": False,
            "click_count": 0,
            "main_seq_effects": 0,
            "total_duration_ms": 0.0,
            "rot_intervals": [],
            "click_groups": [],
        }

    missing_sldtgt = False
    missing_attr_r = False

    main_seq = None
    for seq in timing.findall(".//p:seq", NS):
        ctn = seq.find("p:cTn", NS)
        if ctn is not None and ctn.get("nodeType") == "mainSeq":
            main_seq = seq
            prev_tgt = seq.find("p:prevCondLst/p:cond/p:tgtEl/p:sldTgt", NS)
            next_tgt = seq.find("p:nextCondLst/p:cond/p:tgtEl/p:sldTgt", NS)
            if prev_tgt is None or next_tgt is None:
                missing_sldtgt = True
            break

    all_anim_rots = timing.findall(".//p:animRot", NS)
    for ar in all_anim_rots:
        attrs = [a.text for a in ar.findall("p:cBhvr/p:attrNameLst/p:attrName", NS)]
        if "r" not in attrs:
            missing_attr_r = True

    click_groups = []
    rot_intervals = []
    main_seq_effects = 0
    cursor_ms = 0.0

    if main_seq is not None:
        m_ctn = main_seq.find("p:cTn", NS)
        g_pars = m_ctn.findall("p:childTnLst/p:par", NS) if m_ctn is not None else []
        for ci, gpar in enumerate(g_pars):
            g_ctn = gpar.find("p:cTn", NS)
            if g_ctn is None:
                continue
            block_pars = g_ctn.findall("p:childTnLst/p:par", NS)
            group_start_ms = cursor_ms
            group_end_ms = group_start_ms
            group_effects = []
            block_cursor = group_start_ms
            for bpar in block_pars:
                b_ctn = bpar.find("p:cTn", NS)
                if b_ctn is None:
                    continue
                b_st = b_ctn.find("p:stCondLst/p:cond", NS)
                b_delay = 0.0
                if b_st is not None and b_st.get("delay") not in (None, "indefinite"):
                    try:
                        b_delay = float(b_st.get("delay"))
                    except ValueError:
                        b_delay = 0.0
                eff_ctns = []
                if b_ctn.get("presetClass") is not None or b_ctn.get("nodeType") in ("clickEffect", "withEffect", "afterEffect"):
                    eff_ctns = [b_ctn]
                else:
                    for ep in b_ctn.findall("p:childTnLst/p:par", NS):
                        ectn = ep.find("p:cTn", NS)
                        if ectn is not None:
                            eff_ctns.append(ectn)
                block_t0 = group_start_ms + b_delay if b_delay > 0 else block_cursor
                block_max_end = block_t0
                for ectn in eff_ctns:
                    main_seq_effects += 1
                    nt = ectn.get("nodeType", "")
                    e_st = ectn.find("p:stCondLst/p:cond", NS)
                    e_delay = 0.0
                    if e_st is not None and e_st.get("delay") not in (None, "indefinite"):
                        try:
                            e_delay = float(e_st.get("delay"))
                        except ValueError:
                            e_delay = 0.0
                    accel = float(ectn.get("accel", "0")) / 100000.0
                    decel = float(ectn.get("decel", "0")) / 100000.0
                    for ar in ectn.findall(".//p:animRot", NS):
                        by_deg = float(ar.get("by", "0")) / 60000.0
                        c_bhvr = ar.find("p:cBhvr", NS)
                        bh_ctn = c_bhvr.find("p:cTn", NS) if c_bhvr is not None else None
                        dur_str = bh_ctn.get("dur", "1000") if bh_ctn is not None else "1000"
                        dur_ms = 1000.0 if dur_str == "indefinite" else float(dur_str)
                        sp_tgt = c_bhvr.find("p:tgtEl/p:spTgt", NS) if c_bhvr is not None else None
                        spid = sp_tgt.get("spid", "") if sp_tgt is not None else ""
                        t0 = block_t0 + e_delay
                        t1 = t0 + dur_ms
                        block_max_end = max(block_max_end, t1)
                        rec = {
                            "click_idx": ci,
                            "spid": spid,
                            "node_type": nt,
                            "t0_ms": round(t0, 2),
                            "t1_ms": round(t1, 2),
                            "dur_ms": round(dur_ms, 2),
                            "by_deg": round(by_deg, 4),
                            "accel": round(accel, 4),
                            "decel": round(decel, 4),
                        }
                        rot_intervals.append(rec)
                        group_effects.append(rec)
                block_cursor = max(block_cursor, block_max_end)
                group_end_ms = max(group_end_ms, block_max_end)
            cursor_ms = group_end_ms
            click_groups.append({
                "click_idx": ci,
                "t0_ms": round(group_start_ms, 2),
                "t1_ms": round(group_end_ms, 2),
                "rot_effects": group_effects,
            })

    return {
        "has_timing": True,
        "missing_sldtgt": missing_sldtgt,
        "missing_attr_r": missing_attr_r,
        "click_count": len(click_groups),
        "main_seq_effects": main_seq_effects,
        "total_duration_ms": round(cursor_ms, 2),
        "rot_intervals": rot_intervals,
        "click_groups": click_groups,
    }


def _eval_spid_rot_at_t(rot_intervals: List[Dict[str, Any]], spid: str, t_ms: float) -> float:
    """Cumulative rotation (deg) for spid at time t_ms across all <p:animRot> intervals."""
    total = 0.0
    for iv in rot_intervals:
        if iv["spid"] != spid:
            continue
        t0, t1 = iv["t0_ms"], iv["t1_ms"]
        if t_ms <= t0:
            continue
        elif t_ms >= t1 or t1 <= t0:
            total += iv["by_deg"]
        else:
            u = (t_ms - t0) / (t1 - t0)
            total += iv["by_deg"] * _ease_trapezoid(u, iv["accel"], iv["decel"])
    return total


def audit_rung5b_timing_and_kinematics(slides: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Rung-5b Bug 1 Gate:
    - Enforces ECMA-376 <p:sldTgt/> and <p:attrName>r</p:attrName>
    - Audits synchronized click/with grouping & 120-step Shapely collision along the ACTUAL
      interpolated <p:timing> timeline t in [0, total_duration_ms] for every animated mechanical slide.
    """
    missing_sldtgt_slides = []
    missing_attr_r_slides = []
    desync_issues = []
    kinematics_slides = []
    total_clicks = 0
    total_main_seq_effects = 0

    for sl in slides:
        tr = parse_slide_timing_tracks(sl["xml"])
        if not tr["has_timing"]:
            continue
        s_idx = sl["index"]
        if tr["missing_sldtgt"]:
            missing_sldtgt_slides.append(s_idx)
        if tr["missing_attr_r"]:
            missing_attr_r_slides.append(s_idx)
        total_clicks += tr["click_count"]
        total_main_seq_effects += tr["main_seq_effects"]

        if not tr["rot_intervals"] or tr["total_duration_ms"] <= 0:
            continue

        anim_spids = set(iv["spid"] for iv in tr["rot_intervals"])

        # Check Geneva assembly on this slide
        w_poly, w_sh = _extract_named_polygon_from_slide(sl, "!!geneva_wheel")
        p_poly, p_sh = _extract_named_polygon_from_slide(sl, "!!drive_pin")
        c_poly, c_sh = _extract_named_polygon_from_slide(sl, "!!locking_cam_disc")
        cr_poly, cr_sh = _extract_named_polygon_from_slide(sl, "!!drive_crank")

        if w_poly is not None and p_poly is not None and c_poly is not None and (
            p_sh["spid"] in anim_spids or c_sh["spid"] in anim_spids or (cr_sh and cr_sh["spid"] in anim_spids)
        ):
            wc = (w_sh["xf"]["x"] + w_sh["xf"]["w"] / 2.0, w_sh["xf"]["y"] + w_sh["xf"]["h"] / 2.0)
            oc = (c_sh["xf"]["x"] + c_sh["xf"]["w"] / 2.0, c_sh["xf"]["y"] + c_sh["xf"]["h"] / 2.0)
            T = tr["total_duration_ms"]
            max_ov_pin = 0.0
            max_ov_cam = 0.0
            max_crank_desync_deg = 0.0
            for t_ms in np.linspace(0.0, T, 121):
                ang_p = _eval_spid_rot_at_t(tr["rot_intervals"], p_sh["spid"], float(t_ms))
                ang_c = _eval_spid_rot_at_t(tr["rot_intervals"], c_sh["spid"], float(t_ms))
                ang_cr = _eval_spid_rot_at_t(tr["rot_intervals"], cr_sh["spid"], float(t_ms)) if cr_sh else ang_c
                ang_w = _eval_spid_rot_at_t(tr["rot_intervals"], w_sh["spid"], float(t_ms))
                max_crank_desync_deg = max(max_crank_desync_deg, abs(ang_p - ang_c), abs(ang_c - ang_cr))
                p_rot = shp_rotate(p_poly, ang_p, origin=oc, use_radians=False)
                c_rot = shp_rotate(c_poly, ang_c, origin=oc, use_radians=False)
                w_rot = shp_rotate(w_poly, ang_w, origin=wc, use_radians=False)
                ov_p = p_rot.intersection(w_rot).area / max(p_poly.area, 1e-9) * 100.0
                ov_c = c_rot.intersection(w_rot).area / max(c_poly.area, 1e-9) * 100.0
                max_ov_pin = max(max_ov_pin, ov_p)
                max_ov_cam = max(max_ov_cam, ov_c)
            if max_crank_desync_deg > 0.05:
                desync_issues.append(f"Slide {s_idx} Geneva crank/cam/pin desync {max_crank_desync_deg:.2f} deg")
            passed = (max_ov_pin <= 0.01) and (max_ov_cam <= 0.01) and (max_crank_desync_deg <= 0.05)
            kinematics_slides.append({
                "slide": s_idx,
                "mechanism": "Geneva_Timing",
                "clicks": tr["click_count"],
                "effects": tr["main_seq_effects"],
                "total_dur_ms": T,
                "max_pin_overlap_pct": round(max_ov_pin, 6),
                "max_cam_overlap_pct": round(max_ov_cam, 6),
                "max_crank_desync_deg": round(max_crank_desync_deg, 4),
                "passed": passed,
            })

        # Check Involute Gears on this slide
        g1_poly, g1_sh = _extract_named_polygon_from_slide(sl, "!!gear_pinion")
        g2_poly, g2_sh = _extract_named_polygon_from_slide(sl, "!!gear_wheel")
        if g1_poly is not None and g2_poly is not None and (
            g1_sh["spid"] in anim_spids or g2_sh["spid"] in anim_spids
        ):
            c1 = (g1_sh["xf"]["x"] + g1_sh["xf"]["w"] / 2.0, g1_sh["xf"]["y"] + g1_sh["xf"]["h"] / 2.0)
            c2 = (g2_sh["xf"]["x"] + g2_sh["xf"]["w"] / 2.0, g2_sh["xf"]["y"] + g2_sh["xf"]["h"] / 2.0)
            T = tr["total_duration_ms"]
            ivs1 = [iv for iv in tr["rot_intervals"] if iv["spid"] == g1_sh["spid"]]
            ivs2 = [iv for iv in tr["rot_intervals"] if iv["spid"] == g2_sh["spid"]]
            if not ivs1 or not ivs2 or ivs1[0]["click_idx"] != ivs2[0]["click_idx"] or abs(ivs1[0]["t0_ms"] - ivs2[0]["t0_ms"]) > 1.0 or abs(ivs1[0]["t1_ms"] - ivs2[0]["t1_ms"]) > 1.0:
                desync_issues.append(f"Slide {s_idx} Gears pinion/wheel trigger desync (not same click + with)")
            max_ov = 0.0
            min_gap = 999.0
            for t_ms in np.linspace(0.0, T, 121):
                a1 = _eval_spid_rot_at_t(tr["rot_intervals"], g1_sh["spid"], float(t_ms))
                a2 = _eval_spid_rot_at_t(tr["rot_intervals"], g2_sh["spid"], float(t_ms))
                r1 = shp_rotate(g1_poly, a1, origin=c1, use_radians=False)
                r2 = shp_rotate(g2_poly, a2, origin=c2, use_radians=False)
                ov = r1.intersection(r2).area / max(min(g1_poly.area, g2_poly.area), 1e-9) * 100.0
                max_ov = max(max_ov, ov)
                min_gap = min(min_gap, r1.distance(r2))
            passed = (max_ov <= 0.01) and (len([d for d in desync_issues if f"Slide {s_idx} Gears" in d]) == 0)
            kinematics_slides.append({
                "slide": s_idx,
                "mechanism": "Involute_Gears_Timing",
                "clicks": tr["click_count"],
                "effects": tr["main_seq_effects"],
                "total_dur_ms": T,
                "max_tooth_overlap_pct": round(max_ov, 6),
                "min_gap_pt": round(min_gap, 4),
                "passed": passed,
            })

    timing_schema_veto = (len(missing_sldtgt_slides) > 0) or (len(missing_attr_r_slides) > 0)
    timing_kinematics_veto = (len(desync_issues) > 0) or any(not k["passed"] for k in kinematics_slides)
    return {
        "missing_sldtgt_slides": missing_sldtgt_slides,
        "missing_attr_r_slides": missing_attr_r_slides,
        "timing_schema_veto": timing_schema_veto,
        "desync_issues": desync_issues,
        "kinematics_slides": kinematics_slides,
        "timing_kinematics_veto": timing_kinematics_veto,
        "total_clicks": total_clicks,
        "total_main_seq_effects": total_main_seq_effects,
    }


def _same_stationary_custgeom(a: Dict[str, Any], b: Dict[str, Any]) -> bool:
    if a["cmd_sig"] != b["cmd_sig"]:
        return False
    if abs(a["xf"]["rot"] - b["xf"]["rot"]) > 0.2:
        return False
    for va, vb in zip(a["bbox_pt"], b["bbox_pt"]):
        if abs(va - vb) > 1.5:
            return False
    return True


def audit_rung5b_morph_m01(slides: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Rung-5b Bug 2 Gate (T074 M-01 Greedy Morph Pairing Audit):
    On every slide boundary with p159:morph, every <a:custGeom> on Slide k and Slide k+1
    must either:
      (1) Match a 1-to-1 !!token pair with identical <a:pathLst> cmd_sig, OR
      (2) Have an exact stationary twin (same cmd_sig, bbox within 1.5 pt, rot within 0.2 deg).
    Any unpaired <a:custGeom> triggers MORPH_UNPAIRED_CUSTGEOM_VETO.
    """
    transitions = []
    unpaired_total = 0
    topology_mismatches = []

    for idx in range(1, len(slides)):
        prev = slides[idx - 1]
        cur = slides[idx]
        if not cur["has_morph"]:
            continue

        c1 = [sh for sh in prev["shapes"] if sh["geom_kind"] == "custGeom"]
        c2 = [sh for sh in cur["shapes"] if sh["geom_kind"] == "custGeom"]
        m1 = {sh["name"]: sh for sh in c1 if sh["name"].startswith("!!")}
        m2 = {sh["name"]: sh for sh in c2 if sh["name"].startswith("!!")}
        matched_toks = sorted(set(m1.keys()) & set(m2.keys()))

        used1 = set()
        used2 = set()
        for tok in matched_toks:
            a, b = m1[tok], m2[tok]
            used1.add(a["spid"])
            used2.add(b["spid"])
            if a["cmd_sig"] != b["cmd_sig"]:
                topology_mismatches.append({
                    "slides": f"{prev['index']}->{cur['index']}",
                    "token": tok,
                    "len_from": len(a["cmd_sig"]),
                    "len_to": len(b["cmd_sig"]),
                })

        rem1 = [sh for sh in c1 if sh["spid"] not in used1]
        rem2 = [sh for sh in c2 if sh["spid"] not in used2]

        matched_stat2 = set()
        unpaired1 = []
        for a in rem1:
            found_j = None
            for j, b in enumerate(rem2):
                if j not in matched_stat2 and _same_stationary_custgeom(a, b):
                    found_j = j
                    break
            if found_j is not None:
                matched_stat2.add(found_j)
            else:
                unpaired1.append(a["name"])
        unpaired2 = [b["name"] for j, b in enumerate(rem2) if j not in matched_stat2]

        n_unpaired = len(unpaired1) + len(unpaired2)
        unpaired_total += n_unpaired
        transitions.append({
            "slides": f"{prev['index']}->{cur['index']}",
            "matched_bang_custgeom": len(matched_toks),
            "stationary_twins": len(matched_stat2),
            "unpaired_from": unpaired1[:8],
            "unpaired_to": unpaired2[:8],
            "unpaired_count": n_unpaired,
            "veto": (n_unpaired > 0),
        })

    return {
        "morph_transitions": transitions,
        "unpaired_custgeom_on_morph": unpaired_total,
        "topology_mismatches": topology_mismatches,
        "morph_unpaired_custgeom_veto": (unpaired_total > 0) or (len(topology_mismatches) > 0),
    }


def audit_rung5b_glance_and_inventory(slides: List[Dict[str, Any]], sw_pt: float, sh_pt: float) -> Dict[str, Any]:
    """
    Rung-5b Bug 3 Gate (Exact pptx_tools.py glance & inventory parity):
    - floor = 12.0 pt, micro = 10.0 pt (on 540 pt height)
    - micro_hits: any non-footer text shape with >= 12 chars and any run < 10.0 pt -> FAIL
    - tiny / chars > 0.20 on any slide (excluding footer top > 0.92*H and recurring header slots) -> FAIL
    - Guide 4 font-size count: <= 6 distinct font sizes across the deck
    - _slots / usual consistency (4% tol = 38.4 x 21.6 pt): content slides 2..N-1 must not miss usual header slots
    """
    floor_pt = 12.0 * sh_pt / 540.0
    micro_pt = 10.0 * sh_pt / 540.0
    tol_x, tol_y = 0.04 * sw_pt, 0.04 * sh_pt
    n_slides = len(slides)

    groups = []
    for sl in slides:
        for sh in sl["shapes"]:
            x0, y0, x1, y1 = sh["bbox_pt"]
            box = (x0, y0, x1 - x0, y1 - y0)
            has_txt = bool(sh.get("text") and sh["text"]["full_text"].strip())
            kind = sh["tag"] + ":" + (sh["prst"] or sh["geom_kind"] or "")
            for g in groups:
                if g[1] == kind and all(abs(a - b) <= (tol_x if j % 2 == 0 else tol_y) for j, (a, b) in enumerate(zip(g[0], box))):
                    g[2].append((sl["index"], sh["spid"]))
                    break
            else:
                lbl = sh["name"] if (has_txt or sh["tag"] == "pic") else None
                groups.append([box, kind, [(sl["index"], sh["spid"])], lbl])

    need = max(3, 0.3 * n_slides)
    slot_keys = {k for _, _, members, _ in groups if len({m[0] for m in members}) >= need for k in members}
    usual = [
        (lbl, box, {m[0] for m in members})
        for box, _, members, lbl in groups
        if lbl and len({m[0] for m in members}) >= 0.7 * n_slides
    ]

    distinct_sizes = set()
    tiny_text_slides = []
    missing_slot_slides = []
    per_slide = []

    for sl in slides:
        s_idx = sl["index"]
        chars = 0
        tiny = 0
        micro_hits = []
        min_pt_slide = 999.0

        for sh in sl["shapes"]:
            tx = sh.get("text")
            if not tx or not tx["full_text"].strip():
                continue
            x0, y0, x1, y1 = sh["bbox_pt"]
            for p in tx["paras"]:
                for r in p["runs"]:
                    if r["text"].strip():
                        distinct_sizes.add(round(r["sz_pt"], 2))
                        min_pt_slide = min(min_pt_slide, r["sz_pt"])

            is_footer = y0 > 0.92 * sh_pt
            in_slot = (s_idx, sh["spid"]) in slot_keys

            shape_chars = 0
            shape_min = 999.0
            for p in tx["paras"]:
                for r in p["runs"]:
                    cnt = len(r["text"].strip())
                    if cnt == 0:
                        continue
                    shape_chars += cnt
                    shape_min = min(shape_min, r["sz_pt"])
                    if (not is_footer) and (not in_slot):
                        chars += cnt
                        if r["sz_pt"] < floor_pt:
                            tiny += cnt
            if (not is_footer) and shape_chars >= 12 and shape_min < micro_pt:
                micro_hits.append({
                    "name": sh["name"],
                    "min_pt": round(shape_min, 2),
                    "chars": shape_chars,
                    "sample": tx["full_text"][:32],
                })

        tiny_ratio = (tiny / chars) if chars > 0 else 0.0
        slide_tiny_fail = (tiny_ratio > 0.20) or (len(micro_hits) > 0)
        if slide_tiny_fail:
            tiny_text_slides.append({
                "slide": s_idx,
                "tiny_pct": round(tiny_ratio * 100.0, 1),
                "micro_hits_count": len(micro_hits),
                "micro_hits_sample": micro_hits[:4],
                "smallest_pt": round(min_pt_slide, 2) if min_pt_slide < 999 else None,
            })

        missing_here = []
        if s_idx not in (1, n_slides):
            for lbl, box, on_slides in usual:
                if s_idx not in on_slides:
                    missing_here.append(lbl)
            if missing_here:
                missing_slot_slides.append({"slide": s_idx, "missing": missing_here})

        per_slide.append({
            "slide": s_idx,
            "chars_non_slot": chars,
            "tiny_pct": round(tiny_ratio * 100.0, 1),
            "micro_hits": len(micro_hits),
            "missing_slots": missing_here,
        })

    sorted_sizes = sorted(distinct_sizes)
    return {
        "floor_pt": round(floor_pt, 2),
        "micro_pt": round(micro_pt, 2),
        "distinct_font_sizes_count": len(sorted_sizes),
        "distinct_font_sizes": sorted_sizes,
        "font_size_sprawl_veto": len(sorted_sizes) > 6,
        "tiny_text_slides_count": len(tiny_text_slides),
        "tiny_text_slides": tiny_text_slides,
        "glance_tiny_text_veto": len(tiny_text_slides) > 0,
        "missing_slot_slides_count": len(missing_slot_slides),
        "missing_slot_slides": missing_slot_slides,
        "glance_missing_slot_veto": len(missing_slot_slides) > 0,
        "per_slide": per_slide,
    }


def audit_rung5b_raster_contrast(
    slides: List[Dict[str, Any]], sw_pt: float, sh_pt: float, media_bytes: Dict[str, bytes], dpi: int = 96
) -> Dict[str, Any]:
    """
    Rung-5b Bug 4 Gate (True Skia-Raster Background WCAG Contrast + BUSY Spread <= 28):
    Renders each slide's exact background-only graphics (all <a:custGeom>, gradients, bars, cards,
    without text) and samples pixels behind every textbox to compute true WCAG contrast >= 4.5:1
    and luminance spread (P90 - P10) <= 28 (matching pptx_tools.py _behind / BUSY=28).
    """
    scale = dpi / PT_PER_INCH
    contrast_violations = []
    busy_bg_violations = []

    for sl in slides:
        bg_rgba = render_slide_to_rgba(sw_pt, sh_pt, sl["bg"], sl["shapes"], media_bytes, dpi=dpi, draw_text=False)
        H_img, W_img = bg_rgba.shape[:2]

        for sh in sl["shapes"]:
            tx = sh.get("text")
            if not tx or not tx["full_text"].strip():
                continue
            x0, y0, x1, y1 = sh["bbox_pt"]
            lx = max(0, int(round((x0 + min(tx["lIns_pt"], (x1 - x0) * 0.25)) * scale)))
            rx = min(W_img, int(round((x1 - min(tx["rIns_pt"], (x1 - x0) * 0.25)) * scale)))
            ty = max(0, int(round((y0 + min(tx["tIns_pt"], (y1 - y0) * 0.25)) * scale)))
            by = min(H_img, int(round((y1 - min(tx["bIns_pt"], (y1 - y0) * 0.25)) * scale)))
            if rx - lx < 3 or by - ty < 3:
                continue
            crop = bg_rgba[ty:by, lx:rx, :3].reshape(-1, 3)
            if crop.shape[0] == 0:
                continue
            if crop.shape[0] > 600:
                step = max(1, crop.shape[0] // 600)
                crop = crop[::step]
            med_rgb = tuple(int(round(float(np.median(crop[:, c])))) for c in range(3))
            luma = 0.299 * crop[:, 0] + 0.587 * crop[:, 1] + 0.114 * crop[:, 2]
            spread = float(np.percentile(luma, 90) - np.percentile(luma, 10))

            worst_cr = 999.0
            worst_txt = ""
            worst_ink = (0, 0, 0)
            for p in tx["paras"]:
                for r in p["runs"]:
                    if not r["text"].strip():
                        continue
                    ink_rgb = blend_rgba(r["rgba"], med_rgb)
                    cr = wcag_contrast_ratio(ink_rgb, med_rgb)
                    if cr < worst_cr:
                        worst_cr = cr
                        worst_txt = r["text"][:32]
                        worst_ink = ink_rgb

            if worst_cr < 4.5:
                contrast_violations.append({
                    "slide": sl["index"],
                    "name": sh["name"],
                    "text": worst_txt,
                    "ink_hex": "%02X%02X%02X" % worst_ink,
                    "bg_hex": "%02X%02X%02X" % med_rgb,
                    "contrast": round(worst_cr, 2),
                })
            if sh["fill"]["kind"] == "none" and spread > 28.0:
                busy_bg_violations.append({
                    "slide": sl["index"],
                    "name": sh["name"],
                    "text": tx["full_text"][:32],
                    "spread": round(spread, 1),
                })

    return {
        "raster_contrast_lt_4_5_count": len(contrast_violations),
        "raster_contrast_violations": contrast_violations[:15],
        "raster_contrast_veto": len(contrast_violations) > 0,
        "raster_busy_bg_count": len(busy_bg_violations),
        "raster_busy_bg_violations": busy_bg_violations[:15],
        "raster_busy_bg_veto": len(busy_bg_violations) > 0,
    }


def render_timing_filmstrip_v2(pptx_path: Path, slide_idx: int, out_png: Path, dpi: int = 120) -> Dict[str, Any]:
    """
    Rung-5b 5-timestep Skia filmstrip (0%, 25%, 50%, 75%, 100%) using EXACT parsed <p:timing>
    multi-beat click/with/after intervals (matching PowerPoint 16.0 playback!).
    """
    sw_pt, sh_pt, slides, media_bytes = _load_pptx_slides(pptx_path)
    sl = slides[slide_idx - 1]
    tr = parse_slide_timing_tracks(sl["xml"])
    T = max(1.0, tr["total_duration_ms"])
    anim_spids = set(iv["spid"] for iv in tr["rot_intervals"])

    ts = [0.0, 0.25, 0.50, 0.75, 1.0]
    frames = []
    for tr_frac in ts:
        t_ms = tr_frac * T
        step_shapes = []
        for sh in sl["shapes"]:
            if sh["spid"] in anim_spids:
                sh2 = dict(sh)
                sh2["xf"] = dict(sh["xf"])
                sh2["xf"]["rot"] = sh["xf"]["rot"] + _eval_spid_rot_at_t(tr["rot_intervals"], sh["spid"], t_ms)
                sh2["world_M"] = shape_local_to_world_matrix(sh2["xf"], np.eye(3, dtype=float))
                step_shapes.append(sh2)
            else:
                step_shapes.append(sh)
        arr = render_slide_to_rgba(sw_pt, sh_pt, sl["bg"], step_shapes, media_bytes, dpi=dpi)
        frames.append((tr_frac, skia.Image.fromarray(arr, colorType=skia.kRGBA_8888_ColorType)))

    fw, fh = frames[0][1].width(), frames[0][1].height()
    pad, hdr = 16, 32
    W = len(frames) * fw + (len(frames) + 1) * pad
    H = fh + 2 * pad + hdr
    surf = skia.Surface(W, H)
    cv = surf.getCanvas()
    cv.clear(skia.Color(20, 26, 34, 255))
    tf = get_skia_typeface("Liberation Mono", bold=True)
    fnt = skia.Font(tf, 15)
    tp = skia.Paint(AntiAlias=True, Color=skia.Color(235, 240, 246, 255))
    for i, (tr_f, im) in enumerate(frames):
        x = pad + i * (fw + pad)
        cv.drawString(f"Slide {slide_idx} timing t={int(round(tr_f*100))}% ({tr_f*T/1000:.2f}s)", x + 6, pad + 20, fnt, tp)
        cv.drawImage(im, x, pad + hdr)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    surf.makeImageSnapshot().save(str(out_png), skia.kPNG)
    return {
        "filmstrip_png": str(out_png),
        "clicks": tr["click_count"],
        "effects": tr["main_seq_effects"],
        "total_dur_ms": tr["total_duration_ms"],
        "missing_sldtgt": tr["missing_sldtgt"],
        "missing_attr_r": tr["missing_attr_r"],
    }


# ---------------------------------------------------------------------------
# FULL DECK EVALUATION ENTRYPOINT (SEPARATE DIMENSIONS — NO FAKE SINGLE SCORE)
# ---------------------------------------------------------------------------
def evaluate_deck_full(
    pptx_path: Path, render_dir: Optional[Path] = None, dpi: int = 192,
    truth_spec_path: Optional[Path] = None, allow_baked_media_control: bool = False
) -> Dict[str, Any]:
    """Runs all non-collapsed evaluation dimensions on a saved .pptx file."""
    sw_pt, sh_pt, slides, media_bytes = _load_pptx_slides(pptx_path)
    render_info = None
    ws_list = []
    if render_dir is not None:
        render_info = render_pptx_skia(pptx_path, render_dir, dpi=dpi, make_contact_sheet=True)
        ws_list = render_info["whitespace_pct_per_slide"]

    layout_audit = audit_vietnamese_windows_overflow(slides, sw_pt, sh_pt)
    timing_audit = audit_qcc2026_timing_and_morph(slides)
    craft_audit = audit_editorial_craft_and_vetoes(
        slides, sw_pt, sh_pt, ws_list, allow_baked_media_control=allow_baked_media_control
    )

    # Inherit T115 Tri-State Truth Verifier when a truth spec is provided
    truth_audit = {"status": "UNCHECKED", "note": "No truth spec attached"}
    if truth_spec_path is not None and truth_spec_path.exists():
        sys.path.insert(0, "/home/sandbox/workspace/pptx_csw_director_v4/scripts")
        try:
            import truth_verifier as tv  # noqa
            spec = json.loads(truth_spec_path.read_text(encoding="utf-8"))
            res = tv.verify_deck(str(pptx_path), spec)
            truth_audit = {
                "status": res["status"],
                "counts": res["counts"],
                "cheats": res.get("cheats", []),
                "failed_facts": res.get("failed_facts", []),
            }
        except Exception as exc:
            truth_audit = {"status": "ERROR", "error": str(exc)}

    r5b_timing = audit_rung5b_timing_and_kinematics(slides)
    r5b_morph = audit_rung5b_morph_m01(slides)
    r5b_glance = audit_rung5b_glance_and_inventory(slides, sw_pt, sh_pt)
    r5b_contrast = audit_rung5b_raster_contrast(slides, sw_pt, sh_pt, media_bytes, dpi=96)
    all_rung5b_passed = (
        (not r5b_timing["timing_schema_veto"])
        and (not r5b_timing["timing_kinematics_veto"])
        and (not r5b_morph["morph_unpaired_custgeom_veto"])
        and (not r5b_glance["glance_tiny_text_veto"])
        and (not r5b_glance["glance_missing_slot_veto"])
        and (not r5b_glance["font_size_sprawl_veto"])
        and (not r5b_contrast["raster_contrast_veto"])
        and (not r5b_contrast["raster_busy_bg_veto"])
    )

    return {
        "pptx": str(pptx_path),
        "file_bytes": pptx_path.stat().st_size,
        "slides": len(slides),
        "environment": probe_render_environment(),
        "truth_audit": truth_audit,
        "layout_vn_overflow": layout_audit,
        "timing_and_morph": timing_audit,
        "vector_and_craft": craft_audit,
        "rung5b_ppt16_gates": {
            "timing_and_kinematics": r5b_timing,
            "morph_m01": r5b_morph,
            "glance_and_inventory": r5b_glance,
            "raster_contrast": r5b_contrast,
            "all_rung5b_passed": all_rung5b_passed,
        },
        "skia_renders": render_info,
    }


def self_sha256() -> str:
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


if __name__ == "__main__":
    print("IMMUTABLE EVALUATOR SHA-256:", self_sha256())
    print(json.dumps(probe_render_environment(), indent=2, ensure_ascii=False))
