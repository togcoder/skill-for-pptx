"""Topic-agnostic quickstart demo for PPTX Cinema v3 Engine.

Builds a 2-slide native PowerPoint deck with:
- Dual-scale (1.0x & +22% Windows stress) Skia layout & Vietnamese glyph safety
- 60fps true-RGBA seamless video stage (zero border seam, periodic loop)
- Native PowerPoint Morph transition (!!actor continuity)
- Closed-loop automated critic verification
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

ENGINE_DIR = Path(__file__).resolve().parents[1] / "v3_engine"
sys.path.insert(0, str(ENGINE_DIR))

from declarative_compiler import compile_story_spec
from critic_audit import run_critic


def build_demo(out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    spec = {
        "title": "PPTX Cinema v3 Quickstart Demo",
        "slides": [
            {
                "id": 1,
                "style": "vintage_lab",
                "layout": "split_right_visual",
                "transition": "none",
                "kicker": "ACT I · EDITORIAL ARCHITECTURE",
                "title": "Declarative Layout & Zero-Overlap Typography",
                "subtitle": "Dual-scale metric solver guarantees clean Vietnamese & Latin wrapping",
                "body": [
                    "Separates narrative content (JSON) from geometry, OOXML, and 60fps rendering.",
                    "Tiếng Việt đầy đủ dấu kiểm định bằng Liberation Mono và DejaVu Sans."
                ],
                "stats": [
                    {"value": "0", "label": "Text overlaps (1.0x & +22%)"},
                    {"value": "60 fps", "label": "Native H.264 yuv420p"}
                ],
                "visual": {"type": "parametric", "archetype": "wave_interference", "frames": 60},
                "morph_actors": [{"name": "!!accent_bar", "kind": "rect", "x": 96, "y": 930, "w": 160, "h": 12}],
                "speaker_notes": "Slide 1 demonstrates dual-scale typography and a borderless 60fps motion stage."
            },
            {
                "id": 2,
                "style": "cyanotype_blueprint",
                "layout": "wide_stage_bottom_cols",
                "transition": "morph",
                "kicker": "ACT II · MOTION CONTINUITY",
                "title": "Causal Morph Transition & Multi-Act Visual Contrast",
                "columns": [
                    {"label": "True RGBA", "text": "Explicit kRGBA_8888 export eliminates Linux BGRA channel swaps."},
                    {"label": "Seamless Loop", "text": "Integer-harmonic phase guarantees smooth playback with zero frame jump."},
                    {"label": "Closed-Loop Critic", "text": "Audits raw OOXML and decoded video frames before shipping."}
                ],
                "visual": {"type": "parametric", "archetype": "carrier_flow", "frames": 60},
                "morph_actors": [{"name": "!!accent_bar", "kind": "rect", "x": 520, "y": 930, "w": 280, "h": 12}],
                "speaker_notes": "Slide 2 transitions via native Morph while shifting palette into cyanotype blueprint."
            }
        ]
    }
    spec_path = out_dir / "quickstart_spec.json"
    pptx_path = out_dir / "quickstart_cinema_v3.pptx"
    spec_path.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
    compile_res = compile_story_spec(spec_path, pptx_path, mode="v3_strict")
    critic_res = run_critic(pptx_path, out_dir / "critic_audit")
    return {"compile": compile_res, "critic": critic_res, "pptx": str(pptx_path)}


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix="pptx_v3_demo_"))
    res = build_demo(target)
    print(f"Built: {res['pptx']} | XML errors={res['compile']['xml_errors']} | Vetoes={res['critic']['veto_count']}")
    sys.exit(0 if res["critic"]["veto_count"] == 0 else 1)
