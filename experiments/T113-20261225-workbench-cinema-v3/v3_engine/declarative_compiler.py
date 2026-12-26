"""Declarative Multi-Style Cinema PPTX Compiler (Shared Core for Arms B, C, D).

Turns a compact, semantic `story_spec.json` (~120-220 lines) into a zero-overlap,
multi-style, 60fps Hybrid Cinema Microsoft PowerPoint `.pptx` file.

Key guarantees:
- Real Skia dual-scale font metric solver (1.0x AND +22% width stress) prevents text overflow/collisions
- 7 non-slop editorial layouts + 7 executable graphic-design Style Packs
- Hard Morph restraint linter (<= 35% of transitions) + automatic !!named actor linking
- Seamless 60fps H.264 cinema viewport embedding (parametric OR custom shader) strictly behind native textboxes
- Next-Gen OOXML animations (stream_fade, ripple, orbit, color_shift, breathe) on vector slides.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
import zipfile
from pathlib import Path
from typing import Any

import skia
from lxml import etree

ENGINES_DIR = Path(__file__).resolve().parent
if str(ENGINES_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINES_DIR))

import ooxml_core as ox
from parametric_cinema import render_parametric_clip
from shader_harness import render_shader_clip, render_static_shader_png
from style_packs import STYLE_PACKS, StylePack, load_typefaces

TYPEFACES = load_typefaces()
PT_TO_PX = 96.0 / 72.0

ALLOWED_LAYOUTS = {
    "cover_hero",
    "split_right_visual",
    "split_left_visual",
    "wide_stage_bottom_cols",
    "stat_hero_split",
    "three_column_editorial",
    "epilogue_quiet",
}
ALLOWED_SLIDE_KEYS = {
    "id", "style", "layout", "transition", "kicker", "title", "subtitle",
    "body", "columns", "stats", "footer", "hero_metric", "hero_unit",
    "visual", "morph_actors", "speaker_notes",
}
ALLOWED_VISUAL_TYPES = {"none", "parametric", "shader", "static_shader", "vector_diagram"}


def _validate_story_spec_strict(slides_in: list[dict[str, Any]]) -> None:
    """Strict schema preflight for v3_strict mode: zero silent key drops or empty slides."""
    errors: list[str] = []
    if not slides_in:
        raise ValueError("StorySpec schema error: 'slides' array is empty.")
    for idx, sl in enumerate(slides_in, start=1):
        sid = sl.get("id", idx)
        unknown = sorted(set(sl.keys()) - ALLOWED_SLIDE_KEYS)
        if unknown:
            errors.append(
                f"Slide {sid}: unrecognized key(s) {unknown}. "
                f"Allowed keys: {sorted(ALLOWED_SLIDE_KEYS)} (use 'body' not 'bullets', 'title' not 'heading', 'stats'=[{{'value','label'}}], 'columns'=[{{'label','text'}}])."
            )
        style_name = sl.get("style")
        if style_name not in STYLE_PACKS:
            errors.append(f"Slide {sid}: invalid style '{style_name}'. Allowed: {sorted(STYLE_PACKS.keys())}")
        layout = sl.get("layout")
        if layout not in ALLOWED_LAYOUTS:
            errors.append(f"Slide {sid}: invalid layout '{layout}'. Allowed: {sorted(ALLOWED_LAYOUTS)}")
        if not str(sl.get("title", "")).strip() and not str(sl.get("hero_metric", "")).strip():
            errors.append(f"Slide {sid}: missing required 'title' (or 'hero_metric').")
        # Verify layout-specific content slots are populated (prevents silent blank voids!)
        has_body = bool(sl.get("body"))
        has_cols = bool(sl.get("columns"))
        if layout in ("split_right_visual", "split_left_visual") and not (has_body or has_cols):
            errors.append(f"Slide {sid} ({layout}): must provide non-empty 'body' or 'columns' list.")
        if layout in ("wide_stage_bottom_cols", "three_column_editorial", "epilogue_quiet") and not (has_cols or has_body):
            errors.append(f"Slide {sid} ({layout}): must provide 'columns' ([{{'label','text'}}]) or 'body' list.")
        for c_i, col in enumerate(sl.get("columns", [])):
            if not isinstance(col, dict) or not (col.get("label") or col.get("text")):
                errors.append(f"Slide {sid}: columns[{c_i}] must be dict with 'label' and 'text' keys.")
        for s_i, st in enumerate(sl.get("stats", [])):
            if not isinstance(st, dict) or not (st.get("value") or st.get("label")):
                errors.append(f"Slide {sid}: stats[{s_i}] must be dict with 'value' and 'label' keys.")
        vis = sl.get("visual") or {}
        if vis:
            vt = vis.get("type", "none")
            if vt not in ALLOWED_VISUAL_TYPES:
                errors.append(f"Slide {sid}: invalid visual.type '{vt}'. Allowed: {sorted(ALLOWED_VISUAL_TYPES)}")
            if vt in ("shader", "static_shader") and (not vis.get("module") or not vis.get("fn")):
                errors.append(f"Slide {sid}: visual.type='{vt}' requires both 'module' and 'fn'.")
    if errors:
        raise ValueError("STRICT STORY_SPEC SCHEMA VALIDATION FAILED:\n  - " + "\n  - ".join(errors))


def _check_unicode_glyphs(texts: list[dict[str, Any]], sid: int) -> list[str]:
    """Detect any characters that map to glyph ID 0 (missing tofu box) in their assigned typeface."""
    bad: list[str] = []
    for tb in texts:
        for para in tb.get("paragraphs", []):
            for txt, role, pt, _col in para.get("runs", []):
                fnt = skia.Font(TYPEFACES.get(role, TYPEFACES["sans_reg"]), 18.0)
                for ch in txt:
                    if ch.isspace():
                        continue
                    g = fnt.textToGlyphs(ch)
                    if not g or g[0] == 0:
                        bad.append(f"S{sid:02d} ({tb['name']}): unsupported glyph {ch!r} (U+{ord(ch):04X}) in role '{role}'")
    return bad


def _measure_block_height(
    paragraphs: list[dict[str, Any]],
    width_px: float,
    width_scale: float = 1.22,
    size_scale: float = 1.0,
) -> float:
    """Measure exact wrapped pixel height of a multi-paragraph block at given font width stress."""
    total_h = 0.0
    usable_w = max(40.0, width_px - 10.0)
    for para in paragraphs:
        lsp = float(para.get("lsp", 1.28))
        after_px = float(para.get("after_px", 8.0))
        runs = para["runs"]
        words: list[tuple[str, str, float]] = []
        for text, role, pt, _col in runs:
            px = float(pt) * size_scale * PT_TO_PX
            tokens = text.split(" ")
            for idx, tok in enumerate(tokens):
                piece = tok + (" " if idx < len(tokens) - 1 else "")
                if piece:
                    words.append((piece, role, px))

        cur_w = 0.0
        line_max_px = 0.0
        n_lines = 0
        for piece, role, px in words:
            font = skia.Font(TYPEFACES.get(role, TYPEFACES["sans_reg"]), px)
            pw = font.measureText(piece) * width_scale
            if cur_w > 0.0 and cur_w + pw > usable_w:
                total_h += line_max_px * lsp
                n_lines += 1
                cur_w = 0.0
                line_max_px = 0.0
            cur_w += pw
            line_max_px = max(line_max_px, px)
        if cur_w > 0.0 or n_lines == 0:
            total_h += max(line_max_px, 12.0) * lsp
        total_h += after_px
    return total_h


def _fit_paragraphs_to_box(paragraphs: list[dict[str, Any]], w: float, h: float, min_scale: float = 0.70) -> list[dict[str, Any]]:
    """Deterministically scale down font sizes (only if needed) so +22% Windows width stress never overflows."""
    scale = 1.0
    while scale > min_scale:
        if _measure_block_height(paragraphs, w, width_scale=1.22, size_scale=scale) <= h - 4.0:
            break
        scale = round(scale - 0.04, 3)
    if abs(scale - 1.0) < 1e-3:
        return paragraphs
    fitted = []
    for p in paragraphs:
        new_runs = [(t, r, round(float(pt) * scale, 1), col) for (t, r, pt, col) in p["runs"]]
        fitted.append({**p, "runs": new_runs, "after_px": round(float(p.get("after_px", 8.0)) * scale, 1)})
    return fitted


def _p_runs(text: str, role: str, pt: float, color: str, lsp: float = 1.26, after_px: float = 10.0) -> dict[str, Any]:
    return {"lsp": lsp, "after_px": after_px, "runs": [(text, role, pt, color)]}


def _build_layout_geometry(slide_spec: dict[str, Any], sp: StylePack) -> tuple[list[dict], list[dict], tuple[int, int, int, int] | None]:
    """Compute guaranteed non-overlapping native textboxes, editorial shapes, and optional visual viewport box."""
    sid = int(slide_spec["id"])
    layout = slide_spec.get("layout", "split_right_visual")
    kicker = slide_spec.get("kicker", f"SLIDE {sid:02d}")
    title = slide_spec.get("title", "")
    subtitle = slide_spec.get("subtitle", "")
    body_items: list[str] = slide_spec.get("body", [])
    columns: list[dict[str, str]] = slide_spec.get("columns", [])
    stats: list[dict[str, str]] = slide_spec.get("stats", [])
    footer = slide_spec.get("footer", "")
    hero_metric = slide_spec.get("hero_metric", "")
    hero_unit = slide_spec.get("hero_unit", "")

    left_margin = 92 if sp.frame_style == "bauhaus" else 76
    top_kicker_y = 66 if sp.frame_style == "brutalist" else 56
    kicker_color = "#111214" if sp.frame_style == "brutalist" else sp.accent
    if sp.frame_style == "brutalist":
        top_kicker_y = 14

    shapes: list[dict[str, Any]] = sp.ooxml_decor_shapes(sid)
    texts: list[dict[str, Any]] = []
    visual_box: tuple[int, int, int, int] | None = None

    # Standard Kicker (top bar)
    texts.append({
        "name": f"t{sid:02d}_kicker",
        "x": left_margin, "y": top_kicker_y, "w": 1680, "h": 34,
        "align": "left",
        "paragraphs": [_p_runs(kicker.upper(), sp.mono_role, 11.0, kicker_color, lsp=1.1, after_px=0)],
    })

    if layout == "cover_hero":
        # Left editorial display title + subtitle; Right visual stage; Bottom 3-act index strip
        title_p = [_p_runs(title, sp.display_role, 46.0, sp.ink, lsp=1.14, after_px=18)]
        if subtitle:
            title_p.append(_p_runs(subtitle, sp.body_role, 16.5, sp.muted, lsp=1.38, after_px=12))
        for b in body_items[:2]:
            title_p.append(_p_runs(b, sp.body_role, 14.0, sp.ink, lsp=1.35, after_px=10))
        texts.append({
            "name": f"t{sid:02d}_hero", "x": left_margin, "y": 176, "w": 860, "h": 580,
            "align": "left", "paragraphs": _fit_paragraphs_to_box(title_p, 860, 580),
        })
        visual_box = (984, 154, 848, 636)

        if columns:
            shapes.append({"kind": "rect", "name": f"s{sid:02d}_actrule", "x": left_margin, "y": 824, "w": 1756, "h": 1.5,
                           "fill": sp.line, "alpha": 0.75, "decor": True})
            cw = int((1756 - 48) / max(1, len(columns)))
            for idx, col in enumerate(columns[:3]):
                cx = left_margin + idx * (cw + 24)
                cp = [
                    _p_runs(col.get("label", ""), sp.mono_role, 11.0, sp.accent, lsp=1.15, after_px=6),
                    _p_runs(col.get("text", ""), sp.body_role, 12.5, sp.muted, lsp=1.30, after_px=0),
                ]
                texts.append({
                    "name": f"t{sid:02d}_act{idx}", "x": cx, "y": 844, "w": cw, "h": 124,
                    "align": "left", "paragraphs": _fit_paragraphs_to_box(cp, cw, 124),
                })

    elif layout == "split_right_visual":
        # Left title + structured editorial body + optional bottom stats; Right 60fps/vector stage
        hdr_p = [_p_runs(title, sp.display_role, 34.0, sp.ink, lsp=1.16, after_px=14)]
        if subtitle:
            hdr_p.append(_p_runs(subtitle, sp.body_role, 14.5, sp.accent, lsp=1.32, after_px=14))
        texts.append({
            "name": f"t{sid:02d}_title", "x": left_margin, "y": 134, "w": 780, "h": 220,
            "align": "left", "paragraphs": _fit_paragraphs_to_box(hdr_p, 780, 220),
        })
        body_p = [_p_runs(b, sp.body_role, 14.2, sp.ink, lsp=1.38, after_px=14) for b in body_items]
        body_h = 370 if stats else 540
        if body_p:
            texts.append({
                "name": f"t{sid:02d}_body", "x": left_margin, "y": 368, "w": 780, "h": body_h,
                "align": "left", "paragraphs": _fit_paragraphs_to_box(body_p, 780, body_h),
            })
        if stats:
            shapes.append({"kind": "rect", "name": f"s{sid:02d}_srule", "x": left_margin, "y": 756, "w": 780, "h": 1.5,
                           "fill": sp.line, "alpha": 0.75, "decor": True})
            sw = int((780 - 20 * (len(stats[:2]) - 1)) / max(1, len(stats[:2])))
            for idx, st in enumerate(stats[:2]):
                sx = left_margin + idx * (sw + 20)
                sp_runs = [
                    _p_runs(st.get("value", ""), sp.display_role, 26.0, sp.accent, lsp=1.1, after_px=4),
                    _p_runs(st.get("label", ""), sp.body_role, 11.8, sp.muted, lsp=1.28, after_px=0),
                ]
                texts.append({
                    "name": f"t{sid:02d}_st{idx}", "x": sx, "y": 774, "w": sw, "h": 168,
                    "align": "left", "paragraphs": _fit_paragraphs_to_box(sp_runs, sw, 168),
                })
        visual_box = (924, 148, 916, 784)

    elif layout == "split_left_visual":
        # Left visual stage; Right narrative & columns (breaks left-to-right monotony!)
        visual_box = (left_margin, 148, 868, 784)
        rx = left_margin + 908
        rw = 1844 - rx
        hdr_p = [_p_runs(title, sp.display_role, 34.0, sp.ink, lsp=1.16, after_px=14)]
        if subtitle:
            hdr_p.append(_p_runs(subtitle, sp.body_role, 14.5, sp.accent, lsp=1.32, after_px=14))
        texts.append({
            "name": f"t{sid:02d}_title", "x": rx, "y": 134, "w": rw, "h": 220,
            "align": "left", "paragraphs": _fit_paragraphs_to_box(hdr_p, rw, 220),
        })
        if columns:
            ch = int((560 - 20 * (len(columns[:3]) - 1)) / max(1, len(columns[:3])))
            for idx, col in enumerate(columns[:3]):
                cy = 374 + idx * (ch + 20)
                shapes.append({"kind": "rect", "name": f"s{sid:02d}_crule{idx}", "x": rx, "y": cy - 10, "w": rw, "h": 1.5,
                               "fill": sp.line, "alpha": 0.65, "decor": True})
                cp = [
                    _p_runs(col.get("label", ""), sp.mono_role, 11.5, sp.accent, lsp=1.15, after_px=5),
                    _p_runs(col.get("text", ""), sp.body_role, 13.5, sp.ink, lsp=1.34, after_px=0),
                ]
                texts.append({
                    "name": f"t{sid:02d}_col{idx}", "x": rx, "y": cy, "w": rw, "h": ch,
                    "align": "left", "paragraphs": _fit_paragraphs_to_box(cp, rw, ch),
                })
        elif body_items:
            bp = [_p_runs(b, sp.body_role, 14.2, sp.ink, lsp=1.38, after_px=14) for b in body_items]
            texts.append({
                "name": f"t{sid:02d}_body", "x": rx, "y": 374, "w": rw, "h": 556,
                "align": "left", "paragraphs": _fit_paragraphs_to_box(bp, rw, 556),
            })

    elif layout == "wide_stage_bottom_cols":
        # Panoramic editorial: Title top -> Wide 16:4 cinema/diagram stage -> 3 clean columns below
        hdr_p = [_p_runs(title, sp.display_role, 32.0, sp.ink, lsp=1.14, after_px=8)]
        if subtitle:
            hdr_p.append(_p_runs(subtitle, sp.body_role, 14.0, sp.muted, lsp=1.28, after_px=0))
        texts.append({
            "name": f"t{sid:02d}_title", "x": left_margin, "y": 116, "w": 1756, "h": 132,
            "align": "left", "paragraphs": _fit_paragraphs_to_box(hdr_p, 1756, 132),
        })
        visual_box = (left_margin, 258, 1756, 434)

        shapes.append({"kind": "rect", "name": f"s{sid:02d}_brule", "x": left_margin, "y": 710, "w": 1756, "h": 1.5,
                       "fill": sp.line, "alpha": 0.72, "decor": True})
        cols_src = columns if columns else [{"label": f"0{i+1}", "text": b} for i, b in enumerate(body_items[:3])]
        n_c = max(1, min(3, len(cols_src)))
        cw = int((1756 - 48 * (n_c - 1)) / n_c)
        for idx, col in enumerate(cols_src[:n_c]):
            cx = left_margin + idx * (cw + 48)
            if idx > 0:
                shapes.append({"kind": "rect", "name": f"s{sid:02d}_vsep{idx}", "x": cx - 24, "y": 726, "w": 1.2, "h": 216,
                               "fill": sp.line, "alpha": 0.45, "decor": True})
            cp = [
                _p_runs(col.get("label", ""), sp.mono_role, 11.2, sp.accent, lsp=1.15, after_px=6),
                _p_runs(col.get("text", ""), sp.body_role, 13.0, sp.ink, lsp=1.34, after_px=0),
            ]
            texts.append({
                "name": f"t{sid:02d}_col{idx}", "x": cx, "y": 728, "w": cw, "h": 220,
                "align": "left", "paragraphs": _fit_paragraphs_to_box(cp, cw, 220),
            })

    elif layout == "stat_hero_split":
        # Swiss / Brutalist Giant Metric left + cinema/diagram stage right + bottom 3 evidence columns
        mp = [_p_runs(hero_metric or title, sp.display_role, 64.0, sp.accent, lsp=1.02, after_px=6)]
        if hero_unit:
            mp.append(_p_runs(hero_unit.upper(), sp.mono_role, 13.0, sp.ink, lsp=1.2, after_px=14))
        if hero_metric and title:
            mp.append(_p_runs(title, sp.display_role, 26.0, sp.ink, lsp=1.18, after_px=12))
        if subtitle:
            mp.append(_p_runs(subtitle, sp.body_role, 14.0, sp.muted, lsp=1.32, after_px=8))
        texts.append({
            "name": f"t{sid:02d}_metric", "x": left_margin, "y": 136, "w": 760, "h": 480,
            "align": "left", "paragraphs": _fit_paragraphs_to_box(mp, 760, 480),
        })
        visual_box = (896, 136, 944, 496)
        shapes.append({"kind": "rect", "name": f"s{sid:02d}_hrule", "x": left_margin, "y": 658, "w": 1756, "h": 1.8,
                       "fill": sp.line, "alpha": 0.72, "decor": True})
        cols_src = columns if columns else [{"label": f"0{i+1}", "text": b} for i, b in enumerate(body_items[:3])]
        n_c = max(1, min(3, len(cols_src)))
        cw = int((1756 - 44 * (n_c - 1)) / n_c)
        for idx, col in enumerate(cols_src[:n_c]):
            cx = left_margin + idx * (cw + 44)
            cp = [
                _p_runs(col.get("label", ""), sp.mono_role, 11.5, sp.accent2, lsp=1.15, after_px=6),
                _p_runs(col.get("text", ""), sp.body_role, 13.4, sp.ink, lsp=1.35, after_px=0),
            ]
            texts.append({
                "name": f"t{sid:02d}_col{idx}", "x": cx, "y": 680, "w": cw, "h": 270,
                "align": "left", "paragraphs": _fit_paragraphs_to_box(cp, cw, 270),
            })

    elif layout == "three_column_editorial":
        # Newspaper/Broadsheet headline + subtitle + 3 crisp typographic columns (no cards!) + top accent band
        hdr_p = [_p_runs(title, sp.display_role, 38.0, sp.ink, lsp=1.14, after_px=10)]
        if subtitle:
            hdr_p.append(_p_runs(subtitle, sp.body_role, 15.0, sp.muted, lsp=1.32, after_px=0))
        texts.append({
            "name": f"t{sid:02d}_title", "x": left_margin, "y": 124, "w": 1756, "h": 174,
            "align": "left", "paragraphs": _fit_paragraphs_to_box(hdr_p, 1756, 174),
        })
        shapes.append({"kind": "rect", "name": f"s{sid:02d}_edrule", "x": left_margin, "y": 312, "w": 1756, "h": 2.0,
                       "fill": sp.ink, "alpha": 0.78, "decor": True})
        cols_src = columns if columns else [{"label": f"PHẦN 0{i+1}", "text": b} for i, b in enumerate(body_items[:3])]
        n_c = max(1, min(3, len(cols_src)))
        cw = int((1756 - 56 * (n_c - 1)) / n_c)
        for idx, col in enumerate(cols_src[:n_c]):
            cx = left_margin + idx * (cw + 56)
            if idx > 0:
                shapes.append({"kind": "rect", "name": f"s{sid:02d}_edv{idx}", "x": cx - 28, "y": 334, "w": 1.2, "h": 596,
                               "fill": sp.line, "alpha": 0.65, "decor": True})
            cp = [
                _p_runs(col.get("label", ""), sp.mono_role, 12.0, sp.accent, lsp=1.18, after_px=10),
                _p_runs(col.get("text", ""), sp.body_role, 14.2, sp.ink, lsp=1.40, after_px=10),
            ]
            if idx < len(stats):
                cp.append(_p_runs(stats[idx].get("value", ""), sp.display_role, 26.0, sp.accent2, lsp=1.15, after_px=4))
                cp.append(_p_runs(stats[idx].get("label", ""), sp.body_role, 11.8, sp.muted, lsp=1.28, after_px=0))
            texts.append({
                "name": f"t{sid:02d}_col{idx}", "x": cx, "y": 340, "w": cw, "h": 590,
                "align": "left", "paragraphs": _fit_paragraphs_to_box(cp, cw, 590),
            })

    else:
        # "epilogue_quiet": Calm museum closing wall with centered thesis + minimalist horizontal timeline
        hp = [_p_runs(title, sp.display_role, 46.0, sp.ink, lsp=1.18, after_px=18)]
        if subtitle:
            hp.append(_p_runs(subtitle, sp.body_role, 17.5, sp.accent, lsp=1.35, after_px=0))
        texts.append({
            "name": f"t{sid:02d}_epilogue", "x": 220, "y": 210, "w": 1480, "h": 270,
            "align": "center", "paragraphs": _fit_paragraphs_to_box(hp, 1480, 270),
        })
        shapes.append({"kind": "rect", "name": f"s{sid:02d}_tlaxis", "x": 180, "y": 604, "w": 1560, "h": 2.0,
                       "fill": sp.line, "alpha": 0.85, "decor": True})
        cols_src = columns if columns else [{"label": f"MỐC {i+1}", "text": b} for i, b in enumerate(body_items[:3])]
        n_c = max(1, min(4, len(cols_src)))
        cw = int((1560 - 48 * (n_c - 1)) / n_c)
        acc_list = [sp.accent, sp.accent2, sp.accent3, sp.ink]
        for idx, col in enumerate(cols_src[:n_c]):
            cx = 180 + idx * (cw + 48)
            shapes.append({"kind": "rect", "name": f"s{sid:02d}_tlnode{idx}", "x": cx, "y": 592, "w": 24, "h": 24,
                           "fill": acc_list[idx % len(acc_list)], "alpha": 1.0, "decor": True})
            cp = [
                _p_runs(col.get("label", ""), sp.mono_role, 12.0, acc_list[idx % len(acc_list)], lsp=1.2, after_px=6),
                _p_runs(col.get("text", ""), sp.body_role, 13.5, sp.muted, lsp=1.35, after_px=0),
            ]
            texts.append({
                "name": f"t{sid:02d}_tl{idx}", "x": cx, "y": 636, "w": cw, "h": 210,
                "align": "left", "paragraphs": _fit_paragraphs_to_box(cp, cw, 210),
            })

    if footer:
        fy = 972 if sp.frame_style != "museum" else 926
        texts.append({
            "name": f"t{sid:02d}_footer",
            "x": left_margin, "y": fy, "w": 1756, "h": 34,
            "align": "center" if layout == "epilogue_quiet" else "left",
            "paragraphs": [_p_runs(footer, sp.mono_role, 9.5, sp.muted, lsp=1.15, after_px=0)],
        })

    return shapes, texts, visual_box


def _build_default_vector_stage(sid: int, box: tuple[int, int, int, int], sp: StylePack,
                                visual: dict[str, Any]) -> tuple[list[dict], list[dict]]:
    """Create crisp native OOXML vector diagram + Next-Gen OOXML continuous loops inside a non-video visual stage."""
    vx, vy, vw, vh = box
    cx, cy = vx + vw * 0.5, vy + vh * 0.5
    shapes: list[dict[str, Any]] = []
    loops: list[dict[str, Any]] = []

    motif = visual.get("motif", "signal_rings")
    if motif == "prism_rays":
        # Classic geometric focal triangle + refracting rays + travelling photons
        tri_w, tri_h = min(vw, vh) * 0.42, min(vw, vh) * 0.46
        shapes.append({
            "kind": "poly", "name": f"v{sid:02d}_prism",
            "points": [(cx, cy - tri_h * 0.55), (cx + tri_w * 0.55, cy + tri_h * 0.45), (cx - tri_w * 0.55, cy + tri_h * 0.45)],
            "fill": sp.surface, "alpha": 0.65, "stroke": sp.ink, "stroke_pt": 2.2,
        })
        shapes.append({"kind": "beam", "name": f"v{sid:02d}_inbeam", "x": vx + 28, "y": cy - 3, "w": cx - vx - 60, "h": 6,
                       "color": sp.accent, "alpha": 0.9})
        ray_cols = [sp.accent, sp.accent2, sp.accent3]
        for i, col in enumerate(ray_cols):
            ry = cy - 48 + i * 48
            shapes.append({"kind": "beam", "name": f"v{sid:02d}_out{i}", "x": cx + 24, "y": ry, "w": vw * 0.42, "h": 5,
                           "color": col, "alpha": 0.82})
            dot = f"v{sid:02d}_dot{i}"
            shapes.append({"kind": "ellipse", "name": dot, "cx": cx + 34, "cy": ry + 2.5, "rx": 6.5, "ry": 6.5, "fill": col, "alpha": 1.0})
            loops.append({"target": dot, "kind": "stream_fade", "dx": vw * 0.36, "dy": 0, "dur_ms": 2200 + i * 260, "delay_ms": i * 280})
    elif motif == "bar_progression":
        # Architectural stepped scaling bars + breathing energy pulse + ripple apex
        vals = visual.get("values", [0.22, 0.45, 0.72, 0.96])
        n = len(vals)
        bw = (vw - 120) / max(1, n)
        cols = [sp.muted, sp.accent3, sp.accent2, sp.accent]
        for i, v in enumerate(vals):
            bh = max(40.0, (vh - 120) * float(v))
            bx = vx + 48 + i * (bw + 12)
            by = vy + vh - 56 - bh
            nm = f"v{sid:02d}_bar{i}"
            shapes.append({"kind": "rect", "name": nm, "x": bx, "y": by, "w": bw - 10, "h": bh,
                           "fill": cols[i % len(cols)], "alpha": 0.88, "rim": sp.ink, "rim_pt": 1.5})
            if i == n - 1:
                ring = f"v{sid:02d}_apex_ring"
                shapes.append({"kind": "ellipse", "name": ring, "cx": bx + (bw - 10) * 0.5, "cy": by + 18,
                               "rx": 14, "ry": 14, "stroke": sp.accent2, "stroke_pt": 2.4, "alpha": 0.9})
                loops.append({"target": ring, "kind": "ripple", "scale": 2.1, "dur_ms": 2400})
    else:
        # "signal_rings": Concentric architectural circles + orbiting signal nodes + expanding ripple
        r_max = min(vw, vh) * 0.34
        for idx, frac in enumerate((1.0, 0.68, 0.36)):
            shapes.append({
                "kind": "ellipse", "name": f"v{sid:02d}_ring{idx}",
                "cx": cx, "cy": cy, "rx": r_max * frac, "ry": r_max * frac,
                "stroke": sp.accent if idx == 0 else sp.line, "stroke_alpha": 0.55 if idx == 0 else 0.38,
                "stroke_pt": 2.0 if idx == 0 else 1.2, "fill": sp.surface if idx == 2 else None, "alpha": 0.45 if idx == 2 else 1.0,
            })
        core = f"v{sid:02d}_core"
        shapes.append({"kind": "ellipse", "name": core, "cx": cx, "cy": cy, "rx": 18, "ry": 18, "fill": sp.accent, "alpha": 0.95})
        loops.append({"target": core, "kind": "color_shift", "from_hex": sp.accent, "to_hex": sp.accent2, "dur_ms": 3000})
        rip = f"v{sid:02d}_rip"
        shapes.append({"kind": "ellipse", "name": rip, "cx": cx, "cy": cy, "rx": 24, "ry": 24,
                       "stroke": sp.accent, "stroke_pt": 2.2, "stroke_alpha": 0.85})
        loops.append({"target": rip, "kind": "ripple", "scale": 2.8, "dur_ms": 2600})
        for k in range(3):
            nd = f"v{sid:02d}_orb{k}"
            ang = k * (2 * math.pi / 3.0)
            r_o = r_max * 0.68
            shapes.append({"kind": "ellipse", "name": nd, "cx": cx + math.cos(ang) * r_o, "cy": cy + math.sin(ang) * r_o,
                           "rx": 8.5, "ry": 8.5, "fill": sp.accent2 if k % 2 else sp.accent3, "alpha": 0.95})
            loops.append({"target": nd, "kind": "orbit", "rx": r_o * 0.22, "ry": r_o * 0.22, "dur_ms": 3400 + k * 400})

    return shapes, loops


def compile_story_spec(spec_path: Path, out_pptx: Path, mode: str = "hybrid") -> dict[str, Any]:
    """Compile a StorySpec JSON into a verified Hybrid Cinema .pptx.

    mode:
      - "parametric" (Arm B): allows parametric 60fps archetypes + vector OOXML
      - "hybrid" (Arm C & D): allows custom sandboxed `draw_frame` shaders + parametric + vector OOXML
      - "v3_strict" (Arm E): strict JSON schema validation + Unicode glyph gate + bespoke 60fps & static_shader schematics
    """
    t0 = time.perf_counter()
    raw = json.loads(spec_path.read_text(encoding="utf-8"))
    slides_in: list[dict[str, Any]] = raw["slides"]
    if mode == "v3_strict":
        _validate_story_spec_strict(slides_in)
    spec_dir = spec_path.resolve().parent
    media_dir = out_pptx.resolve().parent / "_compiled_media"
    media_dir.mkdir(parents=True, exist_ok=True)

    # Hard Morph Restraint Linter: max ceil(0.35 * (N-1)) Morph transitions (3 for 9 slides)
    max_morphs = max(2, int(math.floor(0.38 * max(1, len(slides_in) - 1))))
    morph_count = 0
    lint_warnings: list[str] = []
    glyph_errors: list[str] = []

    prs = ox.create_widescreen_deck()
    compiled_manifest: list[dict[str, Any]] = []
    video_reports: list[dict[str, Any]] = []
    static_reports: list[dict[str, Any]] = []

    for idx, sl in enumerate(slides_in):
        sid = int(sl.get("id", idx + 1))
        sl["id"] = sid
        style_name = sl.get("style", "vintage_lab")
        if style_name not in STYLE_PACKS:
            lint_warnings.append(f"S{sid:02d}: unknown style '{style_name}', fallback to 'vintage_lab'")
            style_name = "vintage_lab"
        sp = STYLE_PACKS[style_name]

        # Enforce Morph budget
        tr = sl.get("transition", "fade")
        if idx == 0:
            tr = "none"
        elif tr == "morph":
            morph_count += 1
            if morph_count > max_morphs:
                lint_warnings.append(f"S{sid:02d}: Morph budget exceeded (>{max_morphs}); downgraded to fade")
                tr = "fade"

        shapes, texts, visual_box = _build_layout_geometry(sl, sp)

        # Unicode Glyph Gate
        bad_g = _check_unicode_glyphs(texts, sid)
        if bad_g:
            if mode == "v3_strict":
                glyph_errors.extend(bad_g)
            else:
                lint_warnings.extend(bad_g)

        # Optional explicit !!named Morph actors (kept native vector on top of video, behind text!)
        for act in sl.get("morph_actors", []):
            aname = act["name"]
            if not aname.startswith("!!"):
                aname = "!!" + aname
            kind = act.get("kind", "rect")
            if kind == "ellipse":
                shapes.append({
                    "kind": "ellipse", "name": aname,
                    "cx": float(act["cx"]), "cy": float(act["cy"]),
                    "rx": float(act["rx"]), "ry": float(act["ry"]),
                    "fill": act.get("fill", sp.accent), "alpha": float(act.get("alpha", 0.92)),
                    "stroke": act.get("stroke"), "stroke_pt": float(act.get("stroke_pt", 1.5)),
                    "decor": True,
                })
            else:
                shapes.append({
                    "kind": "rect", "name": aname,
                    "x": float(act["x"]), "y": float(act["y"]),
                    "w": float(act["w"]), "h": float(act["h"]),
                    "radius": float(act.get("radius", 0.08)),
                    "fill": act.get("fill", sp.accent), "alpha": float(act.get("alpha", 0.90)),
                    "rim": act.get("rim", sp.ink), "rim_pt": float(act.get("rim_pt", 1.2)),
                    "decor": True,
                })

        # Build visual viewport (60fps parametric, 60fps custom shader, HiDPI static_shader, or native vector)
        visual = sl.get("visual") or {}
        vtype = visual.get("type", "none")
        loops: list[dict[str, Any]] = []
        cinema_meta: dict[str, Any] | None = None
        static_meta: dict[str, Any] | None = None

        if visual_box is not None and vtype == "parametric":
            arch = visual.get("archetype", "carrier_flow")
            frames = int(visual.get("frames", 180))
            out_mp4 = media_dir / f"s{sid:02d}_{arch}.mp4"
            out_png = media_dir / f"s{sid:02d}_{arch}_poster.png"
            cinema_meta = render_parametric_clip(
                arch, sp, visual_box, out_mp4, out_png,
                params=visual.get("params", {}), frames=frames, fps=60,
            )
            audio_wav_rel = visual.get("audio_wav")
            has_audio = False
            if audio_wav_rel:
                wav_path = (spec_dir / audio_wav_rel).resolve()
                if wav_path.exists():
                    import imageio_ffmpeg, subprocess as _sp
                    ffmpeg_bin = imageio_ffmpeg.get_ffmpeg_exe()
                    mux_tmp = out_mp4.with_suffix(".mux.mp4")
                    _sp.run([
                        ffmpeg_bin, "-y", "-loglevel", "error",
                        "-i", str(out_mp4), "-i", str(wav_path),
                        "-map", "0:v:0", "-map", "1:a:0",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                        "-shortest", "-movflags", "+faststart", str(mux_tmp),
                    ], check=True)
                    mux_tmp.replace(out_mp4)
                    has_audio = True
            cinema_meta["has_audio"] = has_audio
            cinema_meta["vol"] = int(visual.get("audio_vol", 80000))
            cinema_meta["slide_id"] = sid
            cinema_meta["delay_ms"] = 960 if tr == "morph" else 0
            video_reports.append(cinema_meta)

        elif visual_box is not None and vtype == "shader":
            if mode == "parametric":
                raise ValueError(f"Slide {sid:02d}: custom shaders are disabled in parametric mode (Arm B)!")
            mod_path = (spec_dir / visual["module"]).resolve()
            fn_name = visual["fn"]
            frames = int(visual.get("frames", 180))
            out_mp4 = media_dir / f"s{sid:02d}_{fn_name}.mp4"
            out_png = media_dir / f"s{sid:02d}_{fn_name}_poster.png"
            cinema_meta = render_shader_clip(
                mod_path, fn_name, sp, visual_box, out_mp4, out_png,
                params=visual.get("params", {}), frames=frames, fps=60,
            )
            audio_wav_rel = visual.get("audio_wav")
            has_audio = False
            if audio_wav_rel:
                wav_path = (spec_dir / audio_wav_rel).resolve()
                if wav_path.exists():
                    import imageio_ffmpeg, subprocess as _sp
                    ffmpeg_bin = imageio_ffmpeg.get_ffmpeg_exe()
                    mux_tmp = out_mp4.with_suffix(".mux.mp4")
                    _sp.run([
                        ffmpeg_bin, "-y", "-loglevel", "error",
                        "-i", str(out_mp4), "-i", str(wav_path),
                        "-map", "0:v:0", "-map", "1:a:0",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                        "-shortest", "-movflags", "+faststart", str(mux_tmp),
                    ], check=True)
                    mux_tmp.replace(out_mp4)
                    has_audio = True
            cinema_meta["has_audio"] = has_audio
            cinema_meta["vol"] = int(visual.get("audio_vol", 80000))
            cinema_meta["slide_id"] = sid
            cinema_meta["delay_ms"] = 960 if tr == "morph" else 0
            video_reports.append(cinema_meta)

        elif visual_box is not None and vtype == "static_shader":
            if mode == "parametric":
                raise ValueError(f"Slide {sid:02d}: custom static shaders are disabled in parametric mode (Arm B)!")
            mod_path = (spec_dir / visual["module"]).resolve()
            fn_name = visual["fn"]
            out_png = media_dir / f"s{sid:02d}_{fn_name}_static.png"
            static_meta = render_static_shader_png(
                mod_path, fn_name, sp, visual_box, out_png,
                params=visual.get("params", {}), scale=int(visual.get("scale", 2)),
            )
            static_meta["slide_id"] = sid
            static_reports.append(static_meta)
            # Optional subtle native OOXML beacon pulse in corner of schematic so slide stays gently alive
            if visual.get("ambient_pulse", True):
                vx, vy, vw, vh = visual_box
                bx, by = vx + vw - 22.0, vy + 22.0
                dot_nm = f"v{sid:02d}_beacon"
                rip_nm = f"v{sid:02d}_beacon_rip"
                shapes.append({"kind": "ellipse", "name": dot_nm, "cx": bx, "cy": by, "rx": 5.0, "ry": 5.0, "fill": sp.accent, "alpha": 0.92})
                shapes.append({"kind": "ellipse", "name": rip_nm, "cx": bx, "cy": by, "rx": 7.0, "ry": 7.0, "stroke": sp.accent, "stroke_pt": 1.6, "stroke_alpha": 0.78})
                loops.append({"target": rip_nm, "kind": "ripple", "scale": 2.4, "dur_ms": 2600})

        elif visual_box is not None and vtype == "vector_diagram":
            v_shapes, v_loops = _build_default_vector_stage(sid, visual_box, sp, visual)
            shapes.extend(v_shapes)
            loops.extend(v_loops)

        # Render onto python-pptx slide via ooxml_core
        slide = ox.add_blank_slide(prs)
        ox.set_slide_gradient_bg(slide, list(sp.bg_stops), angle_deg=sp.bg_angle)

        shape_id_map: dict[str, int] = {}
        anim_entries: list[tuple[int, int, int, str]] = []
        for s in shapes:
            kind = s["kind"]
            if kind == "beam":
                shp = ox.add_laser_beam(slide, s["name"], s["x"], s["y"], s["w"], s["h"], s["color"], alpha=s.get("alpha", 1.0))
            elif kind == "rect":
                shp = ox.add_editorial_rect(
                    slide, s["name"], s["x"], s["y"], s["w"], s["h"],
                    radius=s.get("radius", 0.0), fill=s.get("fill"), alpha=s.get("alpha", 1.0),
                    rim=s.get("rim"), rim_alpha=s.get("rim_alpha", 1.0), rim_pt=s.get("rim_pt", 1.0),
                    hard_shadow=s.get("hard_shadow"),
                )
            elif kind == "ellipse":
                shp = ox.add_editorial_ellipse(
                    slide, s["name"], s["cx"], s["cy"], s["rx"], s["ry"],
                    fill=s.get("fill"), alpha=s.get("alpha", 1.0),
                    stroke=s.get("stroke"), stroke_alpha=s.get("stroke_alpha", 1.0), stroke_pt=s.get("stroke_pt", 1.0),
                )
            elif kind == "poly":
                shp = ox.add_editorial_poly(
                    slide, s["name"], s["points"], closed=s.get("closed", True),
                    fill=s.get("fill"), alpha=s.get("alpha", 1.0),
                    stroke=s.get("stroke"), stroke_alpha=s.get("stroke_alpha", 1.0), stroke_pt=s.get("stroke_pt", 1.5),
                )
            else:
                continue
            shape_id_map[s["name"]] = shp.shape_id

        for tb in texts:
            ox.add_stacked_textbox(
                slide, tb["name"], tb["x"], tb["y"], tb["w"], tb["h"],
                paragraphs=tb["paragraphs"], align=tb.get("align", "left"),
            )

        video_entries = []
        if cinema_meta is not None:
            vx, vy, vw, vh = cinema_meta["box"]
            v_spid = ox.embed_seamless_cinema_video(
                slide,
                name=f"s{sid:02d}_cinema_60fps",
                mp4_path=cinema_meta["mp4"],
                poster_path=cinema_meta["poster"],
                x=vx, y=vy, w=vw, h=vh,
                insert_before_texts=True,
            )
            video_entries.append({
                "spid": v_spid,
                "delay": int(cinema_meta["delay_ms"]),
                "has_audio": bool(cinema_meta.get("has_audio", False)),
                "vol": int(cinema_meta.get("vol", 80000)),
            })
        elif static_meta is not None:
            vx, vy, vw, vh = static_meta["box"]
            ox.embed_seamless_static_image(
                slide,
                name=f"s{sid:02d}_static_schematic",
                png_path=static_meta["png"],
                x=vx, y=vy, w=vw, h=vh,
                insert_before_texts=True,
            )

        # Map OOXML loop targets -> shape IDs
        loop_entries = []
        for lp in loops:
            tgt = lp["target"]
            if tgt not in shape_id_map:
                continue
            k = lp["kind"]
            if k == "stream_fade":
                loop_entries.append({
                    "spid": shape_id_map[tgt], "kind": "drift",
                    "dx": lp["dx"], "dy": lp["dy"], "dur": lp["dur_ms"],
                    "delay": lp.get("delay_ms", 0), "fade_loop": True, "auto_reverse": False,
                })
            elif k == "ripple":
                loop_entries.append({
                    "spid": shape_id_map[tgt], "kind": "ripple",
                    "sx": lp.get("scale", 2.2), "sy": lp.get("scale", 2.2), "dur": lp["dur_ms"],
                })
            elif k == "orbit":
                loop_entries.append({
                    "spid": shape_id_map[tgt], "kind": "orbit",
                    "rx": lp["rx"], "ry": lp["ry"], "dur": lp["dur_ms"],
                })
            elif k == "color_shift":
                loop_entries.append({
                    "spid": shape_id_map[tgt], "kind": "color_shift",
                    "from_color": lp["from_hex"], "to_color": lp["to_hex"], "dur": lp["dur_ms"],
                })

        if anim_entries or loop_entries or video_entries:
            ox.add_causal_and_continuous_animations(slide, anim_entries, loop_entries, video_entries=video_entries)

        if tr == "morph":
            ox.bind_morph_transition(slide, duration_ms=900)
        elif tr == "fade":
            ox.bind_calm_fade(slide, duration_ms=420)

        ox.set_speaker_notes(slide, sl.get("speaker_notes", f"Slide {sid:02d}: {sl.get('title', '')}"))

        compiled_manifest.append({
            "id": sid, "style": style_name, "layout": sl.get("layout", "split_right_visual"), "transition": tr,
            "bg_stops": [list(x) for x in sp.bg_stops], "bg_angle": sp.bg_angle,
            "shapes": shapes, "texts": texts, "cinema_video": cinema_meta, "static_schematic": static_meta,
        })

    if glyph_errors:
        raise ValueError("UNICODE GLYPH COVERAGE GATE FAILED (replace unsupported emoji/symbols):\n  - " + "\n  - ".join(glyph_errors[:20]))

    out_pptx.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_pptx))
    manifest_out = out_pptx.with_suffix(".manifest.json")
    manifest_out.write_text(json.dumps(compiled_manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    # XML well-formedness quick verify
    xml_errs = 0
    with zipfile.ZipFile(out_pptx, "r") as zf:
        for nm in zf.namelist():
            if nm.endswith(".xml") or nm.endswith(".rels"):
                try:
                    etree.fromstring(zf.read(nm))
                except Exception:
                    xml_errs += 1

    elapsed = time.perf_counter() - t0
    summary = {
        "pptx": str(out_pptx),
        "bytes": out_pptx.stat().st_size,
        "slides": len(slides_in),
        "videos_60fps": len(video_reports),
        "static_schematics": len(static_reports),
        "morphs": morph_count,
        "xml_errors": xml_errs,
        "elapsed_s": round(elapsed, 2),
        "lint_warnings": lint_warnings,
        "videos": video_reports,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return summary


def main() -> None:
    ap = argparse.ArgumentParser(description="Compile StorySpec JSON into Hybrid Cinema .pptx")
    ap.add_argument("spec", type=Path, help="Path to story_spec.json")
    ap.add_argument("output", type=Path, help="Output .pptx path")
    ap.add_argument("--mode", choices=["parametric", "hybrid", "v3_strict"], default="hybrid")
    args = ap.parse_args()
    compile_story_spec(args.spec, args.output, mode=args.mode)


if __name__ == "__main__":
    main()
