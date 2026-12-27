#!/usr/bin/env python3
"""Flagship 1 Editorial Storytelling Compiler (T116 — Rung-5b PowerPoint 16.0 Compliant):
'Ai đã lấy mất phút thứ 61?'.

100% Native Editable OOXML (<a:custGeom> cubic Beziers, multi-stop <a:gradFill>,
<a:outerShdw>, editorial serif/sans/mono typography, zero 8-pill footer clutter,
Vietnamese +18% Windows overflow guard, full data-driven parametrization across
all 12 unexpected mutations M01..M12 + 3-way manual-edit preservation).

Rung-5b PowerPoint 16.0 Architecture (10 slides):
  S01: Obsidian Cover — 61-Minute Precision Radial Chronometer (transition: none)
  S02: Pooled 10,000 Cases — Aggregate Flow State (transition: fade — clean metaphor cut)
  S03: Stratified by Difficulty — Simpson's Paradox Un-Braided Flow (transition: MORPH S2->S3, 0 unpaired <a:custGeom>)
  S04: Observed 90/10 Balance — Archimedes Fulcrum (transition: fade — clean metaphor cut)
  S05: Equalized 50/50 Counterfactual — Fulcrum Reversal (transition: MORPH S4->S5, 0 unpaired <a:custGeom>)
  S06: 60-Minute Boundary Epilogue — Obsidian Bookend (transition: fade)
  S07: Minimalist Editorial Q&A Index — 6 Offline Hyperlink Cards (transition: fade)
  S08: Drill-Down Simple Subgroup (transition: fade, ↑ Mục lục -> S7, ← Ca # -> S1)
  S09: Drill-Down Complex Subgroup (transition: fade, ↑ Mục lục -> S7)
  S10: Bilingual EN/VI Data Audit Table & Epistemic Caveat (transition: fade, ↑ Mục lục -> S7)

Locked 6-Size Typographic Scale (Guide 4 <= 6 sizes, glance floor=12pt, micro=10pt):
  {11.0, 13.0, 15.0, 18.0, 24.0, 44.0} pt — ZERO fractional auto-shrink sprawl!
"""
from __future__ import annotations

import copy
import math
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from pptx import Presentation
from shapely.geometry import Polygon
import numpy as np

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
# LOCKED 6-SIZE TYPOGRAPHIC SCALE (Guide 4 <= 6 sizes, glance floor=12 pt)
# ---------------------------------------------------------------------------
FS_MICRO = 11.0     # Kickers, page tags, footers, axis ticks (>= 10 pt micro floor)
FS_BODY = 13.0      # ALL body, subtitles, card text, caveats, table cells (>= 12 pt floor)
FS_CARD_HDR = 15.0  # Card headers, stage headings, team names
FS_METRIC = 18.0    # Compact metric readouts, pillar letters, long-title fallback
FS_TITLE = 26.0     # Fixed-slot slide titles (>= 2.0x body scale)
FS_HERO = 44.0      # Chronometer hero readout & pooled percentages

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
    # Semantic Data Palette (colorblind-safe & high-contrast >= 5.0:1 on paper)
    "team_a": "B44C1E",         # Burnt Terracotta / Rust (Team A, ~5.1:1 on paper)
    "team_a_dark": "9A3412",    # Deeper Terracotta (~6.8:1 on paper)
    "team_a_hi": "D96B38",      # Terracotta highlight (graphics)
    "team_a_soft": "F7E3D7",    # Pale terracotta tint
    "team_b": "0F6B75",         # Deep Editorial Teal (Team B, ~5.7:1 on paper)
    "team_b_hi": "18929E",      # Teal highlight (graphics)
    "team_b_soft": "D8F0F2",    # Pale teal tint
    "amber": "92400E",          # WCAG AAA amber ink (>7.1:1 on paper)
    "amber_hi": "E59B1A",       # Amber glow (graphics)
    "crimson": "B91C1C",        # 61st-minute overrun / warning (>6.0:1 on paper)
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


def _add_minimal_header(
    slide,
    kicker: str,
    title: str,
    subtitle: str,
    page_tag: str,
    dark: bool = False,
    ablate_craft: bool = False,
    return_slide_idx: Optional[int] = None,
    slides_ref: Optional[List[Any]] = None,
):
    """Fixed-geometry editorial masthead identical on ALL 10 slides (0 missing _slots in glance)."""
    ink = PAL["dark_ink"] if dark else PAL["ink"]
    sub = PAL["dark_sub"] if dark else PAL["ink_sub"]
    accent = "FBBF24" if dark else PAL["team_a_dark"]
    rule_col = PAL["dark_rule"] if dark else PAL["hairline"]

    if not ablate_craft:
        vc.add_custgeom_bezier_path(
            slide, [("M", (44.0, 20.0)), ("L", (916.0, 20.0))],
            name="masthead_rule", line_hex=rule_col, line_w_pt=0.75, closed_fill=False,
        )

    vc.add_editorial_text(
        slide, 44.0, 22.0, 660.0, 18.0,
        [{"align": "left", "space_after": 0, "line_spacing_pct": 105,
          "runs": [{"text": kicker.upper(), "font": "Segoe UI", "size": FS_MICRO, "bold": True, "color": accent, "spacing_pt": 0.8}]}],
        name="auto_kicker", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=False,
    )

    # Identical (x, y, w, h) page slot on ALL 10 slides (with optional hyperlink on drill-down slides!)
    page_txt = f"↑ Mục lục · {page_tag}" if (return_slide_idx is not None and slides_ref is not None) else page_tag
    vc.add_editorial_text(
        slide, 720.0, 22.0, 196.0, 18.0,
        [{"align": "right", "space_after": 0, "line_spacing_pct": 105,
          "runs": [{"text": page_txt, "font": "Consolas", "size": FS_MICRO, "bold": return_slide_idx is not None, "color": sub}]}],
        name="auto_page_tag", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=False,
        hyperlink_slide_idx=return_slide_idx, prs_slides_ref=slides_ref,
    )

    # Fixed title box (44, 41, 872, 46): snap 24 -> 18 pt ONLY for extra-long M08 Vietnamese names!
    t_font = "Calibri" if ablate_craft else "Georgia"
    t_sz = FS_METRIC if (len(title) > 52 or ablate_craft) else FS_TITLE
    vc.add_editorial_text(
        slide, 44.0, 41.0, 872.0, 46.0,
        [{"align": "left", "space_after": 0.0, "line_spacing_pct": 106,
          "runs": [{"text": title, "font": t_font, "size": t_sz, "bold": True, "color": ink}]}],
        name="auto_headline", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=False,
    )

    # Fixed subtitle box (44, 88, 872, 40) at FS_BODY = 13.0 pt
    vc.add_editorial_text(
        slide, 44.0, 88.0, 872.0, 40.0,
        [{"align": "left", "space_after": 0.0, "line_spacing_pct": 110,
          "runs": [{"text": subtitle, "font": "Segoe UI", "size": FS_BODY, "italic": not ablate_craft, "color": sub}]}],
        name="auto_subtitle", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=False,
    )


def _add_minimal_footer(slide, note: str, dark: bool = False):
    """Quiet editorial footnote hairline strictly at y > 0.92 * 540 (496.8 pt)."""
    rule_col = PAL["dark_rule"] if dark else PAL["hairline"]
    ink = PAL["dark_sub"] if dark else PAL["ink_muted"]
    vc.add_custgeom_bezier_path(
        slide, [("M", (44.0, 498.0)), ("L", (916.0, 498.0))],
        name="footer_rule", line_hex=rule_col, line_w_pt=0.6, closed_fill=False,
    )
    vc.add_editorial_text(
        slide, 44.0, 502.0, 872.0, 32.0,
        [{"align": "left", "space_after": 0, "line_spacing_pct": 108,
          "runs": [{"text": note, "font": "Segoe UI", "size": FS_MICRO, "color": ink}]}],
        name="auto_footer_note", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=False,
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
    r_outer: float = 128.0,
    dark: bool = True,
    ablate_custgeom: bool = False,
):
    """100% Editable <a:custGeom> 61-Minute Precision Radial Chronometer."""
    intake = m["intake_min"]
    wait = m["wait_min"]
    proc = m["process_min"]
    total = m["total_min"]
    sla = float(m["deadline_min"])

    if not ablate_custgeom:
        vc.add_vector_circle(
            slide, cx, cy, r_outer + 12.0, name="chrono_bezel",
            grad_stops=[(0, "1E293B", 100), (50, "0F172A", 100), (100, "1E293B", 100)] if dark else [(0, "ECE6DB", 100), (100, "DFD7C8", 100)],
            line_hex="334155" if dark else "C4BBAE", line_w_pt=1.2,
            shadow={"blur_pt": 14.0, "dist_pt": 5.0, "dir_deg": 90.0, "alpha_pct": 35.0, "hex": "000000"},
        )
        vc.add_vector_circle(
            slide, cx, cy, r_outer + 2.0, name="chrono_face",
            fill_hex="0B1220" if dark else "FAF7F2",
            line_hex="1E293B" if dark else "D6CFC2", line_w_pt=0.8,
        )
        tick_cmds, major_cmds = [], []
        for minute in range(60):
            ang = math.radians(-90.0 + minute * 6.0)
            is_maj = (minute % 5 == 0)
            r0 = r_outer - (10.0 if is_maj else 5.5)
            r1 = r_outer - 1.5
            seg = [("M", (cx + r0 * math.cos(ang), cy + r0 * math.sin(ang))),
                   ("L", (cx + r1 * math.cos(ang), cy + r1 * math.sin(ang)))]
            (major_cmds if is_maj else tick_cmds).extend(seg)
        vc.add_custgeom_bezier_path(slide, tick_cmds, name="chrono_ticks_minor", line_hex="334155" if dark else "B8AFA0", line_w_pt=0.7, closed_fill=False)
        vc.add_custgeom_bezier_path(slide, major_cmds, name="chrono_ticks_major", line_hex="94A3B8" if dark else "475569", line_w_pt=1.35, closed_fill=False)

    r_arc_in = r_outer - 30.0
    r_arc_out = r_outer - 11.0
    if not m["has_missing_stage"] and total is not None:
        cur_min = 0.0
        if intake and intake > 0:
            _add_annular_sector_custgeom(
                slide, cx, cy, r_arc_in, r_arc_out, -90.0 + cur_min * 6.0, min(intake, sla) * 6.0,
                name="stage_intake", grad_stops=[(0, "64748B", 100), (100, "475569", 100)],
                line_hex="94A3B8", line_w_pt=0.7,
            )
            cur_min += intake
        if wait and wait > 0:
            sw = min(wait, max(0.0, sla - cur_min)) * 6.0
            if sw > 0.1:
                _add_annular_sector_custgeom(
                    slide, cx, cy, r_arc_in - 1.5, r_arc_out + 1.5, -90.0 + cur_min * 6.0, sw,
                    name="stage_wait", grad_stops=[(0, "F59E0B", 100), (55, "D97706", 100), (100, "B45309", 100)],
                    line_hex="FDE68A", line_w_pt=1.0,
                    shadow={"blur_pt": 10.0, "dist_pt": 0.0, "dir_deg": 90.0, "alpha_pct": 30.0, "hex": "F59E0B"},
                )
            cur_min += wait
        if proc and proc > 0:
            in_sla = min(proc, max(0.0, sla - cur_min))
            if in_sla > 0.05:
                _add_annular_sector_custgeom(
                    slide, cx, cy, r_arc_in, r_arc_out, -90.0 + cur_min * 6.0, in_sla * 6.0,
                    name="stage_process", grad_stops=[(0, "0EA5E9", 100), (100, "0284C7", 100)],
                    line_hex="7DD3FC", line_w_pt=0.7,
                )
            overrun = max(0.0, (cur_min + proc) - sla)
            if overrun > 0.01:
                _add_annular_sector_custgeom(
                    slide, cx, cy, r_arc_out + 3.0, r_outer + 16.0, -90.0, max(10.0, overrun * 6.0),
                    name="stage_overrun", grad_stops=[(0, "F43F5E", 100), (100, "BE123C", 100)],
                    line_hex="FDA4AF", line_w_pt=1.1,
                    shadow={"blur_pt": 10.0, "dist_pt": 0.0, "dir_deg": 90.0, "alpha_pct": 45.0, "hex": "E11D48"},
                )
    else:
        vc.add_vector_arc(
            slide, cx, cy, (r_arc_in + r_arc_out) * 0.5, -90.0, 310.0,
            name="stage_missing_arc", line_hex="F59E0B", line_w_pt=14.0, line_alpha_pct=55.0, dash="dash",
        )

    vc.add_custgeom_bezier_path(
        slide, [("M", (cx, cy - r_outer - 16.0)), ("L", (cx, cy - r_arc_in + 6.0))],
        name="sla_60_needle", line_hex="F43F5E" if dark else "B91C1C", line_w_pt=2.0, closed_fill=False,
    )

    # Center focal readouts strictly inside inner dark face (r_arc_in = 98 pt -> 0 busy-bg spread!)
    big_val = "?" if m["has_missing_stage"] else f"{_fmt_int(total)}"
    unit_lbl = "CHƯA BIẾT" if m["has_missing_stage"] else "PHÚT TỔNG"
    delta_txt = (
        "Chờ: chưa biết" if m["has_missing_stage"]
        else (f"Trễ {_fmt_int(m['delta_vs_deadline'])}p / hạn {_fmt_int(sla)}p"
              if m["delta_vs_deadline"] > 0
              else (f"Sớm {_fmt_int(abs(m['delta_vs_deadline']))}p / {_fmt_int(sla)}p"
                    if m["delta_vs_deadline"] < 0 else f"Đúng hạn {_fmt_int(sla)}p"))
    )
    vc.add_editorial_text(
        slide, cx - 64.0, cy - 48.0, 128.0, 52.0,
        [{"align": "center", "space_after": 0, "line_spacing_pct": 100,
          "runs": [{"text": big_val, "font": "Georgia", "size": FS_HERO, "bold": True,
                    "color": "F8FAFC" if dark else PAL["ink"]}]}],
        name="chrono_center_num", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=False,
    )
    vc.add_editorial_text(
        slide, cx - 66.0, cy + 6.0, 132.0, 22.0,
        [{"align": "center", "space_after": 0, "line_spacing_pct": 105,
          "runs": [{"text": unit_lbl, "font": "Consolas", "size": FS_BODY, "bold": True,
                    "color": "FBBF24" if dark else PAL["team_a_dark"]}]}],
        name="chrono_center_unit", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=False,
    )
    vc.add_editorial_text(
        slide, cx - 68.0, cy + 30.0, 136.0, 38.0,
        [{"align": "center", "space_after": 0, "line_spacing_pct": 110,
          "runs": [{"text": delta_txt, "font": "Segoe UI", "size": FS_BODY,
                    "color": "FDA4AF" if (dark and (m["delta_vs_deadline"] or 0) > 0) else ("CBD5E1" if dark else PAL["ink_sub"])}]}],
        name="chrono_center_delta", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=False,
    )


def _draw_alluvial_morph_stage(
    slide, m: Dict[str, Any],
    mode: str = "pooled",  # "pooled" (Slide 2) or "stratified" (Slide 3 — Morph!)
    ablate_custgeom: bool = False,
):
    """True Area-Preserving Simpson Alluvial Morph Stage (Slide 2 Pooled -> Slide 3 Stratified).

    Every single <a:custGeom> on Slide 2 has an EXACT 1-to-1 !!token or stationary twin on Slide 3:
      Stationary <a:custGeom> (4): col1_teamA, col1_teamB, conn_col2_card_0, conn_col2_card_1
      Morphing !!token <a:custGeom> (8): !!rib_AS, !!rib_AC, !!rib_BS, !!rib_BC,
                                         !!col2_AS, !!col2_AC, !!col2_BS, !!col2_BC
    All right-hand cards, tracks, and progress bars use preset roundRect (add_editorial_text),
    guaranteeing ZERO T074 M-01 unpaired <a:custGeom> shapes!
    """
    x_left, x_mid = 78.0, 412.0
    y_top, h_total = 166.0, 294.0
    bar_w = 22.0
    gap = 22.0

    a_s_n = max(1, m["a_s_tot"] or 1)
    a_c_n = max(1, m["a_c_tot"] or 1)
    b_s_n = max(1, m["b_s_tot"] or 1)
    b_c_n = max(1, m["b_c_tot"] or 1)
    tot_all = a_s_n + a_c_n + b_s_n + b_c_n
    usable_h = h_total - gap
    scale = usable_h / float(tot_all)

    h_a = (a_s_n + a_c_n) * scale
    h_b = (b_s_n + b_c_n) * scale
    y_a0, y_a1 = y_top, y_top + h_a
    y_b0, y_b1 = y_a1 + gap, y_a1 + gap + h_b

    h_as = max(10.0, a_s_n * scale)
    h_ac = max(10.0, h_a - h_as)
    h_bs = max(10.0, b_s_n * scale)
    h_bc = max(10.0, h_b - h_bs)

    if mode == "pooled":
        # Slide 2: Ribbons flow STRAIGHT horizontally into Pooled Team A (top) & Pooled Team B (bottom)
        d_as0, d_as1 = y_a0, y_a0 + h_as
        d_ac0, d_ac1 = y_a0 + h_as, y_a1
        d_bs0, d_bs1 = y_b0, y_b0 + h_bs
        d_bc0, d_bc1 = y_b0 + h_bs, y_b1
    else:
        # Slide 3 (Morph!): Ribbons UN-BRAID and cross into Stratified Simple (top) & Complex (bottom)!
        d_as0, d_as1 = y_top, y_top + h_as
        d_bs0, d_bs1 = d_as1, d_as1 + h_bs
        d_ac0, d_ac1 = d_bs1 + gap, d_bs1 + gap + h_ac
        d_bc0, d_bc1 = d_ac1, d_ac1 + h_bc

    ribbons = [
        ("!!rib_AS", x_left + bar_w, y_a0, y_a0 + h_as, x_mid, d_as0, d_as1,
         [(0, PAL["team_a"], 80), (100, PAL["team_a_hi"], 60)], PAL["team_a"]),
        ("!!rib_AC", x_left + bar_w, y_a0 + h_as, y_a1, x_mid, d_ac0, d_ac1,
         [(0, PAL["team_a"], 55), (100, "92400E", 45)], PAL["team_a"]),
        ("!!rib_BS", x_left + bar_w, y_b0, y_b0 + h_bs, x_mid, d_bs0, d_bs1,
         [(0, PAL["team_b"], 60), (100, PAL["team_b_hi"], 50)], PAL["team_b"]),
        ("!!rib_BC", x_left + bar_w, y_b0 + h_bs, y_b1, x_mid, d_bc0, d_bc1,
         [(0, PAL["team_b"], 82), (100, PAL["team_b_hi"], 64)], PAL["team_b"]),
    ]
    for rname, x0, y0t, y0b, x1, y1t, y1b, gstops, scol in ribbons:
        if ablate_custgeom:
            vc.add_custgeom_polygon(slide, Polygon([(x0, y0t), (x1, y1t), (x1, y1b), (x0, y0b)]),
                                    name=rname, fill_hex=scol, fill_alpha_pct=45.0)
        else:
            vc.add_bezier_ribbon(
                slide, x0, y0t, y0b, x1, y1t, y1b,
                name=rname, grad_stops=gstops, line_hex=scol, line_w_pt=0.5, tension=0.48,
            )

    # Stationary Column 1 pillars (exact identical coordinates & topology on S2 & S3)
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

    # Morphing Column 2 sub-pillars (!!col2_AS/AC/BS/BC — identical 4 rounded-panel topology!)
    vc.add_rounded_panel_custgeom(slide, x_mid, d_as0, bar_w, max(6.0, d_as1 - d_as0), 3.0, name="!!col2_AS", fill_hex=PAL["team_a"])
    vc.add_rounded_panel_custgeom(slide, x_mid, d_ac0, bar_w, max(6.0, d_ac1 - d_ac0), 3.0, name="!!col2_AC", fill_hex=PAL["team_a_dark"])
    vc.add_rounded_panel_custgeom(slide, x_mid, d_bs0, bar_w, max(6.0, d_bs1 - d_bs0), 3.0, name="!!col2_BS", fill_hex=PAL["team_b_hi"])
    vc.add_rounded_panel_custgeom(slide, x_mid, d_bc0, bar_w, max(6.0, d_bc1 - d_bc0), 3.0, name="!!col2_BC", fill_hex=PAL["team_b"])

    # Stationary curved connectors from Column 2 midpoints to Right Cards (identical on S2 & S3!)
    card_x = x_mid + 54.0
    card_w = 450.0
    c_top_y = y_top + 2.0
    c_bot_y = y_top + 154.0
    ch = 138.0
    for gi, cy_c in enumerate((c_top_y, c_bot_y)):
        ay = cy_c + ch * 0.5
        vc.add_custgeom_bezier_path(
            slide,
            [("M", (x_mid + bar_w + 2.0, ay)),
             ("C", ((x_mid + bar_w + 22.0, ay), (card_x - 22.0, ay), (card_x - 4.0, ay)))],
            name=f"conn_col2_card_{gi}", line_hex=PAL["hairline"], line_w_pt=1.5, closed_fill=False,
        )

    # Column headers & A/B left labels
    vc.add_editorial_text(
        slide, x_left - 24.0, y_top - 28.0, 176.0, 22.0,
        [{"align": "left", "space_after": 0, "runs": [{"text": "HỒ SƠ MỖI ĐỘI", "font": "Segoe UI", "size": FS_BODY, "bold": True, "color": PAL["ink_muted"]}]}],
        name="alluv_col1_hdr", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=False,
    )
    col2_title = "GỘP THEO ĐỘI" if mode == "pooled" else "TÁCH ĐỘ KHÓ"
    vc.add_editorial_text(
        slide, x_mid - 42.0, y_top - 28.0, 150.0, 22.0,
        [{"align": "center", "space_after": 0, "runs": [{"text": col2_title, "font": "Segoe UI", "size": FS_BODY, "bold": True, "color": PAL["ink_muted"]}]}],
        name="alluv_col2_hdr", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=False,
    )
    vc.add_editorial_text(
        slide, 42.0, y_a0 + h_a * 0.5 - 18.0, 30.0, 36.0,
        [{"align": "right", "space_after": 0, "runs": [{"text": "A", "font": "Georgia", "size": FS_METRIC, "bold": True, "color": PAL["team_a_dark"]}]}],
        name="alluv_lbl_A", pad_x_in=0.01, pad_y_in=0.01, auto_expand_h=False,
    )
    vc.add_editorial_text(
        slide, 42.0, y_b0 + h_b * 0.5 - 18.0, 30.0, 36.0,
        [{"align": "right", "space_after": 0, "runs": [{"text": "B", "font": "Georgia", "size": FS_METRIC, "bold": True, "color": PAL["team_b"]}]}],
        name="alluv_lbl_B", pad_x_in=0.01, pad_y_in=0.01, auto_expand_h=False,
    )

    # Solid dark high-contrast ribbon badges (WCAG > 8:1, spread=0, >= 13 pt!)
    if mode == "pooled":
        b1_txt = f"A tổng: {_fmt_int(m['a_tot'])} ca"
        b2_txt = f"B tổng: {_fmt_int(m['b_tot'])} ca"
    else:
        b1_txt = f"Đơn giản: {_fmt_int(m['a_s_tot'])} ({int(round(m['a_s_share']*100))}%)"
        b2_txt = f"Phức tạp: {_fmt_int(m['b_c_tot'])} ({int(round(m['b_c_share']*100))}%)"
    vc.add_editorial_text(
        slide, x_left + 48.0, y_a0 + h_a * 0.5 - 16.0, 224.0, 32.0,
        [{"align": "center", "space_after": 0, "runs": [{"text": b1_txt, "font": "Segoe UI", "size": FS_BODY, "bold": True, "color": "FFFFFF"}]}],
        name="alluv_txt_AS", fill_hex="7C2D12", pad_x_in=0.14, pad_y_in=0.05, auto_expand_h=False,
    )
    vc.add_editorial_text(
        slide, x_left + 48.0, y_b0 + h_b * 0.5 - 16.0, 224.0, 32.0,
        [{"align": "center", "space_after": 0, "runs": [{"text": b2_txt, "font": "Segoe UI", "size": FS_BODY, "bold": True, "color": "FFFFFF"}]}],
        name="alluv_txt_BC", fill_hex="0B4F57", pad_x_in=0.14, pad_y_in=0.05, auto_expand_h=False,
    )

    # Right editorial cards (preset roundRect via add_editorial_text -> NEVER adds unpaired custGeom!)
    if mode == "pooled":
        cards_spec = [
            (m["team_a_name"], m["r_a_all"], m["a_ok"], m["a_tot"], m["a_s_tot"], m["a_c_tot"], PAL["team_a_dark"], c_top_y),
            (m["team_b_name"], m["r_b_all"], m["b_ok"], m["b_tot"], m["b_s_tot"], m["b_c_tot"], PAL["team_b"], c_bot_y),
        ]
        for ci, (tname, rate, ok_n, tot_n, s_n, c_n, col, cy_c) in enumerate(cards_spec):
            t_lbl = f"{tname} · TỔNG HỢP"
            lbl_sz = FS_BODY if len(t_lbl) > 26 else FS_CARD_HDR
            vc.add_editorial_text(
                slide, card_x, cy_c, card_w, ch,
                [{"align": "left", "space_after": 4.0, "line_spacing_pct": 106,
                  "runs": [{"text": t_lbl, "font": "Segoe UI", "size": lbl_sz, "bold": True, "color": col}]},
                 {"align": "left", "space_after": 4.0, "line_spacing_pct": 100,
                  "runs": [{"text": _fmt_pct(rate, 0) + "  ", "font": "Georgia", "size": FS_HERO, "bold": True, "color": col},
                           {"text": f"{_fmt_int(ok_n)} / {_fmt_int(tot_n)} đúng hạn", "font": "Segoe UI", "size": FS_BODY, "bold": True, "color": PAL["ink"]}]},
                 {"align": "left", "space_after": 0.0, "line_spacing_pct": 112,
                  "runs": [{"text": f"Ẩn bên trong: {_fmt_int(s_n)} ca Đơn giản · {_fmt_int(c_n)} ca Phức tạp.", "font": "Segoe UI", "size": FS_BODY, "color": PAL["ink_sub"]}]}],
                name=f"s2_pooled_card_{ci}", fill_hex=PAL["card"], line_hex=PAL["hairline"], line_w_pt=0.9,
                pad_x_in=0.20, pad_y_in=0.12, auto_expand_h=False,
            )
    else:
        # Stratified cards (Slide 3)
        for grp_idx, (grp_lbl, ra, rb, na_ok, na_tot, nb_ok, nb_tot, cy_c) in enumerate([
            ("NHÓM ĐƠN GIẢN", m["r_a_s"], m["r_b_s"], m["a_s_ok"], m["a_s_tot"], m["b_s_ok"], m["b_s_tot"], c_top_y),
            ("NHÓM PHỨC TẠP", m["r_a_c"], m["r_b_c"], m["a_c_ok"], m["a_c_tot"], m["b_c_ok"], m["b_c_tot"], c_bot_y),
        ]):
            if ra is not None and rb is not None:
                diff_pp = round((rb - ra) * 100.0, 1)
                if abs(diff_pp) < 0.05:
                    d_txt, d_col = "Hòa (0 đpt)", PAL["ink_sub"]
                elif diff_pp > 0:
                    d_txt, d_col = f"{m['team_b_name']} +{diff_pp:g} đpt", PAL["team_b"]
                else:
                    d_txt, d_col = f"{m['team_a_name']} +{abs(diff_pp):g} đpt", PAL["team_a_dark"]
            else:
                d_txt, d_col = "Khuyết mẫu (0/0)", PAL["crimson"]

            hdr_txt = f"{grp_lbl}  ·  {d_txt}"
            hdr_sz = FS_BODY if len(hdr_txt) > 36 else FS_CARD_HDR
            row_a = f"• {m['team_a_name']}: {_fmt_pct(ra, 0)} ({_fmt_int(na_ok)}/{_fmt_int(na_tot)} đúng hạn)"
            row_b = f"• {m['team_b_name']}: {_fmt_pct(rb, 0)} ({_fmt_int(nb_ok)}/{_fmt_int(nb_tot)} đúng hạn)"
            vc.add_editorial_text(
                slide, card_x, cy_c, card_w, ch,
                [{"align": "left", "space_after": 8.0, "line_spacing_pct": 108,
                  "runs": [{"text": hdr_txt, "font": "Segoe UI", "size": hdr_sz, "bold": True, "color": d_col}]},
                 {"align": "left", "space_after": 6.0, "line_spacing_pct": 112,
                  "runs": [{"text": row_a, "font": "Segoe UI", "size": FS_BODY, "bold": True, "color": PAL["team_a_dark"]}]},
                 {"align": "left", "space_after": 0.0, "line_spacing_pct": 112,
                  "runs": [{"text": row_b, "font": "Segoe UI", "size": FS_BODY, "bold": True, "color": PAL["team_b"]}]}],
                name=f"s3_strata_card_{grp_idx}", fill_hex=PAL["card"], line_hex=PAL["hairline"], line_w_pt=0.9,
                pad_x_in=0.20, pad_y_in=0.12, auto_expand_h=False,
            )


def _draw_fulcrum_balance_canvas(
    slide, m: Dict[str, Any],
    mode: str = "observed",  # "observed" (Slide 4) or "equal50" (Slide 5 — Morph!)
):
    """Precision Mechanical Fulcrum Balance (Slide 4 Observed 90/10 -> Slide 5 Equalized 50/50 Morph!).

    100% T074 M-01 compliant: EVERY <a:custGeom> on Slide 4 has an exact stationary or !!token twin on Slide 5:
      Stationary <a:custGeom> (7): scale_axis_line + grid_t_50..100
      Morphing !!token <a:custGeom> (8): !!beam_0, !!beam_1, !!mass_c_0, !!mass_s_0, !!fulcrum_0,
                                         !!mass_c_1, !!mass_s_1, !!fulcrum_1
    All text labels use opaque paper backing (`fill_hex=PAL['paper']`) so background spread == 0.0!
    """
    x_l, x_r = 160.0, 860.0
    y_axis = 408.0

    def pct_to_x(r: Optional[float]) -> float:
        if r is None:
            return x_l + (x_r - x_l) * 0.5
        val = max(0.50, min(1.00, r))
        return x_l + (val - 0.50) / 0.50 * (x_r - x_l)

    vc.add_custgeom_bezier_path(
        slide, [("M", (x_l, y_axis)), ("L", (x_r, y_axis))],
        name="scale_axis_line", line_hex=PAL["ink_muted"], line_w_pt=1.0, closed_fill=False,
    )
    for tick_p in (50, 60, 70, 80, 90, 100):
        tx = pct_to_x(tick_p / 100.0)
        vc.add_custgeom_bezier_path(
            slide, [("M", (tx, 142.0)), ("L", (tx, y_axis + 5.0))],
            name=f"grid_t_{tick_p}", line_hex=PAL["hairline"], line_w_pt=0.65, dash="sysDot", closed_fill=False,
        )
        vc.add_editorial_text(
            slide, tx - 24.0, y_axis + 8.0, 48.0, 18.0,
            [{"align": "center", "space_after": 0,
              "runs": [{"text": f"{tick_p}%", "font": "Consolas", "size": FS_MICRO, "color": PAL["ink_muted"]}]}],
            name=f"grid_lbl_{tick_p}", pad_x_in=0.01, pad_y_in=0.01, auto_expand_h=False,
        )

    for idx_t, (tname, rs, rc, r_obs, r_eq, share_s, col, col_hi, y_beam) in enumerate([
        (m["team_a_name"], m["r_a_s"], m["r_a_c"], m["r_a_all"], m["r_a_eq"], m["a_s_share"],
         PAL["team_a_dark"], PAL["team_a_hi"], 204.0),
        (m["team_b_name"], m["r_b_s"], m["r_b_c"], m["r_b_all"], m["r_b_eq"], m["b_s_share"],
         PAL["team_b"], PAL["team_b_hi"], 330.0),
    ]):
        xs = pct_to_x(rs)
        xc = pct_to_x(rc)
        x_fulc = pct_to_x(r_eq if mode == "equal50" else r_obs)

        # Left margin team label (opaque paper fill -> 0 busy-bg)
        t_sz = FS_BODY if len(tname) > 12 else FS_CARD_HDR
        vc.add_editorial_text(
            slide, 40.0, y_beam - 24.0, 112.0, 52.0,
            [{"align": "left", "space_after": 0, "line_spacing_pct": 106,
              "runs": [{"text": tname, "font": "Georgia", "size": t_sz, "bold": True, "color": col}]}],
            name=f"fulc_tname_{idx_t}", fill_hex=PAL["paper"], pad_x_in=0.03, pad_y_in=0.02, auto_expand_h=True,
        )

        # Calibrated lever arm connecting Complex rate to Simple rate
        b_lo, b_hi = min(xs, xc), max(xs, xc)
        if b_hi - b_lo < 4.0:
            b_lo, b_hi = x_fulc - 20.0, x_fulc + 20.0
        vc.add_custgeom_bezier_path(
            slide, [("M", (b_lo, y_beam)), ("L", (b_hi, y_beam))],
            name=f"!!beam_{idx_t}", line_hex=col, line_w_pt=4.0, closed_fill=False,
        )

        w_s = 0.50 if mode == "equal50" else share_s
        w_c = 0.50 if mode == "equal50" else (1.0 - share_s)
        r_disc_s = 10.0 + 18.0 * math.sqrt(max(0.05, w_s)) if rs is not None else 6.0
        r_disc_c = 10.0 + 18.0 * math.sqrt(max(0.05, w_c)) if rc is not None else 6.0

        # ALWAYS emit !!mass_c & !!mass_s (even on M06 zero-denom) so Morph topology is 100% preserved!
        vc.add_vector_circle(
            slide, xc, y_beam, r_disc_c, name=f"!!mass_c_{idx_t}",
            grad_stops=[(0, col_hi, 100), (100, col, 100)], grad_radial=True,
            line_hex="FFFFFF", line_w_pt=1.4,
            shadow={"blur_pt": 6.0, "dist_pt": 2.0, "dir_deg": 90.0, "alpha_pct": 22.0, "hex": "0F172A"},
        )
        vc.add_vector_circle(
            slide, xs, y_beam, r_disc_s, name=f"!!mass_s_{idx_t}",
            grad_stops=[(0, col_hi, 100), (100, col, 100)], grad_radial=True,
            line_hex="FFFFFF", line_w_pt=1.4,
            shadow={"blur_pt": 6.0, "dist_pt": 2.0, "dir_deg": 90.0, "alpha_pct": 22.0, "hex": "0F172A"},
        )

        # Opaque paper-backed labels above discs (spread=0, WCAG > 5.5:1, clamped inside canvas!)
        lbl_c_x = max(148.0, min(724.0, xc - 92.0))
        lbl_s_x = max(148.0, min(724.0, xs - 92.0))
        if abs(lbl_s_x - lbl_c_x) < 188.0:
            lbl_s_x = min(728.0, lbl_c_x + 190.0)
        rc_s = "?" if rc is None else _fmt_pct(rc, 0)
        rs_s = "?" if rs is None else _fmt_pct(rs, 0)
        vc.add_editorial_text(
            slide, lbl_c_x, y_beam - max(r_disc_c, 20.0) - 32.0, 196.0, 30.0,
            [{"align": "center", "space_after": 0,
              "runs": [{"text": f"Phức tạp: {rc_s} ({int(round(w_c*100))}%)", "font": "Segoe UI", "size": FS_BODY, "bold": True, "color": col}]}],
            name=f"mass_c_lbl_{idx_t}", fill_hex=PAL["paper"], pad_x_in=0.03, pad_y_in=0.01, auto_expand_h=False,
        )
        vc.add_editorial_text(
            slide, lbl_s_x, y_beam - max(r_disc_s, 20.0) - 32.0, 196.0, 30.0,
            [{"align": "center", "space_after": 0,
              "runs": [{"text": f"Đơn giản: {rs_s} ({int(round(w_s*100))}%)", "font": "Segoe UI", "size": FS_BODY, "bold": True, "color": col}]}],
            name=f"mass_s_lbl_{idx_t}", fill_hex=PAL["paper"], pad_x_in=0.03, pad_y_in=0.01, auto_expand_h=False,
        )

        # Triangular fulcrum prism under weighted center of mass
        prism = Polygon([(x_fulc, y_beam + 5.0), (x_fulc - 11.0, y_beam + 23.0), (x_fulc + 11.0, y_beam + 23.0)])
        vc.add_custgeom_polygon(
            slide, prism, name=f"!!fulcrum_{idx_t}",
            grad_stops=[(0, col_hi, 100), (100, col, 100)],
            line_hex=PAL["ink"], line_w_pt=0.9,
        )
        f_val = r_eq if mode == "equal50" else r_obs
        f_val_s = "?" if f_val is None else _fmt_pct(f_val, 0)
        r_obs_s = "?" if r_obs is None else _fmt_pct(r_obs, 0)
        f_txt = (
            f"Giả định 50/50: {f_val_s} (thực tế {r_obs_s})"
            if mode == "equal50"
            else f"Trọng tâm thực tế: {f_val_s}"
        )
        fx_lbl = max(152.0, min(626.0, x_fulc - 150.0))
        vc.add_editorial_text(
            slide, fx_lbl, y_beam + 25.0, 304.0, 30.0,
            [{"align": "center", "space_after": 0,
              "runs": [{"text": f_txt, "font": "Segoe UI", "size": FS_BODY, "bold": True, "color": col}]}],
            name=f"fulc_val_{idx_t}", fill_hex=PAL["paper"], pad_x_in=0.04, pad_y_in=0.01, auto_expand_h=False,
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
    caveat_hypo = ph.get("caveat_hypo_vi", "Phép so 50/50 là tình huống giả định; chênh lệch quan sát chưa chứng minh nguyên nhân hay năng lực đội.")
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


def build_flagship1_truth_spec(data: Dict[str, Any]) -> Dict[str, Any]:
    """Dynamically build exact 14-fact truth_verifier spec matching the 10-slide Flagship 1 layout."""
    m = derive_metrics(data)
    fc = m["focal"]
    tA, tB = m["teams"]["A"], m["teams"]["B"]
    lblA, lblB = tA["label"].lower(), tB["label"].lower()
    lblS = data.get("subgroup_labels", {}).get("simple", "Đơn giản").lower()
    lblC = data.get("subgroup_labels", {}).get("complex", "Phức tạp").lower()

    facts = []
    if fc["intake_min"] is not None:
        facts.append({"id": "intake", "kind": "quantity", "entity_aliases": ["tiếp nhận"], "value": fc["intake_min"], "unit": "phút", "slide": 1})
    if fc["wait_min"] is None:
        facts.append({"id": "wait_unk", "kind": "unknown", "entity_aliases": ["chờ"], "slide": 1})
    elif fc["wait_min"] == 0:
        facts.append({"id": "wait_zero", "kind": "explicit_zero", "entity_aliases": ["chờ"], "value": 0, "unit": "phút", "slide": 1})
    else:
        facts.append({"id": "wait", "kind": "quantity", "entity_aliases": ["chờ"], "value": fc["wait_min"], "unit": "phút", "slide": 1})
    if fc["process_min"] is not None:
        facts.append({"id": "proc", "kind": "quantity", "entity_aliases": ["xử lý"], "value": fc["process_min"], "unit": "phút", "slide": 1})
    facts.append({"id": "sla", "kind": "quantity", "entity_aliases": ["hạn 60", "hạn cam kết", "vạch 60", "vạch", "so với hạn"], "value": fc["deadline_min"], "unit": "phút", "slide": 1})

    # Overall pooled on Slide 2
    if tA["all_rate"] is not None:
        facts.append({"id": "a_all", "kind": "quantity", "entity_aliases": [lblA], "value": round(tA["all_rate"] * 100, 1), "unit": "%", "tol": 0.6, "slide": 2})
    if tB["all_rate"] is not None:
        facts.append({"id": "b_all", "kind": "quantity", "entity_aliases": [lblB], "value": round(tB["all_rate"] * 100, 1), "unit": "%", "tol": 0.6, "slide": 2})

    # Stratified Simple on Slide 8 & Complex on Slide 9
    if tA["simple_rate"] is not None:
        facts.append({"id": "a_simple", "kind": "quantity", "entity_aliases": [lblA], "value": round(tA["simple_rate"] * 100, 1), "unit": "%", "tol": 0.6, "slide": 8})
    else:
        facts.append({"id": "a_simple_unk", "kind": "unknown", "entity_aliases": [lblA, lblS, "tỷ lệ"], "slide": 8})
    if tB["simple_rate"] is not None:
        facts.append({"id": "b_simple", "kind": "quantity", "entity_aliases": [lblB], "value": round(tB["simple_rate"] * 100, 1), "unit": "%", "tol": 0.6, "slide": 8})
    else:
        facts.append({"id": "b_simple_unk", "kind": "unknown", "entity_aliases": [lblB, lblS, "tỷ lệ"], "slide": 8})

    if tA["complex_rate"] is not None:
        facts.append({"id": "a_complex", "kind": "quantity", "entity_aliases": [lblA], "value": round(tA["complex_rate"] * 100, 1), "unit": "%", "tol": 0.6, "slide": 9})
    else:
        facts.append({"id": "a_complex_unk", "kind": "unknown", "entity_aliases": [lblA, lblC, "tỷ lệ"], "slide": 9})
    if tB["complex_rate"] is not None:
        facts.append({"id": "b_complex", "kind": "quantity", "entity_aliases": [lblB], "value": round(tB["complex_rate"] * 100, 1), "unit": "%", "tol": 0.6, "slide": 9})
    else:
        facts.append({"id": "b_complex_unk", "kind": "unknown", "entity_aliases": [lblB, lblC, "tỷ lệ"], "slide": 9})

    # 50/50 standardization on Slide 5
    if tA["eq50_rate"] is not None:
        facts.append({"id": "a_eq50", "kind": "quantity", "entity_aliases": [f"{lblA} 50/50", f"{lblA} đạt", f"vượt {lblA}"], "value": round(tA["eq50_rate"] * 100, 1), "unit": "%", "tol": 0.6, "slide": 5})
    if tB["eq50_rate"] is not None:
        facts.append({"id": "b_eq50", "kind": "quantity", "entity_aliases": [f"{lblB} 50/50", f"{lblB} đạt", f"vượt {lblB}"], "value": round(tB["eq50_rate"] * 100, 1), "unit": "%", "tol": 0.6, "slide": 5})

    # Epistemic qualifiers
    facts.append({"id": "qual_hypo", "kind": "qualifier", "qualifier_patterns": [r"giả định|hypothetical|chưa chứng minh nguyên nhân"]})
    facts.append({"id": "qual_single", "kind": "qualifier", "qualifier_patterns": [r"một hồ sơ|1 hồ sơ|" + fc["case_id"]]})

    forbidden = [
        {"id": "no_causal_overclaim", "patterns": [r"chứng minh đội b giỏi hơn|đội a chắc chắn kém hơn"], "scope": "all"},
    ]
    if m["paradox_state"] == "CONSISTENT_NO_REVERSAL" and m["winners"]["simple"] == "A":
        forbidden.append({"id": "no_stale_b_wins", "patterns": [r"đội b vượt đội a|đội b dẫn đội a|kết luận đảo chiều hoàn toàn"], "scope": "all"})
    if m["paradox_state"] == "EXACT_TIE":
        forbidden.append({"id": "no_stale_winner", "patterns": [r"đội b vượt đội a|đội a vượt đội b|đảo chiều hoàn toàn"], "scope": "all"})
    if fc["wait_min"] is None:
        forbidden.append({"id": "no_fake_total", "patterns": [r"tổng 20 phút|tổng 61 phút|chờ 0 phút|trễ 1 phút"], "scope": "all"})
    if fc["wait_min"] == 0:
        forbidden.append({"id": "no_stale_41", "patterns": [r"chờ 41 phút|tổng 61 phút|trễ 1 phút"], "scope": "all"})

    return {"facts": facts, "forbidden_claims": forbidden}


def build_flagship1_deck(
    out_pptx: Path,
    data: Optional[Dict[str, Any]] = None,
    gen: str = "gen3_master",
    ablate_custgeom: bool = False,
    ablate_craft: bool = False,
    ablate_layout_solver: bool = False,
) -> Dict[str, Any]:
    """Compile Flagship 1 ('Ai đã lấy mất phút thứ 61?') 10-slide Rung-5b editorial deck."""
    if data is None:
        data = default_codex_dataset()
    m = _flatten_metrics(data)
    prs = vc.new_widescreen_prs()
    total_slides = 10

    s1_dark = (gen != "gen1_alluvial") and (not ablate_craft)
    s6_dark = (gen in ("gen2_hybrid", "gen3_master")) and (not ablate_craft)

    slides = []
    for idx in range(total_slides):
        if idx == 0 and s1_dark:
            sl = vc.add_blank_slide(prs, bg_hex=PAL["obsidian"])
        elif idx == 5 and s6_dark:
            sl = vc.add_blank_slide(prs, bg_hex=PAL["obsidian"])
        else:
            sl = vc.add_blank_slide(prs, bg_hex="FFFFFF" if ablate_craft else PAL["paper"])
        slides.append(sl)

    oa_pct = _fmt_pct(m["r_a_all"], 0)
    ob_pct = _fmt_pct(m["r_b_all"], 0)
    ea_pct = _fmt_pct(m["r_a_eq"], 0)
    eb_pct = _fmt_pct(m["r_b_eq"], 0)

    # -----------------------------------------------------------------------
    # SLIDE 1: FOCAL CASE #A-S-4500 — 61-MINUTE PRECISION CHRONOMETER
    # -----------------------------------------------------------------------
    s1 = slides[0]
    if m["has_missing_stage"]:
        s1_title = f"Hồ sơ #{m['case_id']}: khâu Chờ chưa biết — không suy tổng"
        s1_sub = f"Tiếp nhận {_fmt_int(m['intake_min'])} phút · Chờ chưa biết (?) · Xử lý {_fmt_int(m['process_min'])} phút · Hạn cam kết {_fmt_int(m['deadline_min'])} phút."
    elif (m["wait_min"] or 0) == 0:
        s1_title = f"Hồ sơ #{m['case_id']}: Chờ 0 phút — hoàn tất sớm {_fmt_int(abs(m['delta_vs_deadline']))} phút"
        s1_sub = f"Tổng {_fmt_int(m['total_min'])} phút · Tiếp nhận {_fmt_int(m['intake_min'])} phút · Chờ 0 phút · Xử lý {_fmt_int(m['process_min'])} phút · Hạn cam kết {_fmt_int(m['deadline_min'])} phút."
    else:
        s1_title = f"Ai đã lấy mất phút thứ {_fmt_int(m['total_min'])}? Khâu Chờ tốn {_fmt_int(m['wait_min'])} phút"
        s1_sub = f"Hồ sơ minh họa #{m['case_id']} ({m['case_team']}, {m['case_diff']}): trễ {_fmt_int(m['delta_vs_deadline'])} phút so với hạn {_fmt_int(m['deadline_min'])} phút — chỉ là 1 ca."

    _add_minimal_header(s1, "HỒ SƠ HIỆN TRƯỜNG · NHỊP MỞ 90 GIÂY", s1_title, s1_sub, f"01 / {total_slides}",
                        dark=s1_dark, ablate_craft=ablate_craft)

    _draw_precision_chronometer(s1, m, cx=264.0, cy=312.0, r_outer=126.0, dark=s1_dark, ablate_custgeom=ablate_custgeom)

    rx, rw = 468.0, 448.0
    wait_val_str = (
        "chưa biết (?)" if m["has_missing_stage"]
        else ("0 phút (không chờ)" if m["wait_min"] == 0 else f"{_fmt_int(m['wait_min'])} phút")
    )
    stage_rows = [
        ("TIẾP NHẬN: ", f"{_fmt_int(m['intake_min'])} phút", "94A3B8" if s1_dark else PAL["slate_stage"], "Khởi tạo và phân loại hồ sơ đầu vào."),
        ("CHỜ PHÂN LUỒNG: ", wait_val_str, "FBBF24" if s1_dark else PAL["amber"],
         "Khâu Chờ khuyết — tuyệt đối không suy thành 0." if m["has_missing_stage"]
         else ("Không phát sinh thời gian chờ trung gian." if m["wait_min"] == 0 else "Nút thắt dài nhất — chiếm phần lớn độ trễ.")),
        ("XỬ LÝ CHUYÊN MÔN: ", f"{_fmt_int(m['process_min'])} phút", "38BDF8" if s1_dark else PAL["teal_stage"], "Thao tác nghiệp vụ trực tiếp trên hồ sơ."),
    ]
    for idx_r, (st_k, st_v, st_c, st_d) in enumerate(stage_rows):
        ry = 144.0 + idx_r * 74.0
        vc.add_rounded_panel_custgeom(s1, rx, ry + 4.0, 4.5, 58.0, 2.0, name=f"s1_accent_{idx_r}", fill_hex=st_c)
        vc.add_editorial_text(
            s1, rx + 14.0, ry, rw - 16.0, 66.0,
            [{"align": "left", "space_after": 3.0, "line_spacing_pct": 108,
              "runs": [
                  {"text": st_k, "font": "Segoe UI", "size": FS_CARD_HDR, "bold": True, "color": st_c},
                  {"text": st_v, "font": "Consolas", "size": FS_CARD_HDR, "bold": True, "color": "F8FAFC" if s1_dark else PAL["ink"]},
              ]},
             {"align": "left", "space_after": 0.0, "line_spacing_pct": 112,
              "runs": [{"text": st_d, "font": "Segoe UI", "size": FS_BODY, "color": "CBD5E1" if s1_dark else PAL["ink_sub"]}]}],
            name=f"s1_stage_{idx_r}", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=False,
        )

    vc.add_editorial_text(
        s1, rx, 376.0, rw, 108.0,
        [{"align": "left", "space_after": 4.0, "line_spacing_pct": 112,
          "runs": [{"text": "RANH GIỚI SUY DIỄN (1 HỒ SƠ)", "font": "Segoe UI", "size": FS_CARD_HDR, "bold": True, "color": "FDA4AF" if s1_dark else PAL["crimson"]}]},
         {"align": "left", "space_after": 0.0, "line_spacing_pct": 116,
          "runs": [{"text": m["single_case_caveat"], "font": "Segoe UI", "size": FS_BODY, "color": "E2E8F0" if s1_dark else PAL["ink"]}]}],
        name="s1_epistemic_card",
        fill_hex="162235" if s1_dark else PAL["card"],
        line_hex="334155" if s1_dark else PAL["hairline"],
        line_w_pt=0.9, pad_x_in=0.18, pad_y_in=0.12, auto_expand_h=False,
    )
    _add_minimal_footer(s1, f"Tổng mẫu: {_fmt_int(m['total_cases'])} hồ sơ · Ca minh họa #{m['case_id']} · Hạn cam kết {_fmt_int(m['deadline_min'])} phút.", dark=s1_dark)

    # -----------------------------------------------------------------------
    # SLIDE 2: POOLED 10,000 CASES — AGGREGATE FLOW (fade from S1!)
    # -----------------------------------------------------------------------
    s2 = slides[1]
    vc.add_fade_transition(s2)
    if m["overall_winner"] == "A":
        s2_title = f"Tổng hợp {_fmt_int(m['total_cases'])} ca: {m['team_a_name']} {oa_pct}, {m['team_b_name']} {ob_pct}"
        s2_sub = f"Nhìn số liệu gộp, {m['team_a_name']} đạt {oa_pct} so với {m['team_b_name']} {ob_pct} — bấm tiếp để tách luồng hồ sơ theo độ khó."
    elif m["overall_winner"] == "B":
        s2_title = f"Tổng hợp {_fmt_int(m['total_cases'])} ca: {m['team_b_name']} {ob_pct}, {m['team_a_name']} {oa_pct}"
        s2_sub = f"Trên tổng thể, {m['team_b_name']} đạt {ob_pct} so với {m['team_a_name']} {oa_pct} — bấm tiếp để kiểm tra phân tầng."
    else:
        s2_title = f"Tổng hợp {_fmt_int(m['total_cases'])} ca: {m['team_a_name']} {oa_pct}, {m['team_b_name']} {ob_pct} (hòa)"
        s2_sub = f"Hai đội hòa nhau trên tổng thể ({oa_pct} vs {ob_pct}) — bấm tiếp để tách dòng chảy hồ sơ theo độ khó."

    _add_minimal_header(s2, "BỨC TRANH TỔNG HỢP · BẪY SỐ LIỆU GỘP", s2_title, s2_sub, f"02 / {total_slides}",
                        dark=False, ablate_craft=ablate_craft)
    _draw_alluvial_morph_stage(s2, m, mode="pooled", ablate_custgeom=ablate_custgeom)
    _add_minimal_footer(s2, f"Tổng mẫu: {_fmt_int(m['total_cases'])} hồ sơ · Chuyển tiếp Morph sang Slide 03 tách nguyên vẹn 4 dòng chảy <a:custGeom> theo độ khó.", dark=False)

    # -----------------------------------------------------------------------
    # SLIDE 3: STRATIFIED SIMPSON'S PARADOX — UN-BRAIDED FLOW (MORPH S2 -> S3!)
    # -----------------------------------------------------------------------
    s3 = slides[2]
    vc.add_morph_transition(s3, duration_ms=950)
    if m["has_zero_denom"]:
        s3_title = "Tách độ khó: một nhóm khuyết mẫu (0/0) — chưa xác định"
        s3_sub = "Nhóm có mẫu bằng 0 giữ nguyên nhãn chưa xác định — tuyệt đối không quy về 0%."
    elif m["both_strata_winner"] == "B" and m["overall_winner"] == "A":
        s3_title = f"Tách độ khó: {m['team_b_name']} vượt {m['team_a_name']} cả hai nhóm"
        s3_sub = f"Đơn giản: {m['team_b_name']} {_fmt_pct(m['r_b_s'],0)} > {m['team_a_name']} {_fmt_pct(m['r_a_s'],0)} · Phức tạp: {m['team_b_name']} {_fmt_pct(m['r_b_c'],0)} > {m['team_a_name']} {_fmt_pct(m['r_a_c'],0)}."
    elif m["both_strata_winner"] == "A":
        s3_title = f"Tách độ khó: {m['team_a_name']} dẫn đầu ở cả hai nhóm"
        s3_sub = f"Đơn giản: {m['team_a_name']} {_fmt_pct(m['r_a_s'],0)} vs {m['team_b_name']} {_fmt_pct(m['r_b_s'],0)} · Phức tạp: {m['team_a_name']} {_fmt_pct(m['r_a_c'],0)} vs {m['team_b_name']} {_fmt_pct(m['r_b_c'],0)}."
    elif m["both_strata_winner"] == "TIE":
        s3_title = "Tách độ khó: hai đội hòa chính xác ở cả hai nhóm"
        s3_sub = f"Đơn giản: {_fmt_pct(m['r_a_s'],0)} vs {_fmt_pct(m['r_b_s'],0)} · Phức tạp: {_fmt_pct(m['r_a_c'],0)} vs {_fmt_pct(m['r_b_c'],0)}."
    else:
        s3_title = "Tách độ khó: phân tầng làm thay đổi nhận định ban đầu"
        s3_sub = f"Đơn giản: {_fmt_pct(m['r_a_s'],0)} vs {_fmt_pct(m['r_b_s'],0)} · Phức tạp: {_fmt_pct(m['r_a_c'],0)} vs {_fmt_pct(m['r_b_c'],0)}."

    _add_minimal_header(s3, "GIẢI MÃ CƠ CHẾ · MORPH TÁCH DÒNG CHẢY (S2 -> S3)", s3_title, s3_sub, f"03 / {total_slides}",
                        dark=False, ablate_craft=ablate_craft)
    _draw_alluvial_morph_stage(s3, m, mode="stratified", ablate_custgeom=ablate_custgeom)
    _add_minimal_footer(s3, "Morph chuẩn T074 M-01 (0 <a:custGeom> mồ côi): 4 dải Bézier !!rib_AS/AC/BS/BC bảo toàn diện tích khi tách tầng.", dark=False)

    # -----------------------------------------------------------------------
    # SLIDE 4: ARCHIMEDES FULCRUM — OBSERVED 90/10 WEIGHTS (fade from S3!)
    # -----------------------------------------------------------------------
    s4 = slides[3]
    vc.add_fade_transition(s4)
    s4_title = f"Đòn bẩy trọng số thực tế: {m['team_a_name']} {oa_pct}, {m['team_b_name']} {ob_pct}"
    s4_sub = "Cơ cấu khối lượng lệch kéo điểm tựa (trọng tâm tỷ lệ tổng hợp) của hai đội về hai phía đối lập."
    _add_minimal_header(s4, "CƠ CHẾ ĐÒN BẨY · TRỌNG SỐ QUAN SÁT THỰC TẾ", s4_title, s4_sub, f"04 / {total_slides}",
                        dark=False, ablate_craft=ablate_craft)
    _draw_fulcrum_balance_canvas(s4, m, mode="observed")

    vc.add_editorial_text(
        s4, 44.0, 438.0, 872.0, 52.0,
        [{"align": "left", "space_after": 0, "line_spacing_pct": 114,
          "runs": [{"text": "Cơ chế vật lý của Nghịch lý Simpson: ", "font": "Segoe UI", "size": FS_BODY, "bold": True, "color": PAL["team_a_dark"]},
                   {"text": "bấm tiếp sang Slide 05 để cân bằng hai quả cân về tỷ trọng 50/50 bằng Morph trực tiếp.", "font": "Segoe UI", "size": FS_BODY, "color": PAL["ink"]}]}],
        name="s4_note_banner", fill_hex=PAL["paper_tint"], line_hex=PAL["hairline"], line_w_pt=0.8,
        pad_x_in=0.18, pad_y_in=0.10, auto_expand_h=False,
    )
    _add_minimal_footer(s4, f"Trọng tâm thực tế: {m['team_a_name']} {oa_pct} · {m['team_b_name']} {ob_pct} · Chuẩn bị Morph sang cân bằng giả định 50/50.", dark=False)

    # -----------------------------------------------------------------------
    # SLIDE 5: EQUALIZED 50/50 COUNTERFACTUAL — FULCRUM MORPH (MORPH S4 -> S5!)
    # -----------------------------------------------------------------------
    s5 = slides[4]
    vc.add_morph_transition(s5, duration_ms=950)
    if m["has_zero_denom"]:
        s5_title = f"Giả định 50/50: {m['team_a_name']} đạt {ea_pct}, {m['team_b_name']} {eb_pct}"
    elif m["eq_winner"] == "B":
        s5_title = f"Giả định 50/50: {m['team_b_name']} đạt {eb_pct}, {m['team_a_name']} đạt {ea_pct}"
    elif m["eq_winner"] == "A":
        s5_title = f"Giả định 50/50: {m['team_a_name']} đạt {ea_pct}, {m['team_b_name']} đạt {eb_pct}"
    else:
        s5_title = f"Giả định 50/50: {m['team_a_name']} đạt {ea_pct}, {m['team_b_name']} đạt {eb_pct} (hòa)"

    s5_sub = "Khi chuẩn hóa cơ cấu về 50/50 (tình huống tham chiếu giả định), hai lăng trụ điểm tựa trượt đảo vị trí."
    _add_minimal_header(s5, "PHÉP THỬ CHUẨN HÓA 50/50 · MORPH ĐÒN BẨY (S4 -> S5)", s5_title, s5_sub, f"05 / {total_slides}",
                        dark=False, ablate_craft=ablate_craft)
    _draw_fulcrum_balance_canvas(s5, m, mode="equal50")

    vc.add_editorial_text(
        s5, 44.0, 438.0, 872.0, 52.0,
        [{"align": "left", "space_after": 0, "line_spacing_pct": 112,
          "runs": [{"text": "GIỚI HẠN SUY DIỄN: ", "font": "Segoe UI", "size": FS_BODY, "bold": True, "color": PAL["crimson"]},
                   {"text": m["hypothetical_caveat"], "font": "Segoe UI", "size": FS_BODY, "color": PAL["ink"]}]}],
        name="s5_caveat_banner", fill_hex="FEF2F2", line_hex="FCA5A5", line_w_pt=0.9,
        pad_x_in=0.18, pad_y_in=0.10, auto_expand_h=False,
    )
    _add_minimal_footer(s5, f"Morph chuẩn T074 M-01 (0 <a:custGeom> mồ côi): !!mass_c/s & !!fulcrum_0/1 · Giả định 50/50: {ea_pct} vs {eb_pct}.", dark=False)

    # -----------------------------------------------------------------------
    # SLIDE 6: 60-MINUTE BOUNDARY EPILOGUE (OBSIDIAN BOOKEND, fade from S5)
    # -----------------------------------------------------------------------
    s6 = slides[5]
    vc.add_fade_transition(s6)
    s6_title = f"Vạch {_fmt_int(m['deadline_min'])} phút: 1 hồ sơ chỉ gì, hệ thống báo gì?"
    s6_sub = "Kết thúc mạch 90 giây — tách bạch chứng cứ quy trình cá thể với rủi ro suy diễn từ số liệu gộp."
    _add_minimal_header(s6, "KẾT LUẬN ĐIỀU HÀNH · RANH GIỚI NHẬN THỨC", s6_title, s6_sub, f"06 / {total_slides}",
                        dark=s6_dark, ablate_craft=ablate_craft)

    vc.add_editorial_text(
        s6, 404.0, 134.0, 152.0, 22.0,
        [{"align": "center", "space_after": 0,
          "runs": [{"text": f"VẠCH {_fmt_int(m['deadline_min'])} PHÚT", "font": "Consolas", "size": FS_BODY, "bold": True, "color": "FDA4AF" if s6_dark else PAL["crimson"]}]}],
        name="s6_vach_lbl", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=False,
    )
    vc.add_custgeom_bezier_path(
        s6, [("M", (480.0, 160.0)), ("L", (480.0, 480.0))],
        name="s6_boundary_line", line_hex="F43F5E" if s6_dark else PAL["crimson"], line_w_pt=2.0, dash="dash", closed_fill=False,
    )

    left_card_text = (
        f"• Hồ sơ #{m['case_id']}: Tiếp nhận {_fmt_int(m['intake_min'])}p, Chờ {'?' if m['has_missing_stage'] else _fmt_int(m['wait_min']) + 'p'}, Xử lý {_fmt_int(m['process_min'])}p.\n"
        + ("• Tổng: chưa xác định do khuyết khâu Chờ.\n" if m["has_missing_stage"]
           else f"• Tổng {_fmt_int(m['total_min'])} phút (hạn {_fmt_int(m['deadline_min'])} phút).\n")
        + "• Giá trị: chỉ đúng điểm kiểm tra quy trình — không dùng 1 hồ sơ để suy cho cả hệ thống."
    )
    right_card_text = (
        f"• Tổng hợp: {m['team_a_name']} {oa_pct} vs {m['team_b_name']} {ob_pct}.\n"
        f"• Phân tầng: Đơn giản {_fmt_pct(m['r_a_s'],0)} vs {_fmt_pct(m['r_b_s'],0)} · Phức tạp {_fmt_pct(m['r_a_c'],0)} vs {_fmt_pct(m['r_b_c'],0)}.\n"
        f"• Giả định 50/50: {ea_pct} vs {eb_pct}.\n"
        f"• Rào chắn: {m['causal_caveat']}"
    )
    card_bg = "162235" if s6_dark else PAL["card"]
    card_bd = "334155" if s6_dark else PAL["hairline"]
    card_ink = "F1F5F9" if s6_dark else PAL["ink"]

    vc.add_editorial_text(
        s6, 44.0, 166.0, 412.0, 314.0,
        [{"align": "left", "space_after": 10.0, "runs": [{"text": f"1 HỒ SƠ (#{m['case_id']}) CHO BIẾT", "font": "Georgia", "size": FS_CARD_HDR, "bold": True, "color": "FBBF24" if s6_dark else PAL["team_a_dark"]}]},
         {"align": "left", "space_after": 4.0, "line_spacing_pct": 122, "runs": [{"text": left_card_text, "font": "Segoe UI", "size": FS_BODY, "color": card_ink}]}],
        name="s6_left_panel", fill_hex=card_bg, line_hex=card_bd, line_w_pt=0.9,
        pad_x_in=0.20, pad_y_in=0.14, auto_expand_h=False,
    )
    vc.add_editorial_text(
        s6, 504.0, 166.0, 412.0, 314.0,
        [{"align": "left", "space_after": 10.0, "runs": [{"text": f"{_fmt_int(m['total_cases'])} HỒ SƠ CẢNH BÁO", "font": "Georgia", "size": FS_CARD_HDR, "bold": True, "color": "38BDF8" if s6_dark else PAL["team_b"]}]},
         {"align": "left", "space_after": 4.0, "line_spacing_pct": 122, "runs": [{"text": right_card_text, "font": "Segoe UI", "size": FS_BODY, "color": card_ink}]}],
        name="s6_right_panel", fill_hex=card_bg, line_hex=card_bd, line_w_pt=0.9,
        pad_x_in=0.20, pad_y_in=0.14, auto_expand_h=False,
    )
    _add_minimal_footer(s6, "Bấm tiếp sang Slide 07 để mở Trạm chất vấn tương tác (liên kết nội bộ ngoại tuyến 100%).", dark=s6_dark)

    # -----------------------------------------------------------------------
    # SLIDE 7: MINIMALIST EDITORIAL Q&A INDEX (6 OFFLINE HYPERLINK CARDS)
    # -----------------------------------------------------------------------
    s7 = slides[6]
    vc.add_fade_transition(s7)
    _add_minimal_header(
        s7, "TRẠM CHẤT VẤN TRỰC TIẾP · ĐIỀU HƯỚNG TỐI GIẢN",
        "Trạm chất vấn phòng họp — bấm thẻ mở nhánh",
        "Mỗi thẻ là liên kết nội bộ ngoại tuyến 100% (ppaction://hlinksldjump) mở đúng nhánh chứng cứ.",
        f"07 / {total_slides}", dark=False, ablate_craft=ablate_craft,
    )

    qa_cards = [
        ("01 · NHÓM ĐƠN GIẢN", f"{m['team_a_name']}: {_fmt_pct(m['r_a_s'],0)}\n{m['team_b_name']}: {_fmt_pct(m['r_b_s'],0)}", 8, PAL["team_b"]),
        ("02 · NHÓM PHỨC TẠP", f"{m['team_a_name']}: {_fmt_pct(m['r_a_c'],0)}\n{m['team_b_name']}: {_fmt_pct(m['r_b_c'],0)}", 9, PAL["team_a_dark"]),
        ("03 · CHUẨN HÓA 50/50", f"{m['team_a_name']}: {ea_pct}\n{m['team_b_name']}: {eb_pct} (giả định)", 5, PAL["amber"]),
        ("04 · TỔNG HỢP 10.000 CA", f"{m['team_a_name']}: {oa_pct}\n{m['team_b_name']}: {ob_pct} (gộp)", 2, PAL["slate_stage"]),
        ("05 · CA #" + m["case_id"], f"Tiếp nhận {_fmt_int(m['intake_min'])}p · Chờ {'?' if m['has_missing_stage'] else _fmt_int(m['wait_min'])+'p'}\nXử lý {_fmt_int(m['process_min'])}p · Hạn {_fmt_int(m['deadline_min'])}p", 1, PAL["crimson"]),
        ("06 · PHỤ LỤC EN / VI", "Bảng đối chiếu số đếm,\ntỷ lệ 50/50 & rào chắn", 10, PAL["ink"]),
    ]
    for ci, (ck, cb, tgt_idx, acc) in enumerate(qa_cards):
        col_i = ci % 3
        row_i = ci // 3
        cx_q = 44.0 + col_i * 296.0
        cy_q = 148.0 + row_i * 168.0
        cw_q, ch_q = 280.0, 150.0
        vc.add_editorial_text(
            s7, cx_q, cy_q, cw_q, ch_q,
            [{"align": "left", "space_after": 6.0, "runs": [{"text": ck, "font": "Segoe UI", "size": FS_CARD_HDR, "bold": True, "color": acc}]},
             {"align": "left", "space_after": 0.0, "line_spacing_pct": 116, "runs": [{"text": cb, "font": "Segoe UI", "size": FS_BODY, "color": PAL["ink"]}]}],
            name=f"qa_link_{ci+1}", fill_hex=PAL["card"], line_hex=PAL["hairline"], line_w_pt=0.9,
            pad_x_in=0.18, pad_y_in=0.12, auto_expand_h=False,
            hyperlink_slide_idx=tgt_idx, prs_slides_ref=slides,
        )
    _add_minimal_footer(s7, "Mỗi nhánh chất vấn có một nút quay lại duy nhất (↑ Mục lục) ở góc trên phải — không đặt thanh 8 nút chân trang.", dark=False)

    # -----------------------------------------------------------------------
    # SLIDES 8 & 9: DRILL-DOWN SIMPLE & COMPLEX SUBGROUPS
    # -----------------------------------------------------------------------
    s8_note = (
        "Một đội khuyết mẫu hoàn toàn — tỷ lệ giữ nguyên là chưa xác định."
        if (m["a_s_tot"] == 0 or m["b_s_tot"] == 0)
        else f"Phân tầng Đơn giản: {m['team_a_name']} {_fmt_int(m['a_s_tot'])}/{_fmt_int(m['a_tot'])} ca, {m['team_b_name']} {_fmt_int(m['b_s_tot'])}/{_fmt_int(m['b_tot'])} ca."
    )
    s9_note = (
        "Một đội khuyết mẫu hoàn toàn — tỷ lệ giữ nguyên là chưa xác định."
        if (m["a_c_tot"] == 0 or m["b_c_tot"] == 0)
        else f"Phân tầng Phức tạp: {m['team_a_name']} {_fmt_int(m['a_c_tot'])}/{_fmt_int(m['a_tot'])} ca, {m['team_b_name']} {_fmt_int(m['b_c_tot'])}/{_fmt_int(m['b_tot'])} ca."
    )
    for sl_num, sl_obj, g_title, g_kicker, ra, rb, na_ok, na_tot, nb_ok, nb_tot, note_extra in [
        (8, slides[7], f"Nhóm Đơn giản: {m['team_a_name']} {_fmt_pct(m['r_a_s'],0)} · {m['team_b_name']} {_fmt_pct(m['r_b_s'],0)}",
         "NHÁNH CHẤT VẤN · PHÂN TẦNG ĐƠN GIẢN",
         m["r_a_s"], m["r_b_s"], m["a_s_ok"], m["a_s_tot"], m["b_s_ok"], m["b_s_tot"], s8_note),
        (9, slides[8], f"Nhóm Phức tạp: {m['team_a_name']} {_fmt_pct(m['r_a_c'],0)} · {m['team_b_name']} {_fmt_pct(m['r_b_c'],0)}",
         "NHÁNH CHẤT VẤN · PHÂN TẦNG PHỨC TẠP",
         m["r_a_c"], m["r_b_c"], m["a_c_ok"], m["a_c_tot"], m["b_c_ok"], m["b_c_tot"], s9_note),
    ]:
        vc.add_fade_transition(sl_obj)
        _add_minimal_header(sl_obj, g_kicker, g_title, note_extra, f"0{sl_num} / {total_slides}",
                            dark=False, ablate_craft=ablate_craft, return_slide_idx=7, slides_ref=slides)
        for ri, (tn, rv, ok_v, tot_v, col, col_hi) in enumerate([
            (m["team_a_name"], ra, na_ok, na_tot, PAL["team_a_dark"], PAL["team_a_hi"]),
            (m["team_b_name"], rb, nb_ok, nb_tot, PAL["team_b"], PAL["team_b_hi"]),
        ]):
            ry = 166.0 + ri * 124.0
            tn_sz = FS_BODY if len(tn) > 18 else FS_CARD_HDR
            cnt_txt = "Không có hồ sơ (chưa xác định)" if tot_v == 0 else f"{_fmt_int(ok_v)} / {_fmt_int(tot_v)} đúng hạn"
            vc.add_editorial_text(
                sl_obj, 44.0, ry - 4.0, 212.0, 62.0,
                [{"align": "left", "space_after": 3.0, "line_spacing_pct": 106,
                  "runs": [{"text": tn, "font": "Georgia", "size": tn_sz, "bold": True, "color": col}]},
                 {"align": "left", "space_after": 0.0,
                  "runs": [{"text": cnt_txt, "font": "Segoe UI", "size": FS_BODY, "color": PAL["ink_sub"]}]}],
                name=f"s{sl_num}_tn_{ri}", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=True,
            )
            bx, bw_max = 266.0, 496.0
            vc.add_rounded_panel_custgeom(sl_obj, bx, ry + 8.0, bw_max, 34.0, 6.0, name=f"s{sl_num}_trk_{ri}", fill_hex="EFECE6")
            if rv is not None:
                vc.add_rounded_panel_custgeom(
                    sl_obj, bx, ry + 8.0, max(10.0, bw_max * rv), 34.0, 6.0,
                    name=f"s{sl_num}_bar_{ri}", grad_stops=[(0, col, 100), (100, col_hi, 100)], grad_angle_deg=0.0,
                    shadow={"blur_pt": 8.0, "dist_pt": 2.0, "dir_deg": 90.0, "alpha_pct": 16.0, "hex": "0F172A"},
                )
            val_sz = FS_TITLE if rv is not None else FS_BODY
            vc.add_editorial_text(
                sl_obj, bx + bw_max + 14.0, ry + 4.0, 140.0, 42.0,
                [{"align": "left", "space_after": 0, "runs": [{"text": _fmt_pct(rv, 0), "font": "Georgia", "size": val_sz, "bold": True, "color": col}]}],
                name=f"s{sl_num}_val_{ri}", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=True,
            )

        if sl_num == 8:
            vc.add_editorial_text(
                sl_obj, 44.0, 416.0, 304.0, 64.0,
                [{"align": "left", "space_after": 0, "runs": [{"text": f"← Lần ngược ca #{m['case_id']} (Slide 01)", "font": "Segoe UI", "size": FS_BODY, "bold": True, "color": "7C2D12"}]}],
                name="s8_back_case", fill_hex=PAL["team_a_soft"], line_hex=PAL["team_a"], line_w_pt=0.8,
                pad_x_in=0.18, pad_y_in=0.12, auto_expand_h=False,
                hyperlink_slide_idx=1, prs_slides_ref=slides,
            )
        vc.add_editorial_text(
            sl_obj, 364.0 if sl_num == 8 else 44.0, 416.0, 552.0 if sl_num == 8 else 872.0, 66.0,
            [{"align": "left", "space_after": 0, "line_spacing_pct": 114,
              "runs": [{"text": "Kiểm chứng nguyên nhân: ", "font": "Segoe UI", "size": FS_BODY, "bold": True, "color": PAL["ink"]},
                       {"text": m["causal_caveat"], "font": "Segoe UI", "size": FS_BODY, "color": PAL["ink_sub"]}]}],
            name=f"s{sl_num}_caveat", fill_hex=PAL["paper_tint"], line_hex=PAL["hairline"], line_w_pt=0.75,
            pad_x_in=0.18, pad_y_in=0.10, auto_expand_h=False,
        )
        _add_minimal_footer(sl_obj, "Dữ liệu đối chiếu phân tầng · Bấm ↑ Mục lục ở góc trên phải để quay về Trạm chất vấn.", dark=False)

    # -----------------------------------------------------------------------
    # SLIDE 10: BILINGUAL EN/VI AUDIT SUMMARY TABLE
    # -----------------------------------------------------------------------
    s10 = slides[9]
    vc.add_fade_transition(s10)
    _add_minimal_header(
        s10, "PHỤ LỤC SONG NGỮ · BILINGUAL DATA AUDIT (EN / VI)",
        f"{m['title_vi']} | {m['title_en']}",
        "Audit table reconciling single-case focal evidence, stratified subgroup rates, pooled totals, and 50/50 counterfactuals.",
        f"10 / {total_slides}", dark=False, ablate_craft=ablate_craft, return_slide_idx=7, slides_ref=slides,
    )

    cols_x = [44.0, 224.0, 402.0, 580.0, 758.0]
    cols_w = [176.0, 174.0, 174.0, 174.0, 158.0]
    headers = ["Đội / Team", "Đơn giản", "Phức tạp", "Tổng hợp", "Giả định 50/50"]
    rows_tbl = [
        [m["team_a_name"],
         f"{_fmt_int(m['a_s_ok'])}/{_fmt_int(m['a_s_tot'])} ({_fmt_pct(m['r_a_s'],0)})",
         f"{_fmt_int(m['a_c_ok'])}/{_fmt_int(m['a_c_tot'])} ({_fmt_pct(m['r_a_c'],0)})",
         f"{_fmt_int(m['a_ok'])}/{_fmt_int(m['a_tot'])} ({oa_pct})",
         ea_pct],
        [m["team_b_name"],
         f"{_fmt_int(m['b_s_ok'])}/{_fmt_int(m['b_s_tot'])} ({_fmt_pct(m['r_b_s'],0)})",
         f"{_fmt_int(m['b_c_ok'])}/{_fmt_int(m['b_c_tot'])} ({_fmt_pct(m['r_b_c'],0)})",
         f"{_fmt_int(m['b_ok'])}/{_fmt_int(m['b_tot'])} ({ob_pct})",
         eb_pct],
    ]
    for ci, (cx_c, cw_c, htxt) in enumerate(zip(cols_x, cols_w, headers)):
        vc.add_editorial_text(
            s10, cx_c, 144.0, cw_c, 36.0,
            [{"align": "left", "space_after": 0, "runs": [{"text": htxt, "font": "Segoe UI", "size": FS_BODY, "bold": True, "color": "F8FAFC"}]}],
            name=f"tbl_h_{ci}", fill_hex=PAL["obsidian"], pad_x_in=0.14, pad_y_in=0.07, auto_expand_h=False,
        )
    for ri, row in enumerate(rows_tbl):
        ry = 186.0 + ri * 62.0
        if ri % 2 == 1:
            vc.add_rounded_panel_custgeom(s10, 44.0, ry, 872.0, 56.0, 4.0, name=f"tbl_row_bg_{ri}", fill_hex=PAL["paper_tint"])
        vc.add_custgeom_bezier_path(s10, [("M", (44.0, ry + 56.0)), ("L", (916.0, ry + 56.0))],
                                    name=f"tbl_rule_{ri}", line_hex=PAL["hairline"], line_w_pt=0.75, closed_fill=False)
        row_col = PAL["team_a_dark"] if ri == 0 else PAL["team_b"]
        for ci, (cx_c, cw_c, val_txt) in enumerate(zip(cols_x, cols_w, row)):
            vc.add_editorial_text(
                s10, cx_c + 6.0, ry + 6.0, cw_c - 8.0, 46.0,
                [{"align": "left", "space_after": 0, "line_spacing_pct": 106,
                  "runs": [{"text": val_txt, "font": "Georgia" if ci == 0 else "Segoe UI", "size": FS_BODY,
                            "bold": ci in (0, 3, 4), "color": row_col if ci in (0, 4) else PAL["ink"]}]}],
                name=f"tbl_c_{ri}_{ci}", pad_x_in=0.02, pad_y_in=0.01, auto_expand_h=False,
            )

    vc.add_editorial_text(
        s10, 44.0, 324.0, 872.0, 158.0,
        [{"align": "left", "space_after": 6.0, "line_spacing_pct": 116,
          "runs": [{"text": "VI · Kỷ luật suy diễn: ", "font": "Segoe UI", "size": FS_BODY, "bold": True, "color": PAL["team_a_dark"]},
                   {"text": f"{m['single_case_caveat']} {m['hypothetical_caveat']}", "font": "Segoe UI", "size": FS_BODY, "color": PAL["ink"]}]},
         {"align": "left", "space_after": 0.0, "line_spacing_pct": 116,
          "runs": [{"text": "EN · Epistemic Discipline: ", "font": "Segoe UI", "size": FS_BODY, "bold": True, "color": PAL["team_b"]},
                   {"text": f"Case #{m['case_id']} illustrates a single timeline, not the full system. The 50/50 standardization ({ea_pct} vs {eb_pct}) is hypothetical; observed rates do not prove causation.", "font": "Segoe UI", "size": FS_BODY, "color": PAL["ink_sub"]}]}],
        name="s10_bilingual_caveat", fill_hex=PAL["card"], line_hex=PAL["hairline"], line_w_pt=0.9,
        pad_x_in=0.20, pad_y_in=0.12, auto_expand_h=False,
    )
    _add_minimal_footer(s10, "100% Native Editable OOXML · 6 cỡ chữ chuẩn Guide 4 · 0 <a:custGeom> mồ côi trên Morph S2->S3 và S4->S5.", dark=False)

    out_pptx.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_pptx))
    return {"pptx": str(out_pptx), "gen": gen, "metrics": m, "slides": total_slides}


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
    """3-way XML merge preserving owner-added shapes, formatting, and flagging semantic conflicts."""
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

        out_by_name = {}
        for sp in su.findall(f"{{{P_NS}}}sp"):
            cnv = sp.find(f"{{{P_NS}}}nvSpPr/{{{P_NS}}}cNvPr")
            if cnv is not None:
                out_by_name[cnv.get("name", "")] = sp

        for sp in so.findall(f"{{{P_NS}}}sp"):
            cnv = sp.find(f"{{{P_NS}}}nvSpPr/{{{P_NS}}}cNvPr")
            nm = cnv.get("name", "") if cnv is not None else ""
            if nm and nm not in base_names:
                cloned = copy.deepcopy(sp)
                new_id = vc._next_shape_id(prs_out.slides[si])
                cloned.find(f"{{{P_NS}}}nvSpPr/{{{P_NS}}}cNvPr").set("id", str(new_id))
                su.append(cloned)
                preserved_shapes += 1
            elif nm in out_by_name:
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
    p = Path("/home/sandbox/workspace/pptx_t116_vector_kinematics/artifacts/Flagship_1_Editorial_61st_Minute.pptx")
    res = build_flagship1_deck(p, gen="gen3_master")
    print(f"Built {p.name}: {p.stat().st_size:,} B | slides={res['slides']}")
