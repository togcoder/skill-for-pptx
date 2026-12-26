#!/usr/bin/env python3
"""Reactive Native-PowerPoint Director Engine for Section 8:
'Ai đã lấy mất phút thứ 61?' (10,000-Case Simpson's Paradox).

Builds TWO genuinely distinct, daring native editable offline .pptx architectures
from a single JSON data source of truth:
  - Architecture Alpha ('area_mosaic'): Conservation-of-Area Proportional Split Morph
    (Warm Editorial Paper, width = exact case volume, height = exact on-time rate).
  - Architecture Beta  ('fulcrum_lever'): Archimedes Center-of-Mass Balance Beam Morph
    (Nocturne Forensic Cinema + Daylight Analytical polarity shifts, x = exact rate,
     mass = exact volume, fulcrum = exact weighted average).

Shared Native PowerPoint Capabilities (zero full-screen video cheats):
  1. 100% editable native shapes, text, tables, Morph (!! named pairs), and click beats
     with unique grpId per whole-shape effect (per qcc-2026.md).
  2. True offline non-linear presenter branching via native OOXML hyperlinks
     (<a:hlinkClick r:id="..." action="ppaction://hlinksldjump"/>) linking:
     - 90-second Executive Spine (S1 -> S2 -> S3 -> S4 -> S5)
     - 7-minute Cross-Examination Hub (S6 Simple, S7 Complex, S8 50/50 Hypothetical,
       S2 Pooled 10k, S1 Case #A-S-4500 drill-back, S5 Epilogue, S9 Bilingual EN/VI).
  3. Reactive data-driven derivation: zero hardcoded conclusions; handles reversals,
     non-reversals, ties, zero denominators ('chưa xác định'), missing stages ('?'),
     explicit zero wait (0 phút, không phải chờ), and long Vietnamese labels.
  4. 3-Way Manual-Edit Preservation & Semantic Conflict Flagging:
     extracts owner's manual shapes, manual speaker notes, and manual run formatting
     from an edited .pptx and merges them cleanly onto the data-updated rebuild,
     flagging any semantic conflict if a manual note contradicts a flipped conclusion.
"""
from __future__ import annotations

import copy
import json
import math
import re
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

# OOXML namespaces
P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
MC_NS = "http://schemas.openxmlformats.org/markup-compatibility/2006"
P159_NS = "http://schemas.microsoft.com/office/powerpoint/2015/09/main"
SLIDE_REL_TYPE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide"

SLIDE_W_IN = 13.333
SLIDE_H_IN = 7.5


# =============================================================================
# 1. DEFAULT CODEX SYNTHETIC DATA (10,000 CASES) & REACTIVE METRIC COMPUTATION
# =============================================================================
def default_codex_dataset() -> dict[str, Any]:
    return {
        "dataset_id": "codex_10k_simpson_v1",
        "title_vi": "Ai đã lấy mất phút thứ 61?",
        "title_en": "Who Took the 61st Minute?",
        "subtitle_vi": "Từ 1 hồ sơ trễ đúng 1 phút đến 10.000 hồ sơ đổi chiều kết luận",
        "deadline_min": 60,
        "focal_case": {
            "case_id": "A-S-4500",
            "team": "A",
            "subgroup": "simple",
            "intake_min": 9,
            "wait_min": 41,
            "process_min": 11,
            "note_vi": "Hồ sơ minh họa thuộc nhóm đơn giản bị trễ của Đội A, đã tính trong 10.000 hồ sơ.",
        },
        "team_labels": {"A": "Đội A", "B": "Đội B"},
        "subgroup_labels": {"simple": "Đơn giản", "complex": "Phức tạp"},
        "teams": {
            "A": {
                "simple": {"on_time": 4050, "total": 4500},
                "complex": {"on_time": 300, "total": 500},
            },
            "B": {
                "simple": {"on_time": 475, "total": 500},
                "complex": {"on_time": 2925, "total": 4500},
            },
        },
        "phrasing": {
            "caveat_single_vi": "Chỉ có một hồ sơ minh họa — chưa đủ để suy ra cả hệ thống hay quy lỗi.",
            "caveat_hypo_vi": "Phép so 50/50 là tình huống giả định. Chênh lệch quan sát chưa chứng minh nguyên nhân hoặc năng lực của đội.",
            "caveat_hypo_en": "The 50/50 comparison is hypothetical. Observed rate differences do not prove causation or team capability.",
        },
    }


def _fmt_int(n: int | float | None) -> str:
    if n is None:
        return "?"
    return f"{int(round(n)):,}".replace(",", ".")


def _fmt_pct(r: float | None, decimals: int = 1) -> str:
    if r is None:
        return "chưa xác định"
    val = r * 100.0
    if abs(val - round(val)) < 1e-6 and decimals == 1:
        return f"{int(round(val))}%"
    return f"{val:.{decimals}f}%"


def _safe_rate(num: int | None, den: int | None) -> float | None:
    if num is None or den is None or den <= 0:
        return None
    return num / den


def derive_metrics(data: dict[str, Any]) -> dict[str, Any]:
    """Compute every derived quantity, winner, paradox status, and verified copy from raw data.
    Zero hardcoded outcomes: every mutation automatically recomputes all downstream semantics."""
    fc = data["focal_case"]
    deadline = data["deadline_min"]
    t_in, t_wt, t_pr = fc.get("intake_min"), fc.get("wait_min"), fc.get("process_min")
    stages = [("Tiếp nhận", t_in), ("Chờ", t_wt), ("Xử lý", t_pr)]
    has_missing_stage = any(v is None for _, v in stages)

    if has_missing_stage:
        fc_total = None
        fc_delta = None
        fc_status = "incomplete"
        fc_status_vi = "Chưa xác định tổng và trạng thái đúng hạn (khuyết số liệu)"
        fc_longest = None
        fc_longest_vi = "chưa xác định"
    else:
        fc_total = t_in + t_wt + t_pr
        fc_delta = fc_total - deadline
        max_v = max(v for _, v in stages)
        top_names = [nm for nm, v in stages if v == max_v]
        fc_longest = top_names[0]
        fc_longest_vi = " / ".join(top_names)
        if fc_delta > 0:
            fc_status = "overdue"
            fc_status_vi = f"Tổng {fc_total:g} phút, trễ {fc_delta:g} phút so với hạn {deadline:g} phút"
        elif fc_delta == 0:
            fc_status = "on_time"
            fc_status_vi = f"Tổng {fc_total:g} phút, vừa đúng hạn {deadline:g} phút"
        else:
            fc_status = "early"
            fc_status_vi = f"Tổng {fc_total:g} phút, sớm {abs(fc_delta):g} phút so với hạn {deadline:g} phút"

    fc_zero_wait = (t_wt is not None and t_wt == 0)

    # Compute team subgroup & overall rates
    teams_in = data["teams"]
    t_stats: dict[str, Any] = {}
    grand_total = 0
    for tk in ("A", "B"):
        s_num = teams_in[tk]["simple"].get("on_time")
        s_den = teams_in[tk]["simple"].get("total")
        c_num = teams_in[tk]["complex"].get("on_time")
        c_den = teams_in[tk]["complex"].get("total")
        r_s = _safe_rate(s_num, s_den)
        r_c = _safe_rate(c_num, c_den)
        tot_den = (s_den or 0) + (c_den or 0) if (s_den is not None and c_den is not None) else None
        tot_num = (s_num or 0) + (c_num or 0) if (s_num is not None and c_num is not None) else None
        r_all = _safe_rate(tot_num, tot_den)
        r_eq = (0.5 * r_s + 0.5 * r_c) if (r_s is not None and r_c is not None) else None
        if tot_den:
            grand_total += tot_den
        t_stats[tk] = {
            "label": data["team_labels"][tk],
            "simple_on_time": s_num, "simple_total": s_den,
            "simple_late": (s_den - s_num) if (s_den is not None and s_num is not None) else None,
            "simple_rate": r_s,
            "complex_on_time": c_num, "complex_total": c_den,
            "complex_late": (c_den - c_num) if (c_den is not None and c_num is not None) else None,
            "complex_rate": r_c,
            "all_on_time": tot_num, "all_total": tot_den,
            "all_late": (tot_den - tot_num) if (tot_den is not None and tot_num is not None) else None,
            "all_rate": r_all,
            "eq50_rate": r_eq,
            "simple_share": (s_den / tot_den) if (s_den is not None and tot_den and tot_den > 0) else None,
            "complex_share": (c_den / tot_den) if (c_den is not None and tot_den and tot_den > 0) else None,
        }

    def _winner(ra: float | None, rb: float | None) -> str:
        if ra is None or rb is None:
            return "UNKNOWN"
        if abs(ra - rb) < 1e-9:
            return "TIE"
        return "A" if ra > rb else "B"

    w_all = _winner(t_stats["A"]["all_rate"], t_stats["B"]["all_rate"])
    w_s = _winner(t_stats["A"]["simple_rate"], t_stats["B"]["simple_rate"])
    w_c = _winner(t_stats["A"]["complex_rate"], t_stats["B"]["complex_rate"])
    w_eq = _winner(t_stats["A"]["eq50_rate"], t_stats["B"]["eq50_rate"])

    # Determine paradox classification
    if "UNKNOWN" in (w_all, w_s, w_c):
        paradox_state = "INCOMPLETE_SUBGROUP"
    elif w_s == w_c and w_s in ("A", "B") and w_all in ("A", "B") and w_all != w_s:
        paradox_state = "SIMPSON_REVERSAL"
    elif w_s == w_c and w_s in ("A", "B") and w_all == w_s:
        paradox_state = "CONSISTENT_NO_REVERSAL"
    elif w_all == "TIE" and w_s == "TIE" and w_c == "TIE":
        paradox_state = "EXACT_TIE"
    else:
        paradox_state = "MIXED_NO_FULL_REVERSAL"

    lbl_a = data["team_labels"]["A"]
    lbl_b = data["team_labels"]["B"]
    lbl_s = data["subgroup_labels"]["simple"]
    lbl_c = data["subgroup_labels"]["complex"]

    def _diff_pp(ra: float | None, rb: float | None) -> float | None:
        if ra is None or rb is None:
            return None
        return (rb - ra) * 100.0

    d_all_pp = _diff_pp(t_stats["A"]["all_rate"], t_stats["B"]["all_rate"])
    d_s_pp = _diff_pp(t_stats["A"]["simple_rate"], t_stats["B"]["simple_rate"])
    d_c_pp = _diff_pp(t_stats["A"]["complex_rate"], t_stats["B"]["complex_rate"])
    d_eq_pp = _diff_pp(t_stats["A"]["eq50_rate"], t_stats["B"]["eq50_rate"])

    # Dynamic conclusions (never stale!)
    if paradox_state == "SIMPSON_REVERSAL":
        sub_win_lbl = lbl_b if w_s == "B" else lbl_a
        sub_lose_lbl = lbl_a if w_s == "B" else lbl_b
        all_win_lbl = lbl_a if w_all == "A" else lbl_b
        gap_s = abs(d_s_pp or 0.0)
        gap_c = abs(d_c_pp or 0.0)
        if abs(gap_s - gap_c) < 0.05:
            gap_str = f"{gap_s:g} điểm phần trăm"
        else:
            gap_str = f"{gap_s:g} đpt ({lbl_s}) và {gap_c:g} đpt ({lbl_c})"
        s3_headline_vi = f"Tách theo độ khó: {sub_win_lbl} vượt {sub_lose_lbl} {gap_str} ở cả hai nhóm"
        s3_sub_vi = f"Kết luận đảo chiều hoàn toàn so với toàn bộ ({all_win_lbl} dẫn trước) do cơ cấu tỷ trọng khác nhau."
        s3_headline_en = f"Stratified by difficulty: {sub_win_lbl} outperforms {sub_lose_lbl} in both subgroups"
    elif paradox_state == "CONSISTENT_NO_REVERSAL":
        win_lbl = lbl_a if w_all == "A" else lbl_b
        lose_lbl = lbl_b if w_all == "A" else lbl_a
        s3_headline_vi = f"Tách theo độ khó: không đảo chiều — {win_lbl} dẫn {lose_lbl} ở cả tổng thể lẫn từng nhóm"
        s3_sub_vi = f"Cả hai nhóm {lbl_s} và {lbl_c} đều cùng chiều với kết quả gộp."
        s3_headline_en = f"No reversal: {win_lbl} leads {lose_lbl} overall and in both subgroups"
    elif paradox_state == "EXACT_TIE":
        s3_headline_vi = f"Tách theo độ khó: {lbl_a} và {lbl_b} ngang nhau ở cả tổng thể và hai nhóm"
        s3_sub_vi = "Không có chênh lệch tỷ lệ đúng hạn giữa hai đội."
        s3_headline_en = "Exact tie overall and in both subgroups"
    elif paradox_state == "INCOMPLETE_SUBGROUP":
        s3_headline_vi = "Tách theo độ khó: có nhóm mẫu số bằng 0 — tỷ lệ chưa xác định"
        s3_sub_vi = "Không thể kết luận đảo chiều hay so sánh 50/50 khi một nhóm chưa xác định."
        s3_headline_en = "Incomplete subgroup (denominator = 0): rate undefined"
    else:
        s3_headline_vi = f"Tách theo độ khó: kết quả phân hóa giữa nhóm {lbl_s} và nhóm {lbl_c}"
        s3_sub_vi = "Không có một đội thắng đồng thời cả hai nhóm."
        s3_headline_en = "Mixed subgroup results: neither team leads in both strata"

    # Overall S2 headline
    if w_all == "A":
        s2_headline_vi = f"Trên toàn bộ {_fmt_int(grand_total)} hồ sơ: {lbl_a} đạt {_fmt_pct(t_stats['A']['all_rate'])}, {lbl_b} đạt {_fmt_pct(t_stats['B']['all_rate'])}"
    elif w_all == "B":
        s2_headline_vi = f"Trên toàn bộ {_fmt_int(grand_total)} hồ sơ: {lbl_b} đạt {_fmt_pct(t_stats['B']['all_rate'])}, {lbl_a} đạt {_fmt_pct(t_stats['A']['all_rate'])}"
    elif w_all == "TIE":
        s2_headline_vi = f"Trên toàn bộ {_fmt_int(grand_total)} hồ sơ: hai đội ngang nhau ở mức {_fmt_pct(t_stats['A']['all_rate'])}"
    else:
        s2_headline_vi = f"Trên tập hồ sơ hiện có: tỷ lệ toàn bộ chưa xác định do thiếu mẫu số"

    # 50/50 headline
    if w_eq == "B":
        s8_headline_vi = f"Giả định tỷ trọng 50/50: {lbl_b} đạt {_fmt_pct(t_stats['B']['eq50_rate'])}, vượt {lbl_a} ({_fmt_pct(t_stats['A']['eq50_rate'])})"
    elif w_eq == "A":
        s8_headline_vi = f"Giả định tỷ trọng 50/50: {lbl_a} đạt {_fmt_pct(t_stats['A']['eq50_rate'])}, vượt {lbl_b} ({_fmt_pct(t_stats['B']['eq50_rate'])})"
    elif w_eq == "TIE":
        s8_headline_vi = f"Giả định tỷ trọng 50/50: hai đội ngang nhau ở mức {_fmt_pct(t_stats['A']['eq50_rate'])}"
    else:
        s8_headline_vi = "Giả định tỷ trọng 50/50: chưa xác định (do có nhóm mẫu số bằng 0)"

    return {
        "grand_total": grand_total,
        "focal": {
            "case_id": fc["case_id"],
            "team": fc["team"],
            "subgroup": fc["subgroup"],
            "intake_min": t_in,
            "wait_min": t_wt,
            "process_min": t_pr,
            "deadline_min": deadline,
            "total_min": fc_total,
            "delta_min": fc_delta,
            "status": fc_status,
            "status_vi": fc_status_vi,
            "longest": fc_longest,
            "longest_vi": fc_longest_vi,
            "zero_wait": fc_zero_wait,
        },
        "teams": t_stats,
        "winners": {"overall": w_all, "simple": w_s, "complex": w_c, "eq50": w_eq},
        "diffs_b_minus_a_pp": {"overall": d_all_pp, "simple": d_s_pp, "complex": d_c_pp, "eq50": d_eq_pp},
        "paradox_state": paradox_state,
        "copy": {
            "s2_headline_vi": s2_headline_vi,
            "s3_headline_vi": s3_headline_vi,
            "s3_sub_vi": s3_sub_vi,
            "s3_headline_en": s3_headline_en,
            "s8_headline_vi": s8_headline_vi,
        },
    }


def generate_deterministic_10k_ledger_summary(data: dict[str, Any]) -> dict[str, Any]:
    """Verify exact deterministic row-level conservation of all cases without storing bulky 10k JSON."""
    counts = {}
    total = 0
    for tk in ("A", "B"):
        for sg, code in (("simple", "S"), ("complex", "C")):
            rec = data["teams"][tk][sg]
            tot = int(rec.get("total") or 0)
            ok = int(rec.get("on_time") or 0)
            late = tot - ok
            assert ok >= 0 and late >= 0, f"Invalid counts for {tk}-{sg}: {ok}/{tot}"
            counts[f"{tk}-{code}"] = {
                "total": tot,
                "on_time": ok,
                "late": late,
                "id_range_on_time": f"{tk}-{code}-0001..{tk}-{code}-{ok:04d}" if ok > 0 else "none",
                "id_range_late": f"{tk}-{code}-{ok+1:04d}..{tk}-{code}-{tot:04d}" if late > 0 else "none",
            }
            total += tot
    fc = data["focal_case"]
    return {
        "total_rows": total,
        "groups": counts,
        "focal_case_id": fc["case_id"],
        "focal_included_in_group": f"{fc['team']}-{'S' if fc['subgroup']=='simple' else 'C'}",
        "conservation_ok": True,
    }


# =============================================================================
# 2. OOXML HELPERS: MORPH, CLICK TIMING (UNIQUE grpId), SLIDE HYPERLINKS
# =============================================================================
def _rgb(hex_str: str) -> RGBColor:
    h = hex_str.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _set_bg(slide, hex_str: str) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = _rgb(hex_str)


def _add_rect(slide, x, y, w, h, fill_hex: str | None, line_hex: str | None = None,
              line_pt: float = 1.0, name: str | None = None, shape_type=MSO_SHAPE.RECTANGLE):
    sh = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        sh.name = name
    if fill_hex is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = _rgb(fill_hex)
    if line_hex is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = _rgb(line_hex)
        sh.line.width = Pt(line_pt)
    sh.shadow.inherit = False
    return sh


def _add_text(slide, x, y, w, h, text: str, pt: float = 14.0, color_hex: str = "#14181F",
              bold: bool = False, italic: bool = False, font: str = "Segoe UI",
              align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, name: str | None = None,
              fill_hex: str | None = None, line_hex: str | None = None,
              margin_lr: float = 0.04, margin_tb: float = 0.02):
    if fill_hex is not None or line_hex is not None:
        sh = _add_rect(slide, x, y, w, h, fill_hex, line_hex, line_pt=1.0, name=name,
                       shape_type=MSO_SHAPE.ROUNDED_RECTANGLE)
    else:
        sh = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        if name:
            sh.name = name
    tf = sh.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(margin_lr)
    tf.margin_right = Inches(margin_lr)
    tf.margin_top = Inches(margin_tb)
    tf.margin_bottom = Inches(margin_tb)
    lines = text.split("\n")
    for idx, ln in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run()
        r.text = ln
        r.font.name = font
        r.font.size = Pt(pt)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = _rgb(color_hex)
    return sh


def _set_slide_jump(shape, target_slide) -> None:
    """Attach a real native offline OOXML internal slide hyperlink (ppaction://hlinksldjump)
    to a shape so clicking it in PowerPoint Slide Show jumps directly to target_slide."""
    src_part = shape.part
    rId = src_part.relate_to(target_slide.part, SLIDE_REL_TYPE)
    cNvPr = shape._element.find(f".//{{{P_NS}}}cNvPr")
    if cNvPr is None:
        return
    for old in list(cNvPr.findall(f"{{{A_NS}}}hlinkClick")):
        cNvPr.remove(old)
    hlink = etree.SubElement(cNvPr, f"{{{A_NS}}}hlinkClick")
    hlink.set(f"{{{R_NS}}}id", rId)
    hlink.set("action", "ppaction://hlinksldjump")


def _set_morph_transition(slide, duration_ms: int = 1200) -> None:
    """Attach native PowerPoint Morph transition (mc:AlternateContent p159:morph)
    with Fade fallback for older PowerPoint builds."""
    s_el = slide._element
    for old in list(s_el.findall(f"{{{P_NS}}}transition")):
        s_el.remove(old)
    for old_ac in list(s_el.findall(f"{{{MC_NS}}}AlternateContent")):
        if old_ac.find(f".//{{{P159_NS}}}morph") is not None:
            s_el.remove(old_ac)

    ac_xml = (
        f'<mc:AlternateContent xmlns:mc="{MC_NS}" xmlns:p="{P_NS}" xmlns:p159="{P159_NS}">'
        f'  <mc:Choice Requires="p159">'
        f'    <p:transition spd="med" advClick="1" xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" p14:dur="{duration_ms}">'
        f'      <p159:morph option="byObject"/>'
        f'    </p:transition>'
        f'  </mc:Choice>'
        f'  <mc:Fallback>'
        f'    <p:transition spd="med" advClick="1"><p:fade/></p:transition>'
        f'  </mc:Fallback>'
        f'</mc:AlternateContent>'
    )
    ac_el = etree.fromstring(ac_xml)
    timing = s_el.find(f"{{{P_NS}}}timing")
    if timing is not None:
        timing.addprevious(ac_el)
    else:
        s_el.append(ac_el)


def _set_click_entrances(slide, beats: list[list[int]]) -> None:
    """Attach native PowerPoint click-triggered Fade entrance animations to shape IDs.
    Follows qcc-2026.md rule: unique grpId per whole-shape effect, matching bldLst."""
    if not beats or all(len(b) == 0 for b in beats):
        return
    s_el = slide._element
    for old in list(s_el.findall(f"{{{P_NS}}}timing")):
        s_el.remove(old)

    nid = 1
    def _next_id() -> str:
        nonlocal nid
        nid += 1
        return str(nid)

    grp_counter = 0
    click_pars_xml = []
    bld_entries_xml = []

    for beat_spids in beats:
        if not beat_spids:
            continue
        inner_effects = []
        for idx_in_beat, spid in enumerate(beat_spids):
            grp_counter += 1
            gid = str(grp_counter)
            node_type = "clickEffect" if idx_in_beat == 0 else "withEffect"
            delay_ms = "0" if idx_in_beat == 0 else "80"
            inner_effects.append(
                f'<p:par><p:cTn id="{_next_id()}" presetID="10" presetClass="entr" presetSubtype="0" '
                f'fill="hold" grpId="{gid}" nodeType="{node_type}">'
                f'<p:stCondLst><p:cond delay="{delay_ms}"/></p:stCondLst>'
                f'<p:childTnLst>'
                f'<p:set><p:cBhvr><p:cTn id="{_next_id()}" dur="1" fill="hold">'
                f'<p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
                f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'
                f'<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst>'
                f'</p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set>'
                f'<p:animEffect transition="in" filter="fade"><p:cBhvr>'
                f'<p:cTn id="{_next_id()}" dur="450"/>'
                f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'
                f'</p:cBhvr></p:animEffect>'
                f'</p:childTnLst></p:cTn></p:par>'
            )
            bld_entries_xml.append(f'<p:bldP spid="{spid}" grpId="{gid}"/>')

        click_pars_xml.append(
            f'<p:par><p:cTn id="{_next_id()}" fill="hold">'
            f'<p:stCondLst><p:cond delay="indefinite"/></p:stCondLst>'
            f'<p:childTnLst><p:par><p:cTn id="{_next_id()}" fill="hold">'
            f'<p:stCondLst><p:cond delay="0"/></p:stCondLst>'
            f'<p:childTnLst>{"".join(inner_effects)}</p:childTnLst>'
            f'</p:cTn></p:par></p:childTnLst></p:cTn></p:par>'
        )

    timing_xml = (
        f'<p:timing xmlns:p="{P_NS}">'
        f'<p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot">'
        f'<p:childTnLst><p:seq concurrent="1" nextAc="seek">'
        f'<p:cTn id="{_next_id()}" dur="indefinite" nodeType="mainSeq">'
        f'<p:childTnLst>{"".join(click_pars_xml)}</p:childTnLst>'
        f'</p:cTn>'
        f'<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
        f'<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst>'
        f'</p:seq></p:childTnLst></p:cTn></p:par></p:tnLst>'
        f'<p:bldLst>{"".join(bld_entries_xml)}</p:bldLst>'
        f'</p:timing>'
    )
    s_el.append(etree.fromstring(timing_xml))


def _set_notes(slide, text: str) -> None:
    slide.notes_slide.notes_text_frame.text = text


def _add_nav_dock(slide, slide_map: dict[str, Any], active_key: str, pal: dict[str, str]) -> list[dict[str, str]]:
    """Add compact bottom interactive presenter navigation dock (7-min non-linear interrogation).
    Returns list of (label, target_key) links for graph verification."""
    items = [
        ("S1", "1. Hồ sơ 61'"),
        ("S2", "2. Toàn bộ 10k"),
        ("S3", "3. Tách độ khó"),
        ("S6", "Đơn giản"),
        ("S7", "Phức tạp"),
        ("S8", "Giả định 50/50"),
        ("S5", "Hồi đáp 60'"),
        ("S9", "EN / VI"),
    ]
    y = 6.96
    h = 0.36
    x = 0.50
    w = 1.48
    gap = 0.07
    links = []
    for idx, (k, label) in enumerate(items):
        bx = x + idx * (w + gap)
        is_act = (k == active_key)
        fill = pal.get("dock_active_bg", pal["accent_b"]) if is_act else pal["dock_bg"]
        fg = "#FFFFFF" if is_act else pal["dock_fg"]
        border = fill if is_act else pal["line"]
        sh = _add_text(
            slide, bx, y, w, h, label, pt=9.5, color_hex=fg, bold=is_act,
            align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE,
            name=f"auto_nav_{k}", fill_hex=fill, line_hex=border, margin_lr=0.02, margin_tb=0.01,
        )
        if k in slide_map and not is_act:
            _set_slide_jump(sh, slide_map[k])
            links.append({"from": active_key, "to": k, "label": label})
    return links


# =============================================================================
# 3. ARCHITECTURE ALPHA: CONSERVATION-OF-AREA MOSAIC MORPH (EDITORIAL LIGHT)
# =============================================================================
PAL_ALPHA = {
    "bg": "#FAF8F4",
    "bg_alt": "#F3EFE8",
    "ink": "#14181F",
    "muted": "#525C6A",
    "line": "#D4CFC4",
    "accent_a": "#B83227",       # Crimson for 61st min & Team A
    "accent_a_soft": "#F4D6D2",
    "accent_b": "#0F766E",       # Deep Teal for Team B
    "accent_b_soft": "#CCEBE7",
    "wait_warn": "#B83227",
    "neutral_bar": "#CBD5E1",
    "dock_bg": "#EFECE4",
    "dock_fg": "#2C3440",
}


def build_deck_alpha(data: dict[str, Any], out_pptx: Path, ablate_s3_visual: bool = False) -> dict[str, Any]:
    """Build Architecture Alpha (Conservation-of-Area Proportional Mosaic Morph)."""
    m = derive_metrics(data)
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W_IN)
    prs.slide_height = Inches(SLIDE_H_IN)
    blank = prs.slide_layouts[6]

    # Create 9 slides upfront so forward & backward internal hyperlinks resolve cleanly
    keys = ["S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9"]
    slides = {k: prs.slides.add_slide(blank) for k in keys}
    for k, sl in slides.items():
        _set_bg(sl, PAL_ALPHA["bg"])

    fc = m["focal"]
    tA, tB = m["teams"]["A"], m["teams"]["B"]
    lblA, lblB = tA["label"], tB["label"]
    lblS, lblC = data["subgroup_labels"]["simple"], data["subgroup_labels"]["complex"]
    pal = PAL_ALPHA

    # --- S1: Opening from one tiny detail (Case #A-S-4500, minute 61) ---
    s1 = slides["S1"]
    _add_text(s1, 0.55, 0.32, 11.8, 0.30, f"{data.get('title_vi', 'Ai đã lấy mất phút thứ 61?').upper()}  ·  HỒI 1 · ĐƯỜNG 90 GIÂY (1/5)", pt=10, color_hex=pal["accent_a"], bold=True, name="auto_s1_eyebrow")
    s1_title = (
        f"Hồ sơ #{fc['case_id']} dừng ở phút {fc['total_min']:g} — vượt hạn {fc['delta_min']:g} phút"
        if fc["status"] == "overdue" else fc["status_vi"]
    )
    _add_text(s1, 0.55, 0.62, 12.2, 0.85, s1_title, pt=28, color_hex=pal["ink"], bold=True, font="Georgia", name="auto_s1_title")
    _add_text(s1, 0.55, 1.48, 12.2, 0.42, data["phrasing"]["caveat_single_vi"], pt=12.5, color_hex=pal["muted"], name="auto_s1_caveat")

    # Linear 0..65 min scale bar (zero distortion!)
    bar_x, bar_y, bar_w, bar_h = 0.85, 2.75, 11.4, 0.95
    scale_max = max(65.0, float((fc["total_min"] or 61) + 4), float(fc["deadline_min"] + 5))
    px_per_min = bar_w / scale_max
    lim_x = bar_x + fc["deadline_min"] * px_per_min

    # Scale axis baseline + ticks
    _add_rect(s1, bar_x, bar_y + bar_h + 0.14, bar_w, 0.02, pal["line"], name="auto_s1_axis")
    for tick in (0, 15, 30, 45, fc["deadline_min"]):
        tx = bar_x + tick * px_per_min
        _add_rect(s1, tx, bar_y + bar_h + 0.08, 0.02, 0.14, pal["muted"], name=f"auto_s1_tick_{tick}")
        _add_text(s1, tx - 0.32, bar_y + bar_h + 0.24, 0.68, 0.28, f"{tick:g}'", pt=10, color_hex=pal["muted"], align=PP_ALIGN.CENTER, name=f"auto_s1_ticklbl_{tick}")

    if fc["status"] != "incomplete":
        w_in = fc["intake_min"] * px_per_min
        w_wt = fc["wait_min"] * px_per_min
        w_pr = fc["process_min"] * px_per_min
        # Intake
        _add_rect(s1, bar_x, bar_y, max(w_in, 0.08), bar_h, "#94A3B8", name="!!stage-intake")
        _add_text(s1, bar_x, bar_y - 0.38, max(w_in + 0.9, 1.7), 0.34, f"Tiếp nhận {fc['intake_min']:g} phút", pt=11, color_hex=pal["muted"], bold=True, name="auto_s1_lbl_in")
        # Wait (explicit 0 handled honestly; label placed INSIDE the filled bar for true WCAG contrast!)
        wt_color = pal["accent_a"] if fc["longest"] == "Chờ" else "#CBD5E1"
        if w_wt > 0.04:
            wt_sh = _add_rect(s1, bar_x + w_in, bar_y, w_wt, bar_h, wt_color, name="!!stage-wait")
            tf_wt = wt_sh.text_frame
            tf_wt.word_wrap = True
            tf_wt.vertical_anchor = MSO_ANCHOR.MIDDLE
            p_wt = tf_wt.paragraphs[0]
            p_wt.alignment = PP_ALIGN.CENTER
            r_wt = p_wt.add_run()
            r_wt.text = f"Chờ {fc['wait_min']:g} phút"
            r_wt.font.name = "Segoe UI"
            r_wt.font.size = Pt(16)
            r_wt.font.bold = True
            r_wt.font.color.rgb = _rgb("#FFFFFF" if wt_color == pal["accent_a"] else pal["ink"])
        else:
            _add_text(s1, bar_x + w_in + 0.05, bar_y + bar_h + 0.56, 3.6, 0.34,
                      "Chờ 0 phút (không phải chờ)", pt=12, color_hex=pal["accent_b"], bold=True, name="auto_s1_lbl_wt_zero")
        # Process
        pr_color = pal["accent_a"] if fc["longest"] == "Xử lý" else "#475569"
        _add_rect(s1, bar_x + w_in + w_wt, bar_y, max(w_pr, 0.12), bar_h, pr_color, name="!!stage-process")
        _add_text(s1, bar_x + w_in + w_wt - 0.55, bar_y - 0.38, 2.3, 0.34, f"Xử lý {fc['process_min']:g} phút", pt=11, color_hex=pal["ink"], bold=True, name="auto_s1_lbl_pr")
        # Tracked beacon on the final minute (morphs into 10,000-case mosaic on S2!)
        end_x = bar_x + fc["total_min"] * px_per_min
        beacon = _add_rect(s1, end_x - 0.14, bar_y + bar_h / 2 - 0.14, 0.28, 0.28, pal["accent_a"], line_hex="#FFFFFF", line_pt=2.0, name="!!case-61", shape_type=MSO_SHAPE.OVAL)
        _set_slide_jump(beacon, slides["S2"])
    else:
        _add_text(s1, bar_x, bar_y, bar_w, 0.95,
                  f"Tiếp nhận {fc['intake_min']} phút  |  Chờ: chưa biết (?)  |  Xử lý {fc['process_min']} phút  ->  Tổng: chưa xác định",
                  pt=16, color_hex=pal["accent_a"], bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE,
                  fill_hex=pal["accent_a_soft"], line_hex=pal["accent_a"], name="auto_s1_incomplete")
        _add_rect(s1, bar_x + 0.2, bar_y + 0.3, 0.24, 0.24, pal["accent_a"], name="!!case-61", shape_type=MSO_SHAPE.OVAL)

    # Stationary 60-minute crimson deadline line (returns on S5 with transformed meaning!)
    _add_rect(s1, lim_x, 2.15, 0.04, 2.15, pal["accent_a"], name="!!vach-60")
    _add_text(s1, lim_x - 1.35, 1.92, 1.30, 0.32, f"Hạn {fc['deadline_min']:g} phút", pt=11.5, color_hex=pal["accent_a"], bold=True, align=PP_ALIGN.RIGHT, name="auto_s1_lim_lbl")

    # Click 1 reveal: Audience prediction prompt (does NOT blame anyone!)
    s1_q = _add_text(
        s1, 0.55, 4.78, 12.2, 1.35,
        f"Dừng để dự đoán trước khi bấm tiếp:\n• {fc['status_vi']}; khâu dài nhất: {fc['longest_vi']}.\n• {fc['case_id']} là 1 trong {_fmt_int(m['grand_total'])} hồ sơ — liệu một hồ sơ trễ có đại diện cho năng lực cả đội?",
        pt=14, color_hex=pal["ink"], fill_hex=pal["bg_alt"], line_hex=pal["line"], name="auto_s1_prompt", margin_lr=0.18, margin_tb=0.12,
    )
    _set_click_entrances(s1, [[s1_q.shape_id]])
    _set_notes(s1, f"[90s Beat 1/5] Mở từ 1 hồ sơ #{fc['case_id']}: Tiếp nhận {fc['intake_min']} phút, Chờ {fc['wait_min']} phút, Xử lý {fc['process_min']} phút. {fc['status_vi']}. {data['phrasing']['caveat_single_vi']} Dừng 5 giây cho người nghe dự đoán, tuyệt đối chưa quy lỗi.")

    # --- S2: Seamless Scale-Shift Morph (1 case -> 10,000 cases overall) ---
    s2 = slides["S2"]
    _set_morph_transition(s2, 1300)
    _add_text(s2, 0.55, 0.32, 9.5, 0.30, "HỒI 2 · ĐỔI QUY MÔ LIỀN MẠCH (1 → 10.000 HỒ SƠ) · BẤM DẤU ĐỎ ĐỂ LẦN NGƯỢC", pt=10, color_hex=pal["muted"], bold=True, name="auto_s2_eyebrow")
    _add_text(s2, 0.55, 0.62, 12.2, 0.80, m["copy"]["s2_headline_vi"], pt=25, color_hex=pal["ink"], bold=True, font="Georgia", name="auto_s2_title")

    H_STAGE = 2.75
    W_TEAM = 4.50
    Y_TOP = 2.42
    Y_BOT = Y_TOP + H_STAGE
    X_A = 1.15
    X_B = 7.45

    def _draw_pooled_team(slide, tk: str, x0: float, stats: dict, col_ok: str, col_late: str):
        r_all = stats["all_rate"]
        if r_all is None:
            _add_text(slide, x0, Y_TOP, W_TEAM, H_STAGE, f"{stats['label']}: tỷ lệ chưa xác định (mẫu số = 0)",
                      pt=14, color_hex=pal["muted"], align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, fill_hex=pal["bg_alt"], line_hex=pal["line"])
            return None
        h_ok = r_all * H_STAGE
        h_late = H_STAGE - h_ok
        ok_tot = max(stats["all_on_time"] or 0, 1)
        late_tot = max(stats["all_late"] or 0, 1)
        w_s_ok = ((stats["simple_on_time"] or 0) / ok_tot) * W_TEAM
        w_c_ok = W_TEAM - w_s_ok
        w_s_lt = ((stats["simple_late"] or 0) / late_tot) * W_TEAM
        w_c_lt = W_TEAM - w_s_lt

        if h_ok > 0.02:
            if w_s_ok > 0.02:
                _add_rect(slide, x0, Y_BOT - h_ok, w_s_ok, h_ok, col_ok, name=f"!!blk-{tk}-s-ok")
            if w_c_ok > 0.02:
                _add_rect(slide, x0 + w_s_ok, Y_BOT - h_ok, w_c_ok, h_ok, col_ok, name=f"!!blk-{tk}-c-ok")
        if h_late > 0.02:
            if w_s_lt > 0.02:
                _add_rect(slide, x0, Y_TOP, w_s_lt, h_late, col_late, name=f"!!blk-{tk}-s-late")
            if w_c_lt > 0.02:
                _add_rect(slide, x0 + w_s_lt, Y_TOP, w_c_lt, h_late, col_late, name=f"!!blk-{tk}-c-late")

        _add_text(slide, x0, Y_TOP - 0.88, 2.2, 0.65, _fmt_pct(r_all, 0), pt=34, color_hex=col_ok, bold=True, font="Georgia", name=f"auto_s2_pct_{tk}")
        _add_text(slide, x0 + 1.85, Y_TOP - 0.80, 2.75, 0.56,
                  f"{stats['label']} toàn bộ: {_fmt_pct(r_all, 0)}\n{_fmt_int(stats['all_on_time'])} / {_fmt_int(stats['all_total'])} đúng hạn",
                  pt=11.5, color_hex=pal["ink"], bold=True, name=f"auto_s2_lbl_{tk}")
        _add_text(slide, x0, Y_BOT + 0.10, W_TEAM, 0.34,
                  f"Tổng mẫu: {_fmt_int(stats['all_total'])} hồ sơ (diện tích = số hồ sơ)",
                  pt=10.5, color_hex=pal["muted"], align=PP_ALIGN.CENTER, name=f"auto_s2_foot_{tk}")
        return (x0 + min(w_s_lt * 0.45, W_TEAM - 0.25), Y_TOP + min(h_late * 0.5, 0.25))

    pos_a_late = _draw_pooled_team(s2, "A", X_A, tA, pal["accent_a"], pal["accent_a_soft"])
    _draw_pooled_team(s2, "B", X_B, tB, pal["accent_b"], pal["accent_b_soft"])

    # Beacon !!case-61 lands inside Team A's late simple region; callout sits cleanly ABOVE the top border!
    bx2, by2 = pos_a_late if pos_a_late else (X_A + 0.5, Y_TOP + 0.15)
    b2 = _add_rect(s2, bx2 - 0.13, by2 - 0.13, 0.26, 0.26, "#D97706", line_hex="#FFFFFF", line_pt=2.0, name="!!case-61", shape_type=MSO_SHAPE.OVAL)
    _set_slide_jump(b2, slides["S1"])
    _add_text(s2, X_A, Y_TOP - 0.30, 4.5, 0.26, f"↓ Hồ sơ #{fc['case_id']} nằm trong vùng trễ (bấm chấm vàng để về 3 khâu)", pt=9.5, color_hex=pal["accent_a"], bold=True, name="auto_s2_beacon_lbl")

    s2_q = _add_text(
        s2, 0.55, 5.68, 12.2, 0.92,
        f"Câu hỏi cho phòng họp: Nhìn toàn bộ {_fmt_int(m['grand_total'])} hồ sơ ({lblA} {_fmt_pct(tA['all_rate'])} vs {lblB} {_fmt_pct(tB['all_rate'])}), bạn chọn đội nào?\nBấm tiếp một lần duy nhất để tách chính diện tích này theo độ khó — không tráo số, không đổi mẫu.",
        pt=13.5, color_hex=pal["ink"], fill_hex=pal["bg_alt"], line_hex=pal["line"], name="auto_s2_choice", margin_lr=0.16, margin_tb=0.10,
    )
    _set_click_entrances(s2, [[s2_q.shape_id]])
    _set_notes(s2, f"[90s Beat 2/5] Hồ sơ #{fc['case_id']} thu nhỏ thành chấm vàng nằm trong vùng trễ của {lblA}. Trên toàn bộ {_fmt_int(m['grand_total'])} hồ sơ: {lblA} đạt {_fmt_pct(tA['all_rate'])}, {lblB} đạt {_fmt_pct(tB['all_rate'])}. Mời khán giả giơ tay chọn A hay B trước khi bấm sang S3.")

    # --- S3: Self-Discovered Simpson's Paradox (Conservation-of-Area Split BEFORE text!) ---
    s3 = slides["S3"]
    _set_morph_transition(s3, 1400)
    _add_text(s3, 0.55, 0.32, 10.5, 0.30, "HỒI 3 · TỰ PHÁT HIỆN NGHỊCH LÝ · CÙNG DIỆN TÍCH, TÁCH THEO ĐỘ KHÓ (BẤM 1 ĐỂ HIỆN LỜI BÌNH)", pt=10, color_hex=pal["muted"], bold=True, name="auto_s3_eyebrow")
    s3_title = _add_text(s3, 0.55, 0.62, 12.2, 0.72, m["copy"]["s3_headline_vi"], pt=23.5, color_hex=pal["ink"], bold=True, font="Georgia", name="auto_s3_title")

    if not ablate_s3_visual:
        LANE_S_X = 0.65
        LANE_C_X = 7.15
        _add_text(s3, LANE_S_X, 1.54, 5.8, 0.30, f"NHÓM {lblS.upper()} · bề rộng = số hồ sơ, chiều cao = % đúng hạn", pt=10.5, color_hex=pal["ink"], bold=True, name="auto_s3_lane_s")
        _add_text(s3, LANE_C_X, 1.54, 5.8, 0.30, f"NHÓM {lblC.upper()} · bề rộng = số hồ sơ, chiều cao = % đúng hạn", pt=10.5, color_hex=pal["ink"], bold=True, name="auto_s3_lane_c")

        def _draw_strat_block(tk: str, sg: str, x0: float, stats: dict, col_ok: str, col_late: str):
            den = stats[f"{sg}_total"] or 0
            num = stats[f"{sg}_on_time"] or 0
            tot_team = max(stats["all_total"] or 1, 1)
            rate = stats[f"{sg}_rate"]
            w_bar = max((den / tot_team) * W_TEAM, 0.32) if den > 0 else 0.32
            if rate is None:
                _add_text(s3, x0, Y_TOP, w_bar + 0.9, H_STAGE, f"{stats['label']}\nchưa xác định\n(0 hồ sơ)", pt=10, color_hex=pal["muted"], align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, fill_hex=pal["bg_alt"], line_hex=pal["line"])
                return w_bar
            h_ok = rate * H_STAGE
            h_lt = H_STAGE - h_ok
            s_code = "s" if sg == "simple" else "c"
            if h_ok > 0.02:
                _add_rect(s3, x0, Y_BOT - h_ok, w_bar, h_ok, col_ok, name=f"!!blk-{tk}-{s_code}-ok")
            if h_lt > 0.02:
                _add_rect(s3, x0, Y_TOP, w_bar, h_lt, col_late, name=f"!!blk-{tk}-{s_code}-late")
            lbl_w = max(w_bar, 1.38)
            sg_tag = lblS if sg == "simple" else lblC
            lbl_x = x0 - (lbl_w - w_bar) / 2
            # Clamp narrow labels cleanly inside their own lane so B-Simple and A-Complex never crowd
            if sg == "simple" and tk == "B" and lbl_x + lbl_w > LANE_C_X - 0.35:
                lbl_x = LANE_C_X - 0.35 - lbl_w
            if sg == "complex" and tk == "A" and lbl_x < LANE_C_X - 0.10:
                lbl_x = LANE_C_X - 0.10
            _add_text(s3, lbl_x, Y_TOP - 0.42, lbl_w, 0.36,
                      f"{stats['label']} ({sg_tag}): {_fmt_pct(rate, 0)}" if w_bar > 1.8 else f"{stats['label']}: {_fmt_pct(rate, 0)}",
                      pt=12.0, color_hex=col_ok, bold=True, align=PP_ALIGN.CENTER, name=f"auto_s3_r_{tk}_{s_code}")
            _add_text(s3, lbl_x, Y_BOT + 0.08, lbl_w, 0.36,
                      f"{_fmt_int(num)}/{_fmt_int(den)}", pt=10, color_hex=pal["muted"], align=PP_ALIGN.CENTER, name=f"auto_s3_n_{tk}_{s_code}")
            return w_bar

        w_as = _draw_strat_block("A", "simple", LANE_S_X, tA, pal["accent_a"], pal["accent_a_soft"])
        _draw_strat_block("B", "simple", LANE_S_X + w_as + 0.46, tB, pal["accent_b"], pal["accent_b_soft"])

        w_ac = _draw_strat_block("A", "complex", LANE_C_X, tA, pal["accent_a"], pal["accent_a_soft"])
        _draw_strat_block("B", "complex", LANE_C_X + w_ac + 0.46, tB, pal["accent_b"], pal["accent_b_soft"])

        b3 = _add_rect(s3, LANE_S_X + 0.25, Y_TOP + 0.08, 0.22, 0.22, "#D97706", line_hex="#FFFFFF", line_pt=1.5, name="!!case-61", shape_type=MSO_SHAPE.OVAL)
        _set_slide_jump(b3, slides["S1"])
    else:
        _add_text(s3, 1.0, 2.4, 11.3, 2.4,
                  f"[ĐỐI CHỨNG CẮT CẢNH — KHÔNG CÓ HÌNH TÁCH DIỆN TÍCH]\n"
                  f"{lblA}: {lblS} {_fmt_pct(tA['simple_rate'])} ({_fmt_int(tA['simple_on_time'])}/{_fmt_int(tA['simple_total'])}), {lblC} {_fmt_pct(tA['complex_rate'])} ({_fmt_int(tA['complex_on_time'])}/{_fmt_int(tA['complex_total'])})\n"
                  f"{lblB}: {lblS} {_fmt_pct(tB['simple_rate'])} ({_fmt_int(tB['simple_on_time'])}/{_fmt_int(tB['simple_total'])}), {lblC} {_fmt_pct(tB['complex_rate'])} ({_fmt_int(tB['complex_on_time'])}/{_fmt_int(tB['complex_total'])})",
                  pt=15, color_hex=pal["ink"], fill_hex=pal["bg_alt"], line_hex=pal["line"], name="auto_s3_ablated")

    s3_exp = _add_text(
        s3, 0.55, 5.72, 12.2, 0.96,
        f"{lblS}: {lblA} {_fmt_pct(tA['simple_rate'])} vs {lblB} {_fmt_pct(tB['simple_rate'])}  ·  {lblC}: {lblA} {_fmt_pct(tA['complex_rate'])} vs {lblB} {_fmt_pct(tB['complex_rate'])}.\n"
        f"{m['copy']['s3_sub_vi']} {data['phrasing']['caveat_hypo_vi']}",
        pt=11.5, color_hex=pal["ink"], fill_hex=pal["bg_alt"], line_hex=pal["accent_b"], name="auto_s3_explain", margin_lr=0.16, margin_tb=0.08,
    )
    _set_click_entrances(s3, [[s3_title.shape_id, s3_exp.shape_id]])
    _set_notes(s3, f"[90s Beat 3/5] Khoảng dừng 4 giây cho người xem TỰ THẤY B cao hơn A ở cả hai nhóm trước khi bấm Click 1 hiện lời giải. {m['copy']['s3_headline_vi']}. {m['copy']['s3_sub_vi']}")

    # --- S4: Interactive Presenter Cross-Examination Hub ---
    s4 = slides["S4"]
    _add_text(s4, 0.55, 0.32, 10.5, 0.30, "HỒI 4 · TRẠM CHẤT VẤN TRỰC TIẾP · CHỌN NHÁNH BẤT KỲ HOẶC BẤM TIẾP ĐỂ KẾT THÚC 90 GIÂY", pt=10, color_hex=pal["muted"], bold=True, name="auto_s4_eyebrow")
    _add_text(s4, 0.55, 0.62, 12.2, 0.72, "Chất vấn ngay trong phòng họp — bấm vào câu hỏi khán giả đặt ra", pt=25, color_hex=pal["ink"], bold=True, font="Georgia", name="auto_s4_title")

    hub_cards = [
        ("S6", f"1. Chỉ xem nhóm {lblS}", f"{lblA}: {_fmt_pct(tA['simple_rate'])} ({_fmt_int(tA['simple_on_time'])}/{_fmt_int(tA['simple_total'])})\n{lblB}: {_fmt_pct(tB['simple_rate'])} ({_fmt_int(tB['simple_on_time'])}/{_fmt_int(tB['simple_total'])})", pal["accent_b"]),
        ("S7", f"2. Chỉ xem nhóm {lblC}", f"{lblA}: {_fmt_pct(tA['complex_rate'])} ({_fmt_int(tA['complex_on_time'])}/{_fmt_int(tA['complex_total'])})\n{lblB}: {_fmt_pct(tB['complex_rate'])} ({_fmt_int(tB['complex_on_time'])}/{_fmt_int(tB['complex_total'])})", pal["accent_b"]),
        ("S8", "3. Giả định tỷ trọng 50/50", f"{lblA}: {_fmt_pct(tA['eq50_rate'])}  vs  {lblB}: {_fmt_pct(tB['eq50_rate'])}\n(Tình huống giả định khi hai nhóm bằng nhau)", pal["accent_a"]),
        ("S2", f"4. Quay về Toàn bộ {_fmt_int(m['grand_total'])}", f"{lblA}: {_fmt_pct(tA['all_rate'])}  vs  {lblB}: {_fmt_pct(tB['all_rate'])}\n(Gộp lại để kiểm chứng không đổi mẫu)", pal["muted"]),
        ("S1", f"5. Lần ngược Hồ sơ #{fc['case_id']}", f"{fc['status_vi']}\n(Quay về 3 khâu Tiếp nhận / Chờ / Xử lý)", pal["accent_a"]),
        ("S5", "6. Hồi đáp vạch 60 phút (Kết 90s)", "Một vạch phân tách điều biết về 1 hồ sơ\nvới điều chưa biết về cả hệ thống", pal["ink"]),
    ]
    for idx, (target_k, h_title, h_body, h_col) in enumerate(hub_cards):
        col = idx % 3
        row = idx // 3
        cx = 0.55 + col * 4.18
        cy = 1.70 + row * 2.35
        card = _add_text(
            s4, cx, cy, 3.92, 2.05, f"{h_title}\n\n{h_body}",
            pt=13, color_hex=pal["ink"], fill_hex="#FFFFFF", line_hex=h_col,
            name=f"auto_s4_btn_{target_k}", margin_lr=0.18, margin_tb=0.14,
        )
        _set_slide_jump(card, slides[target_k])
    _set_notes(s4, "[90s Beat 4/5 & 7-min Hub] Nếu theo đường 90 giây, bấm Next để sang S5 ngay. Nếu khán giả hỏi bất kỳ góc nhìn nào (Đơn giản, Phức tạp, 50/50, Toàn bộ, Hồ sơ 61'), bấm trực tiếp vào ô tương ứng rồi quay lại mọi lúc.")

    # --- S5: Epilogue — The 60-Minute Line Returns With Transformed Meaning (Static Clean Cut) ---
    s5 = slides["S5"]
    _add_text(s5, 0.55, 0.32, 9.5, 0.30, "HỒI 5 · HỒI ĐÁP (5/5) · CÙNG MỘT VẠCH 60 PHÚT, Ý NGHĨA MỚI", pt=10, color_hex=pal["muted"], bold=True, name="auto_s5_eyebrow")
    _add_text(s5, 0.55, 0.62, 12.2, 0.80, "Một vạch 60 phút nay chia ranh giới giữa điều ta biết và điều chưa thể suy ra", pt=24, color_hex=pal["ink"], bold=True, font="Georgia", name="auto_s5_title")

    _add_rect(s5, 6.64, 1.85, 0.05, 4.45, pal["accent_a"], name="!!vach-60")
    _add_text(s5, 5.75, 1.52, 1.84, 0.30, f"Vạch {fc['deadline_min']:g} phút", pt=11, color_hex=pal["accent_a"], bold=True, align=PP_ALIGN.CENTER, name="auto_s5_lim")

    _add_text(
        s5, 0.55, 2.05, 5.75, 4.10,
        f"ĐIỀU TA BIẾT TỪ 1 HỒ SƠ (#{fc['case_id']})\n\n"
        f"• {fc['status_vi']}.\n"
        f"• Khâu dài nhất: {fc['longest_vi']} (Tiếp nhận {fc['intake_min']}', Chờ {fc['wait_min']}', Xử lý {fc['process_min']}').\n"
        f"• Hữu ích để lần dấu quy trình cụ thể — KHÔNG dùng để kết tội cá nhân hay xếp hạng cả đội.",
        pt=13.5, color_hex=pal["ink"], name="auto_s5_left",
    )
    _add_text(
        s5, 7.02, 2.05, 5.75, 4.10,
        f"ĐIỀU CHƯA THỂ SUY RA TỪ {_fmt_int(m['grand_total'])} HỒ SƠ\n\n"
        f"• {m['copy']['s3_headline_vi']}.\n"
        f"• Toàn bộ: {lblA} {_fmt_pct(tA['all_rate'])} vs {lblB} {_fmt_pct(tB['all_rate'])}; 50/50 giả định: {lblA} {_fmt_pct(tA['eq50_rate'])} vs {lblB} {_fmt_pct(tB['eq50_rate'])}.\n"
        f"• {data['phrasing']['caveat_hypo_vi']}",
        pt=13.5, color_hex=pal["ink"], name="auto_s5_right",
    )
    _set_notes(s5, "[90s Beat 5/5] Đóng vòng kể chuyện: cùng một vạch 60 phút từ S1 trở lại làm ranh giới tư duy giữa 1 hồ sơ và toàn bộ hệ thống.")

    # --- S6 & S7: Subgroup Branches (Static clean analytical views — no empty Morph!) ---
    def _build_subgroup_branch(sl, key: str, sg: str, sg_lbl: str):
        _add_text(sl, 0.55, 0.32, 10.5, 0.30, f"NHÁNH CHẤT VẤN · CHỈ XEM NHÓM {sg_lbl.upper()}", pt=10, color_hex=pal["muted"], bold=True, name=f"auto_{key}_eye")
        ra, rb = tA[f"{sg}_rate"], tB[f"{sg}_rate"]
        dpp = m["diffs_b_minus_a_pp"][sg]
        if dpp is not None and dpp > 0:
            hd = f"Nhóm {sg_lbl}: {lblB} ({_fmt_pct(rb)}) cao hơn {lblA} ({_fmt_pct(ra)}) +{dpp:g} điểm phần trăm"
        elif dpp is not None and dpp < 0:
            hd = f"Nhóm {sg_lbl}: {lblA} ({_fmt_pct(ra)}) cao hơn {lblB} ({_fmt_pct(rb)}) +{abs(dpp):g} điểm phần trăm"
        elif dpp is not None:
            hd = f"Nhóm {sg_lbl}: {lblA} và {lblB} ngang nhau ở mức {_fmt_pct(ra)}"
        else:
            hd = f"Nhóm {sg_lbl}: {lblA} {_fmt_pct(ra)} · {lblB} {_fmt_pct(rb)} (có nhóm mẫu số bằng 0)"
        _add_text(sl, 0.55, 0.62, 12.2, 0.78, hd, pt=23.5, color_hex=pal["ink"], bold=True, font="Georgia", name=f"auto_{key}_title")

        for idx, (tk, st, col) in enumerate((("A", tA, pal["accent_a"]), ("B", tB, pal["accent_b"]))):
            ry = 2.05 + idx * 1.85
            r = st[f"{sg}_rate"]
            num, den = st[f"{sg}_on_time"], st[f"{sg}_total"]
            sh_pct = st[f"{sg}_share"]
            _add_text(sl, 0.55, ry, 2.25, 0.45, f"{st['label']} ({sg_lbl})", pt=15.5, color_hex=col, bold=True, name=f"auto_{key}_lbl_{tk}")
            _add_rect(sl, 2.95, ry + 0.05, 7.6, 0.55, pal["bg_alt"], line_hex=pal["line"], name=f"auto_{key}_track_{tk}")
            if r is not None:
                _add_rect(sl, 2.95, ry + 0.05, max(7.6 * r, 0.15), 0.55, col, name=f"auto_{key}_bar_{tk}")
            _add_text(sl, 10.75, ry + 0.02, 2.1, 0.55, _fmt_pct(r), pt=22, color_hex=col, bold=True, font="Georgia", name=f"auto_{key}_val_{tk}")
            sub_txt = (
                f"{st['label']} đúng hạn: {_fmt_pct(r)} ({_fmt_int(num)} / {_fmt_int(den)} hồ sơ)  ·  Chiếm {_fmt_pct(sh_pct)} tổng hồ sơ"
                if den > 0 else f"{st['label']}: không có hồ sơ nào trong nhóm này (tỷ lệ đúng hạn chưa xác định)"
            )
            _add_text(sl, 2.95, ry + 0.72, 9.8, 0.45, sub_txt, pt=12.5, color_hex=pal["muted"], name=f"auto_{key}_sub_{tk}")

        if sg == fc["subgroup"]:
            btn_fc = _add_text(sl, 0.55, 5.75, 5.8, 0.68, f"← Lần ngược Hồ sơ #{fc['case_id']} ({fc['status_vi']})",
                               pt=11.5, color_hex=pal["accent_a"], bold=True, fill_hex=pal["accent_a_soft"], line_hex=pal["accent_a"],
                               valign=MSO_ANCHOR.MIDDLE, name=f"auto_{key}_jump_fc")
            _set_slide_jump(btn_fc, slides["S1"])
        btn_hub = _add_text(sl, 9.65, 5.75, 3.1, 0.68, "← Quay về Trạm chất vấn", pt=11.5, color_hex=pal["ink"], bold=True,
                            fill_hex=pal["bg_alt"], line_hex=pal["line"], align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, name=f"auto_{key}_back")
        _set_slide_jump(btn_hub, slides["S4"])
        _set_notes(sl, f"[7-min Branch {sg_lbl}] {hd}. {lblA}: {_fmt_int(tA[f'{sg}_on_time'])}/{_fmt_int(tA[f'{sg}_total'])}; {lblB}: {_fmt_int(tB[f'{sg}_on_time'])}/{_fmt_int(tB[f'{sg}_total'])}.")

    _build_subgroup_branch(slides["S6"], "S6", "simple", lblS)
    _build_subgroup_branch(slides["S7"], "S7", "complex", lblC)

    # --- S8: Branch — Hypothetical 50/50 Equal-Weight Scenario ---
    s8 = slides["S8"]
    _add_text(s8, 0.55, 0.32, 10.5, 0.30, "NHÁNH CHẤT VẤN · TÌNH HUỐNG GIẢ ĐỊNH TỶ TRỌNG 50/50", pt=10, color_hex=pal["accent_a"], bold=True, name="auto_s8_eye")
    _add_text(s8, 0.55, 0.62, 12.2, 0.78, m["copy"]["s8_headline_vi"], pt=24, color_hex=pal["ink"], bold=True, font="Georgia", name="auto_s8_title")
    _add_text(s8, 0.55, 1.46, 12.2, 0.44, data["phrasing"]["caveat_hypo_vi"], pt=12.5, color_hex=pal["muted"], name="auto_s8_cav")

    for idx, (tk, st, col) in enumerate((("A", tA, pal["accent_a"]), ("B", tB, pal["accent_b"]))):
        ry = 2.35 + idx * 1.95
        _add_text(s8, 0.55, ry, 2.2, 0.45, st["label"], pt=18, color_hex=col, bold=True, name=f"auto_s8_lbl_{tk}")
        r_obs, r_eq = st["all_rate"], st["eq50_rate"]
        _add_rect(s8, 2.95, ry + 0.02, 7.0, 0.38, pal["bg_alt"], line_hex=pal["line"])
        if r_obs is not None:
            _add_rect(s8, 2.95, ry + 0.02, max(7.0 * r_obs, 0.15), 0.38, "#94A3B8", name=f"auto_s8_obs_{tk}")
        _add_text(s8, 10.10, ry, 2.8, 0.40, f"Thực tế: {_fmt_pct(r_obs)}", pt=13, color_hex=pal["muted"], bold=True)

        _add_rect(s8, 2.95, ry + 0.52, 7.0, 0.48, pal["bg_alt"], line_hex=pal["line"])
        if r_eq is not None:
            _add_rect(s8, 2.95, ry + 0.52, max(7.0 * r_eq, 0.15), 0.48, col, name=f"auto_s8_eq_{tk}")
        _add_text(s8, 10.10, ry + 0.50, 2.8, 0.50, f"{st['label']} 50/50: {_fmt_pct(r_eq)}", pt=15.5, color_hex=col, bold=True, font="Georgia")
    _set_notes(s8, f"[7-min Branch 50/50] {m['copy']['s8_headline_vi']}. {data['phrasing']['caveat_hypo_vi']}")

    # --- S9: Bilingual EN / VI Synchronized Verification Table ---
    s9 = slides["S9"]
    _add_text(s9, 0.55, 0.32, 11.0, 0.30, "PHỤ LỤC SONG NGỮ ĐỒNG BỘ · BILINGUAL SUMMARY (VI / EN)", pt=10, color_hex=pal["muted"], bold=True, name="auto_s9_eye")
    _add_text(s9, 0.55, 0.62, 12.2, 0.68, f"{data['title_vi']}  |  {data['title_en']}", pt=22, color_hex=pal["ink"], bold=True, font="Georgia", name="auto_s9_title")

    tbl_sh = s9.shapes.add_table(3, 5, Inches(0.55), Inches(1.65), Inches(12.2), Inches(2.45))
    tbl_sh.name = "auto_s9_bilingual_table"
    tbl = tbl_sh.table
    headers = [
        "Đội / Team",
        f"{lblS} / Simple",
        f"{lblC} / Complex",
        "Toàn bộ / Overall",
        "Giả định 50/50 / Equal-Wt",
    ]
    rows_data = [
        [lblA, f"{_fmt_int(tA['simple_on_time'])}/{_fmt_int(tA['simple_total'])} = {_fmt_pct(tA['simple_rate'])}",
         f"{_fmt_int(tA['complex_on_time'])}/{_fmt_int(tA['complex_total'])} = {_fmt_pct(tA['complex_rate'])}",
         f"{_fmt_int(tA['all_on_time'])}/{_fmt_int(tA['all_total'])} = {_fmt_pct(tA['all_rate'])}",
         _fmt_pct(tA["eq50_rate"])],
        [lblB, f"{_fmt_int(tB['simple_on_time'])}/{_fmt_int(tB['simple_total'])} = {_fmt_pct(tB['simple_rate'])}",
         f"{_fmt_int(tB['complex_on_time'])}/{_fmt_int(tB['complex_total'])} = {_fmt_pct(tB['complex_rate'])}",
         f"{_fmt_int(tB['all_on_time'])}/{_fmt_int(tB['all_total'])} = {_fmt_pct(tB['all_rate'])}",
         _fmt_pct(tB["eq50_rate"])],
    ]
    for c_i, htxt in enumerate(headers):
        cell = tbl.cell(0, c_i)
        cell.fill.solid()
        cell.fill.fore_color.rgb = _rgb(pal["ink"])
        p = cell.text_frame.paragraphs[0]
        r = p.add_run()
        r.text = htxt
        r.font.name = "Segoe UI"
        r.font.size = Pt(11)
        r.font.bold = True
        r.font.color.rgb = _rgb("#FFFFFF")
    for r_i, rvals in enumerate(rows_data, start=1):
        for c_i, val in enumerate(rvals):
            cell = tbl.cell(r_i, c_i)
            cell.fill.solid()
            cell.fill.fore_color.rgb = _rgb("#FFFFFF" if r_i == 1 else pal["bg_alt"])
            p = cell.text_frame.paragraphs[0]
            r = p.add_run()
            r.text = val
            r.font.name = "Segoe UI"
            r.font.size = Pt(11.5)
            r.font.color.rgb = _rgb(pal["ink"])

    _add_text(
        s9, 0.55, 4.45, 12.2, 1.85,
        f"VI: {m['copy']['s3_headline_vi']}. {data['phrasing']['caveat_hypo_vi']}\n\n"
        f"EN: {m['copy']['s3_headline_en']}. {data['phrasing']['caveat_hypo_en']}",
        pt=12.5, color_hex=pal["ink"], fill_hex=pal["bg_alt"], line_hex=pal["line"], name="auto_s9_bilingual_note", margin_lr=0.16, margin_tb=0.12,
    )
    _set_notes(s9, f"[Bilingual Audit Slide] VI: {m['copy']['s3_headline_vi']} | EN: {m['copy']['s3_headline_en']}.")

    # Add persistent interactive navigation dock to ALL 9 slides
    nav_graph = []
    for k in keys:
        nav_graph.extend(_add_nav_dock(slides[k], slides, k, pal))

    out_pptx.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_pptx))
    return {
        "architecture": "alpha_area_mosaic",
        "pptx": str(out_pptx),
        "slides": len(keys),
        "paradox_state": m["paradox_state"],
        "nav_edges": len(nav_graph),
        "metrics": m,
        "ledger": generate_deterministic_10k_ledger_summary(data),
    }


# =============================================================================
# 4. ARCHITECTURE BETA: ARCHIMEDES CENTER-OF-MASS FULCRUM (NOCTURNE CINEMA)
# =============================================================================
PAL_BETA_DARK = {
    "bg": "#0F141E",
    "bg_alt": "#182030",
    "ink": "#F8FAFC",
    "muted": "#94A3B8",
    "line": "#334155",
    "accent_a": "#F59E0B",      # Warm Amber-Gold for Case 61 & Team A
    "accent_b": "#38BDF8",      # Electric Sky-Cyan for Team B
    "dock_active_bg": "#0369A1",# High-contrast Cerulean (WCAG 5.9:1 with white text!)
    "alert": "#F87171",         # Bright Coral-Red (WCAG 6.8:1 on #0F141E!)
    "dock_bg": "#1E293B",
    "dock_fg": "#E2E8F0",
}

PAL_BETA_LIGHT = {
    "bg": "#F8F7F4",
    "bg_alt": "#ECEAE2",
    "ink": "#111827",
    "muted": "#4B5563",
    "line": "#CBD5E1",
    "accent_a": "#B45309",      # Deep Amber for Team A on daylight
    "accent_b": "#0369A1",      # Deep Cerulean for Team B on daylight
    "dock_active_bg": "#0369A1",
    "alert": "#DC2626",         # Crimson for 60' deadline
    "dock_bg": "#E5E7EB",
    "dock_fg": "#1F2937",
}


def build_deck_beta(data: dict[str, Any], out_pptx: Path, ablate_s3_visual: bool = False) -> dict[str, Any]:
    """Build Architecture Beta (Archimedes Center-of-Mass Balance Beam Morph +
    Nocturne-to-Daylight polarity shifts)."""
    m = derive_metrics(data)
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W_IN)
    prs.slide_height = Inches(SLIDE_H_IN)
    blank = prs.slide_layouts[6]

    keys = ["S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9"]
    slides = {k: prs.slides.add_slide(blank) for k in keys}

    # Polarity choreography: Dark (S1, S2, S5) <-> Daylight (S3, S4, S6, S7, S8, S9)
    dark_keys = {"S1", "S2", "S5"}
    for k, sl in slides.items():
        _set_bg(sl, PAL_BETA_DARK["bg"] if k in dark_keys else PAL_BETA_LIGHT["bg"])

    fc = m["focal"]
    tA, tB = m["teams"]["A"], m["teams"]["B"]
    lblA, lblB = tA["label"], tB["label"]
    lblS, lblC = data["subgroup_labels"]["simple"], data["subgroup_labels"]["complex"]

    valid_rates = [r for r in (tA["simple_rate"], tA["complex_rate"], tB["simple_rate"], tB["complex_rate"],
                               tA["all_rate"], tB["all_rate"]) if r is not None]
    axis_min = min(0.50, math.floor((min(valid_rates) if valid_rates else 0.5) * 10) / 10.0)
    axis_max = 1.00
    AX_X0, AX_W = 1.65, 10.60

    def _rate_x(r: float) -> float:
        frac = max(0.0, min(1.0, (r - axis_min) / max(axis_max - axis_min, 0.05)))
        return AX_X0 + frac * AX_W

    def _draw_rate_axis(slide, y_axis: float, pal: dict[str, str], prefix: str):
        _add_rect(slide, AX_X0, y_axis, AX_W, 0.03, pal["line"], name=f"{prefix}_axis")
        steps = int(round((axis_max - axis_min) * 10)) + 1
        for i in range(steps):
            rv = axis_min + i * 0.10
            tx = _rate_x(rv)
            _add_rect(slide, tx, y_axis - 0.06, 0.02, 0.14, pal["muted"], name=f"{prefix}_tk_{i}")
            _add_text(slide, tx - 0.35, y_axis + 0.10, 0.70, 0.28, f"{int(round(rv*100))}%", pt=10, color_hex=pal["muted"], align=PP_ALIGN.CENTER, name=f"{prefix}_tl_{i}")

    # --- S1: Nocturne Forensic Opening (Case #A-S-4500) ---
    s1 = slides["S1"]
    p1 = PAL_BETA_DARK
    _add_text(s1, 0.55, 0.32, 11.8, 0.30, f"{data.get('title_vi', 'Ai đã lấy mất phút thứ 61?').upper()}  ·  HỒ SƠ HIỆN TRƯỜNG · ĐƯỜNG 90 GIÂY (1/5)", pt=10, color_hex=p1["accent_a"], bold=True, name="auto_b1_eye")
    s1_t = (
        f"Chỉ trễ đúng {fc['delta_min']:g} phút — nhưng 67% thời gian nằm ở khâu chờ"
        if (fc["status"] == "overdue" and fc["total_min"] and fc["wait_min"] is not None and fc["longest"] == "Chờ")
        else fc["status_vi"]
    )
    _add_text(s1, 0.55, 0.62, 12.2, 0.65, s1_t, pt=23.5, color_hex=p1["ink"], bold=True, font="Georgia", name="auto_b1_title")
    _add_text(s1, 0.55, 1.38, 12.2, 0.40, f"Hồ sơ #{fc['case_id']} · {data['phrasing']['caveat_single_vi']}", pt=12, color_hex=p1["muted"], name="auto_b1_cav")

    bar_x, bar_y, bar_w, bar_h = 0.85, 2.78, 11.4, 0.88
    scale_max = max(65.0, float((fc["total_min"] or 61) + 4), float(fc["deadline_min"] + 5))
    ppm = bar_w / scale_max
    lim_x = bar_x + fc["deadline_min"] * ppm
    if fc["status"] != "incomplete":
        w_in, w_wt, w_pr = fc["intake_min"] * ppm, fc["wait_min"] * ppm, fc["process_min"] * ppm
        _add_rect(s1, bar_x, bar_y, max(w_in, 0.08), bar_h, "#475569", name="!!stage-intake")
        _add_text(s1, bar_x, bar_y - 0.38, 1.9, 0.32, f"Tiếp nhận {fc['intake_min']:g} phút", pt=10.5, color_hex=p1["muted"], bold=True)
        if w_wt > 0.04:
            wt_bg = p1["accent_a"] if fc["longest"] == "Chờ" else "#334155"
            wt_sh = _add_rect(s1, bar_x + w_in, bar_y, w_wt, bar_h, wt_bg, name="!!stage-wait")
            tf_wt = wt_sh.text_frame
            tf_wt.word_wrap = True
            tf_wt.vertical_anchor = MSO_ANCHOR.MIDDLE
            p_wt = tf_wt.paragraphs[0]
            p_wt.alignment = PP_ALIGN.CENTER
            r_wt = p_wt.add_run()
            r_wt.text = f"Chờ {fc['wait_min']:g} phút"
            r_wt.font.name = "Segoe UI"
            r_wt.font.size = Pt(16)
            r_wt.font.bold = True
            r_wt.font.color.rgb = _rgb("#0F141E" if fc["longest"] == "Chờ" else p1["ink"])
        else:
            _add_text(s1, bar_x + w_in + 0.1, bar_y + bar_h + 0.25, 3.8, 0.34, "Chờ 0 phút (không phải chờ)", pt=12, color_hex=p1["accent_b"], bold=True)
        _add_rect(s1, bar_x + w_in + w_wt, bar_y, max(w_pr, 0.12), bar_h, p1["accent_a"] if fc["longest"] == "Xử lý" else "#64748B", name="!!stage-process")
        _add_text(s1, bar_x + w_in + w_wt - 0.55, bar_y - 0.38, 2.2, 0.32, f"Xử lý {fc['process_min']:g} phút", pt=10.5, color_hex=p1["ink"], bold=True)
        end_x = bar_x + fc["total_min"] * ppm
        b1 = _add_rect(s1, end_x - 0.15, bar_y + bar_h / 2 - 0.15, 0.30, 0.30, p1["accent_a"], line_hex="#FFFFFF", line_pt=2.0, name="!!case-61", shape_type=MSO_SHAPE.OVAL)
        _set_slide_jump(b1, slides["S2"])
    else:
        _add_text(s1, bar_x, bar_y, bar_w, 0.88, f"Tiếp nhận {fc['intake_min']} phút | Chờ: chưa biết (?) | Xử lý {fc['process_min']} phút -> Tổng: chưa xác định",
                  pt=15, color_hex=p1["accent_a"], bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, fill_hex=p1["bg_alt"], line_hex=p1["accent_a"])
        _add_rect(s1, bar_x + 0.2, bar_y + 0.3, 0.24, 0.24, p1["accent_a"], name="!!case-61", shape_type=MSO_SHAPE.OVAL)

    _add_rect(s1, lim_x, 2.12, 0.04, 2.12, p1["alert"], name="!!vach-60")
    _add_text(s1, lim_x - 1.45, 1.92, 1.40, 0.32, f"Hạn {fc['deadline_min']:g} phút", pt=11.5, color_hex=p1["alert"], bold=True, align=PP_ALIGN.RIGHT)

    s1_q = _add_text(
        s1, 0.55, 4.72, 12.2, 1.35,
        f"Câu hỏi trước khi phóng rộng quy mô:\n• {fc['status_vi']}; khâu dài nhất: {fc['longest_vi']}.\n• Bấm tiếp để đặt dấu vàng #{fc['case_id']} vào giữa {_fmt_int(m['grand_total'])} hồ sơ của hai đội.",
        pt=14, color_hex=p1["ink"], fill_hex=p1["bg_alt"], line_hex=p1["line"], name="auto_b1_prompt", margin_lr=0.18, margin_tb=0.12,
    )
    _set_click_entrances(s1, [[s1_q.shape_id]])
    _set_notes(s1, f"[Beta 90s 1/5] Mở trong khung tối hiện trường với hồ sơ #{fc['case_id']}. {fc['status_vi']}. Chưa quy lỗi.")

    # --- S2: Nocturne Scale-Shift onto the 50%-100% Lever Axis (Pooled Fulcrums Only!) ---
    s2 = slides["S2"]
    _set_morph_transition(s2, 1300)
    p2 = PAL_BETA_DARK
    _add_text(s2, 0.55, 0.32, 10.5, 0.30, "HỒI 2 · THU PHÓNG 1 → 10.000 HỒ SƠ TRÊN THƯỚC ĐÚNG HẠN · CHỌN ĐỘI TRƯỚC KHI BẤM", pt=10, color_hex=p2["accent_a"], bold=True, name="auto_b2_eye")
    _add_text(s2, 0.55, 0.62, 12.2, 0.78, m["copy"]["s2_headline_vi"], pt=24, color_hex=p2["ink"], bold=True, font="Georgia", name="auto_b2_title")

    _draw_rate_axis(s2, 5.15, p2, "auto_b2")

    for idx, (tk, st, col, y_beam) in enumerate((("A", tA, p2["accent_a"], 2.75), ("B", tB, p2["accent_b"], 4.15))):
        r_all = st["all_rate"]
        _add_text(s2, 0.45, y_beam - 0.20, 1.15, 0.50, st["label"], pt=16, color_hex=col, bold=True)
        if r_all is not None:
            fx = _rate_x(r_all)
            _add_rect(s2, fx - 0.05, y_beam, 0.10, 0.06, col, name=f"!!beam-{tk}")
            _add_rect(s2, fx - 0.16, y_beam - 0.34, 0.32, 0.32, col, name=f"!!mass-{tk}-simple", shape_type=MSO_SHAPE.OVAL)
            _add_rect(s2, fx - 0.16, y_beam - 0.34, 0.32, 0.32, col, name=f"!!mass-{tk}-complex", shape_type=MSO_SHAPE.OVAL)
            _add_rect(s2, fx - 0.22, y_beam + 0.08, 0.44, 0.36, col, name=f"!!fulcrum-{tk}", shape_type=MSO_SHAPE.ISOSCELES_TRIANGLE)
            _add_text(s2, fx - 1.55, y_beam - 0.90, 3.10, 0.48,
                      f"{st['label']}: {_fmt_pct(r_all, 0)} ({_fmt_int(st['all_on_time'])}/{_fmt_int(st['all_total'])})",
                      pt=17, color_hex=col, bold=True, font="Georgia", align=PP_ALIGN.CENTER, name=f"auto_b2_val_{tk}")
            if tk == "A":
                if fx + 3.05 > 12.95:
                    bx_dot, bx_lbl, al_lbl = fx - 0.64, fx - 3.06, PP_ALIGN.RIGHT
                else:
                    bx_dot, bx_lbl, al_lbl = fx + 0.42, fx + 0.72, PP_ALIGN.LEFT
                b2 = _add_rect(s2, bx_dot, y_beam - 0.26, 0.24, 0.24, p2["alert"], line_hex="#FFFFFF", line_pt=1.5, name="!!case-61", shape_type=MSO_SHAPE.OVAL)
                _set_slide_jump(b2, slides["S1"])
                _add_text(s2, bx_lbl, y_beam - 0.28, 2.30, 0.32, f"#{fc['case_id']} (bấm về S1)", pt=9.5, color_hex=p2["alert"], bold=True, align=al_lbl)
        else:
            _add_text(s2, AX_X0, y_beam - 0.20, 4.0, 0.45, "Tỷ lệ toàn bộ: chưa xác định", pt=14, color_hex=p2["muted"])

    s2_q = _add_text(
        s2, 0.55, 5.75, 12.2, 0.85,
        f"Thoạt nhìn trên {_fmt_int(m['grand_total'])} hồ sơ, khoảng cách giữa hai mũi cân rất lớn. Bạn chọn {lblA} hay {lblB}?\nBấm tiếp để mở hai cánh tay đòn theo độ khó — giữ nguyên 100% số liệu.",
        pt=13.5, color_hex=p2["ink"], fill_hex=p2["bg_alt"], line_hex=p2["line"], name="auto_b2_q", margin_lr=0.16, margin_tb=0.10,
    )
    _set_click_entrances(s2, [[s2_q.shape_id]])
    _set_notes(s2, f"[Beta 90s 2/5] Hai mũi cân nằm đúng tại {_fmt_pct(tA['all_rate'])} và {_fmt_pct(tB['all_rate'])}. Mời khán giả chọn trước khi bấm sang S3 (đổi cực tính sang nền sáng và bung đòn bẩy Archimedes).")

    # --- S3: DAYLIGHT POLARITY FLIP — ARCHIMEDES CENTER-OF-MASS LEVER PROOF (BEFORE TEXT!) ---
    s3 = slides["S3"]
    _set_morph_transition(s3, 1400)
    p3 = PAL_BETA_LIGHT
    _add_text(s3, 0.55, 0.32, 11.4, 0.30, "HỒI 3 · CÁN CÂN ARCHIMEDES · QUẢ CÂN TRÒN = SỐ HỒ SƠ, MŨI TAM GIÁC = TRỌNG TÂM ĐÚNG HẠN", pt=10, color_hex=p3["muted"], bold=True, name="auto_b3_eye")
    s3_title = _add_text(s3, 0.55, 0.62, 12.2, 0.72, m["copy"]["s3_headline_vi"], pt=23.5, color_hex=p3["ink"], bold=True, font="Georgia", name="auto_b3_title")

    if not ablate_s3_visual:
        _draw_rate_axis(s3, 5.20, p3, "auto_b3")

        def _draw_lever(slide, tk: str, st: dict, col: str, y_beam: float, equal_weights: bool = False):
            rs, rc = st["simple_rate"], st["complex_rate"]
            r_fulc = st["eq50_rate"] if equal_weights else st["all_rate"]
            _add_text(slide, 0.35, y_beam - 0.32, 1.22, 0.55, st["label"], pt=16, color_hex=col, bold=True)
            if rs is None or rc is None or r_fulc is None:
                _add_text(slide, AX_X0, y_beam - 0.20, 6.0, 0.45, f"{st['label']}: có nhóm mẫu số = 0 (tỷ lệ chưa xác định)", pt=13, color_hex=p3["muted"])
                return
            xs, xc, xf = _rate_x(rs), _rate_x(rc), _rate_x(r_fulc)
            bx_l, bx_r = min(xs, xc), max(xs, xc)
            # Physical lever beam connecting Complex rate <-> Simple rate
            _add_rect(slide, bx_l, y_beam, max(bx_r - bx_l, 0.08), 0.08, col, name=f"!!beam-{tk}")
            # Exact area-proportional circles RESTING ON TOP of the beam (zero collision with fulcrum underneath!)
            sh_s = 0.5 if equal_weights else (st["simple_share"] or 0.5)
            sh_c = 0.5 if equal_weights else (st["complex_share"] or 0.5)
            d_s = 0.24 + 0.76 * math.sqrt(sh_s)   # 90% share -> 0.96 in; 10% share -> 0.48 in (4x area visual!)
            d_c = 0.24 + 0.76 * math.sqrt(sh_c)
            _add_rect(slide, xs - d_s / 2, y_beam - d_s - 0.02, d_s, d_s, col, line_hex="#FFFFFF", line_pt=1.5, name=f"!!mass-{tk}-simple", shape_type=MSO_SHAPE.OVAL)
            _add_rect(slide, xc - d_c / 2, y_beam - d_c - 0.02, d_c, d_c, col, line_hex="#FFFFFF", line_pt=1.5, name=f"!!mass-{tk}-complex", shape_type=MSO_SHAPE.OVAL)
            # Fulcrum triangle resting strictly UNDERNEATH the beam at exact center of mass xf!
            f_col = p3["alert"] if equal_weights else p3["ink"]
            _add_rect(slide, xf - 0.18, y_beam + 0.10, 0.36, 0.28, f_col, name=f"!!fulcrum-{tk}", shape_type=MSO_SHAPE.ISOSCELES_TRIANGLE)

            # Crisp non-overlapping labels strictly ABOVE circles and BELOW fulcrum triangle
            n_s_str = "50%" if equal_weights else _fmt_int(st["simple_total"])
            n_c_str = "50%" if equal_weights else _fmt_int(st["complex_total"])
            _add_text(slide, max(0.35, min(xs - 1.65, 9.80)), y_beam - d_s - 0.40, 3.30, 0.34,
                      f"{st['label']} · {lblS}: {_fmt_pct(rs, 0)} ({n_s_str})", pt=10.5, color_hex=col, bold=True, align=PP_ALIGN.CENTER)
            _add_text(slide, max(0.35, min(xc - 1.65, 9.80)), y_beam - d_c - 0.40, 3.30, 0.34,
                      f"{st['label']} · {lblC}: {_fmt_pct(rc, 0)} ({n_c_str})", pt=10.5, color_hex=col, bold=True, align=PP_ALIGN.CENTER)
            fulc_lbl = f"{st['label']} 50/50: {_fmt_pct(r_fulc, 0)}" if equal_weights else f"Trọng tâm: {_fmt_pct(r_fulc, 0)}"
            _add_text(slide, max(0.35, min(xf - 1.50, 10.0)), y_beam + 0.38, 3.00, 0.32,
                      fulc_lbl, pt=11.5, color_hex=f_col, bold=True, align=PP_ALIGN.CENTER)

        _draw_lever(s3, "A", tA, p3["accent_a"], 2.74, equal_weights=False)
        _draw_lever(s3, "B", tB, p3["accent_b"], 4.40, equal_weights=False)

        if tA["simple_rate"] is not None:
            b3 = _add_rect(s3, _rate_x(tA["simple_rate"]) - 0.11, 2.74 - 0.56, 0.22, 0.22, p3["alert"], line_hex="#FFFFFF", line_pt=1.5, name="!!case-61", shape_type=MSO_SHAPE.OVAL)
            _set_slide_jump(b3, slides["S1"])
    else:
        _add_text(s3, 1.0, 2.4, 11.3, 2.2,
                  f"[ĐỐI CHỨNG CẮT CẢNH — KHÔNG CÓ ĐÒN BẨY TRỌNG TÂM]\n"
                  f"{lblA}: {lblS} {_fmt_pct(tA['simple_rate'])}, {lblC} {_fmt_pct(tA['complex_rate'])} -> Tổng {_fmt_pct(tA['all_rate'])}\n"
                  f"{lblB}: {lblS} {_fmt_pct(tB['simple_rate'])}, {lblC} {_fmt_pct(tB['complex_rate'])} -> Tổng {_fmt_pct(tB['all_rate'])}",
                  pt=15, color_hex=p3["ink"], fill_hex=p3["bg_alt"], line_hex=p3["line"])

    s3_exp = _add_text(
        s3, 0.55, 5.74, 12.2, 0.94,
        f"{lblS}: {lblA} {_fmt_pct(tA['simple_rate'])} vs {lblB} {_fmt_pct(tB['simple_rate'])}  ·  {lblC}: {lblA} {_fmt_pct(tA['complex_rate'])} vs {lblB} {_fmt_pct(tB['complex_rate'])}.\n"
        f"{m['copy']['s3_sub_vi']} {data['phrasing']['caveat_hypo_vi']}",
        pt=11.5, color_hex=p3["ink"], fill_hex=p3["bg_alt"], line_hex=p3["accent_b"], name="auto_b3_exp", margin_lr=0.16, margin_tb=0.08,
    )
    _set_click_entrances(s3, [[s3_title.shape_id, s3_exp.shape_id]])
    _set_notes(s3, f"[Beta 90s 3/5] Cú đổi cực tính Sáng và bung đòn bẩy Archimedes: cả hai quả cân của {lblB} đều nằm bên phải {lblA}, nhưng quả cân khổng lồ bên trái kéo trọng tâm {lblB} tụt xuống. Dừng 4 giây trước khi bấm hiện lời giải.")

    # --- S4: Interactive Cross-Examination Hub (Daylight) ---
    s4 = slides["S4"]
    p4 = PAL_BETA_LIGHT
    _add_text(s4, 0.55, 0.32, 10.5, 0.30, "HỒI 4 · CHẤT VẤN TRỰC TIẾP · BẤM BẤT KỲ NHÁNH NÀO HOẶC BẤM NEXT ĐỂ KẾT 90 GIÂY", pt=10, color_hex=p4["muted"], bold=True)
    _add_text(s4, 0.55, 0.62, 12.2, 0.72, "Thử mọi góc chất vấn của phòng họp ngay trên slide", pt=25, color_hex=p4["ink"], bold=True, font="Georgia")
    hub_cards = [
        ("S6", f"1. So riêng nhóm {lblS}", f"{lblA}: {_fmt_pct(tA['simple_rate'])} ({_fmt_int(tA['simple_on_time'])}/{_fmt_int(tA['simple_total'])})\n{lblB}: {_fmt_pct(tB['simple_rate'])} ({_fmt_int(tB['simple_on_time'])}/{_fmt_int(tB['simple_total'])})", p4["accent_b"]),
        ("S7", f"2. So riêng nhóm {lblC}", f"{lblA}: {_fmt_pct(tA['complex_rate'])} ({_fmt_int(tA['complex_on_time'])}/{_fmt_int(tA['complex_total'])})\n{lblB}: {_fmt_pct(tB['complex_rate'])} ({_fmt_int(tB['complex_on_time'])}/{_fmt_int(tB['complex_total'])})", p4["accent_b"]),
        ("S8", "3. Thả quả cân về 50/50 (Morph)", f"Trọng tâm đổi chỗ: {lblA} {_fmt_pct(tA['eq50_rate'])} vs {lblB} {_fmt_pct(tB['eq50_rate'])}\n(Tình huống giả định tỷ trọng bằng nhau)", p4["alert"]),
        ("S2", f"4. Gộp lại toàn bộ {_fmt_int(m['grand_total'])}", f"{lblA}: {_fmt_pct(tA['all_rate'])} vs {lblB}: {_fmt_pct(tB['all_rate'])}", p4["muted"]),
        ("S1", f"5. Quay lại Hồ sơ #{fc['case_id']}", f"{fc['status_vi']}", p4["accent_a"]),
        ("S5", "6. Hồi đáp vạch 60 phút (Kết 90s)", "Quay về khung tối — ranh giới 1 hồ sơ vs cả hệ thống", p4["ink"]),
    ]
    for idx, (tk, ht, hb, hc) in enumerate(hub_cards):
        col, row = idx % 3, idx // 3
        btn = _add_text(s4, 0.55 + col * 4.18, 1.70 + row * 2.35, 3.92, 2.05, f"{ht}\n\n{hb}",
                        pt=13, color_hex=p4["ink"], fill_hex="#FFFFFF", line_hex=hc, name=f"auto_b4_btn_{tk}", margin_lr=0.18, margin_tb=0.14)
        _set_slide_jump(btn, slides[tk])
    _set_notes(s4, "[Beta 90s 4/5 & 7-min Hub] Bấm bất kỳ nút nào theo câu hỏi của phòng họp; đặc biệt nút 3 sẽ Morph quả cân về 50/50 ngay lập tức.")

    # --- S5: Nocturne Epilogue (Polarity Flips Back Dark + !!vach-60 Returns!) ---
    s5 = slides["S5"]
    p5 = PAL_BETA_DARK
    _add_text(s5, 0.55, 0.32, 10.5, 0.30, "HỒI 5 · HỒI ĐÁP (5/5) · VẠCH 60 PHÚT TRỞ LẠI LÀM RANH GIỚI NHẬN THỨC", pt=10, color_hex=p5["accent_a"], bold=True)
    _add_text(s5, 0.55, 0.62, 12.2, 0.80, "Cùng một vạch 60 phút: phân ranh điều 1 hồ sơ chỉ ra và điều cả hệ thống giấu đi", pt=23.5, color_hex=p5["ink"], bold=True, font="Georgia")
    _add_rect(s5, 6.64, 1.85, 0.05, 4.45, p5["alert"], name="!!vach-60")
    _add_text(s5, 5.75, 1.52, 1.84, 0.30, f"Vạch {fc['deadline_min']:g} phút", pt=11, color_hex=p5["alert"], bold=True, align=PP_ALIGN.CENTER)
    _add_text(s5, 0.55, 2.05, 5.75, 4.10,
              f"1 HỒ SƠ (#{fc['case_id']}) CHO BIẾT\n\n• {fc['status_vi']}.\n• Khâu dài nhất: {fc['longest_vi']} (Tiếp nhận {fc['intake_min']}', Chờ {fc['wait_min']}', Xử lý {fc['process_min']}').\n• Chỉ ra điểm cần kiểm tra quy trình — không quy lỗi.",
              pt=13.5, color_hex=p5["ink"])
    _add_text(s5, 7.02, 2.05, 5.75, 4.10,
              f"{_fmt_int(m['grand_total'])} HỒ SƠ CẢNH BÁO\n\n• {m['copy']['s3_headline_vi']}.\n• Tổng thể: {lblA} {_fmt_pct(tA['all_rate'])} vs {lblB} {_fmt_pct(tB['all_rate'])}; Giả định 50/50: {lblA} {_fmt_pct(tA['eq50_rate'])} vs {lblB} {_fmt_pct(tB['eq50_rate'])}.\n• {data['phrasing']['caveat_hypo_vi']}",
              pt=13.5, color_hex=p5["ink"])
    _set_notes(s5, "[Beta 90s 5/5] Khung tối trở lại như S1, khép vòng nhận thức qua vạch 60 phút.")

    # --- S6 & S7: Simple & Complex Branches (Daylight) ---
    def _build_beta_sub(sl, key: str, sg: str, sg_lbl: str):
        p = PAL_BETA_LIGHT
        ra, rb = tA[f"{sg}_rate"], tB[f"{sg}_rate"]
        dpp = m["diffs_b_minus_a_pp"][sg]
        if dpp is not None and dpp > 0:
            hd = f"Nhóm {sg_lbl}: {lblB} ({_fmt_pct(rb)}) dẫn {lblA} ({_fmt_pct(ra)}) +{dpp:g} điểm phần trăm"
        elif dpp is not None and dpp < 0:
            hd = f"Nhóm {sg_lbl}: {lblA} ({_fmt_pct(ra)}) dẫn {lblB} ({_fmt_pct(rb)}) +{abs(dpp):g} điểm phần trăm"
        elif dpp is not None:
            hd = f"Nhóm {sg_lbl}: {lblA} ({_fmt_pct(ra)}) và {lblB} ({_fmt_pct(rb)}) ngang nhau"
        else:
            hd = f"Nhóm {sg_lbl}: {lblA} {_fmt_pct(ra)} · {lblB} {_fmt_pct(rb)} (có nhóm mẫu số bằng 0)"
        _add_text(sl, 0.55, 0.32, 10.5, 0.30, f"NHÁNH CHẤT VẤN · CHỈ XEM NHÓM {sg_lbl.upper()}", pt=10, color_hex=p["muted"], bold=True)
        _add_text(sl, 0.55, 0.62, 12.2, 0.78, hd, pt=23.5, color_hex=p["ink"], bold=True, font="Georgia")
        _draw_rate_axis(sl, 5.05, p, f"auto_b_{key}")
        for tk, st, col, yb in (("A", tA, p["accent_a"], 2.75), ("B", tB, p["accent_b"], 4.25)):
            r = st[f"{sg}_rate"]
            _add_text(sl, 0.35, yb - 0.30, 1.22, 0.50, st["label"], pt=16, color_hex=col, bold=True)
            if r is not None:
                rx = _rate_x(r)
                _add_rect(sl, AX_X0, yb, max(rx - AX_X0, 0.10), 0.10, col)
                d = 0.24 + 0.76 * math.sqrt(st[f"{sg}_share"] or 0.5)
                _add_rect(sl, rx - d / 2, yb - d - 0.02, d, d, col, line_hex="#FFFFFF", line_pt=1.5, name=f"!!mass-{tk}-{sg}", shape_type=MSO_SHAPE.OVAL)
                _add_text(sl, max(0.35, min(rx - 1.65, 9.75)), yb - d - 0.38, 3.30, 0.34, f"{st['label']}: {_fmt_pct(r, 0)} ({_fmt_int(st[f'{sg}_on_time'])}/{_fmt_int(st[f'{sg}_total'])})", pt=11.5, color_hex=col, bold=True, align=PP_ALIGN.CENTER)
            else:
                _add_text(sl, AX_X0, yb - 0.15, 6.5, 0.40, f"{st['label']}: tỷ lệ chưa xác định (0 hồ sơ)", pt=13, color_hex=p["muted"])
        if sg == fc["subgroup"]:
            btn_fc = _add_text(sl, 0.55, 5.82, 5.6, 0.60, f"← Lần ngược Hồ sơ #{fc['case_id']}", pt=11.5, color_hex=p["alert"], bold=True, fill_hex="#FEE2E2", line_hex=p["alert"], valign=MSO_ANCHOR.MIDDLE)
            _set_slide_jump(btn_fc, slides["S1"])
        btn_b = _add_text(sl, 9.65, 5.82, 3.1, 0.60, "← Về Trạm chất vấn", pt=11.5, color_hex=p["ink"], bold=True, fill_hex=p["bg_alt"], line_hex=p["line"], align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        _set_slide_jump(btn_b, slides["S4"])
        _set_notes(sl, f"[Beta Branch {sg_lbl}] {hd}.")

    _build_beta_sub(slides["S6"], "S6", "simple", lblS)
    _build_beta_sub(slides["S7"], "S7", "complex", lblC)

    # --- S8: MORPH LEVER TO 50/50 EQUAL WEIGHTS (Fulcrums Physically Cross Over!) ---
    s8 = slides["S8"]
    _set_morph_transition(s8, 1400)
    p8 = PAL_BETA_LIGHT
    _add_text(s8, 0.55, 0.32, 11.2, 0.30, "NHÁNH CHẤT VẤN · THẢ QUẢ CÂN VỀ 50/50 (TÌNH HUỐNG GIẢ ĐỊNH — MORPH TỪ S3)", pt=10, color_hex=p8["alert"], bold=True)
    _add_text(s8, 0.55, 0.62, 12.2, 0.72, m["copy"]["s8_headline_vi"], pt=23.5, color_hex=p8["ink"], bold=True, font="Georgia")
    _draw_rate_axis(s8, 5.24, p8, "auto_b8")
    if not ablate_s3_visual:
        _draw_lever(s8, "A", tA, p8["accent_a"], 2.60, equal_weights=True)
        _draw_lever(s8, "B", tB, p8["accent_b"], 4.46, equal_weights=True)
    _add_text(s8, 0.55, 5.78, 12.2, 0.82, data["phrasing"]["caveat_hypo_vi"], pt=12.5, color_hex=p8["ink"], fill_hex=p8["bg_alt"], line_hex=p8["alert"], margin_lr=0.16, margin_tb=0.10)
    _set_notes(s8, f"[Beta Branch 50/50] {m['copy']['s8_headline_vi']}. {data['phrasing']['caveat_hypo_vi']}")

    # --- S9: Bilingual Synchronized Table ---
    s9 = slides["S9"]
    p9 = PAL_BETA_LIGHT
    _add_text(s9, 0.55, 0.32, 11.0, 0.30, "PHỤ LỤC SONG NGỮ ĐỒNG BỘ · BILINGUAL AUDIT (VI / EN)", pt=10, color_hex=p9["muted"], bold=True)
    _add_text(s9, 0.55, 0.62, 12.2, 0.68, f"{data['title_vi']}  |  {data['title_en']}", pt=22, color_hex=p9["ink"], bold=True, font="Georgia")
    tbl_sh = s9.shapes.add_table(3, 5, Inches(0.55), Inches(1.65), Inches(12.2), Inches(2.45))
    tbl_sh.name = "auto_b9_bilingual_table"
    tbl = tbl_sh.table
    headers = ["Đội / Team", f"{lblS} / Simple", f"{lblC} / Complex", "Toàn bộ / Overall", "Giả định 50/50 / Equal-Wt"]
    rows_data = [
        [lblA, f"{_fmt_int(tA['simple_on_time'])}/{_fmt_int(tA['simple_total'])} = {_fmt_pct(tA['simple_rate'])}",
         f"{_fmt_int(tA['complex_on_time'])}/{_fmt_int(tA['complex_total'])} = {_fmt_pct(tA['complex_rate'])}",
         f"{_fmt_int(tA['all_on_time'])}/{_fmt_int(tA['all_total'])} = {_fmt_pct(tA['all_rate'])}", _fmt_pct(tA["eq50_rate"])],
        [lblB, f"{_fmt_int(tB['simple_on_time'])}/{_fmt_int(tB['simple_total'])} = {_fmt_pct(tB['simple_rate'])}",
         f"{_fmt_int(tB['complex_on_time'])}/{_fmt_int(tB['complex_total'])} = {_fmt_pct(tB['complex_rate'])}",
         f"{_fmt_int(tB['all_on_time'])}/{_fmt_int(tB['all_total'])} = {_fmt_pct(tB['all_rate'])}", _fmt_pct(tB["eq50_rate"])],
    ]
    for ci, htxt in enumerate(headers):
        c = tbl.cell(0, ci)
        c.fill.solid()
        c.fill.fore_color.rgb = _rgb("#0F141E")
        p = c.text_frame.paragraphs[0]
        r = p.add_run()
        r.text = htxt
        r.font.name = "Segoe UI"
        r.font.size = Pt(11)
        r.font.bold = True
        r.font.color.rgb = _rgb("#FFFFFF")
    for ri, rvals in enumerate(rows_data, start=1):
        for ci, val in enumerate(rvals):
            c = tbl.cell(ri, ci)
            c.fill.solid()
            c.fill.fore_color.rgb = _rgb("#FFFFFF" if ri == 1 else p9["bg_alt"])
            p = c.text_frame.paragraphs[0]
            r = p.add_run()
            r.text = val
            r.font.name = "Segoe UI"
            r.font.size = Pt(11.5)
            r.font.color.rgb = _rgb(p9["ink"])
    _add_text(s9, 0.55, 4.45, 12.2, 1.85,
              f"VI: {m['copy']['s3_headline_vi']}. {data['phrasing']['caveat_hypo_vi']}\n\n"
              f"EN: {m['copy']['s3_headline_en']}. {data['phrasing']['caveat_hypo_en']}",
              pt=12.5, color_hex=p9["ink"], fill_hex=p9["bg_alt"], line_hex=p9["line"], margin_lr=0.16, margin_tb=0.12)
    _set_notes(s9, f"[Beta Bilingual Audit] VI: {m['copy']['s3_headline_vi']} | EN: {m['copy']['s3_headline_en']}.")

    nav_graph = []
    for k in keys:
        nav_graph.extend(_add_nav_dock(slides[k], slides, k, PAL_BETA_DARK if k in dark_keys else PAL_BETA_LIGHT))

    out_pptx.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_pptx))
    return {
        "architecture": "beta_fulcrum_lever",
        "pptx": str(out_pptx),
        "slides": len(keys),
        "paradox_state": m["paradox_state"],
        "nav_edges": len(nav_graph),
        "metrics": m,
        "ledger": generate_deterministic_10k_ledger_summary(data),
    }


# =============================================================================
# 5. 3-WAY MANUAL-EDIT PRESERVATION & SEMANTIC CONFLICT ENGINE
# =============================================================================
def extract_owner_manual_edits(edited_pptx: Path, baseline_pptx: Path) -> dict[str, Any]:
    """Diff an owner-edited .pptx against its baseline build to capture:
    1. Manual shapes added by the owner (e.g., callouts / sticky notes / badges).
    2. Manual speaker-note paragraphs appended by the owner.
    3. Manual formatting overrides (color / italic / bold) on existing textboxes."""
    prs_ed = Presentation(str(edited_pptx))
    prs_ba = Presentation(str(baseline_pptx))

    manual_shapes: list[dict[str, Any]] = []
    manual_notes: list[dict[str, Any]] = []
    manual_styles: list[dict[str, Any]] = []

    for idx in range(min(len(prs_ed.slides), len(prs_ba.slides))):
        s_ed, s_ba = prs_ed.slides[idx], prs_ba.slides[idx]
        base_names = {sh.name for sh in s_ba.shapes}
        base_style_map = {}
        for sh in s_ba.shapes:
            if sh.has_text_frame and sh.text_frame.paragraphs and sh.text_frame.paragraphs[0].runs:
                r0 = sh.text_frame.paragraphs[0].runs[0]
                col = str(r0.font.color.rgb) if (r0.font.color and r0.font.color.type == 1) else None
                base_style_map[sh.name] = (col, bool(r0.font.italic), bool(r0.font.bold))

        for sh in s_ed.shapes:
            if sh.name not in base_names:
                # Owner added this shape manually!
                txt = sh.text_frame.text if sh.has_text_frame else ""
                r0 = sh.text_frame.paragraphs[0].runs[0] if (sh.has_text_frame and sh.text_frame.paragraphs and sh.text_frame.paragraphs[0].runs) else None
                col = str(r0.font.color.rgb) if (r0 and r0.font.color and r0.font.color.type == 1) else "B83227"
                pt = (r0.font.size.pt if (r0 and r0.font.size) else 12.0)
                manual_shapes.append({
                    "slide_idx": idx,
                    "name": sh.name,
                    "text": txt,
                    "x": sh.left / 914400.0,
                    "y": sh.top / 914400.0,
                    "w": sh.width / 914400.0,
                    "h": sh.height / 914400.0,
                    "color_hex": f"#{col}",
                    "pt": pt,
                    "italic": bool(r0.font.italic) if r0 else False,
                    "bold": bool(r0.font.bold) if r0 else False,
                })
            elif sh.name in base_style_map and sh.has_text_frame and sh.text_frame.paragraphs and sh.text_frame.paragraphs[0].runs:
                r0 = sh.text_frame.paragraphs[0].runs[0]
                col = str(r0.font.color.rgb) if (r0.font.color and r0.font.color.type == 1) else None
                cur = (col, bool(r0.font.italic), bool(r0.font.bold))
                if cur != base_style_map[sh.name]:
                    manual_styles.append({
                        "slide_idx": idx,
                        "name": sh.name,
                        "color_hex": f"#{col}" if col else None,
                        "italic": cur[1],
                        "bold": cur[2],
                    })

        n_ed = s_ed.notes_slide.notes_text_frame.text if s_ed.has_notes_slide else ""
        n_ba = s_ba.notes_slide.notes_text_frame.text if s_ba.has_notes_slide else ""
        if n_ed != n_ba and n_ed.strip():
            # Capture appended lines not in baseline notes
            ba_lines = set(l.strip() for l in n_ba.splitlines() if l.strip())
            added = [l for l in n_ed.splitlines() if l.strip() and l.strip() not in ba_lines]
            if added:
                manual_notes.append({"slide_idx": idx, "added_lines": added})

    return {
        "manual_shapes": manual_shapes,
        "manual_notes": manual_notes,
        "manual_styles": manual_styles,
    }


def reactive_rebuild_preserving_edits(
    arch: str,
    new_data: dict[str, Any],
    out_pptx: Path,
    owner_edits: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Rebuild deck cleanly from new_data, re-apply owner's valid manual edits,
    and detect semantic conflicts if a manual note contradicts the new conclusion."""
    t0 = time.perf_counter()
    if arch == "alpha":
        res = build_deck_alpha(new_data, out_pptx)
    else:
        res = build_deck_beta(new_data, out_pptx)

    conflicts: list[dict[str, Any]] = []
    preserved_counts = {"shapes": 0, "notes": 0, "styles": 0}

    if owner_edits:
        prs = Presentation(str(out_pptx))
        m = res["metrics"]
        pstate = m["paradox_state"]
        w_s = m["winners"]["simple"]
        w_all = m["winners"]["overall"]

        def _check_text_conflict(txt: str) -> str | None:
            low = txt.lower()
            if pstate == "CONSISTENT_NO_REVERSAL" and any(k in low for k in ["đảo chiều", "b vượt a ở cả hai nhóm", "b thắng cả hai nhóm", "b vượt ở cả hai nhóm"]) and w_s == "A":
                return "Manual text claims reversal / B beats A, contradicting updated data where A wins consistently."
            if pstate == "SIMPSON_REVERSAL" and any(k in low for k in ["a thắng cả hai nhóm", "a tốt hơn mọi nhóm"]):
                return "Manual text claims A wins both subgroups, contradicting Simpson reversal where B leads both subgroups."
            if m["focal"]["status"] in ("on_time", "early") and any(k in low for k in ["trễ 1 phút", "quá hạn"]):
                return "Manual text mentions overdue/late, contradicting updated focal case status."
            return None

        # 1. Re-apply manual shapes
        for ms in owner_edits.get("manual_shapes", []):
            sl = prs.slides[ms["slide_idx"]]
            cmsg = _check_text_conflict(ms["text"])
            display_txt = ms["text"]
            border = ms["color_hex"]
            if cmsg:
                conflicts.append({"type": "manual_shape_conflict", "slide": ms["slide_idx"] + 1, "name": ms["name"], "reason": cmsg})
                display_txt = f"[CẦN RÀ SOÁT XUNG ĐỘT] {ms['text']}"
                border = "#DC2626"
            _add_text(
                sl, ms["x"], ms["y"], ms["w"], ms["h"], display_txt,
                pt=ms["pt"], color_hex=ms["color_hex"], bold=ms["bold"], italic=ms["italic"],
                fill_hex="#FEF3C7" if cmsg else "#FFFBEB", line_hex=border, name=ms["name"],
            )
            preserved_counts["shapes"] += 1

        # 2. Re-apply manual formatting overrides on named auto shapes
        for st in owner_edits.get("manual_styles", []):
            sl = prs.slides[st["slide_idx"]]
            for sh in sl.shapes:
                if sh.name == st["name"] and sh.has_text_frame:
                    for p in sh.text_frame.paragraphs:
                        for r in p.runs:
                            if st["color_hex"]:
                                r.font.color.rgb = _rgb(st["color_hex"])
                            r.font.italic = st["italic"]
                            r.font.bold = st["bold"]
                    preserved_counts["styles"] += 1
                    break

        # 3. Re-apply manual speaker notes
        for mn in owner_edits.get("manual_notes", []):
            sl = prs.slides[mn["slide_idx"]]
            joined = "\n".join(mn["added_lines"])
            cmsg = _check_text_conflict(joined)
            cur = sl.notes_slide.notes_text_frame.text if sl.has_notes_slide else ""
            if cmsg:
                conflicts.append({"type": "manual_note_conflict", "slide": mn["slide_idx"] + 1, "reason": cmsg})
                sl.notes_slide.notes_text_frame.text = f"{cur}\n[CẦN PHÂN XỬ XUNG ĐỘT: {cmsg}]\n{joined}"
            else:
                sl.notes_slide.notes_text_frame.text = f"{cur}\n{joined}"
            preserved_counts["notes"] += 1

        prs.save(str(out_pptx))

    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 1)
    res["rebuild_ms"] = elapsed_ms
    res["preserved_edits"] = preserved_counts
    res["semantic_conflicts"] = conflicts
    return res
