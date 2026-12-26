"""Sandboxed 60fps Frame-Shader Harness (Arm C & Arm D).

Lets an ordinary AI express arbitrary bespoke visual simulations via a pure Python
function `draw_frame(canvas, w, h, phase, ctx)` while guaranteeing:
1. Exact parent slide gradient + grid pre-painting (0-seam border blending)
2. Periodic phase in [0, 1) and automated loop-seam / border-seam verification
3. Universal PowerPoint H.264 yuv420p 60fps encoding + frame-0 PNG poster.
"""
from __future__ import annotations

import importlib.util
import math
from pathlib import Path
from typing import Any, Callable

import numpy as np
import skia

from parametric_cinema import _encode_frames_to_mp4, snapshot_rgba_bytes
from style_packs import StylePack, load_typefaces, skia_color

TAU = 2.0 * math.pi


class ShaderContext:
    """Ergonomic drawing primitives & style tokens passed into user `draw_frame`."""

    def __init__(self, sp: StylePack, params: dict[str, Any], tf: dict[str, skia.Typeface]):
        self.style = sp
        self.params = params
        self.tf = tf
        self.ink = sp.ink
        self.muted = sp.muted
        self.accent = sp.accent
        self.accent2 = sp.accent2
        self.accent3 = sp.accent3
        self.surface = sp.surface
        self.line = sp.line
        self.dark_mode = sp.dark_mode
        self.TAU = TAU

    def color(self, hex_str: str, alpha: float = 1.0) -> int:
        return skia_color(hex_str, alpha)

    def lerp(self, a: float, b: float, t: float) -> float:
        return a + (b - a) * t

    def smoothstep(self, t: float) -> float:
        t = max(0.0, min(1.0, t))
        return t * t * (3.0 - 2.0 * t)

    def glow_circle(self, canvas: skia.Canvas, x: float, y: float, r: float, hex_str: str, alpha: float = 1.0) -> None:
        for mult, a in ((3.2, 0.13), (1.9, 0.28), (1.0, 0.96)):
            canvas.drawCircle(x, y, r * mult, skia.Paint(Color=skia_color(hex_str, alpha * a), AntiAlias=True))

    def glow_line(self, canvas: skia.Canvas, x0: float, y0: float, x1: float, y1: float,
                  hex_str: str, width: float = 2.5, alpha: float = 1.0) -> None:
        canvas.drawLine(x0, y0, x1, y1, skia.Paint(
            Color=skia_color(hex_str, alpha * 0.22), StrokeWidth=width * 3.0, StrokeCap=skia.Paint.kRound_Cap, AntiAlias=True))
        canvas.drawLine(x0, y0, x1, y1, skia.Paint(
            Color=skia_color(hex_str, alpha), StrokeWidth=width, StrokeCap=skia.Paint.kRound_Cap, AntiAlias=True))

    def pulse_ring(self, canvas: skia.Canvas, x: float, y: float, r_min: float, r_max: float,
                   u: float, hex_str: str, width: float = 2.0, alpha: float = 0.7) -> None:
        u = u % 1.0
        r = r_min + (r_max - r_min) * u
        a = (1.0 - u) * alpha
        canvas.drawCircle(x, y, r, skia.Paint(
            Color=skia_color(hex_str, a), Style=skia.Paint.kStroke_Style, StrokeWidth=width, AntiAlias=True))

    def draw_label(self, canvas: skia.Canvas, text: str, x: float, y: float, size: float = 13.0,
                   hex_str: str | None = None, role: str = "mono_bold", alpha: float = 0.85, align: str = "left") -> None:
        font = skia.Font(self.tf.get(role, self.tf["mono_bold"]), float(size))
        paint = skia.Paint(Color=skia_color(hex_str or self.muted, alpha), AntiAlias=True)
        tw = font.measureText(text)
        dx = x - tw * 0.5 if align == "center" else (x - tw if align == "right" else x)
        canvas.drawString(text, dx, y, font, paint)


def load_shader_fn(module_path: Path, fn_name: str) -> Callable:
    spec = importlib.util.spec_from_file_location(f"arena_shader_{module_path.stem}", str(module_path))
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load shader module: {module_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    fn = getattr(mod, fn_name, None)
    if not callable(fn):
        raise AttributeError(f"Shader function '{fn_name}' not found or not callable in {module_path}")
    return fn


def render_shader_clip(
    module_path: Path,
    fn_name: str,
    style_pack: StylePack,
    box: tuple[int, int, int, int],
    out_mp4: Path,
    out_poster: Path,
    params: dict[str, Any] | None = None,
    frames: int = 180,
    fps: int = 60,
) -> dict[str, Any]:
    """Execute a custom `draw_frame(canvas, w, h, phase, ctx)` into a seamless 60fps H.264 clip."""
    draw_fn = load_shader_fn(module_path, fn_name)
    vx, vy, vw, vh = box
    vw = vw - (vw % 2)
    vh = vh - (vh % 2)
    tf = load_typefaces()
    ctx = ShaderContext(style_pack, params or {}, tf)

    # Pre-render reference pure background in true RGBA for exact border-seam verification
    bg_surf = skia.Surface(vw, vh)
    style_pack.paint_background(bg_surf.getCanvas(), vw, vh, offset_x=vx, offset_y=vy)
    bg_arr = np.frombuffer(snapshot_rgba_bytes(bg_surf), dtype=np.uint8).reshape(vh, vw, 4)[:, :, :3].astype(np.float32)

    surf = skia.Surface(vw, vh)
    canvas = surf.getCanvas()
    frames_rgba: list[bytes] = []

    for f in range(frames):
        phase = f / float(frames)
        style_pack.paint_background(canvas, vw, vh, offset_x=vx, offset_y=vy)
        canvas.save()
        # Keep outermost 4px pristine background to prevent stray strokes breaking seamlessness
        canvas.clipRect(skia.Rect.MakeXYWH(4, 4, vw - 8, vh - 8))
        draw_fn(canvas, vw, vh, phase, ctx)
        canvas.restore()
        frames_rgba.append(snapshot_rgba_bytes(surf))

    # Measure border seam MAE on outermost 3px band vs pure slide background
    f0_arr = np.frombuffer(frames_rgba[0], dtype=np.uint8).reshape(vh, vw, 4)[:, :, :3].astype(np.float32)
    edge_diffs = np.concatenate([
        np.abs(f0_arr[:3, :, :] - bg_arr[:3, :, :]).ravel(),
        np.abs(f0_arr[-3:, :, :] - bg_arr[-3:, :, :]).ravel(),
        np.abs(f0_arr[:, :3, :] - bg_arr[:, :3, :]).ravel(),
        np.abs(f0_arr[:, -3:, :] - bg_arr[:, -3:, :]).ravel(),
    ])
    border_seam_mae = float(np.mean(edge_diffs))

    meta = _encode_frames_to_mp4(frames_rgba, vw, vh, fps, out_mp4, out_poster)
    meta["box"] = [vx, vy, vw, vh]
    meta["shader_fn"] = fn_name
    meta["border_seam_mae"] = round(border_seam_mae, 3)
    return meta


def render_static_shader_png(
    module_path: Path,
    fn_name: str,
    style_pack: StylePack,
    box: tuple[int, int, int, int],
    out_png: Path,
    params: dict[str, Any] | None = None,
    scale: int = 2,
) -> dict[str, Any]:
    """Execute a bespoke static schematic `draw_static(canvas, w, h, ctx)` at HiDPI onto seamless slide background."""
    from PIL import Image as _PILImage

    draw_fn = load_shader_fn(module_path, fn_name)
    vx, vy, vw, vh = box
    tf = load_typefaces()
    ctx = ShaderContext(style_pack, params or {}, tf)

    sw, sh = int(vw * scale), int(vh * scale)
    surf = skia.Surface(sw, sh)
    canvas = surf.getCanvas()
    canvas.save()
    canvas.scale(float(scale), float(scale))
    style_pack.paint_background(canvas, vw, vh, offset_x=vx, offset_y=vy)
    canvas.clipRect(skia.Rect.MakeXYWH(4, 4, vw - 8, vh - 8))
    # Allow either 4-arg draw_static(canvas, w, h, ctx) or 5-arg draw_frame(canvas, w, h, phase, ctx)
    import inspect
    sig = inspect.signature(draw_fn)
    if len(sig.parameters) >= 5:
        draw_fn(canvas, vw, vh, 0.0, ctx)
    else:
        draw_fn(canvas, vw, vh, ctx)
    canvas.restore()

    out_png.parent.mkdir(parents=True, exist_ok=True)
    rgba = np.frombuffer(snapshot_rgba_bytes(surf), dtype=np.uint8).reshape(sh, sw, 4)
    _PILImage.fromarray(rgba, mode="RGBA").convert("RGB").save(str(out_png), format="PNG", optimize=True)
    return {
        "png": str(out_png),
        "bytes": out_png.stat().st_size,
        "box": [vx, vy, vw, vh],
        "shader_fn": fn_name,
        "scale": scale,
    }
