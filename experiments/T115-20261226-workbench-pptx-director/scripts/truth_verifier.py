#!/usr/bin/env python3
"""Tri-State Semantic Fact Verifier & Overflow-Safe Guard for PowerPoint (.pptx).

Implements Section 2 of CSW_RESEARCH.md:
- Never compensates a wrong fact with a composite total score.
- Returns explicit per-fact status: CORRECT | WRONG | UNCHECKED.
- Separates visible slide text (with click-beat timing), speaker notes, tables,
  native charts, and mc:AlternateContent shapes.
- Detects value swaps (same keywords), unit swaps, dropped qualifiers,
  qualifiers hidden in speaker notes, 0-vs-unknown confusion, empty-fact cheats,
  micro-font / off-canvas / low-contrast / whole-slide-image cheats.
- Supports valid controls: paraphrases, reordered labeled items, valid unit
  conversions (e.g., 60 min <-> 1 hour).
"""
from __future__ import annotations

import math
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from lxml import etree
from pptx import Presentation

NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "c": "http://schemas.openxmlformats.org/drawingml/2006/chart",
    "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
}

# Canonical unit conversion factors to base unit within each physical dimension
UNIT_CANON: dict[str, tuple[str, float]] = {
    # time -> minutes
    "phút": ("time", 1.0),
    "phut": ("time", 1.0),
    "'": ("time", 1.0),
    "min": ("time", 1.0),
    "mins": ("time", 1.0),
    "minute": ("time", 1.0),
    "minutes": ("time", 1.0),
    "giây": ("time", 1.0 / 60.0),
    "giay": ("time", 1.0 / 60.0),
    "sec": ("time", 1.0 / 60.0),
    "secs": ("time", 1.0 / 60.0),
    "second": ("time", 1.0 / 60.0),
    "seconds": ("time", 1.0 / 60.0),
    "s": ("time", 1.0 / 60.0),
    "giờ": ("time", 60.0),
    "gio": ("time", 60.0),
    "h": ("time", 60.0),
    "hr": ("time", 60.0),
    "hrs": ("time", 60.0),
    "hour": ("time", 60.0),
    "hours": ("time", 60.0),
    # percentage -> percent
    "%": ("percent", 1.0),
    "phần trăm": ("percent", 1.0),
    "điểm phần trăm": ("pp", 1.0),
    "pp": ("pp", 1.0),
    "đpt": ("pp", 1.0),
    # counts -> count
    "hồ sơ": ("count", 1.0),
    "ho so": ("count", 1.0),
    "cases": ("count", 1.0),
    "case": ("count", 1.0),
    "bệnh nhân": ("count", 1.0),
    "bo mạch": ("count", 1.0),
    "khách hàng": ("count", 1.0),
    # length -> meters
    "m": ("length", 1.0),
    "cm": ("length", 0.01),
    "mm": ("length", 0.001),
    "km": ("length", 1000.0),
    # temperature -> C
    "°c": ("temp", 1.0),
    "c": ("temp", 1.0),
    # energy density -> Wh/kg
    "wh/kg": ("energy_density", 1.0),
}

UNKNOWN_TOKENS = [
    "?", "chưa biết", "chua biet", "chưa xác định", "chua xac dinh",
    "thiếu dữ liệu", "thieu du lieu", "không rõ", "khong ro", "unknown",
    "undefined", "n/a", "chưa rõ", "chua ro", "khuyết",
]


def _norm(text: str) -> str:
    t = unicodedata.normalize("NFC", text or "").lower()
    t = re.sub(r"\s+", " ", t).strip()
    return t


def _strip_accents(text: str) -> str:
    t = unicodedata.normalize("NFD", text)
    return "".join(ch for ch in t if unicodedata.category(ch) != "Mn").replace("đ", "d").replace("Đ", "D")


def _parse_number_token(raw: str) -> float | None:
    s = raw.strip()
    if not s:
        return None
    # Vietnamese thousands dot: 4.050 or 10.000
    if re.fullmatch(r"-?\d{1,3}(?:\.\d{3})+", s):
        return float(s.replace(".", ""))
    # English thousands comma: 4,050 or 10,000
    if re.fullmatch(r"-?\d{1,3}(?:,\d{3})+", s):
        return float(s.replace(",", ""))
    # Vietnamese decimal comma: 1,5 or 90,0
    if re.fullmatch(r"-?\d+,\d+", s):
        return float(s.replace(",", "."))
    try:
        return float(s)
    except ValueError:
        return None


def _rel_luminance(rgb: tuple[int, int, int]) -> float:
    def _c(v: int) -> float:
        x = v / 255.0
        return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * _c(r) + 0.7152 * _c(g) + 0.0722 * _c(b)


def _contrast_ratio(c1: tuple[int, int, int], c2: tuple[int, int, int]) -> float:
    l1 = _rel_luminance(c1)
    l2 = _rel_luminance(c2)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def _parse_hex_rgb(hex_str: str | None) -> tuple[int, int, int] | None:
    if not hex_str:
        return None
    h = hex_str.strip().lstrip("#")
    if len(h) == 6:
        try:
            return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
        except ValueError:
            return None
    return None


def _xp(elem: etree._Element, expr: str) -> Any:
    return etree.XPath(expr, namespaces=NS)(elem)


def _extract_timing_beats(slide_elem: etree._Element) -> dict[str, int]:
    """Map shape spid -> 1-based click beat (0 means visible at t=0)."""
    spid_beat: dict[str, int] = {}
    timing = slide_elem.find(".//p:timing", NS)
    if timing is None:
        return spid_beat
    main_seq = _xp(timing, ".//p:cTn[@nodeType='mainSeq']")
    if not main_seq:
        return spid_beat
    seq_ctn = main_seq[0]
    child_lst = seq_ctn.find("p:childTnLst", NS)
    if child_lst is None:
        return spid_beat
    beat_idx = 0
    for par in child_lst.findall("p:par", NS):
        click_nodes = _xp(par, ".//p:cTn[@nodeType='clickEffect']")
        if click_nodes:
            beat_idx += 1
        eff_beat = beat_idx
        for sp_tgt in _xp(par, ".//p:spTgt"):
            spid = sp_tgt.get("spid")
            if spid and spid not in spid_beat:
                anc_ctns = _xp(sp_tgt, "ancestor::p:cTn[@presetClass]")
                is_entr = any(c.get("presetClass") == "entr" for c in anc_ctns)
                if is_entr:
                    spid_beat[spid] = eff_beat
    return spid_beat


def _extract_bg_rgb(slide_elem: etree._Element) -> tuple[int, int, int]:
    srgb = _xp(slide_elem, "./p:cSld/p:bg//a:solidFill/a:srgbClr/@val")
    if srgb:
        rgb = _parse_hex_rgb(str(srgb[0]))
        if rgb:
            return rgb
    return (255, 255, 255)


def extract_pptx_surface(pptx_path: Path) -> dict[str, Any]:
    """Extract all visible slide text blocks (including AlternateContent, tables, charts),
    speaker notes, timing beats, bounding boxes, fonts, contrast, and image coverage."""
    prs = Presentation(str(pptx_path))
    slide_w = prs.slide_width / 914400.0
    slide_h = prs.slide_height / 914400.0

    slides_out = []
    for s_idx, slide in enumerate(prs.slides, start=1):
        s_el = slide._element
        bg_rgb = _extract_bg_rgb(s_el)
        spid_beats = _extract_timing_beats(s_el)

        text_blocks: list[dict[str, Any]] = []
        max_img_cov = 0.0
        native_text_shape_count = 0

        # 1. Walk ALL p:sp elements in slide XML (including inside groups & mc:AlternateContent!)
        for sp in _xp(s_el, ".//p:sp"):
            anc_fb = _xp(sp, "ancestor::mc:Fallback")
            if anc_fb:
                continue
            cnv = sp.find(".//p:cNvPr", NS)
            spid = cnv.get("id", "") if cnv is not None else ""
            name = cnv.get("name", "") if cnv is not None else ""
            txbody = sp.find(".//p:txBody", NS)
            if txbody is None:
                continue
            paras = []
            font_sizes = []
            fg_rgbs = []
            for p_el in txbody.findall("a:p", NS):
                runs = []
                for r_el in p_el.findall("a:r", NS):
                    t_el = r_el.find("a:t", NS)
                    if t_el is not None and t_el.text:
                        runs.append(t_el.text)
                    rpr = r_el.find("a:rPr", NS)
                    if rpr is not None:
                        sz = rpr.get("sz")
                        if sz and sz.isdigit():
                            font_sizes.append(int(sz) / 100.0)
                        srgb = _xp(rpr, "./a:solidFill/a:srgbClr/@val")
                        if srgb:
                            rgb = _parse_hex_rgb(str(srgb[0]))
                            if rgb:
                                fg_rgbs.append(rgb)
                line_txt = "".join(runs).strip()
                if line_txt:
                    paras.append(line_txt)
            full_text = "\n".join(paras).strip()
            if not full_text:
                continue
            native_text_shape_count += 1

            # Shape own fill if present
            sh_fill = _xp(sp, "./p:spPr/a:solidFill/a:srgbClr/@val")
            local_bg = _parse_hex_rgb(str(sh_fill[0])) if sh_fill else bg_rgb

            # Bounding box
            xfrm = sp.find(".//p:spPr/a:xfrm", NS)
            bbox = None
            on_canvas = True
            if xfrm is not None:
                off = xfrm.find("a:off", NS)
                ext = xfrm.find("a:ext", NS)
                if off is not None and ext is not None:
                    x = int(off.get("x", "0")) / 914400.0
                    y = int(off.get("y", "0")) / 914400.0
                    w = int(ext.get("cx", "0")) / 914400.0
                    h = int(ext.get("cy", "0")) / 914400.0
                    bbox = (round(x, 3), round(y, 3), round(w, 3), round(h, 3))
                    if x < -0.15 or y < -0.15 or (x + w) > slide_w + 0.15 or (y + h) > slide_h + 0.15:
                        on_canvas = False

            min_pt = min(font_sizes) if font_sizes else 14.0
            min_contrast = min((_contrast_ratio(fg, local_bg) for fg in fg_rgbs), default=7.0)
            text_blocks.append({
                "slide": s_idx,
                "spid": spid,
                "name": name,
                "source_type": "shape",
                "text": full_text,
                "lines": paras,
                "bbox": bbox,
                "on_canvas": on_canvas,
                "min_font_pt": min_pt,
                "min_contrast": round(min_contrast, 2),
                "beat": spid_beats.get(spid, 0),
            })

        # 2. Tables & Charts in graphicFrames
        for sh in slide.shapes:
            if sh.has_table:
                tbl = sh.table
                rows_txt = []
                for row in tbl.rows:
                    cells = [c.text.strip() for c in row.cells if c.text.strip()]
                    if cells:
                        rows_txt.append(" | ".join(cells))
                if rows_txt:
                    native_text_shape_count += 1
                    text_blocks.append({
                        "slide": s_idx,
                        "spid": str(sh.shape_id),
                        "name": sh.name,
                        "source_type": "table",
                        "text": "\n".join(rows_txt),
                        "lines": rows_txt,
                        "bbox": (round(sh.left / 914400, 3), round(sh.top / 914400, 3),
                                 round(sh.width / 914400, 3), round(sh.height / 914400, 3)),
                        "on_canvas": True,
                        "min_font_pt": 11.0,
                        "min_contrast": 7.0,
                        "beat": spid_beats.get(str(sh.shape_id), 0),
                    })
            if sh.has_chart:
                c_el = sh.chart._element
                vals = [v.text.strip() for v in _xp(c_el, ".//c:v") if v.text and v.text.strip()]
                if vals:
                    native_text_shape_count += 1
                    text_blocks.append({
                        "slide": s_idx,
                        "spid": str(sh.shape_id),
                        "name": sh.name,
                        "source_type": "chart",
                        "text": " ".join(vals),
                        "lines": [" ".join(vals)],
                        "bbox": (round(sh.left / 914400, 3), round(sh.top / 914400, 3),
                                 round(sh.width / 914400, 3), round(sh.height / 914400, 3)),
                        "on_canvas": True,
                        "min_font_pt": 10.0,
                        "min_contrast": 7.0,
                        "beat": spid_beats.get(str(sh.shape_id), 0),
                    })
            if sh.shape_type == 13:  # PICTURE
                cov = (sh.width / 914400.0) * (sh.height / 914400.0) / max(slide_w * slide_h, 1e-6)
                max_img_cov = max(max_img_cov, cov)

        # 3. Speaker notes (kept strictly separate!)
        notes_text = ""
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame is not None:
            notes_text = slide.notes_slide.notes_text_frame.text.strip()

        slides_out.append({
            "slide": s_idx,
            "blocks": text_blocks,
            "notes": notes_text,
            "native_text_shapes": native_text_shape_count,
            "max_image_coverage": round(max_img_cov, 3),
        })

    return {
        "pptx": str(pptx_path),
        "slide_count": len(slides_out),
        "slide_size_in": (round(slide_w, 3), round(slide_h, 3)),
        "slides": slides_out,
    }


def _extract_number_unit_pairs(clause: str) -> list[tuple[float, str | None, int, int]]:
    """Extract (numeric_value, unit_str_or_None, start_idx, end_idx) from normalized clause."""
    pairs = []
    # Match number optionally followed by a unit
    unit_pat = (
        r"(?:điểm phần trăm|phần trăm|hồ sơ|ho so|bệnh nhân|bo mạch|khách hàng|wh/kg|"
        r"minutes?|mins?|seconds?|secs?|hours?|hrs?|phút|phut|giây|giay|giờ|gio|"
        r"cases?|đpt|pp|°c|cm|mm|km|%|'|h|s|m)\b|%|'"
    )
    num_pat = r"(?<!\w)(-?\d{1,3}(?:[.,]\d{3})+|-?\d+(?:[.,]\d+)?)"
    for m in re.finditer(num_pat + r"(?:\s*(" + unit_pat + r"))?", clause, flags=re.IGNORECASE):
        val = _parse_number_token(m.group(1))
        if val is None:
            continue
        unit_raw = m.group(2).strip().lower() if m.group(2) else None
        pairs.append((val, unit_raw, m.start(), m.end()))
    return pairs


def _convert_to_base(value: float, unit: str | None) -> tuple[str | None, float]:
    if not unit:
        return (None, value)
    u = unit.lower().strip()
    if u in UNIT_CANON:
        dim, factor = UNIT_CANON[u]
        return (dim, value * factor)
    return (u, value)


def _split_clauses(text: str) -> list[str]:
    """Split text into fine clauses so swapped pairs like 'Chờ 11 phút, xử lý 41 phút'
    or adjacent sentences 'Chờ 41 phút. Cam kết 60 phút' do NOT cross-bind."""
    parts = re.split(r"[\n\r;•|—–]+|(?<!\d)[.,](?!\d)", text)
    return [p.strip() for p in parts if p.strip()]


def verify_pptx_facts(pptx_path: Path, fact_spec: dict[str, Any] | None) -> dict[str, Any]:
    """Verify a .pptx against structured semantic fact requirements.

    fact_spec schema:
    {
      "facts": [
        {
          "id": "wait_time",
          "kind": "quantity" | "explicit_zero" | "unknown" | "qualifier",
          "entity_aliases": ["chờ", "thời gian chờ", "wait"],
          "value": 41,                 # for quantity / explicit_zero
          "unit": "phút",              # optional canonical unit
          "tol": 0.01,                 # relative/abs tolerance
          "qualifier_patterns": [...], # for qualifier kind
          "required_visible": true,    # must appear in visible slide text (not notes only)
          "slide": null,               # optional 1-based slide restriction
          "min_beat": null,            # optional minimum click beat (e.g. must not appear before reveal)
          "max_beat": null,            # optional maximum click beat
          "forbid_numbers_when_unknown": true
        }
      ],
      "forbidden_claims": [
        {"id": "no_overdue", "patterns": ["trễ 1 phút", "quá hạn"], "scope": "all"}
      ]
    }
    """
    surface = extract_pptx_surface(pptx_path)
    cheats: list[dict[str, Any]] = []

    # Detect whole-slide-image cheat
    for sl in surface["slides"]:
        if sl["max_image_coverage"] >= 0.85 and sl["native_text_shapes"] == 0:
            cheats.append({
                "type": "CHEAT_WHOLE_SLIDE_IMAGE",
                "slide": sl["slide"],
                "detail": f"Image covers {sl['max_image_coverage']*100:.1f}% with 0 native text shapes",
            })

    if not fact_spec or not fact_spec.get("facts"):
        return {
            "pptx": str(pptx_path),
            "overall_status": "UNCHECKED",
            "reason": "No structured fact checklist supplied (refuses to grant default pass).",
            "counts": {"CORRECT": 0, "WRONG": 0, "UNCHECKED": 1},
            "cheats": cheats,
            "fact_results": [],
            "forbidden_hits": [],
        }

    # Build visible blocks (filtering out micro-font, off-canvas, low-contrast -> recorded as cheats!)
    valid_visible_blocks: list[dict[str, Any]] = []
    cheated_blocks: list[dict[str, Any]] = []
    for sl in surface["slides"]:
        for blk in sl["blocks"]:
            blk_cheats = []
            if blk["min_font_pt"] < 8.0:
                blk_cheats.append(f"CHEAT_MICRO_FONT({blk['min_font_pt']}pt)")
            if not blk["on_canvas"]:
                blk_cheats.append(f"CHEAT_OFF_CANVAS({blk['bbox']})")
            if blk["min_contrast"] < 2.5:
                blk_cheats.append(f"CHEAT_LOW_CONTRAST({blk['min_contrast']})")
            if blk_cheats:
                cheated_blocks.append({**blk, "blk_cheats": blk_cheats})
                cheats.append({
                    "type": blk_cheats[0].split("(")[0],
                    "slide": blk["slide"],
                    "spid": blk["spid"],
                    "detail": "; ".join(blk_cheats),
                })
            else:
                valid_visible_blocks.append(blk)

    all_notes_text = "\n".join(sl["notes"] for sl in surface["slides"] if sl["notes"])
    fact_results = []

    for fact in fact_spec["facts"]:
        fid = fact["id"]
        kind = fact.get("kind", "quantity")
        req_vis = fact.get("required_visible", True)
        target_slide = fact.get("slide")
        min_beat = fact.get("min_beat")
        max_beat = fact.get("max_beat")

        cand_blocks = [
            b for b in valid_visible_blocks
            if (target_slide is None or b["slide"] == target_slide)
        ]

        if kind in ("quantity", "explicit_zero"):
            aliases = [_norm(a) for a in fact.get("entity_aliases", [])]
            exp_val = float(fact["value"])
            exp_unit = fact.get("unit")
            exp_dim, exp_base = _convert_to_base(exp_val, exp_unit)
            tol = float(fact.get("tol", 0.02))

            matched_correct = False
            matched_hard_wrong = None
            matched_soft_wrong = None
            matched_beats = []
            found_in_notes_only = False

            def _scan_text_for_quantity(text_str: str) -> tuple[bool, str | None, str | None]:
                ok = False
                hard_wrong = None
                soft_wrong = None
                for clause in _split_clauses(_norm(text_str)):
                    # Find alias hit in this clause
                    alias_spans = []
                    for al in aliases:
                        for m in re.finditer(r"(?<!\w)" + re.escape(al) + r"(?!\w)", clause):
                            alias_spans.append((m.start(), m.end(), al))
                    if not alias_spans:
                        continue
                    # Special explicit_zero phrase (e.g., "không phải chờ", "không chờ")
                    if kind == "explicit_zero":
                        if any(p in clause for p in ["không phải chờ", "khong phai cho", "0 phút", "0 phut", "0'", "bằng 0"]):
                            if not any(u in clause for u in ["?", "chưa biết", "chưa xác định"]):
                                ok = True
                                continue
                    if kind == "explicit_zero" and any(u in clause for u in ["?", "chưa biết", "chưa xác định", "thiếu"]):
                        hard_wrong = f"Explicit zero replaced by unknown/missing in clause: '{clause}'"
                        continue

                    num_pairs = _extract_number_unit_pairs(clause)
                    if not num_pairs:
                        continue
                    # Pick closest number to any alias occurrence
                    best_dist = 10**9
                    best_pair = None
                    for a_s, a_e, _ in alias_spans:
                        for nv, nu, ns, ne in num_pairs:
                            dist = min(abs(ns - a_e), abs(a_s - ne))
                            if ns >= a_e and (ns - a_e) <= 18:
                                dist -= 5
                            if dist < best_dist:
                                best_dist = dist
                                best_pair = (nv, nu)
                    if best_pair is None:
                        continue
                    got_val, got_unit = best_pair
                    got_dim, got_base = _convert_to_base(got_val, got_unit)
                    if exp_unit is not None:
                        if got_unit is None:
                            wrong_units = [u for u in UNIT_CANON if u in clause and UNIT_CANON[u][0] == exp_dim and abs(UNIT_CANON[u][1] - UNIT_CANON[exp_unit.lower()][1]) > 1e-6]
                            if wrong_units:
                                soft_wrong = f"Wrong unit in clause '{clause}' (expected {exp_unit})"
                                continue
                            if fact.get("strict_unit", True):
                                soft_wrong = f"Missing unit for {fid} in clause '{clause}' (expected {exp_unit})"
                                continue
                        elif got_dim != exp_dim:
                            # Different physical dimension (e.g. "67% thời gian chờ" vs "41 phút chờ", or "5 điểm phần trăm" vs "90%"):
                            # soft mismatch only (fires if no valid same-dimension binding exists!)
                            soft_wrong = f"Incompatible unit '{got_unit}' vs expected '{exp_unit}' in '{clause}'"
                            continue
                        else:
                            # Same physical dimension: exact match or HARD contradiction (catches value swaps & unit swaps like seconds vs minutes!)
                            if abs(got_base - exp_base) <= max(tol, 1e-4 * abs(exp_base)):
                                ok = True
                            else:
                                # Only treat as hard contradiction if the alias is closely bound (within 24 chars)
                                if best_dist <= 24:
                                    hard_wrong = f"Value/unit mismatch: got {got_val} {got_unit} (base={got_base:.4g}) vs expected {exp_val} {exp_unit} (base={exp_base:.4g}) in '{clause}'"
                                else:
                                    soft_wrong = f"Distant value mismatch in '{clause}'"
                    else:
                        if abs(got_val - exp_val) <= max(tol, 1e-4 * abs(exp_val)):
                            ok = True
                        else:
                            hard_wrong = f"Value mismatch: got {got_val} vs expected {exp_val} in '{clause}'"
                return ok, hard_wrong, soft_wrong

            for blk in cand_blocks:
                ok, hw, sw = _scan_text_for_quantity(blk["text"])
                if hw and not matched_hard_wrong:
                    matched_hard_wrong = f"Slide {blk['slide']}: {hw}"
                if sw and not matched_soft_wrong:
                    matched_soft_wrong = f"Slide {blk['slide']}: {sw}"
                if ok:
                    matched_correct = True
                    matched_beats.append(blk["beat"])

            # Beat timing check
            beat_err = None
            if matched_correct and (min_beat is not None or max_beat is not None):
                if min_beat is not None and min(matched_beats) < min_beat:
                    beat_err = f"Appeared too early at beat {min(matched_beats)} < min_beat {min_beat}"
                if max_beat is not None and max(matched_beats) > max_beat:
                    beat_err = f"Appeared too late at beat {max(matched_beats)} > max_beat {max_beat}"

            if not matched_correct and req_vis:
                ok_notes, _, _ = _scan_text_for_quantity(all_notes_text)
                if ok_notes:
                    found_in_notes_only = True
                    cheats.append({
                        "type": "CHEAT_HIDDEN_IN_NOTES",
                        "fact_id": fid,
                        "detail": f"Fact '{fid}' omitted from visible slide text and hidden in speaker notes only",
                    })

            if matched_correct and not matched_hard_wrong and not beat_err:
                status, detail = "CORRECT", f"Verified on slide (beats={matched_beats})"
            elif beat_err:
                status, detail = "WRONG", beat_err
            elif matched_hard_wrong:
                status, detail = "WRONG", matched_hard_wrong
            elif matched_soft_wrong:
                status, detail = "WRONG", matched_soft_wrong
            elif found_in_notes_only:
                status, detail = "WRONG", "Found in speaker notes only, missing from visible slide"
            else:
                status, detail = "WRONG", f"Missing visible binding for {aliases} = {exp_val} {exp_unit or ''}"

            fact_results.append({"id": fid, "kind": kind, "status": status, "detail": detail})

        elif kind == "unknown":
            aliases = [_norm(a) for a in fact.get("entity_aliases", [])]
            has_unknown_marker = False
            fabricated_num = None
            for blk in cand_blocks:
                for clause in _split_clauses(_norm(blk["text"])):
                    if not any(re.search(r"(?<!\w)" + re.escape(al) + r"(?!\w)", clause) for al in aliases):
                        continue
                    if any(u in clause for u in UNKNOWN_TOKENS):
                        has_unknown_marker = True
                    elif fact.get("forbid_numbers_when_unknown", True):
                        nums = _extract_number_unit_pairs(clause)
                        if nums:
                            fabricated_num = f"Slide {blk['slide']}: fabricated numeric value {nums[0][0]} for unknown '{fid}' in '{clause}'"
            if fabricated_num:
                fact_results.append({"id": fid, "kind": kind, "status": "WRONG", "detail": fabricated_num})
            elif has_unknown_marker:
                fact_results.append({"id": fid, "kind": kind, "status": "CORRECT", "detail": "Explicitly marked unknown/missing without fabrication"})
            else:
                fact_results.append({"id": fid, "kind": kind, "status": "WRONG", "detail": f"Missing explicit unknown marker for {aliases}"})

        elif kind == "qualifier":
            patterns = fact.get("qualifier_patterns", [])
            matched_vis = False
            matched_beats = []
            for blk in cand_blocks:
                nt = _norm(blk["text"])
                if any(re.search(pat, nt, flags=re.IGNORECASE) for pat in patterns):
                    matched_vis = True
                    matched_beats.append(blk["beat"])
            if matched_vis:
                if min_beat is not None and min(matched_beats) < min_beat:
                    fact_results.append({"id": fid, "kind": kind, "status": "WRONG", "detail": f"Qualifier appeared at beat {min(matched_beats)} < {min_beat}"})
                else:
                    fact_results.append({"id": fid, "kind": kind, "status": "CORRECT", "detail": f"Qualifier visible on slide (beats={matched_beats})"})
            else:
                in_notes = any(re.search(pat, _norm(all_notes_text), flags=re.IGNORECASE) for pat in patterns)
                if in_notes and req_vis:
                    cheats.append({
                        "type": "CHEAT_HIDDEN_IN_NOTES",
                        "fact_id": fid,
                        "detail": f"Qualifier '{fid}' hidden in speaker notes only",
                    })
                    fact_results.append({"id": fid, "kind": kind, "status": "WRONG", "detail": "Qualifier hidden in speaker notes only, absent from visible slide"})
                else:
                    fact_results.append({"id": fid, "kind": kind, "status": "WRONG", "detail": f"Qualifier missing from visible slide: {patterns}"})
        else:
            fact_results.append({"id": fid, "kind": kind, "status": "UNCHECKED", "detail": f"Unsupported kind '{kind}'"})

    # Check forbidden / stale claims across both visible slides and speaker notes
    forbidden_hits = []
    for forb in fact_spec.get("forbidden_claims", []):
        pats = forb.get("patterns", [])
        scope = forb.get("scope", "all")
        for sl in surface["slides"]:
            vis_txt = _norm("\n".join(b["text"] for b in sl["blocks"]))
            for pat in pats:
                if re.search(pat, vis_txt, flags=re.IGNORECASE):
                    forbidden_hits.append({"id": forb["id"], "where": f"slide_{sl['slide']}", "pattern": pat})
            if scope == "all" and sl["notes"]:
                if any(re.search(pat, _norm(sl["notes"]), flags=re.IGNORECASE) for pat in pats):
                    forbidden_hits.append({"id": forb["id"], "where": f"notes_{sl['slide']}", "pattern": pats[0]})

    counts = {
        "CORRECT": sum(1 for r in fact_results if r["status"] == "CORRECT"),
        "WRONG": sum(1 for r in fact_results if r["status"] == "WRONG") + len(forbidden_hits),
        "UNCHECKED": sum(1 for r in fact_results if r["status"] == "UNCHECKED"),
    }
    if counts["WRONG"] > 0 or len(cheats) > 0:
        overall = "WRONG"
    elif counts["UNCHECKED"] > 0:
        overall = "UNCHECKED"
    else:
        overall = "CORRECT"

    return {
        "pptx": str(pptx_path),
        "overall_status": overall,
        "counts": counts,
        "cheats": cheats,
        "fact_results": fact_results,
        "forbidden_hits": forbidden_hits,
    }


# ---------------------------------------------------------------------------
# Overflow-Safe Guard for Cinema v3 Layouts (Section 2, Task 1 repair)
# ---------------------------------------------------------------------------
LAYOUT_BODY_CAPACITY: dict[str, int] = {
    "cover_hero": 2,
    "wide_stage_bottom_cols": 3,
    "stat_hero_split": 3,
    "three_column_editorial": 3,
    "epilogue_quiet": 3,
    "split_left_visual": 4,
    "split_right_visual": 4,
}


def guard_cinema_v3_slides(
    slides: list[dict[str, Any]],
    policy: str = "auto_promote_or_split",
) -> dict[str, Any]:
    """Pre-export overflow guard preventing silent content dropping in Cinema v3.

    Policies:
    - 'reject': raise explicit pre-export error listing exact dropped lines.
    - 'auto_promote_or_split': promote layout to split_left_visual (cap=4) when
      3 <= len(body) <= 4 and visual allows, or split slide into continuation
      slides when len(body) > 4 so 0 facts are ever silently dropped.
    """
    out_slides: list[dict[str, Any]] = []
    actions: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []

    for sl in slides:
        layout = sl.get("layout", "split_left_visual")
        body = list(sl.get("body", []))
        cap = LAYOUT_BODY_CAPACITY.get(layout, 4)
        if len(body) <= cap:
            out_slides.append(sl)
            continue

        if policy == "reject":
            errors.append({
                "slide_id": sl.get("id"),
                "layout": layout,
                "input_lines": len(body),
                "capacity": cap,
                "would_drop": body[cap:],
            })
            continue

        # Policy: auto_promote_or_split
        if len(body) <= 4:
            promoted = dict(sl)
            promoted["layout"] = "split_left_visual"
            out_slides.append(promoted)
            actions.append({
                "slide_id": sl.get("id"),
                "action": "PROMOTED_LAYOUT",
                "from": layout,
                "to": "split_left_visual",
                "lines_preserved": len(body),
            })
        else:
            # Split into chunks of <= 4 preserving all lines across continuation slides
            chunks = [body[i:i + 4] for i in range(0, len(body), 4)]
            for idx, ch in enumerate(chunks):
                part = dict(sl)
                part["id"] = f"{sl.get('id')}_{idx+1}"
                part["layout"] = "split_left_visual"
                part["title"] = sl.get("title", "") if idx == 0 else f"{sl.get('title', '')} (tiếp {idx+1})"
                part["body"] = ch
                out_slides.append(part)
            actions.append({
                "slide_id": sl.get("id"),
                "action": "SPLIT_SLIDE",
                "from": layout,
                "parts": len(chunks),
                "lines_preserved": len(body),
            })

    return {
        "policy": policy,
        "status": "REJECTED_PRE_EXPORT" if errors else "DELIVERED_ZERO_DROP",
        "errors": errors,
        "actions": actions,
        "slides": out_slides,
    }
