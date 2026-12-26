#!/usr/bin/env python3
"""High-resolution Rung-2 visual renderer for native .pptx files using Pillow + FreeType.

Accurately draws:
- Solid slide backgrounds
- Rectangles, rounded rectangles, ovals/circles, isosceles triangles, lines/connectors
- Shape rotation (for Archimedes Fulcrum Lever balance beams!)
- Shape fills, borders, embedded PNG pictures, tables
- Vietnamese Unicode text with DejaVuSans / LiberationSans / DejaVuSerif font fallback,
  wrapping, horizontal/vertical alignment, and contrast-preserving color.
- Single-slide PNG export and 3x3 / grid contact-sheet export for visual inspection.
"""
from __future__ import annotations

import io
import math
import textwrap
from pathlib import Path
from typing import Any

from lxml import etree
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation

NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
}

FONT_PATHS = {
    ("sans", False, False): "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ("sans", True, False): "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ("sans", False, True): "/usr/share/fonts/truetype/liberation2/LiberationSans-Italic.ttf",
    ("sans", True, True): "/usr/share/fonts/truetype/liberation2/LiberationSans-BoldItalic.ttf",
    ("serif", False, False): "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    ("serif", True, False): "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    ("serif", False, True): "/usr/share/fonts/truetype/liberation2/LiberationSerif-Italic.ttf",
    ("serif", True, True): "/usr/share/fonts/truetype/liberation2/LiberationSerif-BoldItalic.ttf",
    ("mono", False, False): "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    ("mono", True, False): "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
}

_FONT_CACHE: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def _get_font(family: str | None, bold: bool, italic: bool, px: int) -> ImageFont.FreeTypeFont:
    fam = (family or "").lower()
    if any(k in fam for k in ["georgia", "serif", "cambria", "times", "garamond"]):
        kind = "serif"
    elif any(k in fam for k in ["mono", "consolas", "courier"]):
        kind = "mono"
    else:
        kind = "sans"
    path = FONT_PATHS.get((kind, bold, italic)) or FONT_PATHS.get((kind, bold, False)) or FONT_PATHS[("sans", False, False)]
    px = max(7, min(140, int(round(px))))
    key = (path, px)
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = ImageFont.truetype(path, px)
    return _FONT_CACHE[key]


def _xp(elem: etree._Element, expr: str) -> Any:
    return etree.XPath(expr, namespaces=NS)(elem)


def _hex_to_rgba(hex_str: str | None, alpha: int = 255) -> tuple[int, int, int, int] | None:
    if not hex_str:
        return None
    h = hex_str.strip().lstrip("#")
    if len(h) == 6:
        try:
            return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)
        except ValueError:
            return None
    return None


def _extract_solid_fill(parent_el: etree._Element | None) -> tuple[int, int, int, int] | None:
    if parent_el is None:
        return None
    sf = parent_el.find("a:solidFill", NS)
    if sf is None:
        return None
    srgb = sf.find("a:srgbClr", NS)
    if srgb is None:
        return None
    alpha = 255
    al_el = srgb.find("a:alpha", NS)
    if al_el is not None and al_el.get("val", "").isdigit():
        alpha = int(round(int(al_el.get("val")) / 100000.0 * 255))
    return _hex_to_rgba(srgb.get("val"), alpha)


def _extract_line(spPr: etree._Element | None, scale_px_per_emu: float) -> tuple[tuple[int, int, int, int] | None, float]:
    if spPr is None:
        return (None, 0.0)
    ln = spPr.find("a:ln", NS)
    if ln is None or ln.find("a:noFill", NS) is not None:
        return (None, 0.0)
    col = _extract_solid_fill(ln)
    w_emu = int(ln.get("w", "12700")) if ln.get("w", "").isdigit() else 12700
    w_px = max(1.0, w_emu * scale_px_per_emu)
    return (col, w_px)


def _wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: float) -> list[str]:
    if max_w <= 12:
        return [text]
    words = text.split(" ")
    lines: list[str] = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip() if cur else w
        bbox = draw.textbbox((0, 0), cand, font=font)
        if (bbox[2] - bbox[0]) <= max_w or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines or [""]


def render_slide(prs: Presentation, slide_idx_0: int, width_px: int = 1280) -> Image.Image:
    slide = prs.slides[slide_idx_0]
    sw_emu = prs.slide_width
    sh_emu = prs.slide_height
    height_px = int(round(width_px * sh_emu / sw_emu))
    scale = width_px / float(sw_emu)  # px per EMU
    pt_to_px = (width_px / (sw_emu / 914400.0)) / 72.0

    # Slide background
    s_el = slide._element
    bg_srgb = _xp(s_el, "./p:cSld/p:bg//a:solidFill/a:srgbClr/@val")
    bg_rgba = _hex_to_rgba(str(bg_srgb[0])) if bg_srgb else (255, 255, 255, 255)
    canvas = Image.new("RGBA", (width_px, height_px), bg_rgba)
    draw = ImageDraw.Draw(canvas, "RGBA")

    spTree = s_el.find("./p:cSld/p:spTree", NS)
    if spTree is None:
        return canvas.convert("RGB")

    # Map picture rels
    def _draw_shape_el(el: etree._Element):
        tag = etree.QName(el).localname
        if tag == "pic":
            spPr = el.find("p:spPr", NS)
            xfrm = spPr.find("a:xfrm", NS) if spPr is not None else None
            if xfrm is None:
                return
            off, ext = xfrm.find("a:off", NS), xfrm.find("a:ext", NS)
            if off is None or ext is None:
                return
            x = int(off.get("x", "0")) * scale
            y = int(off.get("y", "0")) * scale
            w = int(ext.get("cx", "0")) * scale
            h = int(ext.get("cy", "0")) * scale
            blip = el.find(".//a:blip", NS)
            if blip is not None:
                rid = blip.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed")
                if rid and rid in slide.part.rels:
                    blob = slide.part.rels[rid].target_part.blob
                    try:
                        im = Image.open(io.BytesIO(blob)).convert("RGBA")
                        im = im.resize((max(1, int(round(w))), max(1, int(round(h)))), Image.Resampling.LANCZOS)
                        canvas.alpha_composite(im, (int(round(x)), int(round(y))))
                    except Exception:
                        pass
            return

        if tag == "graphicFrame":
            xfrm = el.find("p:xfrm", NS)
            # 1. Native OOXML Chart rendering (c:chart) via matplotlib!
            chart_ref = el.find(".//{http://schemas.openxmlformats.org/drawingml/2006/chart}chart")
            if chart_ref is not None and xfrm is not None:
                off, ext = xfrm.find("a:off", NS), xfrm.find("a:ext", NS)
                rid = chart_ref.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
                if off is not None and ext is not None and rid and rid in slide.part.rels:
                    tx = int(off.get("x", "0")) * scale
                    ty = int(off.get("y", "0")) * scale
                    tw = max(40, int(round(int(ext.get("cx", "0")) * scale)))
                    th = max(40, int(round(int(ext.get("cy", "0")) * scale)))
                    try:
                        c_xml = etree.fromstring(slide.part.rels[rid].target_part.blob)
                        CNS = {
                            "c": "http://schemas.openxmlformats.org/drawingml/2006/chart",
                            "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
                        }
                        bar_chart = c_xml.find(".//c:barChart", CNS)
                        if bar_chart is not None:
                            bar_dir_el = bar_chart.find("c:barDir", CNS)
                            bar_dir = bar_dir_el.get("val", "col") if bar_dir_el is not None else "col"
                            grp_el = bar_chart.find("c:grouping", CNS)
                            grouping = grp_el.get("val", "clustered") if grp_el is not None else "clustered"
                            series_list = []
                            cats = []
                            default_cols = ["#1D4ED8", "#0F766E", "#C83E2B", "#64748B", "#D97706"]
                            for si, ser in enumerate(bar_chart.findall("c:ser", CNS)):
                                nm_v = ser.xpath(".//c:tx//c:v/text()", namespaces=CNS)
                                s_name = nm_v[0] if nm_v else f"Series {si+1}"
                                c_vals = ser.xpath(".//c:cat//c:pt/c:v/text()", namespaces=CNS)
                                if c_vals and not cats:
                                    cats = c_vals
                                y_vals = [float(v) for v in ser.xpath(".//c:val//c:pt/c:v/text()", namespaces=CNS)]
                                clr = ser.xpath("./c:spPr/a:solidFill/a:srgbClr/@val", namespaces=CNS)
                                col_hex = f"#{clr[0]}" if clr else default_cols[si % len(default_cols)]
                                series_list.append((s_name, y_vals, col_hex))
                            if series_list and cats:
                                import matplotlib
                                matplotlib.use("Agg")
                                import matplotlib.pyplot as plt
                                import numpy as np
                                dpi = 120
                                fig, ax = plt.subplots(figsize=(tw / dpi, th / dpi), dpi=dpi)
                                fig.patch.set_alpha(0.0)
                                ax.patch.set_alpha(0.0)
                                x_idx = np.arange(len(cats))
                                is_pct = all(0.0 <= v <= 1.05 for _, ys, _ in series_list for v in ys)
                                mult = 100.0 if is_pct else 1.0
                                n_ser = len(series_list)
                                if grouping in ("stacked", "percentStacked"):
                                    bottom = np.zeros(len(cats))
                                    for s_name, ys, col_hex in series_list:
                                        vals = np.array(ys[:len(cats)]) * mult
                                        if bar_dir == "bar":
                                            bars = ax.barh(x_idx, vals, left=bottom, height=0.55, label=s_name, color=col_hex)
                                            for bi, b in enumerate(bars):
                                                ax.text(bottom[bi] + vals[bi] / 2, b.get_y() + b.get_height() / 2,
                                                        f"{vals[bi]:.0f}%" if is_pct else f"{vals[bi]:g}",
                                                        ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")
                                        else:
                                            bars = ax.bar(x_idx, vals, bottom=bottom, width=0.55, label=s_name, color=col_hex)
                                            for bi, b in enumerate(bars):
                                                ax.text(b.get_x() + b.get_width() / 2, bottom[bi] + vals[bi] / 2,
                                                        f"{vals[bi]:.0f}%" if is_pct else f"{vals[bi]:g}",
                                                        ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")
                                        bottom += vals
                                else:
                                    w_bar = 0.72 / max(n_ser, 1)
                                    for si, (s_name, ys, col_hex) in enumerate(series_list):
                                        vals = np.array(ys[:len(cats)]) * mult
                                        offs = (si - (n_ser - 1) / 2.0) * w_bar
                                        if bar_dir == "bar":
                                            bars = ax.barh(x_idx + offs, vals, height=w_bar * 0.9, label=s_name, color=col_hex)
                                            for bi, b in enumerate(bars):
                                                ax.text(vals[bi] + 1.5, b.get_y() + b.get_height() / 2,
                                                        f"{vals[bi]:.0f}%" if is_pct else f"{vals[bi]:g}",
                                                        va="center", fontsize=8, fontweight="bold", color="#1E293B")
                                        else:
                                            bars = ax.bar(x_idx + offs, vals, width=w_bar * 0.9, label=s_name, color=col_hex)
                                            for bi, b in enumerate(bars):
                                                ax.text(b.get_x() + b.get_width() / 2, vals[bi] + 2.0,
                                                        f"{vals[bi]:.0f}%" if is_pct else f"{vals[bi]:g}",
                                                        ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#1E293B")
                                if bar_dir == "bar":
                                    ax.set_yticks(x_idx)
                                    ax.set_yticklabels(cats, fontsize=8.5, color="#1E293B")
                                    if is_pct:
                                        ax.set_xlim(0, 112)
                                else:
                                    ax.set_xticks(x_idx)
                                    ax.set_xticklabels(cats, fontsize=8.5, color="#1E293B")
                                    if is_pct:
                                        ax.set_ylim(0, 112)
                                ax.spines["top"].set_visible(False)
                                ax.spines["right"].set_visible(False)
                                ax.tick_params(labelsize=8, colors="#475569")
                                if n_ser > 1:
                                    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.15), ncol=min(n_ser, 3), frameon=False, fontsize=8)
                                plt.tight_layout(pad=0.4)
                                buf = io.BytesIO()
                                fig.savefig(buf, format="png", transparent=True, dpi=dpi)
                                plt.close(fig)
                                buf.seek(0)
                                cim = Image.open(buf).convert("RGBA").resize((tw, th), Image.Resampling.LANCZOS)
                                canvas.alpha_composite(cim, (int(round(tx)), int(round(ty))))
                    except Exception:
                        pass
                return

            # 2. Native Table rendering (a:tbl)
            tbl = el.find(".//a:tbl", NS)
            if tbl is not None and xfrm is not None:
                off, ext = xfrm.find("a:off", NS), xfrm.find("a:ext", NS)
                if off is not None and ext is not None:
                    tx = int(off.get("x", "0")) * scale
                    ty = int(off.get("y", "0")) * scale
                    gridCols = [int(gc.get("w", "0")) * scale for gc in tbl.findall("./a:tblGrid/a:gridCol", NS)]
                    cy_cur = ty
                    for tr in tbl.findall("a:tr", NS):
                        rh = int(tr.get("h", "300000")) * scale
                        cx_cur = tx
                        for ci, tc in enumerate(tr.findall("a:tc", NS)):
                            cw = gridCols[ci] if ci < len(gridCols) else 80
                            tcPr = tc.find("a:tcPr", NS)
                            fill = _extract_solid_fill(tcPr)
                            if fill:
                                draw.rectangle([cx_cur, cy_cur, cx_cur + cw, cy_cur + rh], fill=fill, outline=(200, 200, 200, 180))
                            else:
                                draw.rectangle([cx_cur, cy_cur, cx_cur + cw, cy_cur + rh], outline=(200, 200, 200, 140))
                            txb = tc.find("a:txBody", NS)
                            if txb is not None:
                                txt = " ".join("".join(t.text or "" for t in p.findall(".//a:t", NS)) for p in txb.findall("a:p", NS)).strip()
                                if txt:
                                    rpr = txb.find(".//a:rPr", NS)
                                    sz_pt = int(rpr.get("sz", "1100")) / 100.0 if (rpr is not None and rpr.get("sz", "").isdigit()) else 11.0
                                    bold = (rpr is not None and rpr.get("b") == "1")
                                    fg = _extract_solid_fill(rpr) or (30, 35, 45, 255)
                                    fnt = _get_font("sans", bold, False, sz_pt * pt_to_px)
                                    wrapped = _wrap_text(draw, txt, fnt, max(20, cw - 10))
                                    ly = cy_cur + 4
                                    for ln in wrapped[:3]:
                                        draw.text((cx_cur + 5, ly), ln, fill=fg, font=fnt)
                                        ly += sz_pt * pt_to_px * 1.18
                            cx_cur += cw
                        cy_cur += rh
            return

        if tag not in ("sp", "cxnSp"):
            return

        spPr = el.find("p:spPr", NS)
        if spPr is None:
            return
        xfrm = spPr.find("a:xfrm", NS)
        if xfrm is None:
            return
        off, ext = xfrm.find("a:off", NS), xfrm.find("a:ext", NS)
        if off is None or ext is None:
            return
        x = int(off.get("x", "0")) * scale
        y = int(off.get("y", "0")) * scale
        w = int(ext.get("cx", "0")) * scale
        h = int(ext.get("cy", "0")) * scale
        rot_60k = int(xfrm.get("rot", "0")) if xfrm.get("rot", "").lstrip("-").isdigit() else 0
        rot_deg = rot_60k / 60000.0

        fill = _extract_solid_fill(spPr)
        line_col, line_w = _extract_line(spPr, scale)
        prst_el = spPr.find("a:prstGeom", NS)
        prst = prst_el.get("prst", "rect") if prst_el is not None else "rect"

        # Draw geometry (handle rotated shapes cleanly via sub-layer)
        if abs(rot_deg) > 0.05:
            pad = int(max(w, h) * 0.6) + 12
            sw_l = max(4, int(round(w + 2 * pad)))
            sh_l = max(4, int(round(h + 2 * pad)))
            layer = Image.new("RGBA", (sw_l, sh_l), (0, 0, 0, 0))
            ld = ImageDraw.Draw(layer, "RGBA")
            box = [pad, pad, pad + w, pad + h]
            if prst in ("oval", "ellipse"):
                ld.ellipse(box, fill=fill, outline=line_col, width=int(round(line_w)) if line_col else 0)
            elif prst == "roundRect":
                rad = max(2, int(min(w, h) * 0.2))
                ld.rounded_rectangle(box, radius=rad, fill=fill, outline=line_col, width=int(round(line_w)) if line_col else 0)
            elif prst == "triangle":
                pts = [(pad + w / 2, pad), (pad, pad + h), (pad + w, pad + h)]
                ld.polygon(pts, fill=fill, outline=line_col)
            else:
                ld.rectangle(box, fill=fill, outline=line_col, width=int(round(line_w)) if line_col else 0)
            # PowerPoint rot is clockwise positive; PIL rotate is counter-clockwise positive
            rot_layer = layer.rotate(-rot_deg, resample=Image.Resampling.BICUBIC, expand=False)
            ox = int(round(x - pad))
            oy = int(round(y - pad))
            canvas.alpha_composite(rot_layer, (ox, oy))
        else:
            box = [x, y, x + w, y + h]
            lw_i = max(1, int(round(line_w))) if line_col else 0
            if prst == "line" or tag == "cxnSp":
                if line_col:
                    draw.line([(x, y), (x + w, y + h)], fill=line_col, width=lw_i)
            elif prst in ("oval", "ellipse"):
                if fill or line_col:
                    draw.ellipse(box, fill=fill, outline=line_col, width=lw_i)
            elif prst == "roundRect":
                if fill or line_col:
                    rad = max(2, int(min(w, h) * 0.18))
                    draw.rounded_rectangle(box, radius=rad, fill=fill, outline=line_col, width=lw_i)
            elif prst == "triangle":
                if fill or line_col:
                    pts = [(x + w / 2, y), (x, y + h), (x + w, y + h)]
                    draw.polygon(pts, fill=fill, outline=line_col)
            else:
                if fill or line_col:
                    draw.rectangle(box, fill=fill, outline=line_col, width=lw_i)

        # Draw text body
        txBody = el.find("p:txBody", NS)
        if txBody is None:
            return
        bodyPr = txBody.find("a:bodyPr", NS)
        lIns = int(bodyPr.get("lIns", "60000")) * scale if (bodyPr is not None and bodyPr.get("lIns", "").isdigit()) else 5.0
        rIns = int(bodyPr.get("rIns", "60000")) * scale if (bodyPr is not None and bodyPr.get("rIns", "").isdigit()) else 5.0
        tIns = int(bodyPr.get("tIns", "40000")) * scale if (bodyPr is not None and bodyPr.get("tIns", "").isdigit()) else 3.0
        bIns = int(bodyPr.get("bIns", "40000")) * scale if (bodyPr is not None and bodyPr.get("bIns", "").isdigit()) else 3.0
        anchor = bodyPr.get("anchor", "t") if bodyPr is not None else "t"

        avail_w = max(10.0, w - lIns - rIns)
        rendered_lines: list[tuple[str, ImageFont.FreeTypeFont, tuple[int, int, int, int], str, float]] = []

        for p_el in txBody.findall("a:p", NS):
            pPr = p_el.find("a:pPr", NS)
            algn = pPr.get("algn", "l") if pPr is not None else "l"
            runs = p_el.findall("a:r", NS)
            if not runs:
                continue
            full_p = "".join((r.find("a:t", NS).text or "") for r in runs if r.find("a:t", NS) is not None)
            if not full_p.strip():
                continue
            # Use first non-empty run styling
            rpr = runs[0].find("a:rPr", NS)
            sz_pt = int(rpr.get("sz", "1400")) / 100.0 if (rpr is not None and rpr.get("sz", "").isdigit()) else 14.0
            bold = (rpr is not None and rpr.get("b") == "1")
            italic = (rpr is not None and rpr.get("i") == "1")
            latin = rpr.find("a:latin", NS) if rpr is not None else None
            fam = latin.get("typeface") if latin is not None else "sans"
            fg = _extract_solid_fill(rpr)
            if fg is None:
                # Auto contrast against fill or slide bg
                ref_bg = fill if fill else bg_rgba
                lum = 0.299 * ref_bg[0] + 0.587 * ref_bg[1] + 0.114 * ref_bg[2]
                fg = (245, 247, 250, 255) if lum < 120 else (25, 30, 40, 255)
            fnt = _get_font(fam, bold, italic, sz_pt * pt_to_px)
            lh = sz_pt * pt_to_px * 1.24
            for wl in _wrap_text(draw, full_p.strip(), fnt, avail_w):
                rendered_lines.append((wl, fnt, fg, algn, lh))

        if not rendered_lines:
            return
        total_th = sum(item[4] for item in rendered_lines)
        if anchor == "ctr":
            cy = y + tIns + max(0.0, (h - tIns - bIns - total_th) / 2.0)
        elif anchor == "b":
            cy = y + h - bIns - total_th
        else:
            cy = y + tIns

        for wl, fnt, fg, algn, lh in rendered_lines:
            tb = draw.textbbox((0, 0), wl, font=fnt)
            tw = tb[2] - tb[0]
            if algn == "ctr":
                cx = x + lIns + max(0.0, (avail_w - tw) / 2.0)
            elif algn == "r":
                cx = x + w - rIns - tw
            else:
                cx = x + lIns
            draw.text((cx, cy), wl, fill=fg, font=fnt)
            cy += lh

    for child in spTree:
        _draw_shape_el(child)

    return canvas.convert("RGB")


def render_deck_contact_sheet(
    pptx_path: Path,
    out_png: Path,
    slide_w: int = 800,
    cols: int = 3,
    title: str | None = None,
) -> dict[str, Any]:
    prs = Presentation(str(pptx_path))
    n = len(prs.slides)
    if n == 0:
        raise ValueError(f"Empty presentation: {pptx_path}")
    imgs = [render_slide(prs, i, width_px=slide_w) for i in range(n)]
    sw, sh = imgs[0].size
    rows = math.ceil(n / cols)
    pad = 24
    hdr_h = 54 if title else 18
    label_h = 26
    sheet_w = cols * sw + (cols + 1) * pad
    sheet_h = hdr_h + rows * (sh + label_h + pad) + pad
    sheet = Image.new("RGB", (sheet_w, sheet_h), (236, 239, 244))
    draw = ImageDraw.Draw(sheet)
    if title:
        tfnt = _get_font("sans", True, False, 24)
        draw.text((pad, 14), title, fill=(24, 32, 46), font=tfnt)
    lfnt = _get_font("sans", True, False, 16)
    for i, im in enumerate(imgs):
        r, c = divmod(i, cols)
        x = pad + c * (sw + pad)
        y = hdr_h + r * (sh + label_h + pad)
        draw.text((x, y), f"Slide {i + 1}", fill=(45, 55, 72), font=lfnt)
        sheet.paste(im, (x, y + label_h))
        draw.rectangle([x, y + label_h, x + sw, y + label_h + sh], outline=(160, 170, 185), width=2)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_png, format="PNG", optimize=True)
    return {"pptx": str(pptx_path), "out_png": str(out_png), "slides": n, "size": (sheet_w, sheet_h)}


def render_individual_slides(pptx_path: Path, out_dir: Path, slide_w: int = 1280) -> list[str]:
    prs = Presentation(str(pptx_path))
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for i in range(len(prs.slides)):
        im = render_slide(prs, i, width_px=slide_w)
        p = out_dir / f"slide_{i+1:02d}.png"
        im.save(p, format="PNG", optimize=True)
        paths.append(str(p))
    return paths
