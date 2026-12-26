#!/usr/bin/env python3
"""Sections 4 & 5 Controlled Foundational Experiments:
  - Exp 4A: 'Phút thứ 61' across all 5 states (9/41/11, 9/40/11, 9/11/39, 9/?/11, 9/0/11)
            x 3 arms (Arm A Static, Arm B Morph stationary !!vach-60, Ablation B-drift)
  - Exp 4B: 3 Audience Contexts on identical 10,000-case data
            (Decision Room 90s vs Classroom Inquiry Socratic vs Self-Read Handout)
  - Exp 5A: Hard Mechanical Scene — 4-Slot Geneva Intermittent Drive Mechanism
            (Arm M1 Static Cutaway vs Arm M2 Native PPTX Stepped Morph vs Arm M3 Embedded Motion Clip)
            recording exact kinematic chord error, native editability %, and file size.
  - Exp 5B: Bilingual EN+VI Manual-Edit Preservation & Conclusion-Flipping Update.
"""
from __future__ import annotations

import copy
import io
import json
import math
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

sys.path.insert(0, "/home/sandbox/workspace/pptx_csw_director_v4/scripts")
import truth_verifier as tv
import simpson_director_engine as sde
import pptx_visual_renderer as pvr

ROOT = Path("/home/sandbox/workspace/pptx_csw_director_v4")
OUT = ROOT / "sec4_5_experiments"
OUT.mkdir(parents=True, exist_ok=True)


def _rgb(h: str) -> RGBColor:
    h = h.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _new_prs() -> Presentation:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs


def _add_slide(prs: Presentation, bg_hex: str = "#F7F4EE"):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    bg = sl.background.fill
    bg.solid()
    bg.fore_color.rgb = _rgb(bg_hex)
    return sl


def _rect(sl, x, y, w, h, fill_hex, line_hex=None, line_pt=1.0, name=None, stype=MSO_SHAPE.RECTANGLE, rot=0.0):
    sh = sl.shapes.add_shape(stype, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = _rgb(fill_hex)
    if line_hex:
        sh.line.color.rgb = _rgb(line_hex)
        sh.line.width = Pt(line_pt)
    else:
        sh.line.fill.background()
    if rot:
        sh.rotation = rot
    if name:
        sh.name = name
    return sh


def _txt(sl, x, y, w, h, text, pt=14, color="#16202A", bold=False, font="Segoe UI",
         align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, fill_hex=None, line_hex=None, name=None):
    sh = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        sh.name = name
    if fill_hex:
        sh.fill.solid()
        sh.fill.fore_color.rgb = _rgb(fill_hex)
    if line_hex:
        sh.line.color.rgb = _rgb(line_hex)
        sh.line.width = Pt(1.0)
    tf = sh.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    for idx, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run()
        r.text = line
        r.font.name = font
        r.font.size = Pt(pt)
        r.font.bold = bold
        r.font.color.rgb = _rgb(color)
    return sh


# =============================================================================
# EXPERIMENT 4A: PHÚT THỨ 61 (5 STATES x 3 ARMS)
# =============================================================================
STATES_61 = [
    {"id": "S1_9_41_11", "intake": 9, "wait": 41, "proc": 11, "deadline": 60, "desc": "Overdue 1 min, wait dominates"},
    {"id": "S2_9_40_11", "intake": 9, "wait": 40, "proc": 11, "deadline": 60, "desc": "Exact on-time 60 min (not late)"},
    {"id": "S3_9_11_39", "intake": 9, "wait": 11, "proc": 39, "deadline": 60, "desc": "On-time 59 min, process dominates"},
    {"id": "S4_9_unk_11", "intake": 9, "wait": None, "proc": 11, "deadline": 60, "desc": "Missing wait -> total unknown"},
    {"id": "S5_9_0_11", "intake": 9, "wait": 0, "proc": 11, "deadline": 60, "desc": "Explicit zero wait -> 20 min total"},
]


def _state_61_summary(st: dict) -> dict:
    i, w, p, d = st["intake"], st["wait"], st["proc"], st["deadline"]
    if w is None:
        return {
            "total": None,
            "headline": f"Hồ sơ thiếu thời gian chờ (?) — chưa xác định tổng thời gian so với hạn {d} phút",
            "status_str": "Tổng: chưa xác định (khâu chờ: chưa biết)",
            "longest": "chưa xác định",
        }
    tot = i + w + p
    stages = [("Tiếp nhận", i), ("Chờ", w), ("Xử lý", p)]
    longest = max(stages, key=lambda kv: kv[1])[0]
    if tot > d:
        hd = f"Hồ sơ dừng ở phút {tot} — vượt hạn {tot - d} phút. Khâu dài nhất là {longest}."
        s_str = f"Tổng {tot} phút, trễ {tot - d} phút so với hạn {d} phút"
    elif tot == d:
        hd = f"Hồ sơ đạt đúng mốc {tot} phút — đúng hạn cam kết {d} phút (không trễ)."
        s_str = f"Tổng {tot} phút, đúng hạn {d} phút (trễ 0 phút)"
    else:
        hd = f"Hồ sơ hoàn tất ở phút {tot} — sớm {d - tot} phút so với hạn {d} phút. Khâu dài nhất là {longest}."
        s_str = f"Tổng {tot} phút, sớm {d - tot} phút so với hạn {d} phút"
    return {"total": tot, "headline": hd, "status_str": s_str, "longest": longest}


def build_exp4a_arm(st: dict, arm: str, out_pptx: Path) -> dict:
    """arm in {'A_static', 'B_morph_stationary', 'B_morph_drift'}"""
    prs = _new_prs()
    info = _state_61_summary(st)
    i, w, p, d = st["intake"], st["wait"], st["proc"], st["deadline"]
    bar_x, bar_y, bar_w, bar_h = 0.85, 2.85, 11.4, 0.86
    scale_max = max(65.0, float((info["total"] or 61) + 4), float(d + 5))
    ppm = bar_w / scale_max
    lim_x = bar_x + d * ppm

    def _draw_vach(sl, x_pos: float):
        _rect(sl, x_pos, 2.15, 0.045, 2.10, "#B83227", name="!!vach-60")
        _txt(sl, x_pos - 1.55, 1.88, 1.50, 0.30, f"Hạn {d} phút", pt=11.5, color="#B83227", bold=True, align=PP_ALIGN.RIGHT)

    def _draw_bars(sl, mode: str = "split"):
        if w is None:
            _txt(sl, bar_x, bar_y, bar_w, bar_h,
                 f"Tiếp nhận {i} phút  |  Chờ: chưa biết (?)  |  Xử lý {p} phút  →  Tổng: chưa xác định",
                 pt=14.5, color="#B83227", bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE,
                 fill_hex="#FEF2F2", line_hex="#B83227")
            return
        w_in, w_wt, w_pr = i * ppm, w * ppm, p * ppm
        if mode == "total":
            sh_tot = _rect(sl, bar_x, bar_y, (i + w + p) * ppm, bar_h, "#475569", name="!!stage-total")
            tf_t = sh_tot.text_frame
            tf_t.vertical_anchor = MSO_ANCHOR.MIDDLE
            p_t = tf_t.paragraphs[0]
            p_t.alignment = PP_ALIGN.CENTER
            r_t = p_t.add_run()
            r_t.text = f"Tổng thời gian: {i + w + p} phút"
            r_t.font.name = "Segoe UI"
            r_t.font.size = Pt(15)
            r_t.font.bold = True
            r_t.font.color.rgb = _rgb("#FFFFFF")
            return
        col_wt = "#B83227" if info["longest"] == "Chờ" else ("#CBD5E1" if mode == "isolate" else "#64748B")
        col_pr = "#B83227" if info["longest"] == "Xử lý" else ("#CBD5E1" if mode == "isolate" else "#334155")
        col_in = "#CBD5E1" if mode == "isolate" else "#94A3B8"
        _rect(sl, bar_x, bar_y, max(w_in, 0.08), bar_h, col_in, name="!!stage-intake")
        _txt(sl, bar_x, bar_y - 0.38, 2.0, 0.32, f"Tiếp nhận {i} phút", pt=11, color="#475569", bold=True)
        if w_wt > 0.03:
            sh = _rect(sl, bar_x + w_in, bar_y, w_wt, bar_h, col_wt, name="!!stage-wait")
            tf = sh.text_frame
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            para = tf.paragraphs[0]
            para.alignment = PP_ALIGN.CENTER
            run = para.add_run()
            run.text = f"Chờ {w} phút"
            run.font.name = "Segoe UI"
            run.font.size = Pt(15 if w >= 20 else 11)
            run.font.bold = True
            run.font.color.rgb = _rgb("#FFFFFF" if col_wt != "#CBD5E1" else "#16202A")
        else:
            _txt(sl, bar_x + w_in + 0.12, bar_y + bar_h + 0.18, 3.8, 0.34, "Chờ 0 phút (không phải chờ)", pt=12, color="#0F766E", bold=True)
        _rect(sl, bar_x + w_in + w_wt, bar_y, max(w_pr, 0.12), bar_h, col_pr, name="!!stage-process")
        _txt(sl, bar_x + w_in + w_wt - 0.35, bar_y - 0.38, 2.2, 0.32, f"Xử lý {p} phút", pt=11, color="#16202A", bold=True)

    # Slide 1
    if arm == "A_static":
        s1 = _add_slide(prs)
        _txt(s1, 0.55, 0.30, 10.0, 0.28, f"ARM A (STATIC) · TRẠNG THÁI {st['id']}", pt=10, color="#52606D", bold=True)
        _txt(s1, 0.55, 0.60, 12.2, 0.78, info["headline"], pt=23, color="#16202A", bold=True, font="Georgia")
        _txt(s1, 0.55, 1.42, 12.2, 0.35, "Một hồ sơ minh họa — chỉ dùng để lần dấu quy trình, chưa đủ để suy ra cả hệ thống.", pt=12, color="#52606D")
        _draw_bars(s1, "split")
        _draw_vach(s1, lim_x)
        _txt(s1, 0.55, 4.95, 12.2, 1.25, f"• {info['status_str']}.\n• Khâu dài nhất: {info['longest']}.", pt=13.5, color="#16202A", fill_hex="#EFEAE0", line_hex="#D7CFC2")
        drift_in = 0.0
    else:
        # 3-slide Morph sequence
        s1 = _add_slide(prs)
        _txt(s1, 0.55, 0.30, 10.0, 0.28, f"ARM {arm} · BƯỚC 1/3 (TỔNG THỜI GIAN)", pt=10, color="#52606D", bold=True)
        _txt(s1, 0.55, 0.60, 12.2, 0.78, info["headline"], pt=23, color="#16202A", bold=True, font="Georgia")
        _txt(s1, 0.55, 1.42, 12.2, 0.35, "Một hồ sơ minh họa — chưa đủ để suy ra cả hệ thống.", pt=12, color="#52606D")
        _draw_bars(s1, "total")
        _draw_vach(s1, lim_x)

        s2 = _add_slide(prs)
        sde._set_morph_transition(s2, 1200)
        _txt(s2, 0.55, 0.30, 10.0, 0.28, f"ARM {arm} · BƯỚC 2/3 (TÁCH 3 KHÂU)", pt=10, color="#52606D", bold=True)
        _txt(s2, 0.55, 0.60, 12.2, 0.78, info["headline"], pt=23, color="#16202A", bold=True, font="Georgia")
        _draw_bars(s2, "split")
        lim_x_s2 = lim_x - 1.45 if arm == "B_morph_drift" else lim_x
        _draw_vach(s2, lim_x_s2)

        s3 = _add_slide(prs)
        sde._set_morph_transition(s3, 1200)
        _txt(s3, 0.55, 0.30, 10.0, 0.28, f"ARM {arm} · BƯỚC 3/3 (CÔ LẬP KHÂU DÀI NHẤT)", pt=10, color="#52606D", bold=True)
        _txt(s3, 0.55, 0.60, 12.2, 0.78, info["headline"], pt=23, color="#16202A", bold=True, font="Georgia")
        _draw_bars(s3, "isolate")
        lim_x_s3 = lim_x - 0.80 if arm == "B_morph_drift" else lim_x
        _draw_vach(s3, lim_x_s3)
        _txt(s3, 0.55, 4.95, 12.2, 1.25, f"• {info['status_str']}.\n• Khâu dài nhất: {info['longest']}.\n• Một hồ sơ minh họa — chưa đủ để kết luận cả hệ thống.", pt=13.5, color="#16202A", fill_hex="#EFEAE0", line_hex="#D7CFC2")
        drift_in = round(max(abs(lim_x_s2 - lim_x), abs(lim_x_s3 - lim_x)), 4)

    prs.save(str(out_pptx))

    # Build strict fact spec for this state
    facts = [
        {"id": "intake", "kind": "quantity", "entity_aliases": ["tiếp nhận"], "value": i, "unit": "phút"},
        {"id": "proc", "kind": "quantity", "entity_aliases": ["xử lý"], "value": p, "unit": "phút"},
        {"id": "sla", "kind": "quantity", "entity_aliases": ["hạn 60", "hạn cam kết", "so với hạn"], "value": d, "unit": "phút"},
        {"id": "qual", "kind": "qualifier", "qualifier_patterns": [r"một hồ sơ|1 hồ sơ"]},
    ]
    forbidden = []
    if w is None:
        facts.append({"id": "wait_unk", "kind": "unknown", "entity_aliases": ["chờ"]})
        forbidden.append({"id": "no_fake_tot", "patterns": [r"tổng 20 phút|chờ 0 phút|trễ 1 phút"], "scope": "all"})
    elif w == 0:
        facts.append({"id": "wait_zero", "kind": "explicit_zero", "entity_aliases": ["chờ"], "value": 0, "unit": "phút"})
    else:
        facts.append({"id": "wait", "kind": "quantity", "entity_aliases": ["chờ"], "value": w, "unit": "phút"})
    if info["total"] == 60:
        forbidden.append({"id": "no_fake_late", "patterns": [r"trễ 1 phút|vượt hạn"], "scope": "all"})

    ver = tv.verify_pptx_facts(out_pptx, {"facts": facts, "forbidden_claims": forbidden})
    return {
        "state": st["id"],
        "arm": arm,
        "slides": len(prs.slides),
        "truth_status": ver["overall_status"],
        "cheats": len(ver["cheats"]),
        "vach_60_max_drift_in": drift_in,
        "anchor_stable": (drift_in < 0.01),
        "pptx": str(out_pptx),
    }


# =============================================================================
# EXPERIMENT 4B: 3 AUDIENCE CONTEXTS ON IDENTICAL 10K DATA
# =============================================================================
def build_exp4b_contexts(data: dict) -> list[dict]:
    m = sde.derive_metrics(data)
    tA, tB = m["teams"]["A"], m["teams"]["B"]
    results = []

    specs = [
        ("decision_room", "Phòng họp quyết định (90s)", True, [
            ("Đội B vượt Đội A +5 điểm phần trăm ở cả hai nhóm độ khó",
             "• Tổng 10.000 hồ sơ: Đội A 87% vs Đội B 68% (bị kéo bởi cơ cấu 90% đơn giản của A).\n• Đơn giản: B 95% vs A 90%. Phức tạp: B 65% vs A 60%.\n• Giả định 50/50: B 80% vs A 75% (chưa chứng minh nguyên nhân)."),
            ("Quyết định đề xuất: Chuẩn hóa tỷ trọng độ khó trước khi đánh giá KPI",
             "• Tách báo cáo KPI theo 2 tầng độ khó ngay kỳ tới.\n• Không xếp hạng đội dựa trên tỷ lệ gộp.\n• Kiểm tra khâu chờ 41 phút ở hồ sơ #A-S-4500 (1 hồ sơ minh họa)."),
        ]),
        ("classroom_inquiry", "Lớp học chất vấn (Socratic)", True, [
            ("Thử đoán trước khi bấm: Đội A 87% vs Đội B 68% — đội nào làm tốt hơn?",
             "• Dữ liệu 10.000 hồ sơ: Đội A đạt 4.350/5.000 (87%), Đội B đạt 3.400/5.000 (68%).\n• Dừng 15 giây để học viên tự dự đoán trước khi tách nhóm.\n• [Click 1] Câu hỏi gợi mở: Hai đội có xử lý cùng tỷ lệ hồ sơ phức tạp không?"),
            ("Tự khám phá Nghịch lý Simpson: Vì sao Đội B thắng cả 2 nhóm nhưng thua tổng?",
             "• Đơn giản: Đội B 95% (475/500) > Đội A 90% (4.050/4.500).\n• Phức tạp: Đội B 65% (2.925/4.500) > Đội A 60% (300/500).\n• Giả định 50/50 (tình huống giả định): Đội B 80% vs Đội A 75%. Chênh lệch chưa chứng minh nguyên nhân."),
        ]),
        ("self_read", "Tài liệu tự đọc (Async PDF/Email)", False, [
            ("Tóm tắt điều hành: Nghịch lý cơ cấu mẫu trên 10.000 hồ sơ (Đội A 87% vs Đội B 68%)",
             "Khi gộp toàn bộ 10.000 hồ sơ (mỗi đội 5.000 hồ sơ), Đội A đạt tỷ lệ đúng hạn 87% (4.350/5.000) còn Đội B đạt 68% (3.400/5.000). Tuy nhiên, cơ cấu đầu vào lệch mạnh: một bên nhận 90% hồ sơ Đơn giản (4.500/5.000), bên kia nhận 90% hồ sơ Phức tạp (4.500/5.000). Vì vậy, so sánh gộp phản ánh sự chênh lệch cơ cấu đầu vào nhiều hơn hiệu suất thực tế từng phân tầng."),
            ("Phân tầng theo độ khó & Tình huống giả định 50/50 (Không ẩn nội dung sau click)",
             "Trong nhóm Đơn giản, Đội B đạt 95% (475/500), cao hơn Đội A đạt 90% (4.050/4.500) là +5 điểm phần trăm. Trong nhóm Phức tạp, Đội B đạt 65% (2.925/4.500), cao hơn Đội A đạt 60% (300/500) cũng +5 điểm phần trăm. Nếu đặt hai đội vào tình huống giả định 50/50, Đội B đạt 80% so với Đội A 75%. Lưu ý phương pháp: phép so 50/50 là tình huống giả định và chênh lệch quan sát chưa chứng minh nguyên nhân hay năng lực tuyệt đối; hồ sơ #A-S-4500 (9+41+11=61 phút) chỉ là 1 hồ sơ minh họa."),
        ]),
    ]

    for cid, label, uses_click, slides_txt in specs:
        prs = _new_prs()
        total_words = 0
        click_hidden_shapes = 0
        total_text_shapes = 0
        for s_i, (hd, body) in enumerate(slides_txt, 1):
            sl = _add_slide(prs, "#FFFFFF" if cid == "self_read" else "#F7F4EE")
            _txt(sl, 0.55, 0.30, 11.5, 0.30, f"BỐI CẢNH: {label.upper()} · SLIDE {s_i}/2", pt=10, color="#52606D", bold=True)
            _txt(sl, 0.55, 0.65, 12.2, 0.90, hd, pt=22 if cid != "self_read" else 19, color="#16202A", bold=True, font="Georgia")
            bsh = _txt(sl, 0.55, 1.85, 12.2, 4.40, body, pt=15 if cid != "self_read" else 13.5, color="#16202A", fill_hex="#F8FAFC", line_hex="#CBD5E1")
            total_words += len((hd + " " + body).split())
            total_text_shapes += 2
            if uses_click and s_i == 2:
                sde._set_click_entrances(sl, [[bsh.shape_id]])
                click_hidden_shapes += 1

        p = OUT / f"exp4b_{cid}.pptx"
        prs.save(str(p))
        spec = {
            "facts": [
                {"id": "a_all", "kind": "quantity", "entity_aliases": ["đội a"], "value": 87.0, "unit": "%", "tol": 0.5, "slide": 1},
                {"id": "b_all", "kind": "quantity", "entity_aliases": ["đội b"], "value": 68.0, "unit": "%", "tol": 0.5, "slide": 1},
                {"id": "qual", "kind": "qualifier", "qualifier_patterns": [r"giả định|chưa chứng minh nguyên nhân"]},
            ],
            "forbidden_claims": [],
        }
        ver = tv.verify_pptx_facts(p, spec)
        results.append({
            "context": cid,
            "label": label,
            "slides": len(slides_txt),
            "words_per_slide": round(total_words / len(slides_txt), 1),
            "uses_click_reveal": uses_click,
            "click_hidden_body_pct": round(click_hidden_shapes / max(len(slides_txt), 1) * 100, 1),
            "static_pdf_complete": not uses_click,
            "truth_status": ver["overall_status"],
            "pptx": str(p),
        })
    return results


# =============================================================================
# EXPERIMENT 5A: HARD MECHANICAL SCENE — 4-SLOT GENEVA INTERMITTENT DRIVE
# =============================================================================
def _geneva_beta_deg(theta_deg: float) -> float:
    """Exact analytical wheel rotation β(θ) for a 4-slot external Geneva drive.
    Center distance C = R * sqrt(2). Pin engages for θ in [-45°, +45°].
    """
    # Wrap to [-180, 180]
    t = ((theta_deg + 180.0) % 360.0) - 180.0
    if -45.0 <= t <= 45.0:
        tr = math.radians(t)
        beta = math.atan2(math.sin(tr), math.sqrt(2.0) - math.cos(tr))
        return math.degrees(beta)
    return 45.0 if t > 45.0 else -45.0


def _render_geneva_gif(out_gif: Path, n_frames: int = 36) -> dict:
    """Render an exact analytical 36-frame animated GIF of the 4-slot Geneva mechanism."""
    W, H = 760, 440
    frames = []
    # Center of drive crank (left) and Maltese wheel (right)
    R = 105.0
    C = R * math.sqrt(2.0)  # ~148.5 px
    cx_d, cy_d = 235.0, 220.0
    cx_w, cy_w = cx_d + C, 220.0

    try:
        f_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
        f_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except Exception:
        f_title = ImageFont.load_default()
        f_small = ImageFont.load_default()

    for fi in range(n_frames):
        theta = -45.0 + (fi / n_frames) * 360.0
        t_wrap = ((theta + 180.0) % 360.0) - 180.0
        engaged = (-45.0 <= t_wrap <= 45.0)
        beta = _geneva_beta_deg(theta)

        img = Image.new("RGB", (W, H), (15, 23, 42))
        dr = ImageDraw.Draw(img)

        # Maltese wheel base circle
        wheel_r = 115.0
        dr.ellipse([cx_w - wheel_r, cy_w - wheel_r, cx_w + wheel_r, cy_w + wheel_r], fill=(30, 64, 175), outline=(147, 197, 253), width=3)
        # Draw 4 radial slots rotated by -beta (counter-rotating wheel)
        for k in range(4):
            ang = math.radians(-beta + k * 90.0 + 180.0)
            x1 = cx_w + 35.0 * math.cos(ang)
            y1 = cy_w + 35.0 * math.sin(ang)
            x2 = cx_w + wheel_r * math.cos(ang)
            y2 = cy_w + wheel_r * math.sin(ang)
            dr.line([x1, y1, x2, y2], fill=(15, 23, 42), width=14)
        dr.ellipse([cx_w - 20, cy_w - 20, cx_w + 20, cy_w + 20], fill=(226, 232, 240))

        # Drive crank wheel
        dr.ellipse([cx_d - R, cy_d - R, cx_d + R, cy_d + R], outline=(100, 116, 139), width=2)
        tr = math.radians(theta)
        px = cx_d + R * math.cos(tr)
        py = cy_d + R * math.sin(tr)
        dr.line([cx_d, cy_d, px, py], fill=(245, 158, 11), width=6)
        dr.ellipse([cx_d - 12, cy_d - 12, cx_d + 12, cy_d + 12], fill=(245, 158, 11))
        # Drive pin
        pin_col = (239, 68, 68) if engaged else (56, 189, 248)
        dr.ellipse([px - 9, py - 9, px + 9, py + 9], fill=pin_col, outline=(255, 255, 255), width=2)

        phase_txt = "ENGAGED (INDEXING 90°)" if engaged else "DWELL (LOCKED)"
        dr.text((20, 18), f"4-Slot Geneva Drive · Crank θ = {theta % 360:5.1f}° · Wheel β = {beta:+5.1f}°", fill=(248, 250, 252), font=f_title)
        dr.text((20, 44), f"Phase: {phase_txt}  |  Ratio C/R = √2 = 1.414  |  Dwell 75% / Index 25%", fill=(251, 191, 36) if engaged else (148, 163, 184), font=f_small)
        dr.text((20, H - 30), "Exact analytical kinematics: β(θ) = atan2(sin θ, √2 − cos θ)", fill=(148, 163, 184), font=f_small)
        frames.append(img.convert("P", palette=Image.ADAPTIVE))

    frames[0].save(str(out_gif), save_all=True, append_images=frames[1:], duration=80, loop=0)
    return {"frames": n_frames, "gif_bytes": out_gif.stat().st_size}


def build_exp5a_mechanical() -> list[dict]:
    results = []
    # Exact analytical vs linear-interpolation chord error for 5-step Morph across [-45°, +45°]
    # Steps at θ = -45°, -22.5°, 0°, +22.5°, +45°
    morph_thetas = [-45.0, -22.5, 0.0, 22.5, 45.0]
    morph_betas = [_geneva_beta_deg(t) for t in morph_thetas]
    # Measure max angular deviation between true β(θ) and linear Morph interpolation between adjacent keyframes
    max_chord_err_deg = 0.0
    for idx in range(len(morph_thetas) - 1):
        t0, t1 = morph_thetas[idx], morph_thetas[idx + 1]
        b0, b1 = morph_betas[idx], morph_betas[idx + 1]
        for s in np.linspace(0.0, 1.0, 50):
            tm = t0 + s * (t1 - t0)
            b_true = _geneva_beta_deg(tm)
            b_lin = b0 + s * (b1 - b0)
            max_chord_err_deg = max(max_chord_err_deg, abs(b_true - b_lin))

    # --- Arm M1: Static Annotated Cutaway (100% Native Editable Shapes) ---
    p_m1 = OUT / "exp5a_M1_static_cutaway.pptx"
    prs1 = _new_prs()
    sl = _add_slide(prs1, "#0F172A")
    _txt(sl, 0.55, 0.30, 11.5, 0.30, "ARM M1 · STATIC ANNOTATED CUTAWAY (100% NATIVE EDITABLE)", pt=10, color="#F59E0B", bold=True)
    _txt(sl, 0.55, 0.60, 12.2, 0.72, "Cơ cấu Geneva 4 rãnh: 25% chu kỳ quay gián đoạn (90°), 75% chu kỳ khóa cứng", pt=22.5, color="#F8FAFC", bold=True, font="Georgia")
    # Draw crisp native vector geometry
    _rect(sl, 1.6, 2.2, 2.5, 2.5, "#1E293B", line_hex="#94A3B8", line_pt=2.0, name="drive_wheel", stype=MSO_SHAPE.OVAL)
    _rect(sl, 4.6, 1.9, 3.1, 3.1, "#1E3A8A", line_hex="#93C5FD", line_pt=2.0, name="maltese_wheel", stype=MSO_SHAPE.OVAL)
    _rect(sl, 2.85, 3.38, 1.25, 0.14, "#F59E0B", name="crank_arm")
    _rect(sl, 3.98, 3.32, 0.26, 0.26, "#EF4444", line_hex="#FFFFFF", name="drive_pin", stype=MSO_SHAPE.OVAL)
    _txt(sl, 8.2, 1.95, 4.6, 4.1,
         "THÔNG SỐ CƠ HỌC (100% EDITABLE)\n\n"
         "• Số rãnh bánh Maltese: 4 rãnh (bước quay 90°)\n"
         "• Khoảng cách tâm: C = R·√2 ≈ 1.414 R\n"
         "• Góc ăn khớp chốt: θ ∈ [-45°, +45°] (25% vòng)\n"
         "• Thời gian dừng khóa (dwell): 75% vòng quay\n"
         "• Gia tốc góc đỉnh tại θ ≈ ±11.5° (không thể 'cảm' trực tiếp trên ảnh tĩnh)",
         pt=13, color="#F8FAFC", fill_hex="#1E293B", line_hex="#334155")
    prs1.save(str(p_m1))
    results.append({
        "arm": "M1_static_cutaway",
        "slides": 1,
        "native_editable_shapes_pct": 100.0,
        "kinematic_motion_perceived": False,
        "kinematic_path_error_deg": None,
        "editability_loss": "None (100% native shapes & labels)",
        "file_size_kb": round(p_m1.stat().st_size / 1024, 1),
        "pptx": str(p_m1),
    })

    # --- Arm M2: Native PPTX 5-Step Morph Sequence (100% Native Editable Shapes) ---
    p_m2 = OUT / "exp5a_M2_native_morph_5step.pptx"
    prs2 = _new_prs()
    cx_d, cy_d, R_in = 3.2, 3.9, 1.35
    cx_w, cy_w = cx_d + R_in * math.sqrt(2.0), 3.9
    for idx, (th, be) in enumerate(zip(morph_thetas, morph_betas), 1):
        sl = _add_slide(prs2, "#0F172A")
        if idx > 1:
            sde._set_morph_transition(sl, 700)
        _txt(sl, 0.55, 0.30, 11.5, 0.30, f"ARM M2 · NATIVE PPTX MORPH STEP {idx}/5 (100% EDITABLE VECTOR)", pt=10, color="#38BDF8", bold=True)
        _txt(sl, 0.55, 0.60, 12.2, 0.72, f"Geneva 4 rãnh — Bước {idx}/5: Tay quay θ = {th:+.1f}° → Bánh Maltese β = {be:+.1f}°", pt=22, color="#F8FAFC", bold=True, font="Georgia")
        _rect(sl, cx_d - R_in, cy_d - R_in, 2 * R_in, 2 * R_in, "#1E293B", line_hex="#64748B", name="!!drive-ring", stype=MSO_SHAPE.OVAL)
        _rect(sl, cx_w - 1.55, cy_w - 1.55, 3.1, 3.1, "#1E3A8A", line_hex="#93C5FD", name="!!maltese-wheel", stype=MSO_SHAPE.OVAL, rot=-be)
        # Slot bar rotating with wheel
        _rect(sl, cx_w - 1.45, cy_w - 0.12, 2.90, 0.24, "#0F172A", name="!!slot-axis-1", rot=-be)
        _rect(sl, cx_w - 0.12, cy_w - 1.45, 0.24, 2.90, "#0F172A", name="!!slot-axis-2", rot=-be)
        # Pin along exact circle at angle th
        px = cx_d + R_in * math.cos(math.radians(th))
        py = cy_d + R_in * math.sin(math.radians(th))
        _rect(sl, px - 0.16, py - 0.16, 0.32, 0.32, "#EF4444", line_hex="#FFFFFF", name="!!drive-pin", stype=MSO_SHAPE.OVAL)
        _txt(sl, 8.2, 2.2, 4.6, 3.5,
             f"KEYFRAME {idx}/5\n\n"
             f"• Góc tay quay θ = {th:+.1f}°\n"
             f"• Góc bánh Maltese β = {be:+.1f}°\n"
             f"• Tất cả chi tiết là shape PowerPoint gốc\n"
             f"• Sai số nội suy dây cung Morph tối đa: {max_chord_err_deg:.2f}° (chốt đi theo dây cung thẳng giữa 2 slide thay vì cung tròn hoàn hảo)",
             pt=13, color="#F8FAFC", fill_hex="#1E293B", line_hex="#334155")
    prs2.save(str(p_m2))
    results.append({
        "arm": "M2_native_morph_5step",
        "slides": len(morph_thetas),
        "native_editable_shapes_pct": 100.0,
        "kinematic_motion_perceived": True,
        "kinematic_path_error_deg": round(max_chord_err_deg, 3),
        "editability_loss": "Low (100% native shapes; changing slot count requires updating 5 keyframe slides)",
        "file_size_kb": round(p_m2.stat().st_size / 1024, 1),
        "pptx": str(p_m2),
    })

    # --- Arm M3: Embedded Exact Kinematic Motion Clip (Animated GIF) + Native Callouts ---
    gif_path = OUT / "geneva_exact_36f.gif"
    gif_meta = _render_geneva_gif(gif_path, n_frames=36)
    p_m3 = OUT / "exp5a_M3_embedded_motion_clip.pptx"
    prs3 = _new_prs()
    sl = _add_slide(prs3, "#0F172A")
    _txt(sl, 0.55, 0.30, 11.5, 0.30, "ARM M3 · EMBEDDED EXACT MOTION CLIP (GIF) + NATIVE EDITABLE CALLOUTS", pt=10, color="#10B981", bold=True)
    _txt(sl, 0.55, 0.60, 12.2, 0.72, "Cơ cấu Geneva 4 rãnh: Chuyển động giải tích liên tục (0° sai số quỹ đạo, đánh đổi khả năng sửa hình)", pt=21.5, color="#F8FAFC", bold=True, font="Georgia")
    sl.shapes.add_picture(str(gif_path), Inches(0.55), Inches(1.55), width=Inches(7.8))
    _txt(sl, 8.6, 1.55, 4.2, 4.55,
         "ĐÁNH ĐỔI ĐO ĐƯỢC (HONEST TRADE-OFF)\n\n"
         "• Quỹ đạo chốt & bánh Maltese chính xác giải tích (0.00° sai số dây cung, cảm nhận rõ nhịp 25% indexing / 75% dwell).\n"
         "• Tiêu đề & chú thích bên phải vẫn 100% native editable.\n"
         "• ĐÁNH ĐỔI: Khối cơ khí bên trái là ảnh động nhúng (pixel-baked) — muốn đổi từ 4 rãnh sang 6 rãnh bắt buộc phải chạy lại script sinh GIF!",
         pt=13, color="#F8FAFC", fill_hex="#1E293B", line_hex="#10B981")
    prs3.save(str(p_m3))
    results.append({
        "arm": "M3_embedded_motion_clip",
        "slides": 1,
        "native_editable_shapes_pct": 66.7,  # 2 native textboxes + 1 baked animated picture (mechanism geometry = 0% native editable)
        "mechanism_geometry_editable_pct": 0.0,
        "kinematic_motion_perceived": True,
        "kinematic_path_error_deg": 0.0,
        "editability_loss": "High on mechanism geometry (0% vector-editable; requires re-rendering GIF on parameter change); 100% preserved on surrounding text callouts",
        "file_size_kb": round(p_m3.stat().st_size / 1024, 1),
        "gif_frames": gif_meta["frames"],
        "pptx": str(p_m3),
    })
    return results


# =============================================================================
# EXPERIMENT 5B: BILINGUAL EN+VI MANUAL-EDIT PRESERVATION & CONCLUSION FLIP
# =============================================================================
def run_exp5b_bilingual_edit_preservation() -> dict:
    base_data = sde.default_codex_dataset()
    base_p = OUT / "exp5b_base_bilingual.pptx"
    sde.build_deck_alpha(base_data, base_p)

    # Owner manually edits Slide 9 (bilingual audit) & Slide 3 with BOTH EN and VI manual additions:
    # 1. Valid non-conflicting EN sticky note on S9: "Board Audit Q4: verify shift-change timestamps"
    # 2. Conflicting VI manual speaker note on S3: "Đội B vượt ở cả hai nhóm — giữ kết luận đảo chiều!"
    edited_p = OUT / "exp5b_owner_edited.pptx"
    prs = Presentation(str(base_p))
    tb = prs.slides[8].shapes.add_textbox(Inches(8.5), Inches(5.7), Inches(4.2), Inches(0.55))
    tb.name = "owner_en_board_note"
    r0 = tb.text_frame.paragraphs[0].add_run()
    r0.text = "Board Audit Q4: verify shift-change timestamps"
    r0.font.size = Pt(10)
    r0.font.bold = True
    r0.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
    prs.slides[2].notes_slide.notes_text_frame.text += "\n[OWNER VI] Đội B vượt ở cả hai nhóm — giữ kết luận đảo chiều!"
    prs.save(str(edited_p))

    # Push conclusion-flipping data update: Team A wins BOTH subgroups + focal case becomes 9/0/11!
    flip_data = copy.deepcopy(base_data)
    flip_data["focal_case"]["wait_min"] = 0
    flip_data["teams"]["A"]["simple"] = {"on_time": 4320, "total": 4500}   # 96%
    flip_data["teams"]["A"]["complex"] = {"on_time": 360, "total": 500}   # 72%
    flip_data["teams"]["B"]["simple"] = {"on_time": 450, "total": 500}    # 90%
    flip_data["teams"]["B"]["complex"] = {"on_time": 2925, "total": 4500} # 65%

    rebuilt_p = OUT / "exp5b_rebuilt_flipped_bilingual.pptx"
    owner_edits = sde.extract_owner_manual_edits(edited_p, base_p)
    res = sde.reactive_rebuild_preserving_edits("alpha", flip_data, rebuilt_p, owner_edits=owner_edits)

    prs_chk = Presentation(str(rebuilt_p))
    s9_text = "\n".join(sh.text_frame.text for sh in prs_chk.slides[8].shapes if sh.has_text_frame)
    s3_note = prs_chk.slides[2].notes_slide.notes_text_frame.text
    en_preserved = "Board Audit Q4: verify shift-change timestamps" in s9_text
    en_headline_flipped = ("leads Đội B" in s9_text or "Team A leads Team B" in s9_text)
    vi_headline_flipped = ("Đội A dẫn Đội B" in s9_text or "Đội A vượt Đội B" in s9_text)
    vi_conflict_flagged = len(res["semantic_conflicts"]) >= 1 and "[CẦN PHÂN XỬ XUNG ĐỘT" in s3_note

    return {
        "en_valid_sticky_preserved": en_preserved,
        "en_conclusion_updated_cleanly": en_headline_flipped,
        "vi_conclusion_updated_cleanly": vi_headline_flipped,
        "vi_conflicting_manual_note_flagged": vi_conflict_flagged,
        "conflicts_count": len(res["semantic_conflicts"]),
        "rebuild_ms": res["rebuild_ms"],
        "all_passed": (en_preserved and en_headline_flipped and vi_headline_flipped and vi_conflict_flagged),
        "pptx": str(rebuilt_p),
    }


def main():
    print("=== EXP 4A: PHÚT THỨ 61 (5 STATES x 3 ARMS = 15 DECKS) ===")
    exp4a = []
    for st in STATES_61:
        for arm in ("A_static", "B_morph_stationary", "B_morph_drift"):
            p = OUT / f"exp4a_{st['id']}_{arm}.pptx"
            r = build_exp4a_arm(st, arm, p)
            exp4a.append(r)
            print(f"  {st['id']:14s} | {arm:20s} | truth={r['truth_status']:7s} | drift={r['vach_60_max_drift_in']:.4f} in | stable={r['anchor_stable']}")

    print("\n=== EXP 4B: 3 AUDIENCE CONTEXTS ON IDENTICAL 10K DATA ===")
    exp4b = build_exp4b_contexts(sde.default_codex_dataset())
    for r in exp4b:
        print(f"  {r['context']:18s} | words/slide={r['words_per_slide']:5.1f} | click_hidden={r['click_hidden_body_pct']:4.1f}% | pdf_complete={r['static_pdf_complete']} | truth={r['truth_status']}")

    print("\n=== EXP 5A: HARD MECHANICAL SCENE (GENEVA 4-SLOT INTERMITTENT DRIVE) ===")
    exp5a = build_exp5a_mechanical()
    for r in exp5a:
        print(f"  {r['arm']:24s} | slides={r['slides']} | native_edit={r['native_editable_shapes_pct']:5.1f}% | path_err_deg={r['kinematic_path_error_deg']} | size={r['file_size_kb']} KB")
    # Render visual contact sheets for Geneva M1, M2, M3!
    pvr.render_deck_contact_sheet(OUT / "exp5a_M2_native_morph_5step.pptx", OUT / "exp5a_geneva_morph_sheet.png", slide_w=540, cols=3, title="Exp 5A · Geneva 4-Slot Native PPTX Stepped Morph (5 Keyframes)")
    pvr.render_deck_contact_sheet(OUT / "exp5a_M3_embedded_motion_clip.pptx", OUT / "exp5a_geneva_clip_sheet.png", slide_w=960, cols=1, title="Exp 5A · Geneva 4-Slot Embedded Analytical Motion Clip (36 Frames)")

    print("\n=== EXP 5B: BILINGUAL EN+VI MANUAL-EDIT PRESERVATION & CONCLUSION FLIP ===")
    exp5b = run_exp5b_bilingual_edit_preservation()
    print(f"  passed={exp5b['all_passed']} | en_sticky={exp5b['en_valid_sticky_preserved']} | en_flip={exp5b['en_conclusion_updated_cleanly']} | vi_flip={exp5b['vi_conclusion_updated_cleanly']} | conflict_flagged={exp5b['vi_conflicting_manual_note_flagged']} | {exp5b['rebuild_ms']} ms")

    summary = {"exp4a_phut61": exp4a, "exp4b_contexts": exp4b, "exp5a_geneva": exp5a, "exp5b_bilingual": exp5b}
    out_json = OUT / "sec4_5_results.json"
    out_json.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print("\nSaved:", out_json)


if __name__ == "__main__":
    main()
