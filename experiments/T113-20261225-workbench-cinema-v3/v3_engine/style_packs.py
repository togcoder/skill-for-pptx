"""Executable Graphic-Design Style Packs for the PPTX Cinema Arena.

Each Style Pack defines a coherent, topic-agnostic visual grammar:
- Slide background gradient & procedural texture/grid (shared between OOXML slide and 60fps viewports)
- Typography hierarchy with Vietnamese-safe fonts (DejaVu / Noto / Liberation fallbacks)
- Accent palette, editorial dividers, border motifs, and Morph accent tones.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any
import skia

CANVAS_W = 1920
CANVAS_H = 1080


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def skia_color(h: str, alpha: float = 1.0) -> int:
    r, g, b = hex_to_rgb(h)
    return skia.ColorSetARGB(int(round(max(0.0, min(1.0, alpha)) * 255)), r, g, b)


def load_typefaces() -> dict[str, skia.Typeface]:
    fm = skia.FontMgr()

    def _pick(cands: list[tuple[str, skia.FontStyle]]) -> skia.Typeface:
        for fam, st in cands:
            tf = fm.matchFamilyStyle(fam, st)
            if tf is not None:
                return tf
        return skia.Typeface()

    reg = skia.FontStyle.Normal()
    bold = skia.FontStyle.Bold()
    ital = skia.FontStyle.Italic()
    return {
        "serif_reg": _pick([("Georgia", reg), ("DejaVu Serif", reg), ("Liberation Serif", reg)]),
        "serif_bold": _pick([("Georgia", bold), ("DejaVu Serif", bold), ("Liberation Serif", bold)]),
        "serif_ital": _pick([("Georgia", ital), ("DejaVu Serif", ital), ("Liberation Serif", ital)]),
        "sans_reg": _pick([("DejaVu Sans", reg), ("Liberation Sans", reg), ("Arial", reg)]),
        "sans_bold": _pick([("DejaVu Sans", bold), ("Liberation Sans", bold), ("Arial", bold)]),
        "mono_reg": _pick([("Liberation Mono", reg), ("Noto Sans Mono CJK JP", reg), ("DejaVu Sans Mono", reg), ("Consolas", reg)]),
        "mono_bold": _pick([("Liberation Mono", bold), ("Noto Sans Mono CJK JP", bold), ("DejaVu Sans Mono", bold), ("Consolas", bold)]),
    }


def pptx_font_for_role(role: str) -> tuple[str, bool, bool]:
    """Return (font_family, bold, italic) compatible with Windows/macOS PowerPoint + Vietnamese."""
    mapping = {
        "serif_reg": ("Georgia", False, False),
        "serif_bold": ("Georgia", True, False),
        "serif_ital": ("Georgia", False, True),
        "sans_reg": ("Segoe UI", False, False),
        "sans_bold": ("Segoe UI", True, False),
        "mono_reg": ("Consolas", False, False),
        "mono_bold": ("Consolas", True, False),
    }
    return mapping.get(role, ("Segoe UI", False, False))


def linear_gradient_points(w: float, h: float, angle_deg: float) -> tuple[tuple[float, float], tuple[float, float]]:
    rad = math.radians(angle_deg)
    dx, dy = math.cos(rad), math.sin(rad)
    cx, cy = w * 0.5, h * 0.5
    half = 0.5 * (abs(w * dx) + abs(h * dy))
    return (cx - dx * half, cy - dy * half), (cx + dx * half, cy + dy * half)


@dataclass(frozen=True)
class StylePack:
    name: str
    label: str
    dark_mode: bool
    bg_stops: tuple[tuple[float, str], ...]
    bg_angle: float
    ink: str
    muted: str
    accent: str
    accent2: str
    accent3: str
    surface: str
    line: str
    display_role: str
    body_role: str
    mono_role: str
    frame_style: str  # "engraving" | "blueprint" | "swiss" | "bauhaus" | "brutalist" | "cinema" | "museum"
    grid_step: int = 0
    grid_color: str = "#FFFFFF"
    grid_alpha: float = 0.0

    def sample_bg_rgb(self, gx: float, gy: float) -> tuple[int, int, int]:
        """Exact RGB of the global 1920x1080 linear gradient at slide pixel (gx, gy)."""
        p0, p1 = linear_gradient_points(CANVAS_W, CANVAS_H, self.bg_angle)
        vx, vy = p1[0] - p0[0], p1[1] - p0[1]
        denom = max(1e-6, vx * vx + vy * vy)
        t = max(0.0, min(1.0, ((gx - p0[0]) * vx + (gy - p0[1]) * vy) / denom))
        stops = sorted(self.bg_stops, key=lambda s: s[0])
        if t <= stops[0][0]:
            return hex_to_rgb(stops[0][1])
        if t >= stops[-1][0]:
            return hex_to_rgb(stops[-1][1])
        for (p_a, c_a), (p_b, c_b) in zip(stops[:-1], stops[1:]):
            if p_a <= t <= p_b:
                u = (t - p_a) / max(1e-6, p_b - p_a)
                ra, ga, ba = hex_to_rgb(c_a)
                rb, gb, bb = hex_to_rgb(c_b)
                return (
                    int(round(ra + (rb - ra) * u)),
                    int(round(ga + (gb - ga) * u)),
                    int(round(ba + (bb - ba) * u)),
                )
        return hex_to_rgb(stops[0][1])

    def paint_background(self, canvas: skia.Canvas, w: int, h: int, offset_x: float = 0.0, offset_y: float = 0.0) -> None:
        """Paint exact slide gradient (+ optional blueprint/dot grid) aligned to global slide coords."""
        p0, p1 = linear_gradient_points(CANVAS_W, CANVAS_H, self.bg_angle)
        lp0 = skia.Point(p0[0] - offset_x, p0[1] - offset_y)
        lp1 = skia.Point(p1[0] - offset_x, p1[1] - offset_y)
        colors = [skia_color(c, 1.0) for _, c in self.bg_stops]
        pos = [float(p) for p, _ in self.bg_stops]
        shader = skia.GradientShader.MakeLinear(points=[lp0, lp1], colors=colors, positions=pos)
        paint = skia.Paint(Shader=shader, AntiAlias=True)
        canvas.drawRect(skia.Rect.MakeWH(w, h), paint)

        if self.grid_step > 0 and self.grid_alpha > 0:
            step = self.grid_step
            gp = skia.Paint(
                Color=skia_color(self.grid_color, self.grid_alpha),
                Style=skia.Paint.kStroke_Style,
                StrokeWidth=1.0,
                AntiAlias=False,
            )
            start_x = int(math.floor(offset_x / step) * step)
            for gx in range(start_x, int(offset_x + w) + step, step):
                lx = gx - offset_x
                if 0 <= lx <= w:
                    canvas.drawLine(lx, 0, lx, h, gp)
            start_y = int(math.floor(offset_y / step) * step)
            for gy in range(start_y, int(offset_y + h) + step, step):
                ly = gy - offset_y
                if 0 <= ly <= h:
                    canvas.drawLine(0, ly, w, ly, gp)

    def ooxml_decor_shapes(self, slide_num: int) -> list[dict[str, Any]]:
        """Generate style-authentic native OOXML structural chrome (borders, rules, grids)."""
        shapes: list[dict[str, Any]] = []
        fs = self.frame_style
        if fs == "engraving":
            shapes.append({"kind": "rect", "name": f"d{slide_num}_outer", "x": 36, "y": 30, "w": 1848, "h": 1020,
                           "rim": self.ink, "rim_alpha": 0.48, "rim_pt": 1.6, "decor": True})
            shapes.append({"kind": "rect", "name": f"d{slide_num}_inner", "x": 46, "y": 40, "w": 1828, "h": 1000,
                           "rim": self.ink, "rim_alpha": 0.24, "rim_pt": 0.75, "decor": True})
            shapes.append({"kind": "rect", "name": f"d{slide_num}_toprule", "x": 76, "y": 98, "w": 1768, "h": 2,
                           "fill": self.accent, "alpha": 0.55, "decor": True})
        elif fs == "blueprint":
            # Technical Cyanotype blueprint frame & drafting grid
            for gx in range(120, 1860, 120):
                shapes.append({"kind": "rect", "name": f"d{slide_num}_gx{gx}", "x": gx, "y": 44, "w": 1, "h": 992,
                               "fill": "#78D4FF", "alpha": 0.11, "decor": True})
            for gy in range(120, 1020, 120):
                shapes.append({"kind": "rect", "name": f"d{slide_num}_gy{gy}", "x": 44, "y": gy, "w": 1832, "h": 1,
                               "fill": "#78D4FF", "alpha": 0.11, "decor": True})
            shapes.append({"kind": "rect", "name": f"d{slide_num}_bpframe", "x": 44, "y": 44, "w": 1832, "h": 992,
                           "rim": "#78D4FF", "rim_alpha": 0.52, "rim_pt": 1.4, "decor": True})
            shapes.append({"kind": "rect", "name": f"d{slide_num}_bptitleblk", "x": 1460, "y": 956, "w": 400, "h": 64,
                           "rim": "#78D4FF", "rim_alpha": 0.48, "rim_pt": 1.0, "decor": True})
        elif fs == "swiss":
            shapes.append({"kind": "rect", "name": f"d{slide_num}_swbar", "x": 0, "y": 0, "w": 1920, "h": 14,
                           "fill": self.accent, "alpha": 1.0, "decor": True})
            shapes.append({"kind": "rect", "name": f"d{slide_num}_swrule", "x": 76, "y": 106, "w": 1768, "h": 2.5,
                           "fill": self.ink, "alpha": 0.85, "decor": True})
            shapes.append({"kind": "rect", "name": f"d{slide_num}_swsq", "x": 1808, "y": 42, "w": 36, "h": 36,
                           "fill": self.accent, "alpha": 1.0, "decor": True})
        elif fs == "bauhaus":
            shapes.append({"kind": "rect", "name": f"d{slide_num}_bhleft", "x": 0, "y": 0, "w": 54, "h": 1080,
                           "fill": self.accent, "alpha": 1.0, "decor": True})
            shapes.append({"kind": "rect", "name": f"d{slide_num}_bhtop", "x": 54, "y": 0, "w": 1866, "h": 14,
                           "fill": self.accent2, "alpha": 1.0, "decor": True})
            shapes.append({"kind": "rect", "name": f"d{slide_num}_bhrule", "x": 96, "y": 102, "w": 1756, "h": 2.5,
                           "fill": self.ink, "alpha": 0.9, "decor": True})
        elif fs == "brutalist":
            shapes.append({"kind": "rect", "name": f"d{slide_num}_brband", "x": 0, "y": 0, "w": 1920, "h": 54,
                           "fill": self.accent, "alpha": 1.0, "decor": True})
            shapes.append({"kind": "rect", "name": f"d{slide_num}_brbot", "x": 64, "y": 988, "w": 1792, "h": 4,
                           "fill": self.ink, "alpha": 0.85, "decor": True})
        elif fs == "cinema":
            shapes.append({"kind": "rect", "name": f"d{slide_num}_cin_top", "x": 72, "y": 66, "w": 1776, "h": 1.5,
                           "fill": self.accent, "alpha": 0.42, "decor": True})
            shapes.append({"kind": "rect", "name": f"d{slide_num}_cin_bot", "x": 72, "y": 1006, "w": 1776, "h": 1.5,
                           "fill": self.accent, "alpha": 0.35, "decor": True})
        elif fs == "museum":
            shapes.append({"kind": "rect", "name": f"d{slide_num}_mus_rule", "x": 680, "y": 896, "w": 560, "h": 1.5,
                           "fill": self.ink, "alpha": 0.25, "decor": True})
        return shapes


STYLE_PACKS: dict[str, StylePack] = {
    "vintage_lab": StylePack(
        name="vintage_lab",
        label="Bản khắc Phòng Lab Cổ điển",
        dark_mode=False,
        bg_stops=((0.0, "#F5F0E3"), (1.0, "#EAE0CC")),
        bg_angle=135.0,
        ink="#1F1C18",
        muted="#5E564B",
        accent="#B8332A",
        accent2="#B47B2B",
        accent3="#2D5A6B",
        surface="#EFE7D5",
        line="#C9BFA9",
        display_role="serif_reg",
        body_role="sans_reg",
        mono_role="mono_bold",
        frame_style="engraving",
        grid_step=0,
    ),
    "cyanotype_blueprint": StylePack(
        name="cyanotype_blueprint",
        label="Bản vẽ Kỹ thuật Cyanotype Blueprint",
        dark_mode=True,
        bg_stops=((0.0, "#0C2C54"), (1.0, "#071B36")),
        bg_angle=125.0,
        ink="#F0F7FF",
        muted="#9AC2E6",
        accent="#67E8F9",
        accent2="#FFD166",
        accent3="#FF6B6B",
        surface="#103666",
        line="#3A77B0",
        display_role="sans_bold",
        body_role="sans_reg",
        mono_role="mono_bold",
        frame_style="blueprint",
        grid_step=120,
        grid_color="#78D4FF",
        grid_alpha=0.11,
    ),
    "swiss_precision": StylePack(
        name="swiss_precision",
        label="Phong cách Thụy Sĩ Chính xác",
        dark_mode=False,
        bg_stops=((0.0, "#F7F6F2"), (1.0, "#EFECE4")),
        bg_angle=90.0,
        ink="#111214",
        muted="#4E535C",
        accent="#D92020",
        accent2="#1A4FA0",
        accent3="#111214",
        surface="#FFFFFF",
        line="#C8C4BA",
        display_role="sans_bold",
        body_role="sans_reg",
        mono_role="mono_bold",
        frame_style="swiss",
        grid_step=0,
    ),
    "bauhaus_editorial": StylePack(
        name="bauhaus_editorial",
        label="Poster Hình học Bauhaus",
        dark_mode=False,
        bg_stops=((0.0, "#F6F1E6"), (1.0, "#ECE5D5")),
        bg_angle=100.0,
        ink="#141413",
        muted="#4F4B43",
        accent="#D62828",
        accent2="#E8A917",
        accent3="#1D4E9E",
        surface="#FCF9F2",
        line="#1D1D1A",
        display_role="sans_bold",
        body_role="sans_reg",
        mono_role="mono_bold",
        frame_style="bauhaus",
        grid_step=0,
    ),
    "neo_brutalist": StylePack(
        name="neo_brutalist",
        label="Neo-Brutalist Kỹ thuật Đen-Vàng Chanh",
        dark_mode=True,
        bg_stops=((0.0, "#0D0F13"), (1.0, "#12151C")),
        bg_angle=115.0,
        ink="#F5F7FA",
        muted="#A3ACB9",
        accent="#D4FF00",
        accent2="#FF5A1F",
        accent3="#38BDF8",
        surface="#171B24",
        line="#2D3443",
        display_role="sans_bold",
        body_role="sans_reg",
        mono_role="mono_bold",
        frame_style="brutalist",
        grid_step=0,
    ),
    "cinema_obsidian": StylePack(
        name="cinema_obsidian",
        label="Điện ảnh Widescreen Tối",
        dark_mode=True,
        bg_stops=((0.0, "#07090F"), (1.0, "#0E1424")),
        bg_angle=135.0,
        ink="#F5F3EE",
        muted="#9BA5B8",
        accent="#E6B84C",
        accent2="#38D9F5",
        accent3="#FF5E7E",
        surface="#111829",
        line="#2A354D",
        display_role="serif_reg",
        body_role="sans_reg",
        mono_role="mono_bold",
        frame_style="cinema",
        grid_step=0,
    ),
    "museum_quiet": StylePack(
        name="museum_quiet",
        label="Tường Bảo tàng Tĩnh Lặng",
        dark_mode=False,
        bg_stops=((0.0, "#F3F1EC"), (1.0, "#EAE6DD")),
        bg_angle=90.0,
        ink="#1A1B1E",
        muted="#5B5E66",
        accent="#A82C24",
        accent2="#1D4E89",
        accent3="#B88428",
        surface="#FBF9F5",
        line="#C7C2B8",
        display_role="serif_reg",
        body_role="sans_reg",
        mono_role="mono_reg",
        frame_style="museum",
        grid_step=0,
    ),
}
