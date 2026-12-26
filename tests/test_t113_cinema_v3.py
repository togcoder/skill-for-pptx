"""Unit & regression tests for T113 PPTX Cinema v3 domain-agnostic engine."""
from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path

import numpy as np
import pytest
import skia

REPO_ROOT = Path(__file__).resolve().parents[1]
V3_ENGINE = REPO_ROOT / "experiments" / "T113-20261225-workbench-cinema-v3" / "v3_engine"
DEMO_DIR = REPO_ROOT / "experiments" / "T113-20261225-workbench-cinema-v3" / "examples"

if str(V3_ENGINE) not in sys.path:
    sys.path.insert(0, str(V3_ENGINE))


def test_true_rgba_no_bgra_channel_swap():
    """Regression guard: Skia surface export must preserve pure Red/Blue without R<->B inversion."""
    surf = skia.Surface(16, 16)
    canvas = surf.getCanvas()
    canvas.clear(skia.ColorSetARGB(255, 220, 30, 30))
    arr = surf.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_8888_ColorType)
    assert arr.shape == (16, 16, 4)
    assert int(arr[8, 8, 0]) == 220 and int(arr[8, 8, 1]) == 30 and int(arr[8, 8, 2]) == 30


def test_vietnamese_glyph_gate_zero_missing():
    """Liberation Mono and DejaVu Sans must cover extended Vietnamese double-diacritic glyphs."""
    from style_packs import load_typefaces

    tfs = load_typefaces()
    sample = "ỀỒỞỎỂẮẲẾỄỐỔỖỶẢửẫĐđƯưƠơ 60fps — ±2.5%"
    for role in ("sans_reg", "sans_bold", "mono_reg", "mono_bold"):
        glyphs = skia.Font(tfs[role], 18.0).textToGlyphs(sample)
        assert all(g != 0 for g in glyphs), f"Missing glyph in {role}: {list(zip(sample, glyphs))}"


def test_v3_strict_rejects_unknown_keys(tmp_path: Path):
    """Strict schema preflight must fail loudly on unrecognized slide keys like 'bullets'."""
    from declarative_compiler import compile_story_spec

    bad_spec = {
        "title": "Bad Spec",
        "slides": [
            {
                "id": 1,
                "style": "vintage_lab",
                "layout": "split_right_visual",
                "title": "Valid Title",
                "bullets": ["Should be rejected in v3_strict"],
                "visual": {"type": "none"},
                "speaker_notes": "Notes",
            }
        ],
    }
    sp = tmp_path / "bad.json"
    sp.write_text(json.dumps(bad_spec), encoding="utf-8")
    with pytest.raises(ValueError):
        compile_story_spec(sp, tmp_path / "bad.pptx", mode="v3_strict")


def test_quickstart_demo_end_to_end_zero_vetoes(tmp_path: Path):
    """2-slide 60fps + Morph deck must compile with 0 XML errors and pass all critic vetoes."""
    if str(DEMO_DIR) not in sys.path:
        sys.path.insert(0, str(DEMO_DIR))
    from quickstart_cinema_demo import build_demo

    res = build_demo(tmp_path / "demo_run")
    assert res["compile"]["xml_errors"] == 0
    assert res["critic"]["veto_count"] == 0, f"Unexpected vetoes: {res['critic']['vetoes']}"
    assert res["critic"]["diagnostics"]["overlaps_1x"] == 0
    assert res["critic"]["diagnostics"]["overlaps_stress22"] == 0
    assert res["critic"]["diagnostics"]["missing_glyphs"] == 0
    assert res["critic"]["audio_audit"]["mp4_total"] == 2
    assert res["critic"]["audio_audit"]["ooxml_unmuted_media_nodes"] == 0


def test_optional_unmuted_aac_audio_muxing(tmp_path: Path):
    """Supplying audio_wav must mux 48 kHz AAC into MP4 and emit OOXML mute='0' media node."""
    from audio_mux import SR_HZ, audit_pptx_audio, write_wav_pcm16
    from declarative_compiler import compile_story_spec

    t = np.linspace(0.0, 0.5, int(SR_HZ * 0.5), endpoint=False)
    wav_path = write_wav_pcm16(tmp_path / "tone.wav", 0.5 * np.sin(2.0 * np.pi * 440.0 * t))
    spec = {
        "title": "Audio Test",
        "slides": [
            {
                "id": 1,
                "style": "cinema_obsidian",
                "layout": "split_right_visual",
                "transition": "none",
                "kicker": "AUDIO TEST",
                "title": "Synchronized 48 kHz AAC Track",
                "body": ["Verifies unmuted OOXML media node and AAC stream muxing."],
                "visual": {
                    "type": "parametric",
                    "archetype": "wave_interference",
                    "frames": 30,
                    "audio_wav": str(wav_path),
                },
                "speaker_notes": "Audio verification slide.",
            }
        ],
    }
    sp = tmp_path / "audio_spec.json"
    out_pptx = tmp_path / "audio_out.pptx"
    sp.write_text(json.dumps(spec), encoding="utf-8")
    res = compile_story_spec(sp, out_pptx, mode="v3_strict")
    assert res["xml_errors"] == 0
    aud = audit_pptx_audio(out_pptx)
    assert aud["mp4_total"] == 1
    assert aud["mp4_with_aac_audio"] == 1
    assert aud["ooxml_unmuted_media_nodes"] == 1
    with zipfile.ZipFile(out_pptx, "r") as zf:
        s1_xml = zf.read("ppt/slides/slide1.xml").decode("utf-8")
        assert 'mute="0"' in s1_xml and 'vol="80000"' in s1_xml
