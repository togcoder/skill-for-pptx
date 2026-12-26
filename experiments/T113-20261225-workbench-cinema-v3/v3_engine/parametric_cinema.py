"""Parametric 60fps Seamless-Loop Cinema Viewport Engine (Arm B).

Provides 6 domain-agnostic, mathematically periodic (phase in [0, 1)) 60fps physics/data
motion archetypes that automatically inherit the parent slide's exact StylePack gradient
and procedural grid for zero-seam border blending inside Microsoft PowerPoint.
"""
from __future__ import annotations

import math
import subprocess
from pathlib import Path
from typing import Any

import imageio_ffmpeg
import numpy as np
import skia

from style_packs import StylePack, skia_color, load_typefaces

TAU = 2.0 * math.pi


def snapshot_rgba_bytes(surf: skia.Surface) -> bytes:
    """Read Skia surface pixels strictly in true RGBA8888 order (prevents Linux BGRA->RGBA R/B swap)."""
    img = surf.makeImageSnapshot()
    arr = img.toarray(colorType=skia.ColorType.kRGBA_8888_ColorType)
    return np.ascontiguousarray(arr, dtype=np.uint8).tobytes()


def _encode_frames_to_mp4(
    frames_rgba: list[bytes],
    w: int,
    h: int,
    fps: int,
    out_mp4: Path,
    out_poster: Path,
) -> dict[str, Any]:
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    out_poster.parent.mkdir(parents=True, exist_ok=True)

    # Save exact frame-0 PNG poster
    from PIL import Image as _PILImage
    a0_rgba = np.frombuffer(frames_rgba[0], dtype=np.uint8).reshape(h, w, 4)
    _PILImage.fromarray(a0_rgba, mode="RGBA").convert("RGB").save(str(out_poster), format="PNG", optimize=True)

    # Compute exact loop seam MAE between frame 0 and last frame
    a0 = a0_rgba[:, :, :3].astype(np.float32)
    a_last = np.frombuffer(frames_rgba[-1], dtype=np.uint8).reshape(h, w, 4)[:, :, :3].astype(np.float32)
    a_mid = np.frombuffer(frames_rgba[len(frames_rgba) // 2], dtype=np.uint8).reshape(h, w, 4)[:, :, :3].astype(np.float32)
    loop_mae = float(np.mean(np.abs(a0 - a_last)))
    motion_delta = float(np.mean(np.abs(a0 - a_mid)))

    ffmpeg_bin = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ffmpeg_bin, "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-pix_fmt", "rgba",
        "-s", f"{w}x{h}",
        "-r", str(fps),
        "-i", "-",
        "-an",
        "-c:v", "libx264",
        "-profile:v", "high",
        "-level", "4.1",
        "-pix_fmt", "yuv420p",
        "-preset", "fast",
        "-crf", "19",
        "-g", str(fps),
        "-movflags", "+faststart",
        str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None
    for buf in frames_rgba:
        proc.stdin.write(buf)
    proc.stdin.close()
    err = proc.stderr.read() if proc.stderr is not None else b""
    proc.wait(timeout=90)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed ({proc.returncode}): {err.decode('utf-8', 'ignore')[-500:]}")

    return {
        "mp4": str(out_mp4),
        "poster": str(out_poster),
        "mp4_bytes": out_mp4.stat().st_size,
        "poster_bytes": out_poster.stat().st_size,
        "frames": len(frames_rgba),
        "fps": fps,
        "loop_mae": round(loop_mae, 3),
        "motion_delta": round(motion_delta, 3),
    }


def _glow_dot(canvas: skia.Canvas, x: float, y: float, r: float, color_hex: str, alpha: float = 1.0) -> None:
    for mult, a in ((3.2, 0.14), (1.9, 0.30), (1.0, 0.95)):
        canvas.drawCircle(x, y, r * mult, skia.Paint(Color=skia_color(color_hex, alpha * a), AntiAlias=True))


def _draw_archetype_frame(
    archetype: str,
    canvas: skia.Canvas,
    w: int,
    h: int,
    phase: float,
    sp: StylePack,
    params: dict[str, Any],
    tf: dict[str, skia.Typeface],
) -> None:
    c_acc = params.get("accent", sp.accent)
    c_acc2 = params.get("accent2", sp.accent2)
    c_acc3 = params.get("accent3", sp.accent3)
    c_ink = sp.ink
    c_line = sp.line
    pad = 24.0

    if archetype == "carrier_flow":
        # Universal 3-zone junction/channel flow with barrier modulation and dual carriers
        n_particles = int(params.get("particles", 28))
        gate_pulse = 0.5 + 0.5 * math.sin(TAU * phase)
        x1 = w * 0.30
        x2 = w * 0.70
        cy = h * 0.52
        ch_h = h * 0.52
        top_y = cy - ch_h * 0.5

        # Draw 3 substrate zones with soft translucent fills
        for zx, zw, col, al in (
            (pad, x1 - pad - 4, c_acc3, 0.16),
            (x1 + 4, x2 - x1 - 8, c_acc2, 0.10 + 0.12 * gate_pulse),
            (x2 + 4, w - pad - x2 - 4, c_acc, 0.16),
        ):
            canvas.drawRoundRect(
                skia.Rect.MakeXYWH(zx, top_y, zw, ch_h), 12, 12,
                skia.Paint(Color=skia_color(col, al), AntiAlias=True),
            )
            canvas.drawRoundRect(
                skia.Rect.MakeXYWH(zx, top_y, zw, ch_h), 12, 12,
                skia.Paint(Color=skia_color(col, 0.55), Style=skia.Paint.kStroke_Style, StrokeWidth=1.8, AntiAlias=True),
            )

        # Gate electrode top cap + electric field vertical lines
        gate_w = (x2 - x1) * 0.64
        gx = (x1 + x2 - gate_w) * 0.5
        canvas.drawRoundRect(
            skia.Rect.MakeXYWH(gx, top_y - 36, gate_w, 24), 6, 6,
            skia.Paint(Color=skia_color(c_acc2, 0.85), AntiAlias=True),
        )
        for k in range(7):
            fx = gx + (k + 0.5) * (gate_w / 7.0)
            flen = (ch_h * 0.42) * (0.4 + 0.6 * gate_pulse)
            canvas.drawLine(
                fx, top_y - 10, fx, top_y + flen,
                skia.Paint(Color=skia_color(c_acc2, 0.25 + 0.45 * gate_pulse), StrokeWidth=1.5, AntiAlias=True),
            )

        # Flowing carrier streams (exact integer harmonic wrap)
        for i in range(n_particles):
            lane = (i % 5) - 2
            u = (phase * 2.0 + i / n_particles) % 1.0
            px = pad + 18 + u * (w - 2 * pad - 36)
            pinch = 1.0 - 0.32 * math.exp(-((u - 0.5) / 0.18) ** 2) * (1.0 - 0.5 * gate_pulse)
            py = cy + lane * (ch_h * 0.14) * pinch + 6.0 * math.sin(TAU * (phase * 2.0 + u * 3.0 + i * 0.2))
            fade = math.sin(math.pi * u) ** 0.5
            col = c_acc if i % 2 == 0 else c_acc3
            _glow_dot(canvas, px, py, 4.5 + 1.5 * (i % 2), col, alpha=fade)

        # Bottom potential waveform trace
        path = skia.Path()
        for step in range(80):
            u = step / 79.0
            px = pad + u * (w - 2 * pad)
            wave = 16.0 * math.sin(TAU * (u * 3.0 - phase * 2.0)) * (0.4 + 0.6 * gate_pulse)
            py = top_y + ch_h + 38 + wave
            if step == 0:
                path.moveTo(px, py)
            else:
                path.lineTo(px, py)
        canvas.drawPath(path, skia.Paint(Color=skia_color(c_acc, 0.78), Style=skia.Paint.kStroke_Style, StrokeWidth=2.4, AntiAlias=True))

    elif archetype == "wave_interference":
        # Universal 2D optical/lithography focusing + mirror reflections + scanning beam
        cx_src = w * 0.14
        cy_src = h * 0.50
        tx = w * 0.84
        ty = h * 0.50

        # Pulsing droplet / wave source
        pulse = 0.5 + 0.5 * math.sin(TAU * phase * 2.0)
        _glow_dot(canvas, cx_src, cy_src, 10 + 4 * pulse, c_acc2, 1.0)

        # Concentric expanding wavefront arcs
        n_rings = 9
        for k in range(n_rings):
            u = (phase + k / n_rings) % 1.0
            rad = 18.0 + u * (w * 0.44)
            al = (1.0 - u) * 0.55
            arc_rect = skia.Rect.MakeXYWH(cx_src - rad, cy_src - rad, rad * 2, rad * 2)
            canvas.drawArc(
                arc_rect, -52, 104, False,
                skia.Paint(Color=skia_color(c_acc, al), Style=skia.Paint.kStroke_Style, StrokeWidth=2.0, AntiAlias=True),
            )

        # Focusing mirrors / Bragg optics elements
        mx = w * 0.52
        for sgn in (-1, 1):
            my = cy_src + sgn * h * 0.28
            canvas.drawRoundRect(
                skia.Rect.MakeXYWH(mx - 42, my - 10, 84, 20), 6, 6,
                skia.Paint(Color=skia_color(c_acc, 0.75), AntiAlias=True),
            )
            # Reflected beams to scanning target
            scan_y = ty + math.sin(TAU * phase) * (h * 0.24)
            canvas.drawLine(
                cx_src, cy_src, mx, my,
                skia.Paint(Color=skia_color(c_acc2, 0.42), StrokeWidth=2.0, AntiAlias=True),
            )
            canvas.drawLine(
                mx, my, tx, scan_y,
                skia.Paint(Color=skia_color(c_acc, 0.72), StrokeWidth=2.4, AntiAlias=True),
            )

        # Target wafer / screen with live scanning laser dot & written lithography trace
        scan_y = ty + math.sin(TAU * phase) * (h * 0.24)
        canvas.drawRoundRect(
            skia.Rect.MakeXYWH(tx - 8, h * 0.14, 16, h * 0.72), 4, 4,
            skia.Paint(Color=skia_color(c_line, 0.55), AntiAlias=True),
        )
        # Fine nanoscale feature lines glowing near scan head
        for j in range(18):
            ly = h * 0.18 + j * (h * 0.64 / 17.0)
            dist = abs(ly - scan_y)
            glow = math.exp(-(dist / 42.0) ** 2)
            canvas.drawLine(
                tx + 16, ly, tx + 16 + 26 + 38 * glow, ly,
                skia.Paint(Color=skia_color(c_acc2 if glow > 0.4 else c_acc, 0.30 + 0.68 * glow), StrokeWidth=2.2, AntiAlias=True),
            )
        _glow_dot(canvas, tx, scan_y, 7.5, c_acc2, 1.0)

    elif archetype == "exponential_curve":
        # Universal logarithmic/exponential scaling curve with travelling energy packets
        left, right = 48.0, w - 36.0
        top, bot = 36.0, h - 48.0
        gw, gh = right - left, bot - top

        # Subtle reference axes & log horizontals
        for k in range(5):
            gy = bot - k * (gh / 4.0)
            canvas.drawLine(left, gy, right, gy, skia.Paint(Color=skia_color(c_line, 0.28), StrokeWidth=1.0))
        canvas.drawLine(left, bot, right, bot, skia.Paint(Color=skia_color(c_ink, 0.65), StrokeWidth=2.0))
        canvas.drawLine(left, top, left, bot, skia.Paint(Color=skia_color(c_ink, 0.65), StrokeWidth=2.0))

        # Exponential curve fill & glowing stroke
        pts = []
        for s in range(90):
            u = s / 89.0
            y_norm = (math.exp(3.4 * u) - 1.0) / (math.exp(3.4) - 1.0)
            pts.append((left + u * gw, bot - y_norm * gh * 0.92))

        fill_p = skia.Path()
        fill_p.moveTo(left, bot)
        for px, py in pts:
            fill_p.lineTo(px, py)
        fill_p.lineTo(right, bot)
        fill_p.close()
        sh = skia.GradientShader.MakeLinear(
            points=[skia.Point(left, top), skia.Point(left, bot)],
            colors=[skia_color(c_acc, 0.34), skia_color(c_acc, 0.02)],
        )
        canvas.drawPath(fill_p, skia.Paint(Shader=sh, AntiAlias=True))

        curve_p = skia.Path()
        for idx, (px, py) in enumerate(pts):
            if idx == 0:
                curve_p.moveTo(px, py)
            else:
                curve_p.lineTo(px, py)
        canvas.drawPath(curve_p, skia.Paint(Color=skia_color(c_acc, 0.92), Style=skia.Paint.kStroke_Style, StrokeWidth=3.2, AntiAlias=True))

        # Periodic travelling highlight pulses along curve + vertical scan
        for k in range(3):
            u = (phase + k / 3.0) % 1.0
            y_norm = (math.exp(3.4 * u) - 1.0) / (math.exp(3.4) - 1.0)
            px = left + u * gw
            py = bot - y_norm * gh * 0.92
            fade = math.sin(math.pi * u) ** 0.4
            canvas.drawLine(px, bot, px, py, skia.Paint(Color=skia_color(c_acc2, 0.25 * fade), StrokeWidth=1.4))
            _glow_dot(canvas, px, py, 6.0, c_acc2, fade)

        # Pulsing milestone nodes
        for mu in (0.12, 0.38, 0.64, 0.88):
            y_norm = (math.exp(3.4 * mu) - 1.0) / (math.exp(3.4) - 1.0)
            mx = left + mu * gw
            my = bot - y_norm * gh * 0.92
            ring_r = 9.0 + 9.0 * ((phase + mu) % 1.0)
            ring_a = (1.0 - ((phase + mu) % 1.0)) * 0.55
            canvas.drawCircle(mx, my, ring_r, skia.Paint(Color=skia_color(c_acc, ring_a), Style=skia.Paint.kStroke_Style, StrokeWidth=1.8, AntiAlias=True))
            canvas.drawCircle(mx, my, 5.5, skia.Paint(Color=skia_color(c_acc2, 0.95), AntiAlias=True))

    elif archetype == "layer_stack_3d":
        # Universal 3D stacked nanosheets / 3D IC / GAA channel wrapping architecture
        n_layers = int(params.get("layers", 4))
        cx, cy = w * 0.50, h * 0.54
        bw, bh = w * 0.56, h * 0.11
        gap = h * 0.145
        y0 = cy - (n_layers - 1) * gap * 0.5

        # Outer surrounding gate jacket pulsing softly
        gp = 0.5 + 0.5 * math.sin(TAU * phase)
        gate_rect = skia.Rect.MakeXYWH(cx - bw * 0.28, y0 - bh * 0.9, bw * 0.56, (n_layers - 1) * gap + bh * 1.8)
        canvas.drawRoundRect(gate_rect, 14, 14, skia.Paint(Color=skia_color(c_acc2, 0.14 + 0.12 * gp), AntiAlias=True))
        canvas.drawRoundRect(
            gate_rect, 14, 14,
            skia.Paint(Color=skia_color(c_acc2, 0.72), Style=skia.Paint.kStroke_Style, StrokeWidth=2.4, AntiAlias=True),
        )

        # Stacked horizontal sheets with 3D perspective slant + moving electron packets inside each sheet
        for li in range(n_layers):
            ly = y0 + li * gap + 4.0 * math.sin(TAU * (phase + li * 0.25))
            poly = skia.Path()
            poly.moveTo(cx - bw * 0.5, ly - bh * 0.32)
            poly.lineTo(cx + bw * 0.44, ly - bh * 0.52)
            poly.lineTo(cx + bw * 0.5, ly + bh * 0.32)
            poly.lineTo(cx - bw * 0.44, ly + bh * 0.52)
            poly.close()
            canvas.drawPath(poly, skia.Paint(Color=skia_color(c_acc, 0.24), AntiAlias=True))
            canvas.drawPath(poly, skia.Paint(Color=skia_color(c_acc, 0.85), Style=skia.Paint.kStroke_Style, StrokeWidth=2.0, AntiAlias=True))

            for k in range(5):
                u = (phase * 2.0 + k / 5.0 + li * 0.17) % 1.0
                px = (cx - bw * 0.44) + u * (bw * 0.88)
                py = ly - (u - 0.5) * (bh * 0.24)
                fade = math.sin(math.pi * u) ** 0.4
                _glow_dot(canvas, px, py, 4.8, c_acc2 if li % 2 else c_acc, fade)

    elif archetype == "matrix_flow":
        # Universal parallel systolic / tensor compute grid + stacked memory bandwidth lanes
        cols = int(params.get("cols", 6))
        rows = int(params.get("rows", 5))
        grid_x0 = w * 0.34
        grid_y0 = h * 0.14
        gw = w * 0.58
        gh = h * 0.72
        cw = gw / cols
        ch = gh / rows

        # Left HBM stacked memory blocks feeding parallel lanes
        mem_x = w * 0.06
        mem_w = w * 0.16
        for r in range(rows):
            ry = grid_y0 + r * ch + 4
            rh = ch - 10
            pulse = 0.5 + 0.5 * math.sin(TAU * (phase * 2.0 - r * 0.18))
            canvas.drawRoundRect(
                skia.Rect.MakeXYWH(mem_x, ry, mem_w, rh), 6, 6,
                skia.Paint(Color=skia_color(c_acc2, 0.22 + 0.26 * pulse), AntiAlias=True),
            )
            canvas.drawRoundRect(
                skia.Rect.MakeXYWH(mem_x, ry, mem_w, rh), 6, 6,
                skia.Paint(Color=skia_color(c_acc2, 0.80), Style=skia.Paint.kStroke_Style, StrokeWidth=1.8, AntiAlias=True),
            )
            # High-bandwidth interposer bus line + streaming packets
            by = ry + rh * 0.5
            canvas.drawLine(mem_x + mem_w, by, grid_x0, by, skia.Paint(Color=skia_color(c_acc2, 0.40), StrokeWidth=2.0))
            for k in range(3):
                u = (phase * 2.0 + k / 3.0 + r * 0.14) % 1.0
                px = mem_x + mem_w + u * (grid_x0 - (mem_x + mem_w))
                _glow_dot(canvas, px, by, 4.0, c_acc2, math.sin(math.pi * u) ** 0.4)

        # Diagonal systolic wave sweeping across tensor grid
        for r in range(rows):
            for c in range(cols):
                diag = (r + c) / max(1.0, (rows + cols - 2))
                wave = 0.5 + 0.5 * math.cos(TAU * (phase * 2.0 - diag * 1.4))
                tx = grid_x0 + c * cw + 5
                ty = grid_y0 + r * ch + 5
                tw = cw - 10
                th = ch - 10
                col = c_acc if wave > 0.55 else c_acc3
                canvas.drawRoundRect(
                    skia.Rect.MakeXYWH(tx, ty, tw, th), 7, 7,
                    skia.Paint(Color=skia_color(col, 0.14 + 0.52 * (wave ** 2)), AntiAlias=True),
                )
                canvas.drawRoundRect(
                    skia.Rect.MakeXYWH(tx, ty, tw, th), 7, 7,
                    skia.Paint(Color=skia_color(col, 0.45 + 0.45 * wave), Style=skia.Paint.kStroke_Style, StrokeWidth=1.6, AntiAlias=True),
                )
                if wave > 0.72:
                    _glow_dot(canvas, tx + tw * 0.5, ty + th * 0.5, 3.8 * wave, c_acc2, wave)

    else:
        # "orbital_constellation": Universal concentric cycles / deep-field parallax
        cx, cy = w * 0.50, h * 0.50
        max_r = min(w, h) * 0.42
        # Subtle parallax starfield
        for i in range(45):
            ang = i * 2.39996
            rr = max_r * (0.18 + 0.85 * ((i * 37) % 100) / 100.0)
            sx = cx + math.cos(ang + phase * TAU * (0.1 if i % 2 else -0.1)) * rr
            sy = cy + math.sin(ang + phase * TAU * (0.1 if i % 2 else -0.1)) * rr * 0.88
            tw = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(TAU * (phase * 2.0 + i * 0.13)))
            canvas.drawCircle(sx, sy, 1.8 + (i % 3) * 0.8, skia.Paint(Color=skia_color(c_ink, 0.45 * tw), AntiAlias=True))
        for k, frac in enumerate((0.36, 0.64, 0.90)):
            r = max_r * frac
            canvas.drawCircle(cx, cy, r, skia.Paint(Color=skia_color(c_line, 0.42), Style=skia.Paint.kStroke_Style, StrokeWidth=1.5, AntiAlias=True))
            n_nodes = 3 + k * 2
            for j in range(n_nodes):
                a = TAU * (phase * (1 if k % 2 == 0 else -1) + j / n_nodes)
                nx = cx + math.cos(a) * r
                ny = cy + math.sin(a) * r
                _glow_dot(canvas, nx, ny, 5.2 - k * 0.6, c_acc if k == 0 else (c_acc2 if k == 1 else c_acc3), 0.95)
        _glow_dot(canvas, cx, cy, 12.0 + 2.5 * math.sin(TAU * phase * 2.0), c_acc, 1.0)


def render_parametric_clip(
    archetype: str,
    style_pack: StylePack,
    box: tuple[int, int, int, int],
    out_mp4: Path,
    out_poster: Path,
    params: dict[str, Any] | None = None,
    frames: int = 180,
    fps: int = 60,
) -> dict[str, Any]:
    """Render a seamless 60fps H.264 clip for a parametric archetype aligned to slide coordinates."""
    vx, vy, vw, vh = box
    # H.264 yuv420p requires even width and height
    vw = vw - (vw % 2)
    vh = vh - (vh % 2)
    params = params or {}
    tf = load_typefaces()

    surf = skia.Surface(vw, vh)
    canvas = surf.getCanvas()
    frames_rgba: list[bytes] = []
    for f in range(frames):
        phase = f / float(frames)
        style_pack.paint_background(canvas, vw, vh, offset_x=vx, offset_y=vy)
        _draw_archetype_frame(archetype, canvas, vw, vh, phase, style_pack, params, tf)
        frames_rgba.append(snapshot_rgba_bytes(surf))

    meta = _encode_frames_to_mp4(frames_rgba, vw, vh, fps, out_mp4, out_poster)
    meta["box"] = [vx, vy, vw, vh]
    meta["archetype"] = archetype
    return meta
