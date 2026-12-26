# Skill: PPTX Cinema v3 Architecture (Domain-Agnostic)

A general-purpose engineering skill enabling any AI author to produce cinema-grade,
multi-style, 60 fps, zero-overlap native Microsoft PowerPoint (`.pptx`) presentations
across **any subject domain** — from executive storytelling to quantitative technical decks.

## Core Design Principle: Separate Narrative, Style, Motion, and Layout

Never hand-code thousands of lines of raw OOXML/coordinate Python per presentation.
Instead, author only two compact artifacts and let the deterministic engine enforce
typography, margins, codec compatibility, and zero-seam visual blending:

1. **`story_spec.json`** — Strict declarative narrative (`--mode v3_strict`): slide
   act identity, Style Pack, Editorial Layout, causal Morph links (`!!actor`),
   quantitative callouts, and speaker notes. Unknown keys (e.g. `bullets`, `heading`)
   and empty slots are rejected at preflight rather than silently dropped.
2. **`scenes.py`** *(optional for custom visuals)* — Compact domain-authentic Skia
   draw functions (`40–90` lines/scene) implementing two contracts:
   - **60 fps Seamless Motion Shader (`"type": "shader"`):** `def fn(canvas, w, h, phase, ctx):`
     rendered at 60 fps (`phase in [0, 1)`) onto the slide's exact background gradient/grid
     using explicit `kRGBA_8888_ColorType` (preventing Linux BGRA channel swaps) and encoded
     to universal H.264 `yuv420p` (`border_seam_mae <= 2.0`, `loop_mae <= 2.5`).
   - **2x HiDPI Custom Static Diagram (`"type": "static_shader"`):** `def fn(canvas, w, h, ctx):`
     rendered at retina 2x resolution onto the slide's exact background, eliminating generic
     placeholder bars/rings on non-video slides.
   - **Optional Synchronized Audio (`"audio_wav"` inside `"visual"`):** Path to a normalized
     48 kHz 16-bit PCM WAV (`audio_mux.write_wav_pcm16`); automatically muxed into 48 kHz AAC
     inside the MP4 with OOXML `<p:cMediaNode mute="0" vol="80000">`. Omit for silent looping
     ambient clips (`mute="1"` by default).

---

## 1. Strict `story_spec.json` Schema (`--mode v3_strict`)

Root object: `{"title": "...", "slides": [ ... ]}`

Allowed keys per slide object:
- `"id"` (int, `1..N`), `"style"` (one of 7 Style Packs), `"layout"` (one of 7 Editorial Layouts)
- `"transition"`: `"none"` (Slide 1), `"fade"` (default), or `"morph"` (use 2–3 causal Morphs
  per deck, linking matching `"!!actor_id"` entries in `"morph_actors"` across consecutive slides;
  the compiler automatically sets video start delay `>= 960 ms` on Morph slides)
- `"kicker"`, `"title"`, `"subtitle"`, `"body"` (list of concise strings)
- `"columns"` (list of `{"label": "...", "text": "..."}`), `"stats"` (list of `{"value": "...", "label": "..."}`)
- `"hero_metric"`, `"hero_unit"` (for `"stat_hero_split"`), `"footer"`
- `"visual"` (`{"type": "shader"|"static_shader"|"parametric"|"vector_diagram"|"none", ...}`)
- `"morph_actors"` (list of `{"name": "!!id", "kind": "rect"|"ellipse", "x": ..., "y": ..., "w": ..., "h": ...}`)
- `"speaker_notes"` (presenter narration for every slide)

---

## 2. Seven Executable Style Packs & Multi-Act Contrast

Assign distinct tonal worlds across presentation Acts so consecutive Acts separate clearly
(`min_act_rgb >= 60.0` verified by `critic_audit.py`):

| Style Pack | Visual Grammar | Palette Family |
|---|---|---|
| `vintage_lab` | Editorial engraving, double hairline rules, Serif + Sans | Warm parchment (light) |
| `swiss_precision` | International Typographic red/cobalt rules, crisp sans | Clean off-white (light) |
| `bauhaus_editorial` | Primary geometric vertical accent bar, modernist grid | Warm cream (light) |
| `cyanotype_blueprint` | Technical blueprint grid with cyan/amber ink | Deep cyanotype blue (mid-dark) |
| `neo_brutalist` | High-voltage accent banner, bold contrast | Matte charcoal (dark) |
| `cinema_obsidian` | Widescreen obsidian cinema with gold/cyan highlights | Deep obsidian (dark) |
| `museum_quiet` | Generous breathing room & calm serif thesis | Soft stone (light) |

---

## 3. Seven Anti-Slop Editorial Layouts & Typography Guarantees

Vary layouts across slides (never repeat identical templates on adjacent slides):
`cover_hero`, `split_right_visual`, `split_left_visual`, `wide_stage_bottom_cols`,
`stat_hero_split`, `three_column_editorial`, `epilogue_quiet`.

Built-in geometric guarantees enforced by `declarative_compiler.py`:
- **Dual-Scale Metric Solver (`1.0x` and `+22%`):** Measures true Skia text wrapping at both
  native width and `+22%` Windows font-width expansion so slides do not overflow when opened
  in Microsoft PowerPoint on Windows.
- **Unicode / Vietnamese Glyph Gate:** Rejects unsupported glyphs/emoji before rendering and
  maps monospace roles to `Liberation Mono` and sans/serif to `DejaVu Sans`/`DejaVu Serif`
  (zero missing Vietnamese diacritics).

---

## 4. Data-to-Visual Decoupling Pattern (For Quantitative or Technical Decks)

When a deck presents quantitative charts, engineering schematics, or simulations derived from
external data or drawings:
1. **Compute First, Render Second:** Run a standalone analysis/solver script that exports
   verified curves and KPIs into a structured file (`telemetry.json` / `traces.npz`).
2. **Single Source of Truth:** Both `story_spec.json` text callouts and `scenes.py` plots
   must read from that exported telemetry file — never eyeball or approximate numbers inside
   drawing code.
3. **Explicit Assumption Card:** Whenever modeling or statistical conventions affect a chart
   (e.g. normalization scale, boundary condition, or metric definition), disclose them concisely
   on an upfront methodology slide so reviewers can audit conventions transparently.

---

## 5. Mandatory Closed-Loop Visual Critic Workflow

```bash
# 1. Compile with strict schema + Unicode glyph validation
python3 v3_engine/declarative_compiler.py story_spec.json deck.pptx --mode v3_strict

# 2. Run neutral OOXML + OpenCV/ffmpeg critic (generates Contact Sheet & 4-Frame Motion Filmstrip)
python3 v3_engine/critic_audit.py deck.pptx ./critic_out
```

Inspect **both** generated images (`contact_sheet.png` and `motion_filmstrip.png`) visually,
resolve every hard veto (`V1`–`V9`: overlaps, `+22%` overflows, margins, z-order, border seam
`> 5.0`, loop jump `> 3.5`, low motion `< 1.5`, missing glyphs, expected audio), and re-verify
once before delivering. Final visual and playback verification belongs in Microsoft PowerPoint
Desktop (`D001`).
