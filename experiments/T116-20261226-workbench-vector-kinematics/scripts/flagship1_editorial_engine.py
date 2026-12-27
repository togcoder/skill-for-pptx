#!/usr/bin/env python3
"""Flagship 1 Editorial Storytelling Compiler (T116): 'Ai đã lấy mất phút thứ 61?'.

100% Native Editable OOXML (<a:custGeom> cubic Beziers, multi-stop <a:gradFill>,
<a:outerShdw>, editorial serif/sans/mono typography, zero 8-pill footer clutter,
Vietnamese +18% Windows overflow guard, full data-driven parametrization across
all 12 unexpected mutations + 3-way manual-edit preservation).

Supports evolutionary generations & ablations:
  - gen1_alluvial : Branch 1A (continuous cubic-Bezier Alluvial Flow Mosaic)
  - gen1_fulcrum  : Branch 1B (precision 61-min radial chronometer + Archimedes fulcrum)
  - gen2_hybrid   : Hybrid synthesis of 1A + 1B (before adversarial visual critique fixes)
  - gen3_master   : Final refined Flagship 1 after visual critique iterations
  - Ablation flags: ablate_custgeom, ablate_craft, ablate_layout_solver
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
import re
import sys
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from lxml import etree
from pptx import Presentation

# Reuse exact canonical 10,000-case dataset & metric derivation from T115
V4_SCRIPTS = Path("/home/sandbox/workspace/pptx_csw_director_v4/scripts")
if str(V4_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(V4_SCRIPTS))
from simpson_director_engine import default_codex_dataset, derive_metrics

T116_SCRIPTS = Path("/home/sandbox/workspace/pptx_t116_vector_kinematics/scripts")
if str(T116_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(T116_SCRIPTS))
import ooxml_vector_compiler as vc

P_NS = vc.P_NS
A_NS = vc.A_NS


# ---------------------------------------------------------------------------
# EDITORIAL PALETTE (NYT GRAPHICS / FINANCIAL TIMES ARCHIVAL PAPER + OBSIDIAN)
# ---------------------------------------------------------------------------
PAL = {
    "paper": "FAF7F2",          # Warm archival ivory paper
    "paper_tint": "F2EDE4",     # Subtle paper surface shift
    "card": "FFFFFF",           # Pure editorial card
    "obsidian": "0E1624",       # Deep midnight editorial opening
    "obsidian_hi": "172236",    # Soft radial dark vignette
    "ink": "111827",            # Primary charcoal ink (>15:1 on paper)
    "ink_sub": "374151",        # Secondary editorial slate (>9.5:1 on paper)
    "ink_muted": "4B5563",      # Hairline metadata (>7.0:1 on paper)
    "hairline": "D6CFC2",       # Subtle print rule
    "dark_ink": "F8FAFC",       # Crisp white ink on obsidian (>17:1)
    "dark_sub": "CBD5E1",       # Slate ink on obsidian (>11:1)
    "dark_rule": "273549",      # Dark blueprint rule
    # Semantic Data Palette (colorblind-safe & high-contrast)
    "team_a": "B44C1E",         # Burnt Terracotta / Rust (Team A)
    "team_a_hi": "D96B38",      # Terracotta highlight
    "team_a_soft": "F7E3D7",    # Pale terracotta tint
    "team_b": "0F6B75",         # Deep Editorial Teal (Team B)
    "team_b_hi": "18929E",      # Teal highlight
    "team_b_soft": "D8F0F2",    # Pale teal tint
    "amber": "92400E",          # High-contrast WCAG AAA amber ink (>= 7.1:1 on paper)
    "amber_hi": "E59B1A",       # Amber glow
    "crimson": "B91C1C",        # 61st-minute overrun / warning
    "crimson_hi": "E11D48",     # Bright overrun accent on dark
    "slate_stage": "475569",    # Intake stage slate
    "teal_stage": "0E7490",     # Processing stage teal
}


def _fmt_int(n: Any) -> str:
    if n is None:
        return "?"
    return f"{int(round(float(n))):,}".replace(",", ".")


def _fmt_pct(r: Optional[float], dec: int = 0) -> str:
    if r is None:
        return "chưa xác định"
    val = r * 100.0
    if dec == 0 and abs(val - round(val)) < 1e-6:
        return f"{int(round(val))}%"
    return f"{val:.1f}%".replace(".", ",")


def _fit_font_size(text: str, box_w_pt: float, base_sz: float, max_lines: int = 1, min_sz: float = 8.2) -> float:
    """Dynamically shrink font size when long Vietnamese labels (+35%) exceed single-line capacity."""
    if not text:
        return base_sz
    avail_w = max(24.0, box_w_pt - 8.0)
    est_w = len(text) * base_sz * 0.56 * 1.18
    cap_w = avail_w * max_lines
    if est_w <= cap_w:
        return base_sz
    return max(min_sz, round(base_sz * (cap_w / est_w) * 0.96, 1))


def _add_minimal_header(
    slide,
    kicker: str,
    title: str,
    subtitle: str,
    page_tag: str,
    dark: bool = False,
    title_size: float = 27.0,
    ablate_craft: bool = False,
    return_slide_idx: Optional[int] = None,
    slides_ref: Optional[List[Any]] = None,
):
    """Editorial masthead with zero bottom-pill clutter and collision-proof dynamic subtitle y."""
    ink = PAL["dark_ink"] if dark else PAL["ink"]
    sub = PAL["dark_sub"] if dark else PAL["ink_sub"]
    accent = "F59E0B" if dark else PAL["team_a"]
    rule_col = PAL["dark_rule"] if dark else PAL["hairline"]

    if not ablate_craft:
        vc.add_custgeom_bezier_path(
            slide, [("M", (44.0, 24.0)), ("L", (916.0, 24.0))],
            name="masthead_rule", line_hex=rule_col, line_w_pt=0.75, closed_fill=False,
        )

    vc.add_editorial_text(
        slide, 44.0, 28.0, 620.0, 18.0,
        [{"align": "left", "space_after": 0, "line_spacing_pct": 108,
          "runs": [{"text": kicker.upper(), "font": "Segoe UI", "size": 9.2, "bold": True, "color": accent, "spacing_pt": 1.2}]}],
        name="auto_kicker", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=False,
    )

    if return_slide_idx is not None and slides_ref is not None:
        vc.add_editorial_text(
            slide, 758.0, 26.0, 158.0, 22.0,
            [{"align": "right", "space_after": 0, "line_spacing_pct": 108,
              "runs": [{"text": f"↑ Mục lục · {page_tag}", "font": "Segoe UI", "size": 9.5, "bold": True, "color": sub}]}],
            name="auto_nav_top", pad_x_in=0.04, pad_y_in=0.02, auto_expand_h=False,
            hyperlink_slide_idx=return_slide_idx, prs_slides_ref=slides_ref,
        )
    else:
        vc.add_editorial_text(
            slide, 720.0, 28.0, 196.0, 18.0,
            [{"align": "right", "space_after": 0, "line_spacing_pct": 108,
              "runs": [{"text": page_tag, "font": "Consolas", "size": 9.2, "color": sub}]}],
            name="auto_page_tag", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=False,
        )

    t_font = "Calibri" if ablate_craft else "Georgia"
    t_sz = 20.0 if ablate_craft else title_size
    # Auto-shrink title dynamically if long Vietnamese label would exceed 2 lines
    t_sz = _fit_font_size(title, 872.0, t_sz, max_lines=2, min_sz=16.5)
    t_paras = [{"align": "left", "space_after": 1.0, "line_spacing_pct": 106,
                "runs": [{"text": title, "font": t_font, "size": t_sz, "bold": True, "color": ink}]}]
    est_h = vc.estimate_vn_windows_height_pt(t_paras, 872.0, 1.5, 1.5, 1.0, 1.0)
    vc.add_editorial_text(
        slide, 44.0, 46.0, 872.0, max(36.0, est_h),
        t_paras, name="auto_headline", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=True,
    )

    sub_y = min(106.0, 46.0 + max(36.0, est_h) + 2.0)
    if subtitle:
        sub_sz = _fit_font_size(subtitle, 868.0, 10.8, max_lines=2, min_sz=8.8)
        vc.add_editorial_text(
            slide, 44.0, sub_y, 868.0, 24.0,
            [{"align": "left", "space_after": 0.0, "line_spacing_pct": 114,
              "runs": [{"text": subtitle, "font": "Segoe UI", "size": sub_sz, "italic": not ablate_craft, "color": sub}]}],
            name="auto_subtitle", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=True,
        )


def _add_minimal_footer(slide, note: str, dark: bool = False):
    """Quiet editorial footnote hairline — ZERO multi-pill clutter."""
    rule_col = PAL["dark_rule"] if dark else PAL["hairline"]
    ink = PAL["dark_sub"] if dark else PAL["ink_muted"]
    vc.add_custgeom_bezier_path(
        slide, [("M", (44.0, 500.0)), ("L", (916.0, 500.0))],
        name="footer_rule", line_hex=rule_col, line_w_pt=0.6, closed_fill=False,
    )
    f_sz = _fit_font_size(note, 872.0, 9.2, max_lines=2, min_sz=8.2)
    vc.add_editorial_text(
        slide, 44.0, 503.0, 872.0, 32.0,
        [{"align": "left", "space_after": 0, "line_spacing_pct": 110,
          "runs": [{"text": note, "font": "Segoe UI", "size": f_sz, "color": ink}]}],
        name="auto_footer_note", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=True,
    )


def _add_annular_sector_custgeom(
    slide,
    cx: float, cy: float,
    r_in: float, r_out: float,
    start_deg: float, sweep_deg: float,
    name: str,
    grad_stops: Optional[List[Tuple[int, str, float]]] = None,
    fill_hex: Optional[str] = None,
    line_hex: Optional[str] = None,
    line_w_pt: float = 0.8,
    shadow: Optional[Dict[str, Any]] = None,
    n_seg: int = 40,
):
    """Build a precision annular dial sector as native <a:custGeom> polygon."""
    from shapely.geometry import Polygon
    import numpy as np
    if abs(sweep_deg) < 0.05:
        return
    a1 = np.linspace(math.radians(start_deg), math.radians(start_deg + sweep_deg), max(8, n_seg))
    a2 = a1[::-1]
    pts = [(cx + r_out * math.cos(a), cy + r_out * math.sin(a)) for a in a1]
    pts += [(cx + r_in * math.cos(a), cy + r_in * math.sin(a)) for a in a2]
    poly = Polygon(pts)
    if not poly.is_valid:
        poly = poly.buffer(0)
    vc.add_custgeom_polygon(
        slide, poly, name=name,
        fill_hex=fill_hex, grad_stops=grad_stops, grad_angle_deg=135.0,
        line_hex=line_hex, line_w_pt=line_w_pt, shadow=shadow,
    )


def _draw_precision_chronometer(
    slide,
    m: Dict[str, Any],
    cx: float, cy: float,
    r_outer: float = 124.0,
    dark: bool = True,
    ablate_custgeom: bool = False,
):
    """100% Editable <a:custGeom> 61-Minute Precision Radial Chronometer (outclasses T113 Cinema v3!)."""
    intake = m["intake_min"]
    wait = m["wait_min"]
    proc = m["process_min"]
    total = m["total_min"]
    sla = float(m["deadline_min"])

    # Outer precision bezel & subtle recessed dial face
    if not ablate_custgeom:
        vc.add_vector_circle(
            slide, cx, cy, r_outer + 12.0, name="!!chrono_bezel",
            grad_stops=[(0, "1E293B", 100), (50, "0F172A", 100), (100, "1E293B", 100)] if dark else [(0, "ECE6DB", 100), (100, "DFD7C8", 100)],
            line_hex="334155" if dark else "C4BBAE", line_w_pt=1.2,
            shadow={"blur_pt": 14.0, "dist_pt": 5.0, "dir_deg": 90.0, "alpha_pct": 35.0, "hex": "000000"},
        )
        vc.add_vector_circle(
            slide, cx, cy, r_outer + 2.0, name="!!chrono_face",
            fill_hex="0B1220" if dark else "FAF7F2",
            line_hex="1E293B" if dark else "D6CFC2", line_w_pt=0.8,
        )
        # 60 precision minute tick marks around dial (12 o'clock = -90 deg = 0 min, 60 min = full circle)
        tick_cmds = []
        major_cmds = []
        for minute in range(60):
            ang = math.radians(-90.0 + minute * 6.0)
            is_maj = (minute % 5 == 0)
            r0 = r_outer - (10.0 if is_maj else 5.5)
            r1 = r_outer - 1.5
            seg = [("M", (cx + r0 * math.cos(ang), cy + r0 * math.sin(ang))),
                   ("L", (cx + r1 * math.cos(ang), cy + r1 * math.sin(ang)))]
            if is_maj:
                major_cmds.extend(seg)
            else:
                tick_cmds.extend(seg)
        vc.add_custgeom_bezier_path(slide, tick_cmds, name="chrono_ticks_minor", line_hex="334155" if dark else "B8AFA0", line_w_pt=0.7, closed_fill=False)
        vc.add_custgeom_bezier_path(slide, major_cmds, name="chrono_ticks_major", line_hex="94A3B8" if dark else "475569", line_w_pt=1.35, closed_fill=False)

    # Map stages onto 60-minute ring (6 deg per minute; > 60 min shows outer crimson overrun arc!)
    r_arc_in = r_outer - 34.0
    r_arc_out = r_outer - 12.0
    if not m["has_missing_stage"] and total is not None:
        cur_min = 0.0
        # 1. Intake arc
        if intake and intake > 0:
            sw = min(intake, sla) * 6.0
            _add_annular_sector_custgeom(
                slide, cx, cy, r_arc_in, r_arc_out, -90.0 + cur_min * 6.0, sw,
                name="!!stage_intake",
                grad_stops=[(0, "64748B", 100), (100, "475569", 100)],
                line_hex="94A3B8", line_w_pt=0.7,
            )
            cur_min += intake
        # 2. Wait arc (dominant bottleneck highlight!)
        if wait and wait > 0:
            sw = min(wait, max(0.0, sla - cur_min)) * 6.0
            if sw > 0.1:
                _add_annular_sector_custgeom(
                    slide, cx, cy, r_arc_in - 2.0, r_arc_out + 2.0, -90.0 + cur_min * 6.0, sw,
                    name="!!stage_wait",
                    grad_stops=[(0, "F59E0B", 100), (55, "D97706", 100), (100, "B45309", 100)],
                    line_hex="FDE68A", line_w_pt=1.0,
                    shadow={"blur_pt": 10.0, "dist_pt": 0.0, "dir_deg": 90.0, "alpha_pct": 30.0, "hex": "F59E0B"},
                )
            cur_min += wait
        # 3. Processing arc (up to 60 min + overrun!)
        if proc and proc > 0:
            in_sla = min(proc, max(0.0, sla - cur_min))
            if in_sla > 0.05:
                _add_annular_sector_custgeom(
                    slide, cx, cy, r_arc_in, r_arc_out, -90.0 + cur_min * 6.0, in_sla * 6.0,
                    name="!!stage_process",
                    grad_stops=[(0, "0EA5E9", 100), (100, "0284C7", 100)],
                    line_hex="7DD3FC", line_w_pt=0.7,
                )
            overrun = max(0.0, (cur_min + proc) - sla)
            if overrun > 0.01:
                # Overrun crimson wedge protruding outside the 60-min perimeter (visual hook!)
                _add_annular_sector_custgeom(
                    slide, cx, cy, r_arc_out + 3.0, r_outer + 17.0,
                    -90.0, max(10.0, overrun * 6.0),
                    name="!!stage_overrun",
                    grad_stops=[(0, "F43F5E", 100), (100, "BE123C", 100)],
                    line_hex="FDA4AF", line_w_pt=1.1,
                    shadow={"blur_pt": 10.0, "dist_pt": 0.0, "dir_deg": 90.0, "alpha_pct": 45.0, "hex": "E11D48"},
                )
    else:
        # Missing stage: dashed uncertainty arc so ZERO fake value is implied!
        vc.add_vector_arc(
            slide, cx, cy, (r_arc_in + r_arc_out) * 0.5, -90.0, 310.0,
            name="!!stage_missing_arc", line_hex="F59E0B", line_w_pt=14.0, line_alpha_pct=55.0, dash="dash",
        )

    # 60-minute SLA vertical index needle at 12 o'clock
    vc.add_custgeom_bezier_path(
        slide, [("M", (cx, cy - r_outer - 18.0)), ("L", (cx, cy - r_arc_in + 8.0))],
        name="sla_60_needle", line_hex="F43F5E" if dark else "B91C1C", line_w_pt=2.0, closed_fill=False,
    )

    # Center focal readout inside chronometer
    big_val = "?" if m["has_missing_stage"] else f"{_fmt_int(total)}"
    unit_lbl = "chưa biết tổng" if m["has_missing_stage"] else "PHÚT TỔNG"
    delta_txt = (
        "Khâu Chờ: chưa biết" if m["has_missing_stage"]
        else (f"Trễ {_fmt_int(m['delta_vs_deadline'])} phút so với hạn {_fmt_int(sla)} phút"
              if m["delta_vs_deadline"] > 0
              else (f"Sớm {_fmt_int(abs(m['delta_vs_deadline']))} phút so với hạn {_fmt_int(sla)} phút"
                    if m["delta_vs_deadline"] < 0 else f"Đúng hạn {_fmt_int(sla)} phút"))
    )
    vc.add_editorial_text(
        slide, cx - 76.0, cy - 42.0, 152.0, 52.0,
        [{"align": "center", "space_after": 0, "line_spacing_pct": 100,
          "runs": [{"text": big_val, "font": "Georgia", "size": 44.0, "bold": True,
                    "color": "F8FAFC" if dark else PAL["ink"]}]}],
        name="chrono_center_num", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=False,
    )
    vc.add_editorial_text(
        slide, cx - 76.0, cy + 8.0, 152.0, 20.0,
        [{"align": "center", "space_after": 0, "line_spacing_pct": 105,
          "runs": [{"text": unit_lbl, "font": "Consolas", "size": 9.8, "bold": True,
                    "color": "F59E0B" if dark else PAL["team_a"]}]}],
        name="chrono_center_unit", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=False,
    )
    vc.add_editorial_text(
        slide, cx - 82.0, cy + 28.0, 164.0, 34.0,
        [{"align": "center", "space_after": 0, "line_spacing_pct": 112,
          "runs": [{"text": delta_txt, "font": "Segoe UI", "size": 9.2,
                    "color": "FDA4AF" if (dark and (m["delta_vs_deadline"] or 0) > 0) else ("CBD5E1" if dark else PAL["ink_sub"])}]}],
        name="chrono_center_delta", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=False,
    )


def _draw_alluvial_simpson_canvas(
    slide, m: Dict[str, Any],
    x_left: float = 76.0, x_mid: float = 415.0, x_right: float = 755.0,
    y_top: float = 148.0, h_total: float = 290.0,
    ablate_custgeom: bool = False,
):
    """Continuous Cubic-Bezier Alluvial Flow Mosaic illustrating the 10,000-case Simpson's Paradox.

    Flow: [Đội A / Đội B totals] ==(smooth cubicBezTo ribbons)==> [Đơn giản / Phức tạp volume]
          ==(smooth cubicBezTo ribbons)==> [Tỉ lệ đúng hạn từng nhóm: B dẫn A +5 đpt ở cả hai!]
    """
    a_s_n = max(1, m["a_s_tot"] or 1)
    a_c_n = max(1, m["a_c_tot"] or 1)
    b_s_n = max(1, m["b_s_tot"] or 1)
    b_c_n = max(1, m["b_c_tot"] or 1)
    tot_all = a_s_n + a_c_n + b_s_n + b_c_n
    gap = 22.0
    usable_h = h_total - gap
    scale = usable_h / float(tot_all)

    # Column 1: Team A (top) & Team B (bottom)
    h_a = (a_s_n + a_c_n) * scale
    h_b = (b_s_n + b_c_n) * scale
    y_a0, y_a1 = y_top, y_top + h_a
    y_b0, y_b1 = y_a1 + gap, y_a1 + gap + h_b

    # Split Team A into Simple (top) and Complex (bottom)
    h_as = max(8.0, a_s_n * scale)
    h_ac = max(8.0, h_a - h_as)
    h_bs = max(8.0, b_s_n * scale)
    h_bc = max(8.0, h_b - h_bs)

    # Column 2: Simple group (top: A-S + B-S) and Complex group (bottom: A-C + B-C)
    h_simp = h_as + h_bs
    h_comp = h_ac + h_bc
    ym_s0 = y_top
    ym_as_end = ym_s0 + h_as
    ym_bs_end = ym_as_end + h_bs
    ym_c0 = ym_bs_end + gap
    ym_ac_end = ym_c0 + h_ac
    ym_bc_end = ym_ac_end + h_bc

    bar_w = 22.0
    # Draw smooth S-curve ribbons from Col 1 -> Col 2
    ribbons = [
        ("!!rib_AS", x_left + bar_w, y_a0, y_a0 + h_as, x_mid, ym_s0, ym_as_end,
         [(0, PAL["team_a"], 78), (100, PAL["team_a_hi"], 58)], PAL["team_a"]),
        ("!!rib_AC", x_left + bar_w, y_a0 + h_as, y_a1, x_mid, ym_c0, ym_ac_end,
         [(0, PAL["team_a"], 52), (100, "92400E", 42)], PAL["team_a"]),
        ("!!rib_BS", x_left + bar_w, y_b0, y_b0 + h_bs, x_mid, ym_as_end, ym_bs_end,
         [(0, PAL["team_b"], 58), (100, PAL["team_b_hi"], 48)], PAL["team_b"]),
        ("!!rib_BC", x_left + bar_w, y_b0 + h_bs, y_b1, x_mid, ym_ac_end, ym_bc_end,
         [(0, PAL["team_b"], 80), (100, PAL["team_b_hi"], 62)], PAL["team_b"]),
    ]
    for rname, x0, y0t, y0b, x1, y1t, y1b, gstops, scol in ribbons:
        if ablate_custgeom:
            # Ablated mode: straight polygon band
            from shapely.geometry import Polygon
            vc.add_custgeom_polygon(slide, Polygon([(x0, y0t), (x1, y1t), (x1, y1b), (x0, y0b)]),
                                    name=rname, fill_hex=scol, fill_alpha_pct=45.0)
        else:
            vc.add_bezier_ribbon(
                slide, x0, y0t, y0b, x1, y1t, y1b,
                name=rname, grad_stops=gstops, line_hex=scol, line_w_pt=0.5, tension=0.48,
            )

    # Column 1 & Column 2 architectural vertical pillars
    vc.add_rounded_panel_custgeom(
        slide, x_left, y_a0, bar_w, h_a, 4.0, name="col1_teamA",
        grad_stops=[(0, PAL["team_a_hi"], 100), (100, PAL["team_a"], 100)],
        shadow={"blur_pt": 6.0, "dist_pt": 2.0, "dir_deg": 90.0, "alpha_pct": 18.0, "hex": "0F172A"},
    )
    vc.add_rounded_panel_custgeom(
        slide, x_left, y_b0, bar_w, h_b, 4.0, name="col1_teamB",
        grad_stops=[(0, PAL["team_b_hi"], 100), (100, PAL["team_b"], 100)],
        shadow={"blur_pt": 6.0, "dist_pt": 2.0, "dir_deg": 90.0, "alpha_pct": 18.0, "hex": "0F172A"},
    )
    # Column 2 pillars (Simple vs Complex strata)
    vc.add_rounded_panel_custgeom(
        slide, x_mid, ym_s0, bar_w, h_as, 3.0, name="col2_AS", fill_hex=PAL["team_a"],
    )
    vc.add_rounded_panel_custgeom(
        slide, x_mid, ym_as_end, bar_w, h_bs, 3.0, name="col2_BS", fill_hex=PAL["team_b"],
    )
    vc.add_rounded_panel_custgeom(
        slide, x_mid, ym_c0, bar_w, h_ac, 3.0, name="col2_AC", fill_hex=PAL["team_a"], fill_alpha_pct=80.0,
    )
    vc.add_rounded_panel_custgeom(
        slide, x_mid, ym_ac_end, bar_w, h_bc, 3.0, name="col2_BC", fill_hex=PAL["team_b"],
    )

    # Column 3 (Right): Stratified On-Time Rate comparison cards connected by crisp hairlines
    # Simple card (top) & Complex card (bottom)
    card_x = x_mid + 64.0
    card_w = 420.0
    for grp_idx, (grp_lbl, ra, rb, na_ok, na_tot, nb_ok, nb_tot, cy_card, anchor_y) in enumerate([
        ("NHÓM ĐƠN GIẢN", m["r_a_s"], m["r_b_s"], m["a_s_ok"], m["a_s_tot"], m["b_s_ok"], m["b_s_tot"],
         ym_s0 + 4.0, (ym_s0 + ym_bs_end) * 0.5),
        ("NHÓM PHỨC TẠP", m["r_a_c"], m["r_b_c"], m["a_c_ok"], m["a_c_tot"], m["b_c_ok"], m["b_c_tot"],
         ym_c0 + 4.0, (ym_c0 + ym_bc_end) * 0.5),
    ]):
        ch = 128.0
        # Curved connector from Column 2 stratum to Stratified Performance Card
        vc.add_custgeom_bezier_path(
            slide,
            [("M", (x_mid + bar_w + 2.0, anchor_y)),
             ("C", ((x_mid + bar_w + 26.0, anchor_y), (card_x - 24.0, cy_card + ch * 0.5), (card_x - 4.0, cy_card + ch * 0.5)))],
            name=f"conn_col2_card_{grp_idx}", line_hex=PAL["hairline"], line_w_pt=1.4, closed_fill=False,
        )
        vc.add_rounded_panel_custgeom(
            slide, card_x, cy_card, card_w, ch, 8.0, name=f"strata_card_{grp_idx}",
            fill_hex=PAL["card"], line_hex=PAL["hairline"], line_w_pt=0.9,
            shadow={"blur_pt": 10.0, "dist_pt": 3.0, "dir_deg": 90.0, "alpha_pct": 10.0, "hex": "0F172A"},
        )
        # Stratum delta badge
        if ra is not None and rb is not None:
            diff_pp = round((rb - ra) * 100.0, 1)
            if abs(diff_pp) < 0.05:
                d_txt = "Bằng nhau (0 đpt)"
                d_col = PAL["ink_sub"]
            elif diff_pp > 0:
                d_txt = f"{m['team_b_name']} dẫn +{diff_pp:g} đpt"
                d_col = PAL["team_b"]
            else:
                d_txt = f"{m['team_a_name']} dẫn +{abs(diff_pp):g} đpt"
                d_col = PAL["team_a"]
        else:
            d_txt = "Không so sánh được (mẫu = 0)"
            d_col = PAL["crimson"]

        vc.add_editorial_text(
            slide, card_x + 14.0, cy_card + 10.0, 180.0, 20.0,
            [{"align": "left", "space_after": 0, "line_spacing_pct": 105,
              "runs": [{"text": grp_lbl, "font": "Segoe UI", "size": 9.8, "bold": True, "color": PAL["ink_muted"]}]}],
            name=f"strata_hdr_{grp_idx}", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=False,
        )
        vc.add_editorial_text(
            slide, card_x + 190.0, cy_card + 10.0, 216.0, 22.0,
            [{"align": "right", "space_after": 0, "line_spacing_pct": 105,
              "runs": [{"text": d_txt, "font": "Segoe UI", "size": _fit_font_size(d_txt, 216.0, 10.2, 1, 8.2), "bold": True, "color": d_col}]}],
            name=f"strata_delta_{grp_idx}", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=True,
        )

        # Horizontal precision bars inside card for Team A & Team B
        bar_x0 = card_x + 114.0
        bar_max_w = 198.0
        for row_i, (tname, rate, ok_n, tot_n, bcol, gstops) in enumerate([
            (m["team_a_name"], ra, na_ok, na_tot, PAL["team_a"], [(0, PAL["team_a"], 100), (100, PAL["team_a_hi"], 100)]),
            (m["team_b_name"], rb, nb_ok, nb_tot, PAL["team_b"], [(0, PAL["team_b"], 100), (100, PAL["team_b_hi"], 100)]),
        ]):
            ry = cy_card + 42.0 + row_i * 40.0
            vc.add_editorial_text(
                slide, card_x + 12.0, ry - 4.0, 98.0, 32.0,
                [{"align": "left", "space_after": 0, "line_spacing_pct": 102,
                  "runs": [{"text": tname, "font": "Segoe UI", "size": _fit_font_size(tname, 98.0, 10.2, 2, 8.2), "bold": True, "color": PAL["ink"]}]}],
                name=f"strata_lbl_{grp_idx}_{row_i}", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=True,
            )
            # Track background
            vc.add_rounded_panel_custgeom(
                slide, bar_x0, ry + 1.0, bar_max_w, 16.0, 3.5,
                name=f"strata_trk_{grp_idx}_{row_i}", fill_hex="EFECE6",
            )
            if rate is not None:
                bw = max(4.0, bar_max_w * max(0.0, min(1.0, rate)))
                vc.add_rounded_panel_custgeom(
                    slide, bar_x0, ry + 1.0, bw, 16.0, 3.5,
                    name=f"!!bar_g{grp_idx}_r{row_i}", grad_stops=gstops, grad_angle_deg=0.0,
                )
            pct_str = _fmt_pct(rate, 0)
            vc.add_editorial_text(
                slide, bar_x0 + bar_max_w + 8.0, ry - 4.0, 90.0, 26.0,
                [{"align": "left", "space_after": 0, "line_spacing_pct": 105,
                  "runs": [{"text": pct_str, "font": "Consolas", "size": 12.0 if rate is not None else 8.4, "bold": True, "color": bcol}]}],
                name=f"strata_val_{grp_idx}_{row_i}", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=True,
            )
            vc.add_editorial_text(
                slide, bar_x0, ry + 20.0, 280.0, 16.0,
                [{"align": "left", "space_after": 0, "line_spacing_pct": 105,
                  "runs": [{"text": f"{_fmt_int(ok_n)} / {_fmt_int(tot_n)} hồ sơ đúng hạn", "font": "Segoe UI", "size": 8.6, "color": PAL["ink_muted"]}]}],
                name=f"strata_cnt_{grp_idx}_{row_i}", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=False,
            )

    # Column labels above pillars
    vc.add_editorial_text(
        slide, x_left - 24.0, y_top - 26.0, 140.0, 22.0,
        [{"align": "left", "space_after": 0, "runs": [{"text": "TỔNG HỒ SƠ MỖI ĐỘI", "font": "Segoe UI", "size": 8.8, "bold": True, "color": PAL["ink_muted"]}]}],
        name="alluv_col1_hdr", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=False,
    )
    vc.add_editorial_text(
        slide, x_mid - 50.0, y_top - 26.0, 160.0, 22.0,
        [{"align": "center", "space_after": 0, "runs": [{"text": "CƠ CẤU ĐỘ KHÓ (90/10)", "font": "Segoe UI", "size": 8.8, "bold": True, "color": PAL["ink_muted"]}]}],
        name="alluv_col2_hdr", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=False,
    )
    # Left labels for Team A / Team B
    vc.add_editorial_text(
        slide, 42.0, y_a0 + h_a * 0.5 - 22.0, 30.0, 44.0,
        [{"align": "right", "space_after": 0, "runs": [{"text": "A", "font": "Georgia", "size": 22.0, "bold": True, "color": PAL["team_a"]}]}],
        name="alluv_lbl_A", pad_x_in=0.01, pad_y_in=0.01, auto_expand_h=False,
    )
    vc.add_editorial_text(
        slide, 42.0, y_b0 + h_b * 0.5 - 22.0, 30.0, 44.0,
        [{"align": "right", "space_after": 0, "runs": [{"text": "B", "font": "Georgia", "size": 22.0, "bold": True, "color": PAL["team_b"]}]}],
        name="alluv_lbl_B", pad_x_in=0.01, pad_y_in=0.01, auto_expand_h=False,
    )
    # High-contrast WCAG AAA ribbon badges (solid dark backing, >= 0.175 in optical padding)
    vc.add_editorial_text(
        slide, x_left + 38.0, y_a0 + h_as * 0.5 - 15.0, 232.0, 30.0,
        [{"align": "center", "space_after": 0,
          "runs": [{"text": f"Đơn giản: {_fmt_int(m['a_s_tot'])} ca ({int(round(m['a_s_share']*100))}%)", "font": "Segoe UI", "size": 9.6, "bold": True, "color": "FFFFFF"}]}],
        name="alluv_txt_AS", fill_hex="7C2D12", pad_x_in=0.18, pad_y_in=0.08, auto_expand_h=True,
    )
    vc.add_editorial_text(
        slide, x_left + 38.0, y_b0 + h_bs + h_bc * 0.5 - 15.0, 232.0, 30.0,
        [{"align": "center", "space_after": 0,
          "runs": [{"text": f"Phức tạp: {_fmt_int(m['b_c_tot'])} ca ({int(round(m['b_c_share']*100))}%)", "font": "Segoe UI", "size": 9.6, "bold": True, "color": "FFFFFF"}]}],
        name="alluv_txt_BC", fill_hex="0B4F57", pad_x_in=0.18, pad_y_in=0.08, auto_expand_h=True,
    )


def _draw_fulcrum_balance_canvas(
    slide, m: Dict[str, Any],
    mode: str = "equal50",  # "observed" or "equal50"
    cx: float = 480.0, cy: float = 285.0,
):
    """Precision Mechanical Fulcrum / Slope Balance showing Observed vs 50/50 Counterfactual."""
    x_l, x_r = 120.0, 840.0
    # Horizontal axis 50%..100%
    def pct_to_x(r: Optional[float]) -> float:
        if r is None:
            return x_l + (x_r - x_l) * 0.5
        val = max(0.50, min(1.00, r))
        return x_l + (val - 0.50) / 0.50 * (x_r - x_l)

    # Editorial scale baseline
    y_axis = 418.0
    vc.add_custgeom_bezier_path(
        slide, [("M", (x_l, y_axis)), ("L", (x_r, y_axis))],
        name="scale_axis_line", line_hex=PAL["ink_muted"], line_w_pt=1.0, closed_fill=False,
    )
    for tick_p in (50, 60, 70, 80, 90, 100):
        tx = pct_to_x(tick_p / 100.0)
        vc.add_custgeom_bezier_path(
            slide, [("M", (tx, 152.0)), ("L", (tx, y_axis + 5.0))],
            name=f"grid_t_{tick_p}", line_hex=PAL["hairline"], line_w_pt=0.65, dash="sysDot", closed_fill=False,
        )
        vc.add_editorial_text(
            slide, tx - 22.0, y_axis + 8.0, 44.0, 18.0,
            [{"align": "center", "space_after": 0,
              "runs": [{"text": f"{tick_p}%", "font": "Consolas", "size": 9.5, "color": PAL["ink_muted"]}]}],
            name=f"grid_lbl_{tick_p}", pad_x_in=0.01, pad_y_in=0.01, auto_expand_h=False,
        )

    # Two calibrated balance beams: Team A (y=210) & Team B (y=335)
    for idx_t, (tname, rs, rc, r_obs, r_eq, share_s, col, col_hi, y_beam) in enumerate([
        (m["team_a_name"], m["r_a_s"], m["r_a_c"], m["r_a_all"], m["r_a_eq"], m["a_s_share"],
         PAL["team_a"], PAL["team_a_hi"], 212.0),
        (m["team_b_name"], m["r_b_s"], m["r_b_c"], m["r_b_all"], m["r_b_eq"], m["b_s_share"],
         PAL["team_b"], PAL["team_b_hi"], 338.0),
    ]):
        xs = pct_to_x(rs)
        xc = pct_to_x(rc)
        x_fulc = pct_to_x(r_eq if mode == "equal50" else r_obs)
        x_ghost = pct_to_x(r_obs if mode == "equal50" else r_eq)

        # Team label on left margin
        vc.add_editorial_text(
            slide, 38.0, y_beam - 22.0, 78.0, 46.0,
            [{"align": "left", "space_after": 0, "line_spacing_pct": 102,
              "runs": [{"text": tname, "font": "Georgia", "size": _fit_font_size(tname, 78.0, 13.5, 3, 8.2), "bold": True, "color": col}]}],
            name=f"fulc_tname_{idx_t}", pad_x_in=0.01, pad_y_in=0.01, auto_expand_h=True,
        )

        # Calibrated lever arm connecting Complex rate to Simple rate
        vc.add_custgeom_bezier_path(
            slide, [("M", (min(xs, xc), y_beam)), ("L", (max(xs, xc), y_beam))],
            name=f"!!beam_{idx_t}", line_hex=col, line_w_pt=4.0, closed_fill=False,
        )

        # Mass discs sized proportionally to weight (50/50 equalized vs 90/10 observed!)
        w_s = 0.50 if mode == "equal50" else share_s
        w_c = 0.50 if mode == "equal50" else (1.0 - share_s)
        r_disc_s = 10.0 + 18.0 * math.sqrt(max(0.05, w_s))
        r_disc_c = 10.0 + 18.0 * math.sqrt(max(0.05, w_c))

        if rc is not None:
            vc.add_vector_circle(
                slide, xc, y_beam, r_disc_c, name=f"!!mass_c_{idx_t}",
                grad_stops=[(0, col_hi, 100), (100, col, 100)], grad_radial=True,
                line_hex="FFFFFF", line_w_pt=1.4,
                shadow={"blur_pt": 6.0, "dist_pt": 2.0, "dir_deg": 90.0, "alpha_pct": 22.0, "hex": "0F172A"},
            )
            vc.add_editorial_text(
                slide, xc - 78.0, y_beam - r_disc_c - 22.0, 156.0, 20.0,
                [{"align": "center", "space_after": 0,
                  "runs": [{"text": f"Phức tạp: {_fmt_pct(rc, 0)} ({int(round(w_c*100))}%)", "font": "Segoe UI", "size": 9.2, "bold": True, "color": col}]}],
                name=f"mass_c_lbl_{idx_t}", pad_x_in=0.01, pad_y_in=0.01, auto_expand_h=False,
            )

        if rs is not None:
            vc.add_vector_circle(
                slide, xs, y_beam, r_disc_s, name=f"!!mass_s_{idx_t}",
                grad_stops=[(0, col_hi, 100), (100, col, 100)], grad_radial=True,
                line_hex="FFFFFF", line_w_pt=1.4,
                shadow={"blur_pt": 6.0, "dist_pt": 2.0, "dir_deg": 90.0, "alpha_pct": 22.0, "hex": "0F172A"},
            )
            vc.add_editorial_text(
                slide, xs - 78.0, y_beam - r_disc_s - 22.0, 156.0, 20.0,
                [{"align": "center", "space_after": 0,
                  "runs": [{"text": f"Đơn giản: {_fmt_pct(rs, 0)} ({int(round(w_s*100))}%)", "font": "Segoe UI", "size": 9.2, "bold": True, "color": col}]}],
                name=f"mass_s_lbl_{idx_t}", pad_x_in=0.01, pad_y_in=0.01, auto_expand_h=False,
            )

        # Ghost dashed reference arrow showing shift from Observed -> 50/50
        if mode == "equal50" and r_obs is not None and r_eq is not None and abs(x_fulc - x_ghost) > 6.0:
            vc.add_custgeom_bezier_path(
                slide,
                [("M", (x_ghost, y_beam + 20.0)),
                 ("C", (((x_ghost + x_fulc) * 0.5, y_beam + 32.0), ((x_ghost + x_fulc) * 0.5, y_beam + 32.0), (x_fulc, y_beam + 20.0)))],
                name=f"shift_arc_{idx_t}", line_hex=col, line_w_pt=1.25, dash="dash", closed_fill=False,
            )
            vc.add_editorial_text(
                slide, x_ghost - 54.0, y_beam + 32.0, 108.0, 18.0,
                [{"align": "center", "space_after": 0,
                  "runs": [{"text": f"Thực tế: {_fmt_pct(r_obs, 0)}", "font": "Consolas", "size": 8.6, "color": PAL["ink_muted"]}]}],
                name=f"ghost_lbl_{idx_t}", pad_x_in=0.01, pad_y_in=0.01, auto_expand_h=False,
            )

        # Precision triangular fulcrum prism under weighted center of mass!
        from shapely.geometry import Polygon
        prism = Polygon([(x_fulc, y_beam + 5.0), (x_fulc - 11.0, y_beam + 23.0), (x_fulc + 11.0, y_beam + 23.0)])
        vc.add_custgeom_polygon(
            slide, prism, name=f"!!fulcrum_{idx_t}",
            grad_stops=[(0, col_hi, 100), (100, col, 100)],
            line_hex=PAL["ink"], line_w_pt=0.9,
        )
        f_val = r_eq if mode == "equal50" else r_obs
        f_prefix = "Giả định 50/50" if mode == "equal50" else "Trọng tâm thực tế"
        vc.add_editorial_text(
            slide, x_fulc - 86.0, y_beam + 34.0, 172.0, 22.0,
            [{"align": "center", "space_after": 0,
              "runs": [{"text": f"{f_prefix}: {_fmt_pct(f_val, 0)}", "font": "Segoe UI", "size": 10.0, "bold": True, "color": col}]}],
            name=f"fulc_val_{idx_t}", pad_x_in=0.01, pad_y_in=0.01, auto_expand_h=False,
        )


def _flatten_metrics(data: Dict[str, Any]) -> Dict[str, Any]:
    raw = derive_metrics(data)
    f = raw["focal"]
    ta = raw["teams"]["A"]
    tb = raw["teams"]["B"]
    w = raw["winners"]
    ph = data.get("phrasing", {})
    has_missing = (f["intake_min"] is None or f["wait_min"] is None or f["process_min"] is None)
    has_zero_denom = (ta["simple_total"] == 0 or ta["complex_total"] == 0 or tb["simple_total"] == 0 or tb["complex_total"] == 0)
    both_win = w["simple"] if (w["simple"] == w["complex"] and w["simple"] in ("A", "B", "TIE")) else "MIXED"
    caveat_single = ph.get("caveat_single_vi", "Chỉ có một hồ sơ minh họa — chưa đủ để suy ra cả hệ thống hay quy lỗi.")
    caveat_hypo = ph.get("caveat_hypo_vi", "Phép so 50/50 là tình huống giả định. Chênh lệch quan sát chưa chứng minh nguyên nhân hoặc năng lực của đội.")
    return {
        "raw": raw,
        "title_vi": data.get("title_vi", "Ai đã lấy mất phút thứ 61?"),
        "title_en": data.get("title_en", "Who Took the 61st Minute?"),
        "total_cases": raw["grand_total"],
        "deadline_min": f["deadline_min"],
        "case_id": f["case_id"],
        "case_team": ta["label"] if f["team"] == "A" else tb["label"],
        "case_diff": data.get("subgroup_labels", {}).get(f["subgroup"], "Đơn giản"),
        "intake_min": f["intake_min"],
        "wait_min": f["wait_min"],
        "process_min": f["process_min"],
        "total_min": f["total_min"],
        "delta_vs_deadline": f["delta_min"],
        "has_missing_stage": has_missing,
        "has_zero_denom": has_zero_denom,
        "team_a_name": ta["label"],
        "team_b_name": tb["label"],
        "a_s_ok": ta["simple_on_time"], "a_s_tot": ta["simple_total"], "r_a_s": ta["simple_rate"],
        "a_c_ok": ta["complex_on_time"], "a_c_tot": ta["complex_total"], "r_a_c": ta["complex_rate"],
        "a_ok": ta["all_on_time"], "a_tot": ta["all_total"], "r_a_all": ta["all_rate"], "r_a_eq": ta["eq50_rate"],
        "a_s_share": ta["simple_share"],
        "a_c_share": ta["complex_share"],
        "b_s_ok": tb["simple_on_time"], "b_s_tot": tb["simple_total"], "r_b_s": tb["simple_rate"],
        "b_c_ok": tb["complex_on_time"], "b_c_tot": tb["complex_total"], "r_b_c": tb["complex_rate"],
        "b_ok": tb["all_on_time"], "b_tot": tb["all_total"], "r_b_all": tb["all_rate"], "r_b_eq": tb["eq50_rate"],
        "b_s_share": tb["simple_share"],
        "b_c_share": tb["complex_share"],
        "overall_winner": w["overall"],
        "both_strata_winner": both_win,
        "eq_winner": w["eq50"],
        "paradox_state": raw["paradox_state"],
        "single_case_caveat": caveat_single,
        "hypothetical_caveat": caveat_hypo,
        "causal_caveat": ph.get("caveat_hypo_vi", caveat_hypo),
    }


def build_flagship1_deck(
    out_pptx: Path,
    data: Optional[Dict[str, Any]] = None,
    gen: str = "gen3_master",
    ablate_custgeom: bool = False,
    ablate_craft: bool = False,
    ablate_layout_solver: bool = False,
) -> Dict[str, Any]:
    """Compile Flagship 1 ('Ai đã lấy mất phút thứ 61?') 9-slide editorial deck.

    Returns compile manifest dict with derived metrics and shape metadata.
    """
    if data is None:
        data = default_codex_dataset()
    m = _flatten_metrics(data)
    prs = vc.new_widescreen_prs()

    # Pre-create 9 slides so cross-slide offline hyperlinks resolve cleanly
    # S1: Obsidian dark cover + 61-min chronometer (unless gen1_alluvial uses paper)
    # S2..S9: Warm archival ivory paper (except S5 epilogue obsidian contrast bookend!)
    s1_dark = (gen != "gen1_alluvial") and (not ablate_craft)
    s5_dark = (gen in ("gen2_hybrid", "gen3_master")) and (not ablate_craft)

    slides = []
    for idx in range(9):
        if idx == 0 and s1_dark:
            sl = vc.add_blank_slide(prs, bg_hex=PAL["obsidian"])
        elif idx == 4 and s5_dark:
            sl = vc.add_blank_slide(prs, bg_hex=PAL["obsidian"])
        else:
            sl = vc.add_blank_slide(prs, bg_hex="FFFFFF" if ablate_craft else PAL["paper"])
        slides.append(sl)

    # -----------------------------------------------------------------------
    # SLIDE 1: FOCAL CASE #A-S-4500 — 61-MINUTE PRECISION CHRONOMETER
    # -----------------------------------------------------------------------
    s1 = slides[0]
    if m["has_missing_stage"]:
        s1_title = f"Hồ sơ #{m['case_id']}: khâu Chờ chưa biết — không suy tổng thời gian"
        s1_sub = f"Tiếp nhận {_fmt_int(m['intake_min'])} phút · Chờ chưa biết (?) · Xử lý {_fmt_int(m['process_min'])} phút · Hạn cam kết {_fmt_int(m['deadline_min'])} phút."
    elif (m["wait_min"] or 0) == 0:
        s1_title = f"Hồ sơ #{m['case_id']}: Chờ 0 phút — hoàn tất sớm {_fmt_int(abs(m['delta_vs_deadline']))} phút"
        s1_sub = f"Tổng {_fmt_int(m['total_min'])} phút · Tiếp nhận {_fmt_int(m['intake_min'])} phút · Chờ 0 phút · Xử lý {_fmt_int(m['process_min'])} phút · Hạn cam kết {_fmt_int(m['deadline_min'])} phút."
    else:
        s1_title = f"Ai đã lấy mất phút thứ {_fmt_int(m['total_min'])}? Khâu Chờ tốn {_fmt_int(m['wait_min'])} phút"
        s1_sub = f"Hồ sơ minh họa #{m['case_id']} ({m['case_team']}, nhóm {m['case_diff']}): trễ {_fmt_int(m['delta_vs_deadline'])} phút so với hạn {_fmt_int(m['deadline_min'])} phút — chỉ là 1 trường hợp, chưa đủ suy ra cả hệ thống."

    _add_minimal_header(s1, "HỒ SƠ HIỆN TRƯỜNG · NHỊP MỞ 90 GIÂY", s1_title, s1_sub, "01 / 09",
                        dark=s1_dark, title_size=26.5, ablate_craft=ablate_craft)

    if gen == "gen1_alluvial":
        # Branch 1A: Horizontal stacked editorial timeline bar
        bx, by, bw, bh = 68.0, 195.0, 824.0, 56.0
        tot_ref = max(61.0, float(m["total_min"] or 61.0))
        w_in = bw * (float(m["intake_min"] or 0) / tot_ref)
        w_wt = bw * (float(m["wait_min"] or 0) / tot_ref)
        w_pr = bw * (float(m["process_min"] or 0) / tot_ref)
        vc.add_rounded_panel_custgeom(s1, bx, by, max(8.0, w_in), bh, 4.0, "!!stage_intake", fill_hex=PAL["slate_stage"])
        if w_wt > 0:
            vc.add_rounded_panel_custgeom(s1, bx + w_in, by, w_wt, bh, 2.0, "!!stage_wait",
                                          grad_stops=[(0, PAL["amber_hi"], 100), (100, PAL["amber"], 100)])
        vc.add_rounded_panel_custgeom(s1, bx + w_in + w_wt, by, max(8.0, w_pr), bh, 4.0, "!!stage_process", fill_hex=PAL["teal_stage"])
        x60 = bx + bw * (float(m["deadline_min"]) / tot_ref)
        vc.add_custgeom_bezier_path(s1, [("M", (x60, by - 22.0)), ("L", (x60, by + bh + 22.0))],
                                    name="sla_60_line", line_hex=PAL["crimson"], line_w_pt=2.0, dash="dash", closed_fill=False)
        vc.add_editorial_text(
            s1, 68.0, 290.0, 824.0, 120.0,
            [{"align": "left", "space_after": 6.0, "runs": [{"text": f"Tiếp nhận {_fmt_int(m['intake_min'])} phút · Chờ {_fmt_int(m['wait_min'])} phút · Xử lý {_fmt_int(m['process_min'])} phút · Tổng {_fmt_int(m['total_min'])} phút (hạn {_fmt_int(m['deadline_min'])} phút).", "font": "Segoe UI", "size": 13.0, "bold": True, "color": PAL["ink"]}]},
             {"align": "left", "space_after": 0.0, "runs": [{"text": "Lưu ý: một hồ sơ minh họa chỉ giúp lần dấu điểm nghẽn quy trình, chưa đủ để đánh giá năng lực toàn đội hay cả hệ thống.", "font": "Segoe UI", "size": 11.5, "color": PAL["ink_sub"]}]}],
            name="s1_alluv_summary", pad_x_in=0.18, pad_y_in=0.14, fill_hex=PAL["card"], line_hex=PAL["hairline"], line_w_pt=0.8,
        )
    else:
        # Branch 1B / Gen 2 / Gen 3: Precision 61-Minute Native Vector Chronometer (left-center) + Editorial Breakdown (right)
        _draw_precision_chronometer(s1, m, cx=278.0, cy=306.0, r_outer=124.0, dark=s1_dark, ablate_custgeom=ablate_custgeom)

        # Right column: 3 unified editorial stage telemetry rows (name + exact unit in one paragraph!)
        rx = 486.0
        rw = 428.0
        wait_val_str = (
            "chưa biết (?)" if m["has_missing_stage"]
            else ("0 phút (không chờ)" if m["wait_min"] == 0 else f"{_fmt_int(m['wait_min'])} phút")
        )
        stage_rows = [
            ("TIẾP NHẬN: ", f"{_fmt_int(m['intake_min'])} phút", "94A3B8", "Khởi tạo và phân loại hồ sơ đầu vào."),
            ("CHỜ PHÂN LUỒNG: ", wait_val_str, "F59E0B",
             "Dữ liệu khâu Chờ khuyết — tuyệt đối không suy thành không." if m["has_missing_stage"]
             else ("Không phát sinh thời gian chờ trung gian." if m["wait_min"] == 0 else "Nút thắt dài nhất — chiếm phần lớn độ trễ của hồ sơ.")),
            ("XỬ LÝ CHUYÊN MÔN: ", f"{_fmt_int(m['process_min'])} phút", "38BDF8", "Thao tác nghiệp vụ trực tiếp trên hồ sơ."),
        ]
        for idx_r, (st_k, st_v, st_c, st_d) in enumerate(stage_rows):
            ry = 148.0 + idx_r * 76.0
            # Left vertical accent bar (custGeom)
            vc.add_rounded_panel_custgeom(
                s1, rx, ry + 4.0, 4.5, 56.0, 2.0, name=f"s1_accent_{idx_r}", fill_hex=st_c,
            )
            vc.add_editorial_text(
                s1, rx + 14.0, ry - 2.0, rw - 16.0, 26.0,
                [{"align": "left", "space_after": 0, "line_spacing_pct": 108,
                  "runs": [
                      {"text": st_k, "font": "Segoe UI", "size": 10.2, "bold": True, "color": st_c},
                      {"text": st_v, "font": "Consolas", "size": 13.0, "bold": True, "color": "F8FAFC" if s1_dark else PAL["ink"]},
                  ]}],
                name=f"s1_stk_{idx_r}", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=True,
            )
            vc.add_editorial_text(
                s1, rx + 14.0, ry + 26.0, rw - 16.0, 34.0,
                [{"align": "left", "space_after": 0, "line_spacing_pct": 115,
                  "runs": [{"text": st_d, "font": "Segoe UI", "size": 10.2, "color": "CBD5E1" if s1_dark else PAL["ink_sub"]}]}],
                name=f"s1_std_{idx_r}", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=True,
            )

        # Epistemic guard panel (optical padding >= 0.18 in!)
        vc.add_editorial_text(
            s1, rx, 384.0, rw, 98.0,
            [{"align": "left", "space_after": 3.0, "line_spacing_pct": 115,
              "runs": [{"text": "CÂU HỎI MỞ TRƯỚC KHI PHÓNG RỘNG 10.000 HỒ SƠ", "font": "Segoe UI", "size": 9.2, "bold": True, "color": "FDA4AF" if s1_dark else PAL["crimson"]}]},
             {"align": "left", "space_after": 0.0, "line_spacing_pct": 118,
              "runs": [{"text": m["single_case_caveat"] + f" · Bấm tiếp để đặt #{m['case_id']} vào toàn cảnh {_fmt_int(m['total_cases'])} hồ sơ.", "font": "Segoe UI", "size": 10.4, "color": "E2E8F0" if s1_dark else PAL["ink"]}]}],
            name="s1_epistemic_card",
            fill_hex="162235" if s1_dark else PAL["card"],
            line_hex="334155" if s1_dark else PAL["hairline"],
            line_w_pt=0.9, pad_x_in=0.18, pad_y_in=0.13, auto_expand_h=True,
        )

    _add_minimal_footer(s1, f"Dữ liệu báo cáo: {_fmt_int(m['total_cases'])} hồ sơ ({m['team_a_name']} {_fmt_int(m['a_tot'])}, {m['team_b_name']} {_fmt_int(m['b_tot'])}) · Ca minh họa #{m['case_id']} · Hạn cam kết {_fmt_int(m['deadline_min'])} phút.", dark=s1_dark)

    # -----------------------------------------------------------------------
    # SLIDE 2: POOLED 10,000 CASES — THE OVERALL TRAP
    # -----------------------------------------------------------------------
    s2 = slides[1]
    vc.add_morph_transition(s2, duration_ms=800)
    oa_pct = _fmt_pct(m["r_a_all"], 0)
    ob_pct = _fmt_pct(m["r_b_all"], 0)
    if m["overall_winner"] == "A":
        s2_title = f"Tổng hợp {_fmt_int(m['total_cases'])} hồ sơ: {m['team_a_name']} {oa_pct}, {m['team_b_name']} {ob_pct}"
        s2_sub = f"Nhìn bề mặt tổng hợp, {m['team_a_name']} đạt {oa_pct} so với {m['team_b_name']} {ob_pct} — nhưng liệu so sánh gộp này có đang che giấu cơ cấu đầu việc?"
    elif m["overall_winner"] == "B":
        s2_title = f"Tổng hợp {_fmt_int(m['total_cases'])} hồ sơ: {m['team_b_name']} {ob_pct}, {m['team_a_name']} {oa_pct}"
        s2_sub = f"Trên tổng thể, {m['team_b_name']} đạt {ob_pct} so với {m['team_a_name']} {oa_pct} — kiểm tra phân tầng độ khó ở nhịp tiếp theo."
    else:
        s2_title = f"Tổng hợp {_fmt_int(m['total_cases'])} hồ sơ: {m['team_a_name']} {oa_pct}, {m['team_b_name']} {ob_pct} (hòa)"
        s2_sub = f"Hai đội hòa nhau trên tổng thể ({m['team_a_name']} {oa_pct}, {m['team_b_name']} {ob_pct}) — kiểm tra phân tầng độ khó ở nhịp tiếp theo."

    _add_minimal_header(s2, "BỨC TRANH TỔNG HỢP · BẪY SỐ LIỆU GỘP", s2_title, s2_sub, "02 / 09",
                        dark=False, title_size=26.0, ablate_craft=ablate_craft)

    # Two grand editorial hero metric cards with curved progress arcs & proportional ribbons
    for idx_t, (tname, rate, ok_n, tot_n, col, col_hi, col_soft, cx_card) in enumerate([
        (m["team_a_name"], m["r_a_all"], m["a_ok"], m["a_tot"], PAL["team_a"], PAL["team_a_hi"], PAL["team_a_soft"], 44.0),
        (m["team_b_name"], m["r_b_all"], m["b_ok"], m["b_tot"], PAL["team_b"], PAL["team_b_hi"], PAL["team_b_soft"], 494.0),
    ]):
        cw, ch = 422.0, 266.0
        vc.add_rounded_panel_custgeom(
            s2, cx_card, 144.0, cw, ch, 10.0, name=f"s2_card_{idx_t}",
            fill_hex=PAL["card"], line_hex=PAL["hairline"], line_w_pt=0.9,
            shadow={"blur_pt": 12.0, "dist_pt": 3.5, "dir_deg": 90.0, "alpha_pct": 10.0, "hex": "0F172A"},
        )
        # Top color accent stripe
        vc.add_rounded_panel_custgeom(
            s2, cx_card + 18.0, 158.0, 64.0, 4.0, 2.0, name=f"s2_stripe_{idx_t}", fill_hex=col,
        )
        lbl_s2 = f"{tname.upper()} · TỔNG HỢP"
        vc.add_editorial_text(
            s2, cx_card + 18.0, 166.0, 268.0, 28.0,
            [{"align": "left", "space_after": 0, "line_spacing_pct": 104,
              "runs": [{"text": lbl_s2, "font": "Segoe UI", "size": _fit_font_size(lbl_s2, 268.0, 10.2, 2, 8.2), "bold": True, "color": PAL["ink_muted"]}]}],
            name=f"s2_lbl_{idx_t}", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=True,
        )
        # Giant editorial serif figure
        vc.add_editorial_text(
            s2, cx_card + 18.0, 198.0, 220.0, 68.0,
            [{"align": "left", "space_after": 0, "line_spacing_pct": 100,
              "runs": [{"text": _fmt_pct(rate, 0), "font": "Georgia", "size": 52.0, "bold": True, "color": col}]}],
            name=f"s2_hero_{idx_t}", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=False,
        )
        # Right circular gauge (100% editable custGeom ring!)
        gcx, gcy = cx_card + cw - 78.0, 226.0
        vc.add_vector_circle(s2, gcx, gcy, 44.0, name=f"s2_gbg_{idx_t}", fill_hex=col_soft, line_hex=PAL["hairline"], line_w_pt=0.6)
        if rate is not None:
            _add_annular_sector_custgeom(
                s2, gcx, gcy, 30.0, 44.0, -90.0, 360.0 * max(0.01, min(0.999, rate)),
                name=f"!!s2_ring_{idx_t}", grad_stops=[(0, col_hi, 100), (100, col, 100)],
            )
        vc.add_vector_circle(s2, gcx, gcy, 30.0, name=f"s2_gin_{idx_t}", fill_hex=PAL["card"])
        vc.add_editorial_text(
            s2, gcx - 28.0, gcy - 10.0, 56.0, 20.0,
            [{"align": "center", "space_after": 0,
              "runs": [{"text": f"{_fmt_int(tot_n)}", "font": "Consolas", "size": 10.0, "bold": True, "color": PAL["ink"]}]}],
            name=f"s2_gcnt_{idx_t}", pad_x_in=0.01, pad_y_in=0.01, auto_expand_h=False,
        )

        # Exact fraction & proportional progress bar
        vc.add_editorial_text(
            s2, cx_card + 18.0, 286.0, cw - 36.0, 24.0,
            [{"align": "left", "space_after": 0,
              "runs": [{"text": f"{_fmt_int(ok_n)} / {_fmt_int(tot_n)} hồ sơ đúng hạn ({_fmt_int(tot_n - ok_n)} hồ sơ trễ)", "font": "Segoe UI", "size": 11.2, "bold": True, "color": PAL["ink"]}]}],
            name=f"s2_frac_{idx_t}", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=False,
        )
        bar_w_full = cw - 36.0
        vc.add_rounded_panel_custgeom(s2, cx_card + 18.0, 318.0, bar_w_full, 18.0, 4.0, name=f"s2_barbg_{idx_t}", fill_hex="EFECE6")
        if rate is not None:
            vc.add_rounded_panel_custgeom(
                s2, cx_card + 18.0, 318.0, max(6.0, bar_w_full * rate), 18.0, 4.0,
                name=f"!!s2_bar_{idx_t}", grad_stops=[(0, col, 100), (100, col_hi, 100)], grad_angle_deg=0.0,
            )
        # Hint of hidden workload mix at card bottom (case counts, not competing %)
        s_cnt = m["a_s_tot"] if idx_t == 0 else m["b_s_tot"]
        c_cnt = m["a_c_tot"] if idx_t == 0 else m["b_c_tot"]
        vc.add_editorial_text(
            s2, cx_card + 18.0, 352.0, cw - 36.0, 40.0,
            [{"align": "left", "space_after": 0, "line_spacing_pct": 116,
              "runs": [{"text": f"Cơ cấu hồ sơ ẩn: {_fmt_int(s_cnt)} ca Đơn giản / {_fmt_int(c_cnt)} ca Phức tạp.", "font": "Segoe UI", "size": 10.2, "color": PAL["ink_sub"]}]}],
            name=f"s2_mixhint_{idx_t}", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=True,
        )

    # Bottom editorial callout question
    prompt_body = (
        f"Chỉ nhìn tỷ lệ gộp ({m['team_a_name']} {oa_pct}, {m['team_b_name']} {ob_pct}), phần lớn người xem dễ kết luận sớm. "
        f"Bấm tiếp để tách dòng chảy {_fmt_int(m['total_cases'])} hồ sơ theo độ khó."
    )
    vc.add_editorial_text(
        s2, 44.0, 424.0, 872.0, 62.0,
        [{"align": "left", "space_after": 0, "line_spacing_pct": 114,
          "runs": [{"text": "Câu hỏi mở trước khi phân tầng: ", "font": "Segoe UI", "size": _fit_font_size(prompt_body, 820.0, 11.0, 2, 9.0), "bold": True, "color": PAL["team_a"]},
                   {"text": prompt_body, "font": "Segoe UI", "size": _fit_font_size(prompt_body, 820.0, 11.0, 2, 9.0), "color": PAL["ink"]}]}],
        name="s2_prompt_box", fill_hex=PAL["paper_tint"], line_hex=PAL["hairline"], line_w_pt=0.8,
        pad_x_in=0.18, pad_y_in=0.11, auto_expand_h=True,
    )
    _add_minimal_footer(s2, f"Tổng mẫu: {_fmt_int(m['total_cases'])} hồ sơ · Ca #{m['case_id']} là 1 trong {_fmt_int(m['a_tot'] - m['a_ok'])} hồ sơ trễ của {m['team_a_name']}.", dark=False)

    # -----------------------------------------------------------------------
    # SLIDE 3: SIMPSON'S PARADOX — ALLUVIAL CUBIC-BEZIER FLOW OR FULCRUM
    # -----------------------------------------------------------------------
    s3 = slides[2]
    vc.add_morph_transition(s3, duration_ms=900)
    if m["has_zero_denom"]:
        s3_title = "Tách theo độ khó: một nhóm khuyết mẫu (0/0) — chưa xác định"
        s3_sub = "Nhóm có mẫu bằng 0 được gắn nhãn chưa xác định — tuyệt đối không quy về 0% hay suy ngược tổng thể."
    elif m["both_strata_winner"] == "B" and m["overall_winner"] == "A":
        s3_title = f"Tách theo độ khó: {m['team_b_name']} vượt {m['team_a_name']} ở cả hai nhóm — Nghịch lý Simpson"
        s3_sub = f"Đơn giản: {m['team_b_name']} {_fmt_pct(m['r_b_s'],0)} > {m['team_a_name']} {_fmt_pct(m['r_a_s'],0)} · Phức tạp: {m['team_b_name']} {_fmt_pct(m['r_b_c'],0)} > {m['team_a_name']} {_fmt_pct(m['r_a_c'],0)}."
    elif m["both_strata_winner"] == "A":
        s3_title = f"Tách theo độ khó: {m['team_a_name']} dẫn đầu ở cả hai nhóm"
        s3_sub = f"Đơn giản: {m['team_a_name']} {_fmt_pct(m['r_a_s'],0)} vs {m['team_b_name']} {_fmt_pct(m['r_b_s'],0)} · Phức tạp: {m['team_a_name']} {_fmt_pct(m['r_a_c'],0)} vs {m['team_b_name']} {_fmt_pct(m['r_b_c'],0)}."
    elif m["both_strata_winner"] == "TIE":
        s3_title = "Tách theo độ khó: hai đội hòa nhau chính xác ở cả hai nhóm"
        s3_sub = f"Đơn giản: {m['team_a_name']} {_fmt_pct(m['r_a_s'],0)}, {m['team_b_name']} {_fmt_pct(m['r_b_s'],0)} · Phức tạp: {m['team_a_name']} {_fmt_pct(m['r_a_c'],0)}, {m['team_b_name']} {_fmt_pct(m['r_b_c'],0)}."
    else:
        s3_title = "Tách theo độ khó: bức tranh phân tầng thay đổi nhận định ban đầu"
        s3_sub = f"Đơn giản: {m['team_a_name']} {_fmt_pct(m['r_a_s'],0)} vs {m['team_b_name']} {_fmt_pct(m['r_b_s'],0)} · Phức tạp: {m['team_a_name']} {_fmt_pct(m['r_a_c'],0)} vs {m['team_b_name']} {_fmt_pct(m['r_b_c'],0)}."

    _add_minimal_header(s3, "GIẢI MÃ CƠ CHẾ · PHÂN TẦNG ĐỘ KHÓ", s3_title, s3_sub, "03 / 09",
                        dark=False, title_size=25.0, ablate_craft=ablate_craft)

    if gen == "gen1_fulcrum":
        _draw_fulcrum_balance_canvas(s3, m, mode="observed")
    else:
        _draw_alluvial_simpson_canvas(s3, m, ablate_custgeom=ablate_custgeom)

    _add_minimal_footer(s3, f"Chú giải: {m['causal_caveat']} · Tách theo độ khó giúp loại bỏ nhiễu cơ cấu khối lượng.", dark=False)

    # -----------------------------------------------------------------------
    # SLIDE 4: HYPOTHETICAL 50/50 STANDARDIZATION — MECHANICAL FULCRUM MORPH
    # -----------------------------------------------------------------------
    s4 = slides[3]
    vc.add_morph_transition(s4, duration_ms=900)
    ea_pct = _fmt_pct(m["r_a_eq"], 0)
    eb_pct = _fmt_pct(m["r_b_eq"], 0)
    if m["has_zero_denom"]:
        s4_title = f"Giả định 50/50: {m['team_a_name']} đạt {ea_pct}, {m['team_b_name']} đạt {eb_pct} (khuyết mẫu)"
    elif m["eq_winner"] == "B":
        s4_title = f"Giả định 50/50: {m['team_b_name']} đạt {eb_pct}, {m['team_a_name']} đạt {ea_pct}"
    elif m["eq_winner"] == "A":
        s4_title = f"Giả định 50/50: {m['team_a_name']} đạt {ea_pct}, {m['team_b_name']} đạt {eb_pct}"
    else:
        s4_title = f"Giả định 50/50: {m['team_a_name']} đạt {ea_pct}, {m['team_b_name']} đạt {eb_pct} (ngang nhau)"

    s4_sub = "Khi đặt cả hai đội trên cùng cơ cấu 50/50 (tình huống tham chiếu giả định), trọng tâm tỷ lệ đúng hạn dịch chuyển rõ rệt."
    _add_minimal_header(s4, "PHÉP THỬ CHUẨN HÓA · TÌNH HUỐNG GIẢ ĐỊNH", s4_title, s4_sub, "04 / 09",
                        dark=False, title_size=25.0, ablate_craft=ablate_craft)

    _draw_fulcrum_balance_canvas(s4, m, mode="equal50")

    # Prominent epistemic caveat banner
    vc.add_editorial_text(
        s4, 44.0, 446.0, 872.0, 48.0,
        [{"align": "left", "space_after": 0, "line_spacing_pct": 114,
          "runs": [{"text": "GIỚI HẠN SUY DIỄN BẮT BUỘC: ", "font": "Segoe UI", "size": 9.6, "bold": True, "color": PAL["crimson"]},
                   {"text": m["hypothetical_caveat"], "font": "Segoe UI", "size": 10.0, "color": PAL["ink"]}]}],
        name="s4_caveat_banner", fill_hex="FEF2F2", line_hex="FCA5A5", line_w_pt=0.9,
        pad_x_in=0.18, pad_y_in=0.11, auto_expand_h=True,
    )
    _add_minimal_footer(s4, f"Tham chiếu giả định 50/50: {m['team_a_name']} đạt {ea_pct} · {m['team_b_name']} đạt {eb_pct}.", dark=False)

    # -----------------------------------------------------------------------
    # SLIDE 5: 60-MINUTE BOUNDARY EPILOGUE (90-SECOND SPINE FINALE)
    # -----------------------------------------------------------------------
    s5 = slides[4]
    vc.add_morph_transition(s5, duration_ms=850)
    s5_title = f"Cùng một vạch {_fmt_int(m['deadline_min'])} phút: 1 hồ sơ chỉ ra gì, cả hệ thống cảnh báo gì?"
    s5_sub = "Kết thúc mạch 90 giây — tách bạch chứng cứ vận hành cá thể với rủi ro suy diễn từ số liệu gộp."
    _add_minimal_header(s5, "KẾT LUẬN ĐIỀU HÀNH · RANH GIỚI NHẬN THỨC", s5_title, s5_sub, "05 / 09",
                        dark=s5_dark, title_size=24.5, ablate_craft=ablate_craft)

    # Glowing central 60-min boundary divider
    vc.add_custgeom_bezier_path(
        s5, [("M", (480.0, 152.0)), ("L", (480.0, 474.0))],
        name="s5_boundary_line", line_hex="F43F5E" if s5_dark else PAL["crimson"], line_w_pt=2.0, dash="dash", closed_fill=False,
    )
    vc.add_editorial_text(
        s5, 426.0, 132.0, 108.0, 20.0,
        [{"align": "center", "space_after": 0,
          "runs": [{"text": f"VẠCH {_fmt_int(m['deadline_min'])} PHÚT", "font": "Consolas", "size": 9.5, "bold": True, "color": "FDA4AF" if s5_dark else PAL["crimson"]}]}],
        name="s5_vach_lbl", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=False,
    )

    left_card_text = (
        f"• Hồ sơ #{m['case_id']}: Tiếp nhận {_fmt_int(m['intake_min'])} phút, Chờ {'chưa biết (?)' if m['has_missing_stage'] else _fmt_int(m['wait_min']) + ' phút'}, Xử lý {_fmt_int(m['process_min'])} phút.\n"
        + (f"• Tổng thời gian: chưa xác định do khuyết khâu Chờ.\n" if m["has_missing_stage"]
           else f"• Tổng {_fmt_int(m['total_min'])} phút ({'trễ ' + _fmt_int(m['delta_vs_deadline']) + ' phút' if m['delta_vs_deadline']>0 else ('sớm ' + _fmt_int(abs(m['delta_vs_deadline'])) + ' phút' if m['delta_vs_deadline']<0 else 'đúng hạn')} so với hạn {_fmt_int(m['deadline_min'])} phút).\n")
        + "• Giá trị thực tiễn: chỉ ra đúng điểm cần kiểm tra quy trình — không dùng một ca để kết luận cả hệ thống."
    )
    right_card_text = (
        f"• Toàn bộ {_fmt_int(m['total_cases'])} hồ sơ: tổng hợp {m['team_a_name']} {oa_pct} vs {m['team_b_name']} {ob_pct}.\n"
        f"• Phân tầng độ khó: Đơn giản {_fmt_pct(m['r_a_s'],0)} vs {_fmt_pct(m['r_b_s'],0)} · Phức tạp {_fmt_pct(m['r_a_c'],0)} vs {_fmt_pct(m['r_b_c'],0)}.\n"
        f"• Giả định 50/50: {m['team_a_name']} {ea_pct} vs {m['team_b_name']} {eb_pct} (tình huống tham chiếu).\n"
        f"• Kỷ luật suy diễn: {m['causal_caveat']}"
    )

    card_bg = "162235" if s5_dark else PAL["card"]
    card_bd = "334155" if s5_dark else PAL["hairline"]
    card_ink = "F1F5F9" if s5_dark else PAL["ink"]

    vc.add_editorial_text(
        s5, 44.0, 162.0, 412.0, 308.0,
        [{"align": "left", "space_after": 10.0, "runs": [{"text": f"1 HỒ SƠ (#{m['case_id']}) CHO BIẾT", "font": "Georgia", "size": 15.0, "bold": True, "color": "F59E0B" if s5_dark else PAL["team_a"]}]},
         {"align": "left", "space_after": 6.0, "line_spacing_pct": 124, "runs": [{"text": left_card_text, "font": "Segoe UI", "size": 11.0, "color": card_ink}]}],
        name="s5_left_panel", fill_hex=card_bg, line_hex=card_bd, line_w_pt=0.9,
        pad_x_in=0.20, pad_y_in=0.16, auto_expand_h=True,
    )
    vc.add_editorial_text(
        s5, 504.0, 162.0, 412.0, 308.0,
        [{"align": "left", "space_after": 10.0, "runs": [{"text": f"{_fmt_int(m['total_cases'])} HỒ SƠ CẢNH BÁO", "font": "Georgia", "size": 15.0, "bold": True, "color": "38BDF8" if s5_dark else PAL["team_b"]}]},
         {"align": "left", "space_after": 6.0, "line_spacing_pct": 124, "runs": [{"text": right_card_text, "font": "Segoe UI", "size": 11.0, "color": card_ink}]}],
        name="s5_right_panel", fill_hex=card_bg, line_hex=card_bd, line_w_pt=0.9,
        pad_x_in=0.20, pad_y_in=0.16, auto_expand_h=True,
    )
    _add_minimal_footer(s5, "Bấm tiếp sang Slide 06 để mở Trạm chất vấn tương tác (nhánh hỏi-đáp không tuyến tính).", dark=s5_dark)

    # -----------------------------------------------------------------------
    # SLIDE 6: MINIMALIST EDITORIAL Q&A INDEX (ZERO 8-PILL CLUTTER!)
    # -----------------------------------------------------------------------
    s6 = slides[5]
    _add_minimal_header(
        s6, "TRẠM CHẤT VẤN TRỰC TIẾP · ĐIỀU HƯỚNG TỐI GIẢN",
        "Bấm trực tiếp vào câu hỏi của phòng họp — không cần thanh nút rối mắt",
        "Mỗi thẻ là liên kết nội bộ ngoại tuyến 100% (ppaction://hlinksldjump), mở đúng nhánh chứng cứ và có lối quay lại một chạm.",
        "06 / 09", dark=False, title_size=24.5, ablate_craft=ablate_craft,
    )

    qa_cards = [
        ("01 · NHÓM ĐƠN GIẢN", f"{m['team_a_name']} {_fmt_pct(m['r_a_s'],0)} ({_fmt_int(m['a_s_ok'])}/{_fmt_int(m['a_s_tot'])})\n{m['team_b_name']} {_fmt_pct(m['r_b_s'],0)} ({_fmt_int(m['b_s_ok'])}/{_fmt_int(m['b_s_tot'])})", 7, PAL["team_b"]),
        ("02 · NHÓM PHỨC TẠP", f"{m['team_a_name']} {_fmt_pct(m['r_a_c'],0)} ({_fmt_int(m['a_c_ok'])}/{_fmt_int(m['a_c_tot'])})\n{m['team_b_name']} {_fmt_pct(m['r_b_c'],0)} ({_fmt_int(m['b_c_ok'])}/{_fmt_int(m['b_c_tot'])})", 8, PAL["team_a"]),
        ("03 · CHUẨN HÓA 50/50", f"{m['team_a_name']} {ea_pct} vs {m['team_b_name']} {eb_pct}\nTình huống giả định tỷ trọng bằng nhau", 4, PAL["amber"]),
        ("04 · TỔNG HỢP 10.000 CA", f"{m['team_a_name']} {oa_pct} vs {m['team_b_name']} {ob_pct}\nGộp lại để đối chiếu bẫy cơ cấu", 2, PAL["slate_stage"]),
        ("05 · LẦN NGƯỢC CA #" + m["case_id"], f"Tiếp nhận {_fmt_int(m['intake_min'])}, Chờ {'?' if m['has_missing_stage'] else _fmt_int(m['wait_min'])}, Xử lý {_fmt_int(m['process_min'])}\nQuay về đồng hồ 61 phút", 1, PAL["crimson"]),
        ("06 · PHỤ LỤC SONG NGỮ EN/VI", "Bảng kiểm chứng toàn bộ số đếm, tỷ lệ,\ngiả định 50/50 và rào chắn nhân quả", 9, PAL["ink"]),
    ]
    for ci, (ck, cb, tgt_idx, acc) in enumerate(qa_cards):
        col_i = ci % 3
        row_i = ci // 3
        cx_q = 44.0 + col_i * 296.0
        cy_q = 148.0 + row_i * 168.0
        cw_q, ch_q = 280.0, 148.0
        vc.add_rounded_panel_custgeom(
            s6, cx_q, cy_q, cw_q, ch_q, 8.0, name=f"qa_bg_{ci+1}",
            fill_hex=PAL["card"], line_hex=PAL["hairline"], line_w_pt=0.9,
            shadow={"blur_pt": 10.0, "dist_pt": 2.5, "dir_deg": 90.0, "alpha_pct": 9.0, "hex": "0F172A"},
        )
        vc.add_rounded_panel_custgeom(s6, cx_q + 18.0, cy_q + 16.0, 44.0, 3.5, 1.5, name=f"qa_bar_{ci+1}", fill_hex=acc)
        vc.add_editorial_text(
            s6, cx_q, cy_q + 24.0, cw_q, ch_q - 28.0,
            [{"align": "left", "space_after": 5.0, "runs": [{"text": ck, "font": "Segoe UI", "size": 10.0, "bold": True, "color": acc}]},
             {"align": "left", "space_after": 2.0, "line_spacing_pct": 116,
              "runs": [{"text": cb, "font": "Segoe UI", "size": _fit_font_size(max(cb.split("\n"), key=len), cw_q - 26.0, 10.0, 2, 8.2), "color": PAL["ink"]}]}],
            name=f"qa_link_{ci+1}", pad_x_in=0.18, pad_y_in=0.09, auto_expand_h=True,
            hyperlink_slide_idx=tgt_idx, prs_slides_ref=slides,
        )
    _add_minimal_footer(s6, "Mỗi nhánh hỏi-đáp có một nút quay lại gọn nhẹ (↑ Mục lục) ở góc trên phải — không đặt thanh 8 nút lặp lại ở chân trang.", dark=False)

    # -----------------------------------------------------------------------
    # SLIDE 7 & 8: DRILL-DOWN SIMPLE & COMPLEX SUBGROUPS
    # -----------------------------------------------------------------------
    s7_note = (
        f"Một đội khuyết mẫu hoàn toàn — tỷ lệ đúng hạn giữ nguyên là chưa xác định."
        if (m["a_s_tot"] == 0 or m["b_s_tot"] == 0)
        else f"Quy mô phân tầng Đơn giản: {m['team_a_name']} nhận {_fmt_int(m['a_s_tot'])}/{_fmt_int(m['a_tot'])} hồ sơ, {m['team_b_name']} nhận {_fmt_int(m['b_s_tot'])}/{_fmt_int(m['b_tot'])} hồ sơ."
    )
    s8_note = (
        f"Một đội khuyết mẫu hoàn toàn — tỷ lệ đúng hạn giữ nguyên là chưa xác định."
        if (m["a_c_tot"] == 0 or m["b_c_tot"] == 0)
        else f"Quy mô phân tầng Phức tạp: {m['team_a_name']} nhận {_fmt_int(m['a_c_tot'])}/{_fmt_int(m['a_tot'])} hồ sơ, {m['team_b_name']} nhận {_fmt_int(m['b_c_tot'])}/{_fmt_int(m['b_tot'])} hồ sơ."
    )
    for sl_num, sl_obj, g_title, g_kicker, ra, rb, na_ok, na_tot, nb_ok, nb_tot, note_extra in [
        (7, slides[6], f"Nhóm Đơn giản: {m['team_a_name']} {_fmt_pct(m['r_a_s'],0)} · {m['team_b_name']} {_fmt_pct(m['r_b_s'],0)}",
         "NHÁNH CHẤT VẤN · PHÂN TẦNG ĐƠN GIẢN",
         m["r_a_s"], m["r_b_s"], m["a_s_ok"], m["a_s_tot"], m["b_s_ok"], m["b_s_tot"],
         s7_note),
        (8, slides[7], f"Nhóm Phức tạp: {m['team_a_name']} {_fmt_pct(m['r_a_c'],0)} · {m['team_b_name']} {_fmt_pct(m['r_b_c'],0)}",
         "NHÁNH CHẤT VẤN · PHÂN TẦNG PHỨC TẠP",
         m["r_a_c"], m["r_b_c"], m["a_c_ok"], m["a_c_tot"], m["b_c_ok"], m["b_c_tot"],
         s8_note),
    ]:
        _add_minimal_header(sl_obj, g_kicker, g_title, note_extra, f"0{sl_num} / 09",
                            dark=False, title_size=24.5, ablate_craft=ablate_craft,
                            return_slide_idx=6, slides_ref=slides)
        for ri, (tn, rv, ok_v, tot_v, col, col_hi) in enumerate([
            (m["team_a_name"], ra, na_ok, na_tot, PAL["team_a"], PAL["team_a_hi"]),
            (m["team_b_name"], rb, nb_ok, nb_tot, PAL["team_b"], PAL["team_b_hi"]),
        ]):
            ry = 172.0 + ri * 124.0
            vc.add_editorial_text(
                sl_obj, 44.0, ry - 4.0, 208.0, 34.0,
                [{"align": "left", "space_after": 0, "line_spacing_pct": 104,
                  "runs": [{"text": tn, "font": "Georgia", "size": _fit_font_size(tn, 208.0, 16.5, 2, 8.8), "bold": True, "color": col}]}],
                name=f"s{sl_num}_tn_{ri}", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=True,
            )
            vc.add_editorial_text(
                sl_obj, 44.0, ry + 34.0, 210.0, 22.0,
                [{"align": "left", "space_after": 0, "runs": [{"text": f"{_fmt_int(ok_v)} / {_fmt_int(tot_v)} hồ sơ đúng hạn", "font": "Segoe UI", "size": 10.5, "color": PAL["ink_sub"]}]}],
                name=f"s{sl_num}_cnt_{ri}", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=False,
            )
            bx = 264.0
            bw_max = 520.0
            vc.add_rounded_panel_custgeom(sl_obj, bx, ry + 8.0, bw_max, 34.0, 6.0, name=f"s{sl_num}_trk_{ri}", fill_hex="EFECE6")
            if rv is not None:
                vc.add_rounded_panel_custgeom(
                    sl_obj, bx, ry + 8.0, max(10.0, bw_max * rv), 34.0, 6.0,
                    name=f"!!s{sl_num}_bar_{ri}", grad_stops=[(0, col, 100), (100, col_hi, 100)], grad_angle_deg=0.0,
                    shadow={"blur_pt": 8.0, "dist_pt": 2.0, "dir_deg": 90.0, "alpha_pct": 16.0, "hex": "0F172A"},
                )
            vc.add_editorial_text(
                sl_obj, bx + bw_max + 16.0, ry + 2.0, 116.0, 42.0,
                [{"align": "left", "space_after": 0, "runs": [{"text": _fmt_pct(rv, 0), "font": "Georgia", "size": 24.0 if rv is not None else 10.5, "bold": True, "color": col}]}],
                name=f"s{sl_num}_val_{ri}", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=True,
            )

        if sl_num == 7:
            vc.add_editorial_text(
                sl_obj, 44.0, 424.0, 300.0, 44.0,
                [{"align": "left", "space_after": 0, "runs": [{"text": f"← Lần ngược hồ sơ #{m['case_id']} (Slide 01)", "font": "Segoe UI", "size": 10.5, "bold": True, "color": "7C2D12"}]}],
                name="s7_back_case", fill_hex=PAL["team_a_soft"], line_hex=PAL["team_a"], line_w_pt=0.8,
                pad_x_in=0.18, pad_y_in=0.11, auto_expand_h=False,
                hyperlink_slide_idx=1, prs_slides_ref=slides,
            )
        vc.add_editorial_text(
            sl_obj, 360.0 if sl_num == 7 else 44.0, 424.0, 556.0 if sl_num == 7 else 872.0, 56.0,
            [{"align": "left", "space_after": 0, "line_spacing_pct": 115,
              "runs": [{"text": "Kiểm chứng nguyên nhân: ", "font": "Segoe UI", "size": 10.2, "bold": True, "color": PAL["ink"]},
                       {"text": m["causal_caveat"], "font": "Segoe UI", "size": 10.2, "color": PAL["ink_sub"]}]}],
            name=f"s{sl_num}_caveat", fill_hex=PAL["paper_tint"], line_hex=PAL["hairline"], line_w_pt=0.75,
            pad_x_in=0.18, pad_y_in=0.11, auto_expand_h=True,
        )
        _add_minimal_footer(sl_obj, "Dữ liệu đối chiếu phân tầng · Bấm ↑ Mục lục ở góc trên phải để quay về Trạm chất vấn.", dark=False)

    # -----------------------------------------------------------------------
    # SLIDE 9: BILINGUAL EN/VI AUDIT SUMMARY TABLE
    # -----------------------------------------------------------------------
    s9 = slides[8]
    _add_minimal_header(
        s9, "PHỤ LỤC SONG NGỮ · BILINGUAL DATA AUDIT (EN / VI)",
        f"{m['title_vi']}  |  {m['title_en']}",
        "Full audit table reconciling single-case focal evidence, stratified subgroup rates, overall pooled rates, and 50/50 counterfactuals.",
        "09 / 09", dark=False, title_size=23.5, ablate_craft=ablate_craft,
        return_slide_idx=6, slides_ref=slides,
    )

    cols_x = [44.0, 214.0, 392.0, 570.0, 748.0]
    cols_w = [170.0, 178.0, 178.0, 178.0, 168.0]
    headers = ["Đội / Team", "Đơn giản / Simple", "Phức tạp / Complex", "Tổng hợp / Overall", "Giả định 50/50"]
    rows_tbl = [
        [m["team_a_name"],
         f"{_fmt_int(m['a_s_ok'])} / {_fmt_int(m['a_s_tot'])} ({_fmt_pct(m['r_a_s'],0)})",
         f"{_fmt_int(m['a_c_ok'])} / {_fmt_int(m['a_c_tot'])} ({_fmt_pct(m['r_a_c'],0)})",
         f"{_fmt_int(m['a_ok'])} / {_fmt_int(m['a_tot'])} ({oa_pct})",
         ea_pct],
        [m["team_b_name"],
         f"{_fmt_int(m['b_s_ok'])} / {_fmt_int(m['b_s_tot'])} ({_fmt_pct(m['r_b_s'],0)})",
         f"{_fmt_int(m['b_c_ok'])} / {_fmt_int(m['b_c_tot'])} ({_fmt_pct(m['r_b_c'],0)})",
         f"{_fmt_int(m['b_ok'])} / {_fmt_int(m['b_tot'])} ({ob_pct})",
         eb_pct],
    ]
    # High-contrast WCAG AAA dark-filled editorial header cells (17.5:1 contrast, optical padding >= 0.175 in!)
    for ci, (cx_c, cw_c, htxt) in enumerate(zip(cols_x, cols_w, headers)):
        vc.add_editorial_text(
            s9, cx_c, 152.0, cw_c - 2.0, 38.0,
            [{"align": "left", "space_after": 0, "runs": [{"text": htxt, "font": "Segoe UI", "size": 9.5, "bold": True, "color": "F8FAFC"}]}],
            name=f"tbl_h_{ci}", fill_hex=PAL["obsidian"], pad_x_in=0.175, pad_y_in=0.10, auto_expand_h=False,
        )
    for ri, row in enumerate(rows_tbl):
        ry = 196.0 + ri * 58.0
        if ri % 2 == 1:
            vc.add_rounded_panel_custgeom(s9, 44.0, ry, 872.0, 52.0, 4.0, name=f"tbl_row_bg_{ri}", fill_hex=PAL["paper_tint"])
        vc.add_custgeom_bezier_path(s9, [("M", (44.0, ry + 52.0)), ("L", (916.0, ry + 52.0))],
                                    name=f"tbl_rule_{ri}", line_hex=PAL["hairline"], line_w_pt=0.75, closed_fill=False)
        row_col = PAL["team_a"] if ri == 0 else PAL["team_b"]
        for ci, (cx_c, cw_c, val_txt) in enumerate(zip(cols_x, cols_w, row)):
            cell_sz = _fit_font_size(val_txt, cw_c - 14.0, 11.2 if ci == 0 else 10.2, 2, 8.2)
            vc.add_editorial_text(
                s9, cx_c + 10.0, ry + 10.0, cw_c - 12.0, 32.0,
                [{"align": "left", "space_after": 0, "line_spacing_pct": 106,
                  "runs": [{"text": val_txt, "font": "Georgia" if ci == 0 else "Consolas", "size": cell_sz,
                            "bold": ci in (0, 3, 4), "color": row_col if ci in (0, 4) else PAL["ink"]}]}],
                name=f"tbl_c_{ri}_{ci}", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=True,
            )

    # Topology-locked narrative Morph beacons gliding across the 5-slide executive spine (S1..S5)
    # Identical 4-segment cubic-Bezier circle topology on every slide -> smooth zero-scramble Morph!
    spine_positions = [
        # (slide_idx, posA, posB, posSLA) — glides smoothly along the y=24 top editorial rule
        (0, (486.0, 24.0), (504.0, 24.0), (278.0, 24.0)),
        (1, (256.0, 24.0), (706.0, 24.0), (480.0, 24.0)),
        (2, (340.0, 24.0), (560.0, 24.0), (740.0, 24.0)),
        (3, (640.0, 24.0), (700.0, 24.0), (480.0, 24.0)),
        (4, (360.0, 24.0), (600.0, 24.0), (480.0, 24.0)),
    ]
    for s_idx, pA, pB, pSLA in spine_positions:
        sl_sp = slides[s_idx]
        vc.add_vector_circle(sl_sp, pA[0], pA[1], 3.6, name="!!spine_beacon_A", fill_hex=PAL["team_a"])
        vc.add_vector_circle(sl_sp, pB[0], pB[1], 3.6, name="!!spine_beacon_B", fill_hex=PAL["team_b"])
        vc.add_vector_circle(sl_sp, pSLA[0], pSLA[1], 3.6, name="!!spine_beacon_60", fill_hex=PAL["crimson"])

    # Bilingual epistemic caveat card
    vc.add_editorial_text(
        s9, 44.0, 326.0, 872.0, 146.0,
        [{"align": "left", "space_after": 6.0, "line_spacing_pct": 120,
          "runs": [{"text": "VI · Kỷ luật suy diễn: ", "font": "Segoe UI", "size": 10.8, "bold": True, "color": PAL["team_a"]},
                   {"text": f"{m['single_case_caveat']} {m['hypothetical_caveat']} {m['causal_caveat']}", "font": "Segoe UI", "size": 10.5, "color": PAL["ink"]}]},
         {"align": "left", "space_after": 0.0, "line_spacing_pct": 120,
          "runs": [{"text": "EN · Epistemic Discipline: ", "font": "Segoe UI", "size": 10.8, "bold": True, "color": PAL["team_b"]},
                   {"text": f"Focal case #{m['case_id']} illustrates a single timeline and does not generalize to the full system. The 50/50 comparison ({ea_pct} vs {eb_pct}) is a hypothetical standardization; observed rate differences do not prove causation or intrinsic team capability.", "font": "Segoe UI", "size": 10.5, "color": PAL["ink_sub"]}]}],
        name="s9_bilingual_caveat", fill_hex=PAL["card"], line_hex=PAL["hairline"], line_w_pt=0.9,
        pad_x_in=0.20, pad_y_in=0.14, auto_expand_h=True,
    )
    _add_minimal_footer(s9, "100% Native Editable OOXML (<a:custGeom> cubic Beziers, multi-stop gradients, optical padding >= 0.16 in, zero baked charts).", dark=False)

    out_pptx.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_pptx))
    return {"pptx": str(out_pptx), "gen": gen, "metrics": m, "slides": 9}


# ---------------------------------------------------------------------------
# 3-WAY MANUAL-EDIT PRESERVATION & SEMANTIC CONFLICT ENGINE (M10, M11, M12)
# ---------------------------------------------------------------------------
def rebuild_preserving_manual_edits(
    base_pptx: Path,
    owner_edited_pptx: Path,
    new_data: Dict[str, Any],
    out_pptx: Path,
    gen: str = "gen3_master",
) -> Dict[str, Any]:
    """3-way XML merge:
      1. Regenerates fresh data-driven deck from `new_data`
      2. Preserves any owner-added shapes (e.g., sticky notes) from `owner_edited_pptx` not in `base_pptx`
      3. Preserves owner-modified formatting (`rPr` color/italic/bold) on unchanged shape names
      4. Flags semantic conflicts in owner-added speaker notes or text if they contradict new metrics!
    """
    manifest = build_flagship1_deck(out_pptx, data=new_data, gen=gen)
    m = manifest["metrics"]

    prs_base = Presentation(str(base_pptx))
    prs_owner = Presentation(str(owner_edited_pptx))
    prs_out = Presentation(str(out_pptx))

    preserved_shapes = 0
    preserved_styles = 0
    conflicts_flagged: List[str] = []

    for si in range(min(len(prs_base.slides), len(prs_owner.slides), len(prs_out.slides))):
        sb = prs_base.slides[si]._element.find(f"{{{P_NS}}}cSld/{{{P_NS}}}spTree")
        so = prs_owner.slides[si]._element.find(f"{{{P_NS}}}cSld/{{{P_NS}}}spTree")
        su = prs_out.slides[si]._element.find(f"{{{P_NS}}}cSld/{{{P_NS}}}spTree")

        base_names = set()
        base_rpr: Dict[str, Tuple[Optional[str], Optional[str]]] = {}
        for sp in sb.findall(f"{{{P_NS}}}sp"):
            cnv = sp.find(f"{{{P_NS}}}nvSpPr/{{{P_NS}}}cNvPr")
            nm = cnv.get("name", "") if cnv is not None else ""
            base_names.add(nm)
            rpr = sp.find(f".//{{{A_NS}}}rPr")
            if rpr is not None:
                clr = rpr.find(f"{{{A_NS}}}solidFill/{{{A_NS}}}srgbClr")
                base_rpr[nm] = (clr.get("val") if clr is not None else None, rpr.get("i"))

        # Check owner-added shapes & owner-styled existing shapes
        out_by_name = {}
        for sp in su.findall(f"{{{P_NS}}}sp"):
            cnv = sp.find(f"{{{P_NS}}}nvSpPr/{{{P_NS}}}cNvPr")
            if cnv is not None:
                out_by_name[cnv.get("name", "")] = sp

        for sp in so.findall(f"{{{P_NS}}}sp"):
            cnv = sp.find(f"{{{P_NS}}}nvSpPr/{{{P_NS}}}cNvPr")
            nm = cnv.get("name", "") if cnv is not None else ""
            if nm and nm not in base_names:
                # Owner added this custom shape (e.g., manual sticky note) -> preserve verbatim!
                cloned = copy.deepcopy(sp)
                new_id = vc._next_shape_id(prs_out.slides[si])
                cloned.find(f"{{{P_NS}}}nvSpPr/{{{P_NS}}}cNvPr").set("id", str(new_id))
                su.append(cloned)
                preserved_shapes += 1
            elif nm in out_by_name:
                # Check if owner changed formatting (color or italic) relative to base
                rpr_o = sp.find(f".//{{{A_NS}}}rPr")
                if rpr_o is not None:
                    clr_o = rpr_o.find(f"{{{A_NS}}}solidFill/{{{A_NS}}}srgbClr")
                    sig_o = (clr_o.get("val") if clr_o is not None else None, rpr_o.get("i"))
                    if sig_o != base_rpr.get(nm):
                        for rpr_u in out_by_name[nm].findall(f".//{{{A_NS}}}rPr"):
                            if sig_o[0]:
                                sf = rpr_u.find(f"{{{A_NS}}}solidFill")
                                if sf is not None:
                                    sc = sf.find(f"{{{A_NS}}}srgbClr")
                                    if sc is not None:
                                        sc.set("val", sig_o[0])
                            if sig_o[1] is not None:
                                rpr_u.set("i", sig_o[1])
                        preserved_styles += 1

        # Check speaker notes for manual notes & semantic conflicts
        if prs_owner.slides[si].has_notes_slide:
            note_txt = prs_owner.slides[si].notes_slide.notes_text_frame.text or ""
            if note_txt.strip():
                conflict = False
                if m["both_strata_winner"] == "A" and re.search(r"đội b.*(vượt|thắng).*cả hai", note_txt.lower()):
                    conflict = True
                    conflicts_flagged.append(f"Slide {si+1}: Ghi chú thủ công nói Đội B thắng cả hai nhóm, mâu thuẫn dữ liệu mới (Đội A thắng cả hai nhóm).")
                out_notes = prs_out.slides[si].notes_slide.notes_text_frame
                if conflict:
                    out_notes.text = f"[CONFLICT_FLAG: Mâu thuẫn dữ liệu mới — {m['team_a_name']} dẫn cả hai nhóm] {note_txt}"
                else:
                    out_notes.text = note_txt

    prs_out.save(str(out_pptx))
    return {
        "preserved_shapes": preserved_shapes,
        "preserved_styles": preserved_styles,
        "conflicts_flagged": conflicts_flagged,
        "manifest": manifest,
    }


if __name__ == "__main__":
    out_dir = Path("/home/sandbox/workspace/pptx_t116_vector_kinematics/gen1_flagship1")
    out_dir.mkdir(parents=True, exist_ok=True)
    for g in ("gen1_alluvial", "gen1_fulcrum", "gen2_hybrid"):
        p = out_dir / f"F1_{g}.pptx"
        res = build_flagship1_deck(p, gen=g)
        print(f"Built {p.name}: {p.stat().st_size:,} bytes")
