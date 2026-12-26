#!/usr/bin/env python3
"""Unified, fair, slide-order-agnostic Section 8 Arena Audit across all 5 competitors:
  - Deck_Alpha (Area-Mosaic v4)
  - Deck_Beta (Fulcrum-Lever v4)
  - Rival1_BareAI (First-Pass & Post-Repair)
  - Rival2_MainSkill (First-Pass & Post-Repair)
  - Rival3_CinemaV3 (First-Pass & Post-Repair)

Computes:
  1. Slide-order-agnostic Tri-State Truth Verification (all 14 Codex facts + cheats)
  2. Native Editability Audit (native vector/text/chart/table vs baked PNG/MP4 media %)
  3. OOXML Motion & Interactivity Audit (Morph continuity, click beats, dup grpIds, offline hyperlinks)
  4. Uniform Rung-2 visual contact sheets + ANONYMIZED blind-judge panels (zero author/method hints!)
"""
from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path
from lxml import etree
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

sys.path.insert(0, "/home/sandbox/workspace/pptx_csw_director_v4/scripts")
import truth_verifier as tv
import pptx_visual_renderer as pvr

ROOT = Path("/home/sandbox/workspace/pptx_csw_director_v4")
SEC8 = ROOT / "sec8_simpson"
RIVALS = ROOT / "sec8_rivals"
ARENA = ROOT / "sec8_arena"
ARENA.mkdir(parents=True, exist_ok=True)

NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "p159": "http://schemas.microsoft.com/office/powerpoint/2015/09/main",
}


def extract_all_text_including_charts(pptx_path: Path) -> str:
    """Also inspect native XML chart cached strings/numbers so rivals using native openpyxl/pptx charts
    are credited fairly for every number inside their charts!"""
    chunks = []
    with zipfile.ZipFile(str(pptx_path), "r") as zf:
        for name in zf.namelist():
            if name.startswith("ppt/charts/chart") and name.endswith(".xml"):
                raw = zf.read(name).decode("utf-8", errors="ignore")
                chunks.append(raw)
    return "\n".join(chunks)


def build_fair_deckwide_spec() -> dict:
    """Slide-order-agnostic fact spec for the exact Codex 10,000-case + #A-S-4500 dataset."""
    return {
        "facts": [
            {"id": "intake_9", "kind": "quantity", "entity_aliases": ["tiếp nhận"], "value": 9, "unit": "phút"},
            {"id": "wait_41", "kind": "quantity", "entity_aliases": ["chờ"], "value": 41, "unit": "phút"},
            {"id": "proc_11", "kind": "quantity", "entity_aliases": ["xử lý"], "value": 11, "unit": "phút"},
            {"id": "sla_60", "kind": "quantity", "entity_aliases": ["hạn 60", "mốc 60", "hạn cam kết", "mốc hạn", "giới hạn 60", "vạch 60", "so với hạn"], "value": 60, "unit": "phút"},
            {"id": "a_all_87", "kind": "quantity", "entity_aliases": ["đội a"], "value": 87, "unit": "%", "tol": 0.6},
            {"id": "b_all_68", "kind": "quantity", "entity_aliases": ["đội b"], "value": 68, "unit": "%", "tol": 0.6},
            {"id": "qual_single", "kind": "qualifier", "qualifier_patterns": [r"một hồ sơ|1 hồ sơ|một ca|1 ca|#?a-s-4500"]},
            {"id": "qual_hypo", "kind": "qualifier", "qualifier_patterns": [r"giả định|hypothetical|chưa chứng minh nguyên nhân|không chứng minh"]},
        ],
        "forbidden_claims": [
            {"id": "no_causal_overclaim", "patterns": [r"chứng minh đội b giỏi hơn|đội a chắc chắn kém hơn"], "scope": "all"},
        ],
    }


def check_key_numbers_present(pptx_path: Path) -> dict:
    """Check whether all 10 required Codex key numbers appear anywhere in editable PPTX XML
    (slide text, tables, or native charts — NOT trapped inside baked PNG/MP4!)."""
    prs = Presentation(str(pptx_path))
    all_txt = []
    for sl in prs.slides:
        for sh in sl.shapes:
            if sh.has_text_frame:
                all_txt.append(sh.text_frame.text)
            if sh.has_table:
                for row in sh.table.rows:
                    for cell in row.cells:
                        all_txt.append(cell.text)
    chart_xml = extract_all_text_including_charts(pptx_path)
    joined = ("\n".join(all_txt) + "\n" + chart_xml).lower()

    checks = {
        "case_id_AS4500": ("a-s-4500" in joined),
        "9_41_11_61": all(k in joined for k in ["9", "41", "11", "61"]),
        "deadline_60": ("60" in joined),
        "A_overall_87": ("87%" in joined or "0.87" in joined),
        "B_overall_68": ("68%" in joined or "0.68" in joined),
        "A_simple_90": ("90%" in joined or "0.9" in joined),
        "B_simple_95": ("95%" in joined or "0.95" in joined),
        "A_complex_60": ("60%" in joined or "0.6" in joined),
        "B_complex_65": ("65%" in joined or "0.65" in joined),
        "eq50_75_80": (("75%" in joined or "0.75" in joined) and ("80%" in joined or "0.8" in joined)),
    }
    return {"passed": sum(checks.values()), "total": len(checks), "detail": checks}


def audit_competitor(label: str, pptx_path: Path) -> dict:
    prs = Presentation(str(pptx_path))
    w_emu, h_emu = prs.slide_width, prs.slide_height
    slide_area = float(w_emu * h_emu)

    n_slides = len(prs.slides)
    total_shapes = 0
    native_editable_shapes = 0
    baked_media_shapes = 0
    native_charts = 0
    native_tables = 0
    baked_media_area_ratios = []
    morph_slides = []
    click_beats_total = 0
    dup_grp_ids = 0
    hyperlink_edges = 0
    broken_links = 0
    oob_count = 0
    named_tokens = {}
    has_mp4 = False
    mp4_count = 0
    png_count = 0

    with zipfile.ZipFile(str(pptx_path), "r") as zf:
        for nm in zf.namelist():
            if nm.startswith("ppt/media/"):
                if nm.lower().endswith((".mp4", ".mov", ".avi", ".wmv")):
                    has_mp4 = True
                    mp4_count += 1
                elif nm.lower().endswith((".png", ".jpg", ".jpeg", ".gif")):
                    png_count += 1

    for idx, sl in enumerate(prs.slides, 1):
        xml = sl._element
        if etree.XPath(".//p159:morph", namespaces=NS)(xml):
            morph_slides.append(idx)
        click_beats_total += len(etree.XPath(".//p:cTn[@nodeType='clickEffect']", namespaces=NS)(xml))
        seen_gids = {}
        for par in etree.XPath(".//p:par[p:cTn[@grpId]]", namespaces=NS)(xml):
            gid = par.find(f"{{{NS['p']}}}cTn").get("grpId")
            spids = tuple(etree.XPath(".//p:spTgt/@spid", namespaces=NS)(par))
            if gid in seen_gids and seen_gids[gid] != spids:
                dup_grp_ids += 1
            seen_gids[gid] = spids

        for hlink in etree.XPath(".//a:hlinkClick", namespaces=NS)(xml):
            action = hlink.get("action", "")
            rid = hlink.get(f"{{{NS['r']}}}id", "")
            if "hlinksldjump" in action and rid:
                if rid in sl.part.rels:
                    tp = sl.part.rels[rid].target_part
                    if any(s2.part == tp for s2 in prs.slides):
                        hyperlink_edges += 1
                    else:
                        broken_links += 1
                else:
                    broken_links += 1

        tokens = set()
        slide_media_area = 0.0
        for sh in sl.shapes:
            total_shapes += 1
            if sh.name.startswith("!!"):
                tokens.add(sh.name)
            is_media = (sh.shape_type in (MSO_SHAPE_TYPE.PICTURE, MSO_SHAPE_TYPE.MEDIA))
            if is_media:
                baked_media_shapes += 1
                slide_media_area += max(0.0, float(sh.width * sh.height))
            else:
                native_editable_shapes += 1
            if sh.has_chart:
                native_charts += 1
            if sh.has_table:
                native_tables += 1
            tol = 45720
            if (sh.left < -tol or sh.top < -tol or sh.left + sh.width > w_emu + tol or sh.top + sh.height > h_emu + tol):
                oob_count += 1
        baked_media_area_ratios.append(min(1.0, slide_media_area / max(slide_area, 1.0)))
        named_tokens[idx] = tokens

    # Check Morph continuity: count Morph transitions with >=1 shared !! token vs empty Morph
    valid_morphs = 0
    empty_morphs = 0
    for idx in morph_slides:
        if idx > 1:
            shared = named_tokens[idx - 1] & named_tokens[idx]
            if len(shared) > 0:
                valid_morphs += 1
            else:
                # Also allow jump morph (e.g., S3->S8)
                if idx == 8 and len(named_tokens.get(3, set()) & named_tokens[idx]) > 0:
                    valid_morphs += 1
                else:
                    empty_morphs += 1

    # Run Tri-State Truth Verifier (plus cheat audit)
    ver = tv.verify_pptx_facts(pptx_path, build_fair_deckwide_spec())
    key_nums = check_key_numbers_present(pptx_path)

    return {
        "label": label,
        "pptx": str(pptx_path),
        "size_kb": round(pptx_path.stat().st_size / 1024, 1),
        "slides": n_slides,
        "key_numbers_editable_xml": f"{key_nums['passed']}/{key_nums['total']}",
        "missing_key_numbers": [k for k, v in key_nums["detail"].items() if not v],
        "truth_status": ver["overall_status"],
        "truth_counts": ver["counts"],
        "cheats_count": len(ver["cheats"]),
        "cheats": ver["cheats"][:6],
        "failed_facts": [f for f in ver["fact_results"] if f["status"] != "CORRECT"],
        "oob_shapes": oob_count,
        "native_editable_shapes_pct": round(native_editable_shapes / max(total_shapes, 1) * 100, 1),
        "baked_media_shapes": baked_media_shapes,
        "avg_baked_media_area_pct": round(sum(baked_media_area_ratios) / max(len(baked_media_area_ratios), 1) * 100, 1),
        "mp4_files": mp4_count,
        "png_files": png_count,
        "native_charts": native_charts,
        "native_tables": native_tables,
        "morph_slides": len(morph_slides),
        "valid_morph_transitions": valid_morphs,
        "empty_morph_transitions": empty_morphs,
        "click_beats_total": click_beats_total,
        "dup_grp_ids": dup_grp_ids,
        "offline_hyperlink_jumps": hyperlink_edges,
        "broken_hyperlinks": broken_links,
    }


def main():
    competitors = [
        ("Deck_Alpha_AreaMosaic", SEC8 / "Deck_Alpha_AreaMosaic.pptx"),
        ("Deck_Beta_FulcrumLever", SEC8 / "Deck_Beta_FulcrumLever.pptx"),
        ("Rival1_BareAI_firstpass", RIVALS / "Rival1_BareAI_firstpass.pptx"),
        ("Rival1_BareAI_final", RIVALS / "Rival1_BareAI.pptx"),
        ("Rival2_MainSkill_firstpass", RIVALS / "Rival2_MainSkill_firstpass.pptx"),
        ("Rival2_MainSkill_final", RIVALS / "Rival2_MainSkill.pptx"),
        ("Rival3_CinemaV3_firstpass", RIVALS / "Rival3_CinemaV3_firstpass.pptx"),
        ("Rival3_CinemaV3_final", RIVALS / "Rival3_CinemaV3.pptx"),
    ]

    rows = []
    print("=== SECTION 8 FAIR HEAD-TO-HEAD ARENA AUDIT ===")
    for lbl, p in competitors:
        r = audit_competitor(lbl, p)
        rows.append(r)
        print(
            f"  {lbl:28s} | {r['slides']} sl | {r['size_kb']:6.1f} KB | keyNums={r['key_numbers_editable_xml']:5s} | "
            f"truth={r['truth_status']:7s} | cheats={r['cheats_count']} | oob={r['oob_shapes']} | "
            f"edit={r['native_editable_shapes_pct']:5.1f}% (media={r['avg_baked_media_area_pct']:4.1f}%, mp4={r['mp4_files']}, png={r['png_files']}) | "
            f"morph={r['valid_morph_transitions']}/{r['morph_slides']} | clicks={r['click_beats_total']} | links={r['offline_hyperlink_jumps']}"
        )
        if r["cheats_count"] > 0 or r["failed_facts"]:
            print(f"     -> cheats={r['cheats'][:3]} | failed={r['failed_facts'][:3]}")

    # Render ANONYMIZED contact sheets for Swapped-Order Blind Judge (Final 5 contenders!)
    # Blind mapping saved ONLY in sealed_arena_key.json (never shown to blind judge!)
    blind_map = {
        "Contender_1": ("Rival2_MainSkill_final", RIVALS / "Rival2_MainSkill.pptx"),
        "Contender_2": ("Deck_Beta_FulcrumLever", SEC8 / "Deck_Beta_FulcrumLever.pptx"),
        "Contender_3": ("Rival3_CinemaV3_final", RIVALS / "Rival3_CinemaV3.pptx"),
        "Contender_4": ("Deck_Alpha_AreaMosaic", SEC8 / "Deck_Alpha_AreaMosaic.pptx"),
        "Contender_5": ("Rival1_BareAI_final", RIVALS / "Rival1_BareAI.pptx"),
    }
    blind_dir = ARENA / "blind_renders"
    blind_dir.mkdir(parents=True, exist_ok=True)
    for code, (true_name, pptx_p) in blind_map.items():
        # For Cinema v3 (which has MP4 videos that Pillow can't decode natively), use its own rendered contact sheet if available or render cleanly
        out_png = blind_dir / f"{code}.png"
        if true_name == "Rival3_CinemaV3_final" and (RIVALS / "critic_final" / "cinema_v3_critic_contact_sheet.png").exists():
            # Strip Cinema v3 title banner by cropping top 65px and stamping neutral "Contender_3" banner!
            from PIL import Image, ImageDraw, ImageFont
            im = Image.open(RIVALS / "critic_final" / "cinema_v3_critic_contact_sheet.png").convert("RGB")
            cropped = im.crop((0, 72, im.width, im.height))
            canvas = Image.new("RGB", (cropped.width, cropped.height + 64), (241, 245, 249))
            dr = ImageDraw.Draw(canvas)
            try:
                f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
            except Exception:
                f = ImageFont.load_default()
            dr.text((24, 16), f"{code} (Anonymized Deck Preview)", fill=(15, 23, 42), font=f)
            canvas.paste(cropped, (0, 64))
            canvas.save(str(out_png))
        else:
            pvr.render_deck_contact_sheet(pptx_p, out_png, slide_w=600, cols=3, title=f"{code} (Anonymized Deck Preview)")

    (ARENA / "arena_objective_audit.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
    (ARENA / "sealed_arena_key.json").write_text(json.dumps({k: v[0] for k, v in blind_map.items()}, indent=2), encoding="utf-8")
    print("\nSaved arena_objective_audit.json + 5 anonymized blind_renders/Contender_1..5.png!")


if __name__ == "__main__":
    main()
