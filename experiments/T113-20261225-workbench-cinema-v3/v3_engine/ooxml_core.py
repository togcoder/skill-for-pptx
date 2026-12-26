"""
v6 Editorial Multi-Paradigm OOXML Pure-Vector Primitives (python-pptx + lxml).

Extends v5 primitives to support authentic graphic-design paradigms in 100% native
PowerPoint DrawingML vector geometry (ZERO bitmaps/rasters):
  - `add_editorial_rect`: sharp or rounded rects, solid/gradient fill, thick or dashed
    borders, and optional Neo-Brutalist solid hard offset shadows.
  - `add_editorial_ellipse`: native ovals/circles/rings with fill/stroke/dash for orbits,
    sun/eclipse coronas, Bauhaus circles, Risograph overprint discs & halftone dots.
  - `add_editorial_poly`: native `<a:custGeom>` polygons & open polylines for glass prisms,
    refracted spectrum fans, sinusoidal E/B waves, curved GR light bending, Bauhaus wedges,
    compressed attosecond envelopes, and JWST's 18 hexagonal Beryllium mirror segments.
  - Re-exports `add_stacked_textbox`, `add_laser_beam`, `add_light_field`,
    `bind_morph_transition`, `bind_calm_fade`, `add_causal_animations`, `set_speaker_notes`.
"""

from __future__ import annotations

import sys
from typing import Optional, Sequence, Tuple
from lxml import etree
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Emu, Pt

sys.path.insert(0, "/home/sandbox/workspace/pptx_art_v5_causal/scripts")
from ooxml_v5_primitives import (  # noqa: F401
    PX_TO_EMU,
    SLIDE_W_PX,
    SLIDE_H_PX,
    NS_A,
    NS_P,
    NS_P14,
    NS_P159,
    NS_MC,
    FONT_ROLES,
    _a,
    _p,
    _hex,
    create_widescreen_deck,
    add_blank_slide,
    set_slide_gradient_bg,
    add_light_field,
    add_optical_monolith,
    add_laser_beam,
    add_stacked_textbox,
    bind_calm_fade,
    bind_morph_transition,
    add_causal_animations,
    set_speaker_notes,
)

# Extend FONT_ROLES with heavy display & crisp technical roles
FONT_ROLES["sans_black"] = ("Arial Black", True, False, -10)
FONT_ROLES["serif_ital_bold"] = ("Georgia", True, True, -10)

SUP_MAP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺", "0123456789-+")
SUB_MAP = str.maketrans("₀₁₂₃₄₅₆₇₈₉₋₊", "0123456789-+")
_SUP_CHARS = set("⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺")
_SUB_CHARS = set("₀₁₂₃₄₅₆₇₈₉₋₊")


def split_script_segments(text: str):
    """Split text into (segment, mode) where mode is 0 (normal), +1 (sup), -1 (sub), translating to ASCII."""
    if not any(ch in _SUP_CHARS or ch in _SUB_CHARS for ch in text):
        return [(text, 0)]
    out = []
    buf = []
    cur_mode = 0
    for ch in text:
        if ch in _SUP_CHARS:
            m = 1
            c = ch.translate(SUP_MAP)
        elif ch in _SUB_CHARS:
            m = -1
            c = ch.translate(SUB_MAP)
        else:
            m = 0
            c = ch
        if buf and m != cur_mode:
            out.append(("".join(buf), cur_mode))
            buf = [c]
            cur_mode = m
        else:
            if not buf:
                cur_mode = m
            buf.append(c)
    if buf:
        out.append(("".join(buf), cur_mode))
    return out


def add_stacked_textbox(
    slide,
    name: str,
    x: float,
    y: float,
    w: float,
    h: float,
    paragraphs: Sequence[dict],
    align: str = "left",
):
    """Create ONE native PowerPoint TextFrame with stacked paragraphs & native OOXML sup/sub baselines."""
    from pptx.dml.color import RGBColor
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN

    tb = slide.shapes.add_textbox(
        Emu(int(round(x * PX_TO_EMU))),
        Emu(int(round(y * PX_TO_EMU))),
        Emu(int(round(w * PX_TO_EMU))),
        Emu(int(round(h * PX_TO_EMU))),
    )
    tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = Emu(0)
    tf.margin_right = Emu(0)
    tf.margin_top = Emu(0)
    tf.margin_bottom = Emu(0)

    align_map = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}

    for p_idx, pspec in enumerate(paragraphs):
        p = tf.paragraphs[0] if p_idx == 0 else tf.add_paragraph()
        p.alignment = align_map.get(pspec.get("align", align), PP_ALIGN.LEFT)
        p.line_spacing = float(pspec.get("lsp", 1.22))
        p.space_before = Pt(0)
        after_px = float(pspec.get("after_px", 0.0))
        p.space_after = Pt(after_px * 0.5)

        for text, role, size_pt, color in pspec["runs"]:
            fname, bold, italic, spc_hun = FONT_ROLES.get(role, ("Segoe UI", False, False, 0))
            for seg_text, mode in split_script_segments(text):
                r = p.add_run()
                r.text = seg_text
                r.font.name = fname
                r.font.size = Pt(size_pt)
                r.font.bold = bold
                r.font.italic = italic
                r.font.color.rgb = RGBColor.from_string(_hex(color))
                rPr = r._r.get_or_add_rPr()
                if spc_hun != 0:
                    rPr.set("spc", str(spc_hun))
                if mode == 1:
                    rPr.set("baseline", "30000")
                elif mode == -1:
                    rPr.set("baseline", "-25000")
    return tb


def _set_solid_fill(spPr, color: Optional[str], alpha: float = 1.0) -> None:
    for tag in ("solidFill", "gradFill", "noFill"):
        old = spPr.find(_a(tag))
        if old is not None:
            spPr.remove(old)
    if not color or alpha <= 0.0:
        etree.SubElement(spPr, _a("noFill"))
        return
    sf = etree.SubElement(spPr, _a("solidFill"))
    srgb = etree.SubElement(sf, _a("srgbClr"), val=_hex(color))
    if alpha < 0.999:
        etree.SubElement(srgb, _a("alpha"), val=str(int(round(alpha * 100000))))


def _set_grad_fill(spPr, stops: Sequence[Tuple[float, str, float]], angle_deg: float = 90.0) -> None:
    for tag in ("solidFill", "gradFill", "noFill"):
        old = spPr.find(_a(tag))
        if old is not None:
            spPr.remove(old)
    gf = etree.SubElement(spPr, _a("gradFill"), rotWithShape="1")
    gsLst = etree.SubElement(gf, _a("gsLst"))
    for pos, col, alpha in stops:
        gs = etree.SubElement(gsLst, _a("gs"), pos=str(int(round(pos * 100000))))
        srgb = etree.SubElement(gs, _a("srgbClr"), val=_hex(col))
        if alpha < 0.999:
            etree.SubElement(srgb, _a("alpha"), val=str(int(round(alpha * 100000))))
    etree.SubElement(gf, _a("lin"), ang=str(int(round((angle_deg % 360.0) * 60000))), scaled="1")


def _set_line(
    spPr,
    color: Optional[str],
    width_pt: float = 1.0,
    alpha: float = 1.0,
    dash: Optional[str] = None,
    cap: str = "flat",
) -> None:
    old = spPr.find(_a("ln"))
    if old is not None:
        spPr.remove(old)
    ln = etree.SubElement(spPr, _a("ln"), w=str(int(round(width_pt * 12700))), cap=cap)
    if not color or width_pt <= 0.0 or alpha <= 0.0:
        etree.SubElement(ln, _a("noFill"))
        return
    sf = etree.SubElement(ln, _a("solidFill"))
    srgb = etree.SubElement(sf, _a("srgbClr"), val=_hex(color))
    if alpha < 0.999:
        etree.SubElement(srgb, _a("alpha"), val=str(int(round(alpha * 100000))))
    if dash:
        dash_map = {"dash": "dash", "dot": "sysDot", "lgDash": "lgDash", "dashDot": "dashDot"}
        etree.SubElement(ln, _a("prstDash"), val=dash_map.get(dash, "dash"))
    etree.SubElement(ln, _a("round"))


def add_editorial_rect(
    slide,
    name: str,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    radius: float = 0.0,
    fill: Optional[str] = None,
    alpha: float = 1.0,
    grad: Optional[Sequence[Tuple[float, str, float]]] = None,
    angle: float = 90.0,
    rim: Optional[str] = None,
    rim_alpha: float = 1.0,
    rim_pt: float = 1.0,
    dash: Optional[str] = None,
    hard_shadow: Optional[Tuple[float, float, str]] = None,
):
    """Add crisp editorial rectangle (optionally with Neo-Brutalist solid offset shadow)."""
    if hard_shadow is not None:
        dx, dy, scol = hard_shadow
        sh_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius > 0.001 else MSO_SHAPE.RECTANGLE
        sh = slide.shapes.add_shape(
            sh_type,
            Emu(int(round((x + dx) * PX_TO_EMU))),
            Emu(int(round((y + dy) * PX_TO_EMU))),
            Emu(int(round(max(1.0, w) * PX_TO_EMU))),
            Emu(int(round(max(1.0, h) * PX_TO_EMU))),
        )
        sh.name = f"{name}__hshad"
        if radius > 0.001:
            sh.adjustments[0] = radius
        _set_solid_fill(sh._element.spPr, scol, 1.0)
        _set_line(sh._element.spPr, None, 0.0)

    sh_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius > 0.001 else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(
        sh_type,
        Emu(int(round(x * PX_TO_EMU))),
        Emu(int(round(y * PX_TO_EMU))),
        Emu(int(round(max(1.0, w) * PX_TO_EMU))),
        Emu(int(round(max(1.0, h) * PX_TO_EMU))),
    )
    shp.name = name
    if radius > 0.001:
        shp.adjustments[0] = radius
    spPr = shp._element.spPr
    if grad:
        _set_grad_fill(spPr, grad, angle_deg=angle)
    else:
        _set_solid_fill(spPr, fill, alpha)
    _set_line(spPr, rim, width_pt=rim_pt, alpha=rim_alpha, dash=dash)
    return shp


def add_editorial_ellipse(
    slide,
    name: str,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    *,
    fill: Optional[str] = None,
    alpha: float = 1.0,
    stroke: Optional[str] = None,
    stroke_alpha: float = 1.0,
    stroke_pt: float = 1.0,
    dash: Optional[str] = None,
    hard_shadow: Optional[Tuple[float, float, str]] = None,
):
    """Add native vector ellipse / circle / ring."""
    x = cx - rx
    y = cy - ry
    w = max(2.0, 2.0 * rx)
    h = max(2.0, 2.0 * ry)
    if hard_shadow is not None:
        dx, dy, scol = hard_shadow
        sh = slide.shapes.add_shape(
            MSO_SHAPE.OVAL,
            Emu(int(round((x + dx) * PX_TO_EMU))),
            Emu(int(round((y + dy) * PX_TO_EMU))),
            Emu(int(round(w * PX_TO_EMU))),
            Emu(int(round(h * PX_TO_EMU))),
        )
        sh.name = f"{name}__hshad"
        _set_solid_fill(sh._element.spPr, scol, 1.0)
        _set_line(sh._element.spPr, None, 0.0)

    shp = slide.shapes.add_shape(
        MSO_SHAPE.OVAL,
        Emu(int(round(x * PX_TO_EMU))),
        Emu(int(round(y * PX_TO_EMU))),
        Emu(int(round(w * PX_TO_EMU))),
        Emu(int(round(h * PX_TO_EMU))),
    )
    shp.name = name
    spPr = shp._element.spPr
    _set_solid_fill(spPr, fill, alpha)
    _set_line(spPr, stroke, width_pt=stroke_pt, alpha=stroke_alpha, dash=dash)
    return shp


def add_editorial_poly(
    slide,
    name: str,
    points: Sequence[Sequence[float]],
    *,
    closed: bool = True,
    fill: Optional[str] = None,
    alpha: float = 1.0,
    stroke: Optional[str] = None,
    stroke_alpha: float = 1.0,
    stroke_pt: float = 1.5,
    dash: Optional[str] = None,
):
    """Add a 100% native OOXML `<a:custGeom>` polygon or open polyline curve."""
    if len(points) < 2:
        raise ValueError(f"Polygon {name} needs >= 2 points")
    xs = [float(p[0]) for p in points]
    ys = [float(p[1]) for p in points]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    w_px = max(2.0, max_x - min_x)
    h_px = max(2.0, max_y - min_y)

    # Start from a standard shape then swap prstGeom -> custGeom cleanly
    shp = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Emu(int(round(min_x * PX_TO_EMU))),
        Emu(int(round(min_y * PX_TO_EMU))),
        Emu(int(round(w_px * PX_TO_EMU))),
        Emu(int(round(h_px * PX_TO_EMU))),
    )
    shp.name = name
    spPr = shp._element.spPr

    old_geom = spPr.find(_a("prstGeom"))
    if old_geom is not None:
        spPr.remove(old_geom)

    # Coordinate space in 10x sub-pixel precision for razor-smooth curves
    SCALE = 10
    pw = max(20, int(round(w_px * SCALE)))
    ph = max(20, int(round(h_px * SCALE)))

    cust = etree.Element(_a("custGeom"))
    etree.SubElement(cust, _a("avLst"))
    etree.SubElement(cust, _a("gdLst"))
    etree.SubElement(cust, _a("ahLst"))
    etree.SubElement(cust, _a("cxnLst"))
    etree.SubElement(cust, _a("rect"), l="l", t="t", r="r", b="b")
    pathLst = etree.SubElement(cust, _a("pathLst"))
    path_el = etree.SubElement(pathLst, _a("path"), w=str(pw), h=str(ph))

    for idx, (px, py) in enumerate(points):
        lx = int(round((float(px) - min_x) * SCALE))
        ly = int(round((float(py) - min_y) * SCALE))
        cmd = etree.SubElement(path_el, _a("moveTo") if idx == 0 else _a("lnTo"))
        etree.SubElement(cmd, _a("pt"), x=str(lx), y=str(ly))
    if closed:
        etree.SubElement(path_el, _a("close"))

    # Insert custGeom immediately after xfrm
    xfrm = spPr.find(_a("xfrm"))
    if xfrm is not None:
        spPr.insert(list(spPr).index(xfrm) + 1, cust)
    else:
        spPr.insert(0, cust)

    _set_solid_fill(spPr, fill if closed else None, alpha if closed else 0.0)
    _set_line(spPr, stroke, width_pt=stroke_pt, alpha=stroke_alpha, dash=dash, cap="rnd")
    return shp


# =============================================================================
# NATIVE OOXML CONTINUOUS PHYSICS MOTION ENGINE (<p:timing> repeatCount="indefinite")
# =============================================================================

def build_linear_motion_path(dx_px: float, dy_px: float) -> str:
    """Relative OOXML motion path string (fractions of 1920x1080 slide)."""
    dx = dx_px / SLIDE_W_PX
    dy = dy_px / SLIDE_H_PX
    return f"M 0 0 L {dx:.5f} {dy:.5f} E"


def build_polyline_motion_path(points_px: Sequence[Sequence[float]]) -> str:
    """Piecewise-linear relative OOXML motion path starting at points_px[0]."""
    x0, y0 = float(points_px[0][0]), float(points_px[0][1])
    parts = ["M 0 0"]
    for px, py in points_px[1:]:
        dx = (float(px) - x0) / SLIDE_W_PX
        dy = (float(py) - y0) / SLIDE_H_PX
        parts.append(f"L {dx:.5f} {dy:.5f}")
    parts.append("E")
    return " ".join(parts)


def build_elliptical_orbit_path(rx_px: float, ry_px: float, clockwise: bool = True) -> str:
    """Exact 4-segment cubic Bezier closed ellipse starting at top apex (0, 0), center at (0, +ry)."""
    rx = rx_px / SLIDE_W_PX
    ry = ry_px / SLIDE_H_PX
    k = 0.55228475
    s = 1.0 if clockwise else -1.0
    return (
        f"M 0 0 "
        f"C {s*k*rx:.5f} 0 {s*rx:.5f} {(1-k)*ry:.5f} {s*rx:.5f} {ry:.5f} "
        f"C {s*rx:.5f} {(1+k)*ry:.5f} {s*k*rx:.5f} {2*ry:.5f} 0 {2*ry:.5f} "
        f"C {-s*k*rx:.5f} {2*ry:.5f} {-s*rx:.5f} {(1+k)*ry:.5f} {-s*rx:.5f} {ry:.5f} "
        f"C {-s*rx:.5f} {(1-k)*ry:.5f} {-s*k*rx:.5f} 0 0 0 E"
    )


def embed_seamless_cinema_video(
    slide,
    name: str,
    mp4_path: str,
    poster_path: str,
    x: float,
    y: float,
    w: float,
    h: float,
    insert_before_texts: bool = True,
) -> int:
    """Embed a seamless H.264 60fps looping physics clip behind editable PowerPoint textboxes.

    Uses python-pptx's native `add_movie(..., mime_type='video/mp4')` so package parts,
    `[Content_Types].xml`, `video` + `p14:media` relationships, and crisp PNG poster frames
    are 100% Microsoft PowerPoint 2016–365 compliant, then moves `<p:pic>` strictly before
    all native textboxes in `spTree` so typography stays razor-sharp and editable on top.
    """
    movie_shape = slide.shapes.add_movie(
        mp4_path,
        left=Emu(int(round(x * PX_TO_EMU))),
        top=Emu(int(round(y * PX_TO_EMU))),
        width=Emu(int(round(w * PX_TO_EMU))),
        height=Emu(int(round(h * PX_TO_EMU))),
        poster_frame_image=poster_path,
        mime_type="video/mp4",
    )
    movie_shape.name = name
    pic_el = movie_shape._element
    spid = int(movie_shape.shape_id)

    # Ensure crisp no-line frame around the video picture so edges stay 100% invisible
    spPr = pic_el.find(_p("spPr"))
    if spPr is not None:
        old_ln = spPr.find(_a("ln"))
        if old_ln is not None:
            spPr.remove(old_ln)
        ln = etree.SubElement(spPr, _a("ln"))
        etree.SubElement(ln, _a("noFill"))

    # Reposition `<p:pic>` strictly behind textboxes (and behind `!!named` Morph actors)
    if insert_before_texts:
        spTree = slide.shapes._spTree
        insert_idx = None
        for idx, child in enumerate(list(spTree)):
            if child is pic_el:
                continue
            if child.tag == _p("sp"):
                nvSpPr = child.find(_p("nvSpPr"))
                cNvPr = nvSpPr.find(_p("cNvPr")) if nvSpPr is not None else None
                cNvSpPr = nvSpPr.find(_p("cNvSpPr")) if nvSpPr is not None else None
                is_txbox = cNvSpPr is not None and cNvSpPr.get("txBox") == "1"
                cname = cNvPr.get("name", "") if cNvPr is not None else ""
                if is_txbox or cname.startswith("!!"):
                    insert_idx = idx
                    break
        if insert_idx is not None:
            spTree.remove(pic_el)
            spTree.insert(insert_idx, pic_el)

    return spid


def embed_seamless_static_image(
    slide,
    name: str,
    png_path: str,
    x: float,
    y: float,
    w: float,
    h: float,
    insert_before_texts: bool = True,
) -> int:
    """Embed a borderless HiDPI bespoke schematic PNG strictly behind native editable textboxes."""
    pic_shape = slide.shapes.add_picture(
        png_path,
        left=Emu(int(round(x * PX_TO_EMU))),
        top=Emu(int(round(y * PX_TO_EMU))),
        width=Emu(int(round(w * PX_TO_EMU))),
        height=Emu(int(round(h * PX_TO_EMU))),
    )
    pic_shape.name = name
    pic_el = pic_shape._element
    spid = int(pic_shape.shape_id)

    spPr = pic_el.find(_p("spPr"))
    if spPr is not None:
        old_ln = spPr.find(_a("ln"))
        if old_ln is not None:
            spPr.remove(old_ln)
        ln = etree.SubElement(spPr, _a("ln"))
        etree.SubElement(ln, _a("noFill"))

    if insert_before_texts:
        spTree = slide.shapes._spTree
        insert_idx = None
        for idx, child in enumerate(list(spTree)):
            if child is pic_el:
                continue
            if child.tag == _p("sp"):
                nvSpPr = child.find(_p("nvSpPr"))
                cNvPr = nvSpPr.find(_p("cNvPr")) if nvSpPr is not None else None
                cNvSpPr = nvSpPr.find(_p("cNvSpPr")) if nvSpPr is not None else None
                is_txbox = cNvSpPr is not None and cNvSpPr.get("txBox") == "1"
                cname = cNvPr.get("name", "") if cNvPr is not None else ""
                if is_txbox or cname.startswith("!!"):
                    insert_idx = idx
                    break
        if insert_idx is not None:
            spTree.remove(pic_el)
            spTree.insert(insert_idx, pic_el)

    return spid


def _append_opacity_envelope(parent_child_tn, next_id, spid: int, dur_ms: int, peak: float = 1.0, fade_in_pct: int = 12000, fade_out_pct: int = 88000) -> None:
    """Attach a smooth sinusoidal-like opacity fade-in/out keyframe envelope (`0 -> peak -> 0`)
    so looping motion particles never snap or teleport abruptly at cycle boundaries."""
    anim = etree.SubElement(parent_child_tn, _p("anim"), calcmode="lin", valueType="num")
    cBhvr = etree.SubElement(anim, _p("cBhvr"))
    etree.SubElement(
        cBhvr, _p("cTn"), id=next_id(), dur=str(dur_ms),
        repeatCount="indefinite", fill="hold",
    )
    tgt = etree.SubElement(cBhvr, _p("tgtEl"))
    etree.SubElement(tgt, _p("spTgt"), spid=str(spid))
    attrLst = etree.SubElement(cBhvr, _p("attrNameLst"))
    etree.SubElement(attrLst, _p("attrName")).text = "style.opacity"
    tavLst = etree.SubElement(anim, _p("tavLst"))
    for tm_val, op_val in [("0", "0"), (str(fade_in_pct), f"{peak:.3f}"), (str(fade_out_pct), f"{peak:.3f}"), ("100000", "0")]:
        tav = etree.SubElement(tavLst, _p("tav"), tm=tm_val)
        val = etree.SubElement(tav, _p("val"))
        etree.SubElement(val, _p("fltVal"), val=op_val)


def add_causal_and_continuous_animations(
    slide,
    entrance_entries: Sequence[Tuple[int, int, int, str]],
    loop_entries: Sequence[dict],
    video_entries: Sequence[dict] = (),
) -> None:
    """Inject schema-valid native OOXML `<p:timing>` combining:
      1. Causal entrance animations (`fade` / `wipe`)
      2. Auto-started, muted, infinitely looping 60fps H.264 `<p:video>` cinema scenes
         (`playFrom(0.0)` in `mainSeq` + `<p:video><p:cMediaNode repeatCount="indefinite">` under `tmRoot`)
      3. Next-Gen continuous OOXML physics loops (`motion` with smooth `accel`/`decel` & optional
         `fade_loop` opacity envelopes, `spin`, `breathe`, `ripple` scale+fade, `color_shift` via
         `<p:animClr>`, and `pulse_fade`).
    """
    if not entrance_entries and not loop_entries and not video_entries:
        return
    sld = slide._element
    old = sld.find(_p("timing"))
    if old is not None:
        sld.remove(old)

    ctn_id = 1

    def next_id() -> str:
        nonlocal ctn_id
        v = str(ctn_id)
        ctn_id += 1
        return v

    timing = etree.Element(_p("timing"))
    tnLst = etree.SubElement(timing, _p("tnLst"))
    root_par = etree.SubElement(tnLst, _p("par"))
    root_cTn = etree.SubElement(root_par, _p("cTn"), id=next_id(), dur="indefinite", restart="never", nodeType="tmRoot")
    root_child = etree.SubElement(root_cTn, _p("childTnLst"))

    seq = etree.SubElement(root_child, _p("seq"), concurrent="1", nextAc="seek")
    seq_cTn = etree.SubElement(seq, _p("cTn"), id=next_id(), dur="indefinite", nodeType="mainSeq")
    seq_child = etree.SubElement(seq_cTn, _p("childTnLst"))

    outer_par = etree.SubElement(seq_child, _p("par"))
    outer_cTn = etree.SubElement(outer_par, _p("cTn"), id=next_id(), fill="hold")
    stCond = etree.SubElement(outer_cTn, _p("stCondLst"))
    etree.SubElement(stCond, _p("cond"), delay="0")
    outer_child = etree.SubElement(outer_cTn, _p("childTnLst"))

    group_par = etree.SubElement(outer_child, _p("par"))
    group_cTn = etree.SubElement(group_par, _p("cTn"), id=next_id(), fill="hold")
    g_st = etree.SubElement(group_cTn, _p("stCondLst"))
    etree.SubElement(g_st, _p("cond"), delay="0")
    group_child = etree.SubElement(group_cTn, _p("childTnLst"))

    subtype_map = {
        "fade": ("10", "0"),
        "wipe(right)": ("22", "8"),
        "wipe(left)": ("22", "2"),
        "wipe(up)": ("22", "4"),
        "wipe(down)": ("22", "1"),
    }

    first_emitted = False

    # 1. Auto-start 60fps embedded cinema videos immediately (or post-Morph delay) with ZERO clicks
    for ve in video_entries:
        v_spid = int(ve["spid"])
        v_delay = int(ve.get("delay", 0))
        node_type = "afterEffect" if not first_emitted else "withEffect"
        first_emitted = True

        v_par = etree.SubElement(group_child, _p("par"))
        v_cTn = etree.SubElement(
            v_par,
            _p("cTn"),
            id=next_id(),
            presetID="1",
            presetClass="mediacall",
            presetSubtype="0",
            fill="hold",
            nodeType=node_type,
        )
        vst = etree.SubElement(v_cTn, _p("stCondLst"))
        etree.SubElement(vst, _p("cond"), delay=str(v_delay))
        vchild = etree.SubElement(v_cTn, _p("childTnLst"))

        cmd = etree.SubElement(vchild, _p("cmd"), type="call", cmd="playFrom(0.0)")
        cBhvr = etree.SubElement(cmd, _p("cBhvr"))
        etree.SubElement(cBhvr, _p("cTn"), id=next_id(), dur="1", fill="hold")
        tgt = etree.SubElement(cBhvr, _p("tgtEl"))
        etree.SubElement(tgt, _p("spTgt"), spid=str(v_spid))

    # 2. Causal entrance animations (fade / wipe)
    for spid, delay_ms, dur_ms, flt in entrance_entries:
        preset_id, subtype = subtype_map.get(flt, ("10", "0"))
        item_par = etree.SubElement(group_child, _p("par"))
        node_type = "afterEffect" if not first_emitted else "withEffect"
        first_emitted = True
        item_cTn = etree.SubElement(
            item_par,
            _p("cTn"),
            id=next_id(),
            presetID=preset_id,
            presetClass="entr",
            presetSubtype=subtype,
            fill="hold",
            nodeType=node_type,
        )
        ist = etree.SubElement(item_cTn, _p("stCondLst"))
        etree.SubElement(ist, _p("cond"), delay=str(int(delay_ms)))
        ichild = etree.SubElement(item_cTn, _p("childTnLst"))

        st = etree.SubElement(ichild, _p("set"))
        cBhvr = etree.SubElement(st, _p("cBhvr"))
        scTn = etree.SubElement(cBhvr, _p("cTn"), id=next_id(), dur="1", fill="hold")
        sst = etree.SubElement(scTn, _p("stCondLst"))
        etree.SubElement(sst, _p("cond"), delay="0")
        tgt = etree.SubElement(cBhvr, _p("tgtEl"))
        etree.SubElement(tgt, _p("spTgt"), spid=str(int(spid)))
        attrLst = etree.SubElement(cBhvr, _p("attrNameLst"))
        etree.SubElement(attrLst, _p("attrName")).text = "style.visibility"
        to = etree.SubElement(st, _p("to"))
        etree.SubElement(to, _p("strVal"), val="visible")

        ae = etree.SubElement(ichild, _p("animEffect"), transition="in", filter=flt)
        acBhvr = etree.SubElement(ae, _p("cBhvr"))
        etree.SubElement(acBhvr, _p("cTn"), id=next_id(), dur=str(int(dur_ms)))
        atgt = etree.SubElement(acBhvr, _p("tgtEl"))
        etree.SubElement(atgt, _p("spTgt"), spid=str(int(spid)))

    # 3. Continuous indefinite physics loops (auto-started withEffect, zero clicks needed)
    for lp in loop_entries:
        spid = int(lp["spid"])
        lkind = lp["kind"]
        delay_ms = int(lp.get("delay", 0))
        dur_ms = int(lp.get("dur", 3000))
        auto_rev = "1" if lp.get("auto_rev", False) else "0"

        node_type = "afterEffect" if not first_emitted else "withEffect"
        first_emitted = True

        item_par = etree.SubElement(group_child, _p("par"))
        if lkind == "motion":
            p_class, p_id, p_sub = "path", "64", "0"
        elif lkind == "spin":
            p_class, p_id, p_sub = "emph", "8", "0"
        elif lkind in ("breathe", "ripple"):
            p_class, p_id, p_sub = "emph", "6", "0"
        elif lkind == "color_shift":
            p_class, p_id, p_sub = "emph", "7", "0"
        else:  # pulse_fade
            p_class, p_id, p_sub = "emph", "26", "0"

        item_cTn = etree.SubElement(
            item_par,
            _p("cTn"),
            id=next_id(),
            presetID=p_id,
            presetClass=p_class,
            presetSubtype=p_sub,
            fill="hold",
            nodeType=node_type,
        )
        ist = etree.SubElement(item_cTn, _p("stCondLst"))
        etree.SubElement(ist, _p("cond"), delay=str(delay_ms))
        ichild = etree.SubElement(item_cTn, _p("childTnLst"))

        if lkind == "motion":
            am = etree.SubElement(
                ichild,
                _p("animMotion"),
                origin="layout",
                path=lp["path"],
                pathEditMode="relative",
                rAng="0",
                ptsTypes="",
            )
            cBhvr = etree.SubElement(am, _p("cBhvr"))
            cTn_attrs = {
                "id": next_id(),
                "dur": str(dur_ms),
                "repeatCount": "indefinite",
                "fill": "hold",
            }
            if auto_rev == "1":
                cTn_attrs["autoRev"] = "1"
                cTn_attrs["accel"] = str(int(lp.get("accel", 40000)))
                cTn_attrs["decel"] = str(int(lp.get("decel", 40000)))
            else:
                if lp.get("accel"):
                    cTn_attrs["accel"] = str(int(lp["accel"]))
                if lp.get("decel"):
                    cTn_attrs["decel"] = str(int(lp["decel"]))
            etree.SubElement(cBhvr, _p("cTn"), **cTn_attrs)
            tgt = etree.SubElement(cBhvr, _p("tgtEl"))
            etree.SubElement(tgt, _p("spTgt"), spid=str(spid))
            attrLst = etree.SubElement(cBhvr, _p("attrNameLst"))
            etree.SubElement(attrLst, _p("attrName")).text = "ppt_x"
            etree.SubElement(attrLst, _p("attrName")).text = "ppt_y"

            # Optional smooth opacity fade-in/out envelope so non-reversing packets never snap on loop reset
            if lp.get("fade_loop", False):
                _append_opacity_envelope(ichild, next_id, spid, dur_ms, peak=float(lp.get("peak_alpha", 1.0)))

        elif lkind == "spin":
            by_val = int(round(float(lp.get("by_deg", 360.0)) * 60000.0))
            ar = etree.SubElement(ichild, _p("animRot"), by=str(by_val))
            cBhvr = etree.SubElement(ar, _p("cBhvr"))
            etree.SubElement(
                cBhvr,
                _p("cTn"),
                id=next_id(),
                dur=str(dur_ms),
                repeatCount="indefinite",
                fill="hold",
            )
            tgt = etree.SubElement(cBhvr, _p("tgtEl"))
            etree.SubElement(tgt, _p("spTgt"), spid=str(spid))
            attrLst = etree.SubElement(cBhvr, _p("attrNameLst"))
            etree.SubElement(attrLst, _p("attrName")).text = "r"

        elif lkind == "breathe":
            sc = int(round(float(lp.get("scale_pct", 108.0)) * 1000.0))
            asc = etree.SubElement(ichild, _p("animScale"))
            cBhvr = etree.SubElement(asc, _p("cBhvr"))
            etree.SubElement(
                cBhvr,
                _p("cTn"),
                id=next_id(),
                dur=str(dur_ms),
                accel="45000",
                decel="45000",
                autoRev="1",
                repeatCount="indefinite",
                fill="hold",
            )
            tgt = etree.SubElement(cBhvr, _p("tgtEl"))
            etree.SubElement(tgt, _p("spTgt"), spid=str(spid))
            etree.SubElement(asc, _p("by"), x=str(sc), y=str(sc))

        elif lkind == "ripple":
            # Simultaneous smooth radial expansion + opacity dissolve (real radiating wave ring!)
            sc = int(round(float(lp.get("scale_pct", 220.0)) * 1000.0))
            asc = etree.SubElement(ichild, _p("animScale"))
            cBhvr = etree.SubElement(asc, _p("cBhvr"))
            etree.SubElement(
                cBhvr,
                _p("cTn"),
                id=next_id(),
                dur=str(dur_ms),
                decel="65000",
                repeatCount="indefinite",
                fill="hold",
            )
            tgt = etree.SubElement(cBhvr, _p("tgtEl"))
            etree.SubElement(tgt, _p("spTgt"), spid=str(spid))
            etree.SubElement(asc, _p("by"), x=str(sc), y=str(sc))
            _append_opacity_envelope(ichild, next_id, spid, dur_ms, peak=float(lp.get("peak_alpha", 0.85)), fade_in_pct=15000, fade_out_pct=45000)

        elif lkind == "color_shift":
            # Native OOXML continuous RGB spectral color morphing (e.g., Cosmic Redshift / CPA Chirp)
            ac = etree.SubElement(ichild, _p("animClr"), clrSpc="rgb", dir="cw")
            cBhvr = etree.SubElement(ac, _p("cBhvr"))
            etree.SubElement(
                cBhvr,
                _p("cTn"),
                id=next_id(),
                dur=str(dur_ms),
                accel="35000",
                decel="35000",
                autoRev="1" if lp.get("auto_rev", True) else "0",
                repeatCount="indefinite",
                fill="hold",
            )
            tgt = etree.SubElement(cBhvr, _p("tgtEl"))
            etree.SubElement(tgt, _p("spTgt"), spid=str(spid))
            attrLst = etree.SubElement(cBhvr, _p("attrNameLst"))
            etree.SubElement(attrLst, _p("attrName")).text = "fillcolor"
            frm = etree.SubElement(ac, _p("from"))
            etree.SubElement(frm, _a("srgbClr"), val=_hex(lp["from_color"]))
            to = etree.SubElement(ac, _p("to"))
            etree.SubElement(to, _a("srgbClr"), val=_hex(lp["to_color"]))

        elif lkind == "pulse_fade":
            ae = etree.SubElement(ichild, _p("animEffect"), transition="out", filter="fade")
            cBhvr = etree.SubElement(ae, _p("cBhvr"))
            etree.SubElement(
                cBhvr,
                _p("cTn"),
                id=next_id(),
                dur=str(dur_ms),
                accel="40000",
                decel="40000",
                autoRev="1",
                repeatCount="indefinite",
                fill="hold",
            )
            tgt = etree.SubElement(cBhvr, _p("tgtEl"))
            etree.SubElement(tgt, _p("spTgt"), spid=str(spid))

    prevCond = etree.SubElement(seq, _p("prevCondLst"))
    p_c = etree.SubElement(prevCond, _p("cond"), evt="onPrev", delay="0")
    etree.SubElement(etree.SubElement(p_c, _p("tgtEl")), _p("sldTgt"))
    nextCond = etree.SubElement(seq, _p("nextCondLst"))
    n_c = etree.SubElement(nextCond, _p("cond"), evt="onNext", delay="0")
    etree.SubElement(etree.SubElement(n_c, _p("tgtEl")), _p("sldTgt"))

    # 4. Media timeline nodes as direct siblings of mainSeq under tmRoot (Microsoft PowerPoint spec for Loop until Stopped)
    for ve in video_entries:
        v_spid = int(ve["spid"])
        has_audio = bool(ve.get("has_audio", False))
        vol_val = str(int(ve.get("vol", 80000))) if has_audio else "0"
        mute_val = "0" if has_audio else "1"
        vid = etree.SubElement(root_child, _p("video"))
        cmn = etree.SubElement(
            vid,
            _p("cMediaNode"),
            vol=vol_val,
            mute=mute_val,
            numSld="1",
            showWhenStopped="1",
        )
        mcTn = etree.SubElement(
            cmn,
            _p("cTn"),
            id=next_id(),
            repeatCount="indefinite",
            fill="hold",
            display="0",
        )
        mst = etree.SubElement(mcTn, _p("stCondLst"))
        etree.SubElement(mst, _p("cond"), delay="indefinite")
        mend = etree.SubElement(mcTn, _p("endCondLst"))
        mcond = etree.SubElement(mend, _p("cond"), evt="onStopAudio", delay="0")
        etree.SubElement(etree.SubElement(mcond, _p("tgtEl")), _p("sldTgt"))
        mtgt = etree.SubElement(cmn, _p("tgtEl"))
        etree.SubElement(mtgt, _p("spTgt"), spid=str(v_spid))

    sld.append(timing)

