"""Closed-Loop Visual, Geometric, Motion & Audio Critic CLI (PPTX Cinema v3).

Runs deterministic quality gates directly on any `.pptx` archive (raw OOXML + OpenCV/ffmpeg)
and renders a full-deck Contact Sheet PNG and 4-frame Motion Delta Filmstrip PNG so an AI
author or reviewer can visually inspect and refine the deck before shipping.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ENGINES_DIR = Path(__file__).resolve().parent
if str(ENGINES_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINES_DIR))

from arena_judge import evaluate_pptx
from audio_mux import audit_pptx_audio


def run_critic(pptx_path: Path, critic_dir: Path, expect_audio: int = 0) -> dict:
    rep = evaluate_pptx(pptx_path, critic_dir, label="CINEMA_V3_CRITIC")
    aud = audit_pptx_audio(pptx_path)
    diag = rep["diagnostics"]
    vids = rep["videos"]

    vetoes: list[str] = []
    if diag["overlaps_1x"] > 0 or diag["overlaps_stress22"] > 0:
        vetoes.append(f"V1 TEXT_OVERLAP: 1x={diag['overlaps_1x']}, +22%={diag['overlaps_stress22']}")
    if diag["overflows_stress22"] > 0:
        vetoes.append(f"V2 TEXT_OVERFLOW: +22%={diag['overflows_stress22']}")
    if diag["margin_violations"] > 0:
        vetoes.append(f"V3 MARGIN_CLIP: {diag['margin_violations']}")
    if diag["zorder_violations"] > 0:
        vetoes.append(f"V4 VIDEO_OVER_TEXT: {diag['zorder_violations']}")
    for v in vids:
        if v["border_seam_mae"] > 5.0:
            vetoes.append(f"V5 VIDEO_SEAM S{v['slide']:02d}: border_seam_mae={v['border_seam_mae']} (>5.0)")
        if v["loop_mae"] > 3.5:
            vetoes.append(f"V6 LOOP_JUMP S{v['slide']:02d}: loop_mae={v['loop_mae']} (>3.5)")
        if v["motion_energy"] < 1.5:
            vetoes.append(f"V7 LOW_MOTION S{v['slide']:02d}: motion_energy={v['motion_energy']} (<1.5)")
    if diag.get("missing_glyphs", 0) > 0:
        vetoes.append(f"V8 MISSING_GLYPHS: count={diag['missing_glyphs']} chars={diag.get('missing_glyph_chars', [])}")
    if expect_audio > 0 and (aud["mp4_with_aac_audio"] < expect_audio or aud["ooxml_unmuted_media_nodes"] < expect_audio):
        vetoes.append(f"V9 AUDIO_TRACK: expected>={expect_audio}, got aac={aud['mp4_with_aac_audio']} unmuted={aud['ooxml_unmuted_media_nodes']}")

    return {
        "pptx": str(pptx_path),
        "veto_count": len(vetoes),
        "vetoes": vetoes,
        "audio_audit": aud,
        "diagnostics": diag,
        "videos": vids,
        "contact_sheet": rep["contact_sheet"],
        "motion_filmstrip": rep["motion_filmstrip"],
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Closed-Loop Visual, Motion & Audio Critic (PPTX Cinema v3)")
    ap.add_argument("pptx", type=Path)
    ap.add_argument("critic_dir", type=Path)
    ap.add_argument("--expect-audio", type=int, default=0, help="Minimum number of unmuted AAC slides expected")
    ap.add_argument("--json-out", type=Path, default=None, help="Optional path to save full JSON report")
    args = ap.parse_args()

    out = run_critic(args.pptx, args.critic_dir, expect_audio=args.expect_audio)
    if args.json_out:
        args.json_out.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    print("=== PPTX CINEMA v3 CLOSED-LOOP CRITIC ===")
    print(f"Contact Sheet   : {out['contact_sheet']}")
    print(f"Motion Filmstrip: {out['motion_filmstrip']}")
    print(f"Hard Vetoes     : {out['veto_count']}")
    for v in out["vetoes"]:
        print("  -", v)
    if out["veto_count"] == 0:
        print("  ALL HARD VETOES PASSED (0 defects). Inspect contact sheet & filmstrip visually.")
    print(f"Audio Audit     : {json.dumps(out['audio_audit'])}")
    sys.exit(0 if out["veto_count"] == 0 else 2)


if __name__ == "__main__":
    main()
