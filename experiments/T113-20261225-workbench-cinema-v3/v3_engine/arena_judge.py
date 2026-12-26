"""Neutral OOXML + Computer Vision Arena Judge & Renderer (PPTX Arena T113).

Evaluates ANY `.pptx` file strictly from its raw OOXML ZIP + embedded MP4 streams
(no dependence on builder manifests), ensuring 100% fair comparison across Arms A, B, C, D.

Produces:
- Exact 80-point objective rubric (D1..D5) + full diagnostic JSON
- Neutral 9-slide Contact Sheet PNG (3x3 grid rendered directly from OOXML + real video frame 0)
- Motion-Delta Filmstrip PNG (t=0.0, 0.25, 0.50, 0.75 for every embedded MP4)
"""
from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import tempfile
import zipfile
from pathlib import Path
from typing import Any

import cv2
import imageio_ffmpeg
import numpy as np
import skia
from lxml import etree

ENGINES_DIR = Path(__file__).resolve().parent
if str(ENGINES_DIR) not in sys.path if "sys" in globals() else False:
    pass

import sys
if str(ENGINES_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINES_DIR))

from style_packs import load_typefaces

P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
P14_NS = "http://schemas.microsoft.com/office/powerpoint/2010/main"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"

EMU_PER_PX = 9525.0  # 1920px == 20 inches == 18,288,000 EMU? Wait: 13.333in * 914400 = 12,192,000 -> 6350 EMU/px!
CANVAS_W = 1920
CANVAS_H = 1080
TYPEFACES = load_typefaces()

# Optional domain-specific fact checklist; empty/None runs pure domain-agnostic evaluation.
DEFAULT_REQUIRED_FACT_GROUPS: list[tuple[str, list[str]]] = []


def _hex_to_skia(hex_str: str, alpha: float = 1.0) -> int:
    h = hex_str.lstrip("#")
    if len(h) != 6:
        return skia.ColorSetARGB(int(alpha * 255), 128, 128, 128)
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return skia.ColorSetARGB(int(round(max(0.0, min(1.0, alpha)) * 255)), r, g, b)


def _extract_srgb(parent_el) -> tuple[str | None, float]:
    if parent_el is None:
        return None, 1.0
    srgb = parent_el.find(f"./{{{A_NS}}}srgbClr")
    if srgb is None:
        return None, 1.0
    val = srgb.get("val")
    al = 1.0
    ael = srgb.find(f"./{{{A_NS}}}alpha")
    if ael is not None and ael.get("val"):
        try:
            al = int(ael.get("val")) / 100000.0
        except Exception:
            al = 1.0
    return f"#{val}" if val else None, al


def _resolve_slide_dims(zf: zipfile.ZipFile) -> tuple[float, float]:
    pres = etree.fromstring(zf.read("ppt/presentation.xml"))
    sldSz = pres.find(f".//{{{P_NS}}}sldSz")
    if sldSz is not None:
        cx = float(sldSz.get("cx", "12192000"))
        cy = float(sldSz.get("cy", "6858000"))
        return cx, cy
    return 12192000.0, 6858000.0


def _pick_tf(face: str | None, bold: bool, italic: bool) -> skia.Typeface:
    f = (face or "").lower()
    if any(k in f for k in ("mono", "consolas", "courier")):
        return TYPEFACES["mono_bold" if bold else "mono_reg"]
    if any(k in f for k in ("georgia", "serif", "times", "cambria", "garamond")):
        if italic:
            return TYPEFACES["serif_ital"]
        return TYPEFACES["serif_bold" if bold else "serif_reg"]
    return TYPEFACES["sans_bold" if bold else "sans_reg"]


def _paint_ooxml_bg(canvas: skia.Canvas, root: etree._Element) -> tuple[float, float, float]:
    """Paint slide background from raw OOXML <p:bg> and return mean RGB."""
    bgPr = root.find(f".//{{{P_NS}}}cSld/{{{P_NS}}}bg/{{{P_NS}}}bgPr")
    if bgPr is not None:
        grad = bgPr.find(f"./{{{A_NS}}}gradFill")
        if grad is not None:
            stops = []
            for gs in grad.findall(f"./{{{A_NS}}}gsLst/{{{A_NS}}}gs"):
                pos = int(gs.get("pos", "0")) / 100000.0
                col, al = _extract_srgb(gs)
                if col:
                    stops.append((pos, col, al))
            stops.sort(key=lambda t: t[0])
            lin = grad.find(f"./{{{A_NS}}}lin")
            ang = int(lin.get("ang", "5400000")) / 60000.0 if lin is not None else 90.0
            if len(stops) >= 2:
                rad = math.radians(ang)
                dx, dy = math.cos(rad), math.sin(rad)
                cx, cy = CANVAS_W * 0.5, CANVAS_H * 0.5
                half = 0.5 * (abs(CANVAS_W * dx) + abs(CANVAS_H * dy))
                p0 = skia.Point(cx - dx * half, cy - dy * half)
                p1 = skia.Point(cx + dx * half, cy + dy * half)
                sh = skia.GradientShader.MakeLinear(
                    points=[p0, p1],
                    colors=[_hex_to_skia(c, a) for _, c, a in stops],
                    positions=[p for p, _, _ in stops],
                )
                canvas.drawRect(skia.Rect.MakeWH(CANVAS_W, CANVAS_H), skia.Paint(Shader=sh, AntiAlias=True))
                rgbs = [(int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16)) for _, c, _ in stops]
                return tuple(float(np.mean([r[i] for r in rgbs])) for i in range(3))
        solid = bgPr.find(f"./{{{A_NS}}}solidFill")
        col, al = _extract_srgb(solid)
        if col:
            canvas.clear(_hex_to_skia(col, al))
            return (float(int(col[1:3], 16)), float(int(col[3:5], 16)), float(int(col[5:7], 16)))
    canvas.clear(skia.ColorSetARGB(255, 255, 255, 255))
    return (255.0, 255.0, 255.0)


def _boxes_overlap(a: tuple[float, float, float, float], b: tuple[float, float, float, float], pad: float = 2.0) -> bool:
    return not (a[2] <= b[0] + pad or b[2] <= a[0] + pad or a[3] <= b[1] + pad or b[3] <= a[1] + pad)


def _probe_and_sample_mp4(mp4_bytes: bytes) -> dict[str, Any]:
    """Probe H.264 stream metadata and sample 4 key frames + last frame via OpenCV + ffmpeg."""
    ffmpeg_bin = imageio_ffmpeg.get_ffmpeg_exe()
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td) / "clip.mp4"
        tmp.write_bytes(mp4_bytes)
        proc = subprocess.run([ffmpeg_bin, "-i", str(tmp)], capture_output=True, text=True)
        stderr = proc.stderr
        is_h264 = "h264" in stderr.lower()
        is_yuv420p = "yuv420p" in stderr.lower()
        has_audio = "audio:" in stderr.lower()
        m_fps = re.search(r"(\d+(?:\.\d+)?)\s*fps", stderr)
        fps = float(m_fps.group(1)) if m_fps else 0.0

        cap = cv2.VideoCapture(str(tmp))
        total_f = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if total_f <= 0:
            # Read sequentially if metadata count absent
            all_f = []
            while True:
                ok, fr = cap.read()
                if not ok:
                    break
                all_f.append(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))
            cap.release()
            total_f = len(all_f)
            if total_f == 0:
                return {"ok": False, "is_h264": is_h264, "is_yuv420p": is_yuv420p, "fps": fps, "has_audio": has_audio}
            idxs = [0, total_f // 4, total_f // 2, (3 * total_f) // 4, total_f - 1]
            sampled = [all_f[min(i, total_f - 1)] for i in idxs]
        else:
            idxs = [0, max(0, total_f // 4), max(0, total_f // 2), max(0, (3 * total_f) // 4), max(0, total_f - 1)]
            sampled = []
            for idx in idxs:
                cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
                ok, fr = cap.read()
                if ok:
                    sampled.append(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))
            cap.release()
            if len(sampled) < 2:
                return {"ok": False, "is_h264": is_h264, "is_yuv420p": is_yuv420p, "fps": fps, "has_audio": has_audio}

        f0 = sampled[0].astype(np.float32)
        f_last = sampled[-1].astype(np.float32)
        loop_mae = float(np.mean(np.abs(f0 - f_last)))
        deltas = [float(np.mean(np.abs(sampled[i].astype(np.float32) - sampled[i + 1].astype(np.float32))))
                  for i in range(len(sampled) - 2)]
        motion_energy = float(np.mean(deltas)) if deltas else 0.0

        return {
            "ok": True,
            "is_h264": is_h264,
            "is_yuv420p": is_yuv420p,
            "has_audio": has_audio,
            "fps": fps,
            "frames": total_f,
            "w": int(sampled[0].shape[1]),
            "h": int(sampled[0].shape[0]),
            "loop_mae": round(loop_mae, 3),
            "motion_energy": round(motion_energy, 3),
            "sampled_rgb": sampled[:4],  # t=0, 0.25, 0.50, 0.75
        }


def evaluate_pptx(pptx_path: Path, out_dir: Path, label: str = "DECK", required_facts: list[tuple[str, list[str]]] | None = None) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(pptx_path, "r") as zf:
        names = zf.namelist()
        # XML well-formedness check
        xml_errors = 0
        for nm in names:
            if nm.endswith(".xml") or nm.endswith(".rels"):
                try:
                    etree.fromstring(zf.read(nm))
                except Exception:
                    xml_errors += 1

        ct_root = etree.fromstring(zf.read("[Content_Types].xml"))
        has_mp4_ct = any(
            (el.get("ContentType", "").lower() == "video/mp4")
            for el in ct_root
        )

        sld_cx, sld_cy = _resolve_slide_dims(zf)
        sx = CANVAS_W / sld_cx
        sy = CANVAS_H / sld_cy

        slide_files = sorted(
            [n for n in names if re.match(r"^ppt/slides/slide\d+\.xml$", n)],
            key=lambda s: int(re.search(r"slide(\d+)\.xml$", s).group(1)),
        )
        n_slides = len(slide_files)

        all_text_corpus: list[str] = []
        notes_count = 0
        morph_slides: list[int] = []
        active_motion_slides: set[int] = set()
        total_editable_tboxes = 0

        d1_overlaps_norm = 0
        d1_overlaps_stress = 0
        d1_overflows_stress = 0
        d1_margin_violations = 0
        d1_zorder_violations = 0
        d1_issues: list[str] = []
        missing_glyph_count = 0
        missing_glyph_chars: set[str] = set()

        bg_rgbs: list[tuple[float, float, float]] = []
        font_families_seen: set[str] = set()
        font_sizes_seen: list[float] = []
        layout_signatures: list[tuple[int, int, int]] = []

        video_metrics: list[dict[str, Any]] = []
        filmstrip_rows: list[tuple[str, list[np.ndarray]]] = []
        slide_imgs: list[skia.Image] = []

        for sidx, sfile in enumerate(slide_files, start=1):
            root = etree.fromstring(zf.read(sfile))
            rels_file = f"ppt/slides/_rels/slide{sidx}.xml.rels"
            rels: dict[str, tuple[str, str]] = {}
            if rels_file in names:
                rr = etree.fromstring(zf.read(rels_file))
                for rel in rr.findall(f"{{{REL_NS}}}Relationship"):
                    rels[rel.get("Id")] = (rel.get("Type", ""), rel.get("Target", ""))
                    if "notesSlide" in rel.get("Type", ""):
                        ntgt = rel.get("Target", "").replace("../", "ppt/")
                        if ntgt in names:
                            nroot = etree.fromstring(zf.read(ntgt))
                            ntxt = "".join(t.text or "" for t in nroot.findall(f".//{{{A_NS}}}t")).strip()
                            if len(ntxt) > 8:
                                notes_count += 1

            # Check transition
            tr = root.find(f".//{{{P_NS}}}transition")
            is_morph = tr is not None and any(el.tag.endswith("morph") for el in tr.iter())
            if is_morph:
                morph_slides.append(sidx)

            # Check OOXML loops / timing
            timing = root.find(f".//{{{P_NS}}}timing")
            indef_nodes = 0
            play_cmds: dict[str, int] = {}
            vid_indef: set[str] = set()
            if timing is not None:
                for ctn in timing.findall(f".//{{{P_NS}}}cTn"):
                    if ctn.get("repeatCount") == "indefinite":
                        indef_nodes += 1
                for cmd in timing.findall(f".//{{{P_NS}}}cmd"):
                    if "play" in (cmd.get("cmd") or "").lower():
                        spTgt = cmd.find(f".//{{{P_NS}}}spTgt")
                        if spTgt is not None:
                            # find nearest ancestor cond delay
                            d_ms = 0
                            anc = cmd
                            for _ in range(5):
                                anc = anc.getparent()
                                if anc is None:
                                    break
                                cond = anc.find(f"./{{{P_NS}}}cTn/{{{P_NS}}}stCondLst/{{{P_NS}}}cond")
                                if cond is not None and cond.get("delay") and cond.get("delay").isdigit():
                                    d_ms = max(d_ms, int(cond.get("delay")))
                            play_cmds[spTgt.get("spid")] = d_ms
                for vel in timing.findall(f".//{{{P_NS}}}video"):
                    cm = vel.find(f"./{{{P_NS}}}cMediaNode")
                    if cm is not None:
                        ct = cm.find(f"./{{{P_NS}}}cTn")
                        st = cm.find(f".//{{{P_NS}}}spTgt")
                        if ct is not None and ct.get("repeatCount") == "indefinite" and st is not None:
                            vid_indef.add(st.get("spid"))

            if indef_nodes > 0:
                active_motion_slides.add(sidx)

            # Render slide directly from OOXML onto Skia surface
            surf = skia.Surface(CANVAS_W, CANVAS_H)
            canvas = surf.getCanvas()
            mean_rgb = _paint_ooxml_bg(canvas, root)
            bg_rgbs.append(mean_rgb)

            # Snapshot pure background in TRUE RGB (explicit kRGBA_8888_ColorType avoids Linux BGRA swap!)
            bg_only_arr = surf.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_8888_ColorType)[:, :, :3].astype(np.float32)

            spTree = root.find(f".//{{{P_NS}}}spTree")
            children = list(spTree) if spTree is not None else []
            first_tx_idx = None
            for ci, ch in enumerate(children):
                if ch.tag == f"{{{P_NS}}}sp":
                    txb = ch.find(f"./{{{P_NS}}}txBody")
                    if txb is not None and "".join(t.text or "" for t in txb.findall(f".//{{{A_NS}}}t")).strip():
                        first_tx_idx = ci
                        break

            text_boxes_norm: list[tuple[str, tuple[float, float, float, float]]] = []
            text_boxes_stress: list[tuple[str, tuple[float, float, float, float]]] = []

            for ci, ch in enumerate(children):
                tag = etree.QName(ch).localname
                if tag == "pic":
                    cNvPr = ch.find(f"./{{{P_NS}}}nvPicPr/{{{P_NS}}}cNvPr")
                    pic_id = cNvPr.get("id", "") if cNvPr is not None else ""
                    xfrm = ch.find(f"./{{{P_NS}}}spPr/{{{A_NS}}}xfrm")
                    if xfrm is None:
                        continue
                    off = xfrm.find(f"./{{{A_NS}}}off")
                    ext = xfrm.find(f"./{{{A_NS}}}ext")
                    px = float(off.get("x", "0")) * sx
                    py = float(off.get("y", "0")) * sy
                    pw = float(ext.get("cx", "0")) * sx
                    ph = float(ext.get("cy", "0")) * sy

                    # Check if this pic is a video
                    vfile = ch.find(f".//{{{A_NS}}}videoFile")
                    p14m = ch.find(f".//{{{P14_NS}}}media")
                    blip = ch.find(f".//{{{A_NS}}}blip")
                    mp4_target = None
                    if p14m is not None:
                        rid = p14m.get(f"{{{R_NS}}}embed")
                        if rid in rels:
                            mp4_target = rels[rid][1].replace("../", "ppt/")
                    elif vfile is not None:
                        rid = vfile.get(f"{{{R_NS}}}link")
                        if rid in rels:
                            mp4_target = rels[rid][1].replace("../", "ppt/")

                    if mp4_target and mp4_target in names:
                        active_motion_slides.add(sidx)
                        if first_tx_idx is not None and ci > first_tx_idx:
                            d1_zorder_violations += 1
                            d1_issues.append(f"S{sidx:02d}: video pic idx {ci} sits ABOVE textbox idx {first_tx_idx}")
                        # Paint frame-0 (prefer actual MP4 frame 0, fallback to poster)
                        probe = _probe_and_sample_mp4(zf.read(mp4_target))
                        border_mae = 99.0
                        if probe.get("ok"):
                            fr0 = probe["sampled_rgb"][0]
                            filmstrip_rows.append((f"S{sidx:02d}", probe["sampled_rgb"]))
                            # Draw frame 0 onto slide canvas
                            rgba0 = np.dstack([fr0, np.full(fr0.shape[:2], 255, dtype=np.uint8)])
                            simg = skia.Image.frombytes(rgba0.tobytes(), (fr0.shape[1], fr0.shape[0]),
                                                        skia.kRGBA_8888_ColorType, skia.AlphaType.kUnpremul_AlphaType)
                            canvas.drawImageRect(simg, skia.Rect.MakeXYWH(px, py, pw, ph),
                                                 skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
                            # Compute border seam MAE vs underlying slide background (outer 2px ring)
                            ix0, iy0 = max(0, int(round(px))), max(0, int(round(py)))
                            ix1, iy1 = min(CANVAS_W, int(round(px + pw))), min(CANVAS_H, int(round(py + ph)))
                            if ix1 - ix0 > 8 and iy1 - iy0 > 8:
                                resized = cv2.resize(fr0, (ix1 - ix0, iy1 - iy0), interpolation=cv2.INTER_LINEAR).astype(np.float32)
                                bg_crop = bg_only_arr[iy0:iy1, ix0:ix1, :]
                                ring = np.concatenate([
                                    np.abs(resized[:2, :, :] - bg_crop[:2, :, :]).ravel(),
                                    np.abs(resized[-2:, :, :] - bg_crop[-2:, :, :]).ravel(),
                                    np.abs(resized[:, :2, :] - bg_crop[:, :2, :]).ravel(),
                                    np.abs(resized[:, -2:, :] - bg_crop[:, -2:, :]).ravel(),
                                ])
                                border_mae = float(np.mean(ring))
                        video_metrics.append({
                            "slide": sidx,
                            "pic_id": pic_id,
                            "target": mp4_target,
                            "ok": probe.get("ok", False),
                            "is_h264": probe.get("is_h264", False),
                            "is_yuv420p": probe.get("is_yuv420p", False),
                            "has_audio": probe.get("has_audio", True),
                            "fps": probe.get("fps", 0.0),
                            "loop_mae": probe.get("loop_mae", 99.0),
                            "motion_energy": probe.get("motion_energy", 0.0),
                            "border_seam_mae": round(border_mae, 3),
                            "auto_play": pic_id in play_cmds,
                            "delay_ms": play_cmds.get(pic_id, -1),
                            "indef_loop": pic_id in vid_indef,
                            "on_morph_slide": is_morph,
                        })
                    elif blip is not None:
                        rid = blip.get(f"{{{R_NS}}}embed")
                        if rid in rels:
                            img_t = rels[rid][1].replace("../", "ppt/")
                            if img_t in names:
                                simg = skia.Image.MakeFromEncoded(skia.Data.MakeWithCopy(zf.read(img_t)))
                                if simg is not None:
                                    canvas.drawImageRect(simg, skia.Rect.MakeXYWH(px, py, pw, ph),
                                                         skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))

                elif tag == "sp":
                    spPr = ch.find(f"./{{{P_NS}}}spPr")
                    xfrm = spPr.find(f"./{{{A_NS}}}xfrm") if spPr is not None else None
                    if xfrm is None:
                        continue
                    off = xfrm.find(f"./{{{A_NS}}}off")
                    ext = xfrm.find(f"./{{{A_NS}}}ext")
                    if off is None or ext is None:
                        continue
                    x = float(off.get("x", "0")) * sx
                    y = float(off.get("y", "0")) * sy
                    w = float(ext.get("cx", "0")) * sx
                    h = float(ext.get("cy", "0")) * sy

                    # Draw shape fill/stroke
                    prst = spPr.find(f"./{{{A_NS}}}prstGeom")
                    prst_name = prst.get("prst", "rect") if prst is not None else "rect"
                    solid = spPr.find(f"./{{{A_NS}}}solidFill")
                    fcol, fal = _extract_srgb(solid)
                    if fcol:
                        fp = skia.Paint(Color=_hex_to_skia(fcol, fal), AntiAlias=True)
                        if prst_name == "ellipse":
                            canvas.drawOval(skia.Rect.MakeXYWH(x, y, w, h), fp)
                        elif prst_name == "roundRect":
                            canvas.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), min(w, h) * 0.12, min(w, h) * 0.12, fp)
                        else:
                            canvas.drawRect(skia.Rect.MakeXYWH(x, y, w, h), fp)

                    ln = spPr.find(f"./{{{A_NS}}}ln")
                    if ln is not None and ln.find(f"./{{{A_NS}}}noFill") is None:
                        lcol, lal = _extract_srgb(ln.find(f"./{{{A_NS}}}solidFill"))
                        if lcol:
                            lw = max(1.0, float(ln.get("w", "12700")) / 12700.0 * 1.33)
                            lp = skia.Paint(Color=_hex_to_skia(lcol, lal), Style=skia.Paint.kStroke_Style, StrokeWidth=lw, AntiAlias=True)
                            if prst_name == "ellipse":
                                canvas.drawOval(skia.Rect.MakeXYWH(x, y, w, h), lp)
                            else:
                                canvas.drawRect(skia.Rect.MakeXYWH(x, y, w, h), lp)

                    # Draw & audit text body (both 1.0x and +22% width stress)
                    txBody = ch.find(f"./{{{P_NS}}}txBody")
                    if txBody is None:
                        continue
                    cNvPr = ch.find(f"./{{{P_NS}}}nvSpPr/{{{P_NS}}}cNvPr")
                    sname = cNvPr.get("name", f"sp_{ci}") if cNvPr is not None else f"sp_{ci}"
                    paras = txBody.findall(f"./{{{A_NS}}}p")
                    full_txt = " ".join("".join(t.text or "" for t in p.findall(f".//{{{A_NS}}}t")) for p in paras).strip()
                    if not full_txt:
                        continue

                    total_editable_tboxes += 1
                    all_text_corpus.append(full_txt)
                    layout_signatures.append((sidx, int(round(x / 160)), int(round(y / 120))))

                    def _measure_and_optionally_draw(scale_w: float, do_draw: bool) -> tuple[float, float, float, float]:
                        cur_y = y + 4.0
                        min_x, min_y, max_x, max_y = 1e9, 1e9, -1e9, -1e9
                        usable_w = max(30.0, w - 8.0)
                        for p in paras:
                            pPr = p.find(f"./{{{A_NS}}}pPr")
                            algn = pPr.get("algn", "l") if pPr is not None else "l"
                            lsp = 1.24
                            if pPr is not None:
                                lnSpc = pPr.find(f"./{{{A_NS}}}lnSpc/{{{A_NS}}}spcPct")
                                if lnSpc is not None and lnSpc.get("val"):
                                    lsp = max(1.0, int(lnSpc.get("val")) / 100000.0)
                            after_px = 6.0
                            if pPr is not None:
                                spcA = pPr.find(f"./{{{A_NS}}}spcAft/{{{A_NS}}}spcPts")
                                if spcA is not None and spcA.get("val"):
                                    after_px = (int(spcA.get("val")) / 100.0) * 1.333

                            runs_out = []
                            for r in p.findall(f"./{{{A_NS}}}r"):
                                t_el = r.find(f"./{{{A_NS}}}t")
                                txt = (t_el.text or "") if t_el is not None else ""
                                if not txt:
                                    continue
                                rPr = r.find(f"./{{{A_NS}}}rPr")
                                sz_pt = (int(rPr.get("sz")) / 100.0) if (rPr is not None and rPr.get("sz")) else 14.0
                                bld = (rPr.get("b") == "1") if rPr is not None else False
                                itl = (rPr.get("i") == "1") if rPr is not None else False
                                lat = rPr.find(f"./{{{A_NS}}}latin") if rPr is not None else None
                                face = lat.get("typeface") if lat is not None else "Segoe UI"
                                rcol, ral = _extract_srgb(rPr.find(f"./{{{A_NS}}}solidFill")) if rPr is not None else (None, 1.0)
                                if not rcol:
                                    rcol = "#F5F5F5" if sum(mean_rgb) / 3.0 < 120 else "#181818"
                                if do_draw:
                                    font_families_seen.add(face)
                                    font_sizes_seen.append(sz_pt)
                                tf = _pick_tf(face, bld, itl)
                                px_sz = sz_pt * (96.0 / 72.0)
                                for idx_tok, tok in enumerate(txt.split(" ")):
                                    piece = tok + (" " if idx_tok < len(txt.split(" ")) - 1 else "")
                                    if piece:
                                        runs_out.append((piece, tf, px_sz, rcol, ral))

                            if not runs_out:
                                cur_y += 14.0
                                continue

                            # Greedy wrap
                            lines = []
                            cur_line = []
                            cur_w = 0.0
                            for item in runs_out:
                                piece, tf, px_sz, rcol, ral = item
                                fnt = skia.Font(tf, px_sz)
                                pw_tok = fnt.measureText(piece) * scale_w
                                if cur_line and cur_w + pw_tok > usable_w:
                                    lines.append((cur_line, cur_w))
                                    cur_line = []
                                    cur_w = 0.0
                                cur_line.append((piece, fnt, px_sz, rcol, ral, pw_tok))
                                cur_w += pw_tok
                            if cur_line:
                                lines.append((cur_line, cur_w))

                            for ln_items, ln_w in lines:
                                max_px = max(it[2] for it in ln_items)
                                dx = x + 4.0
                                if algn == "ctr":
                                    dx = x + max(0.0, (w - ln_w) * 0.5)
                                elif algn == "r":
                                    dx = x + max(0.0, w - ln_w - 4.0)
                                top_y = cur_y
                                base_y = cur_y + max_px * 0.86
                                bot_y = cur_y + max_px * 1.06
                                min_x = min(min_x, dx)
                                min_y = min(min_y, top_y)
                                max_x = max(max_x, dx + ln_w)
                                max_y = max(max_y, bot_y)
                                if do_draw:
                                    cx_draw = dx
                                    for piece, fnt, px_sz, rcol, ral, pw_tok in ln_items:
                                        for ch_g in piece:
                                            if not ch_g.isspace():
                                                gids = fnt.textToGlyphs(ch_g)
                                                if not gids or gids[0] == 0:
                                                    nonlocal missing_glyph_count
                                                    missing_glyph_count += 1
                                                    missing_glyph_chars.add(ch_g)
                                        canvas.drawString(piece, cx_draw, base_y, fnt,
                                                          skia.Paint(Color=_hex_to_skia(rcol, ral), AntiAlias=True))
                                        cx_draw += pw_tok
                                cur_y += max_px * lsp
                            cur_y += after_px

                        if min_x > max_x:
                            return (x, y, x + 1, y + 1)
                        return (min_x, min_y, max_x, max_y)

                    bn = _measure_and_optionally_draw(1.0, do_draw=True)
                    bs = _measure_and_optionally_draw(1.22, do_draw=False)

                    # Margin & box overflow checks
                    if bn[0] < 8 or bn[1] < 4 or bn[2] > CANVAS_W - 8 or bn[3] > CANVAS_H - 4:
                        d1_margin_violations += 1
                        d1_issues.append(f"S{sidx:02d} `{sname}` outside canvas margin: {tuple(round(v, 1) for v in bn)}")
                    if bs[3] > y + h + 14.0:
                        d1_overflows_stress += 1
                        d1_issues.append(f"S{sidx:02d} `{sname}` +22% vertical overflow: bot={bs[3]:.1f} > y+h={y+h:.1f}")

                    for prev_n, pb in text_boxes_norm:
                        if _boxes_overlap(bn, pb, pad=3.0):
                            d1_overlaps_norm += 1
                            d1_issues.append(f"S{sidx:02d} `{sname}` overlaps `{prev_n}` at 1.0x")
                    for prev_n, pb in text_boxes_stress:
                        if _boxes_overlap(bs, pb, pad=3.0):
                            d1_overlaps_stress += 1
                            d1_issues.append(f"S{sidx:02d} `{sname}` overlaps `{prev_n}` at +22%")

                    text_boxes_norm.append((sname, bn))
                    text_boxes_stress.append((sname, bs))

            slide_imgs.append(surf.makeImageSnapshot())

        # Render Neutral 3x3 Contact Sheet
        cw, ch = 640, 360
        gx, gy = 28, 56
        cols = 3
        rows = max(1, math.ceil(n_slides / 3))
        sheet_w = cols * cw + (cols + 1) * gx
        sheet_h = 84 + rows * (ch + gy) + 28
        sh_surf = skia.Surface(sheet_w, sheet_h)
        sc = sh_surf.getCanvas()
        sc.clear(skia.ColorSetARGB(255, 14, 16, 22))
        sc.drawString(
            f"{label}  ·  {n_slides} SLIDES  ·  NEUTRAL OOXML RENDER (FRAME-0 COMPOSITE)",
            gx, 48, skia.Font(TYPEFACES["mono_bold"], 18), skia.Paint(Color=skia.ColorSetARGB(255, 235, 190, 90), AntiAlias=True),
        )
        for i, simg in enumerate(slide_imgs):
            r, c = divmod(i, 3)
            x0 = gx + c * (cw + gx)
            y0 = 84 + r * (ch + gy)
            sc.drawImageRect(simg, skia.Rect.MakeXYWH(x0, y0, cw, ch),
                             skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
            sc.drawRect(skia.Rect.MakeXYWH(x0, y0, cw, ch),
                        skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=1.5, Color=skia.ColorSetARGB(140, 140, 155, 185)))
            sc.drawString(f"SLIDE {i+1:02d}", x0, y0 - 10, skia.Font(TYPEFACES["mono_bold"], 13),
                          skia.Paint(Color=skia.ColorSetARGB(255, 210, 218, 230), AntiAlias=True))
        contact_path = out_dir / f"{label.lower()}_contact_sheet.png"
        contact_path.write_bytes(bytes(sh_surf.makeImageSnapshot().encodeToData(skia.EncodedImageFormat.kPNG, 92)))

        # Render Motion-Delta Filmstrip (if videos exist)
        filmstrip_path = out_dir / f"{label.lower()}_motion_filmstrip.png"
        if filmstrip_rows:
            tw, th = 320, 180
            fw = 90 + 4 * (tw + 14) + 20
            fh = 64 + len(filmstrip_rows) * (th + 26) + 20
            fs_surf = skia.Surface(fw, fh)
            fc = fs_surf.getCanvas()
            fc.clear(skia.ColorSetARGB(255, 14, 16, 22))
            fc.drawString(
                f"{label}  ·  60 FPS MOTION DELTA FILMSTRIP (t = 0.00 / 0.25 / 0.50 / 0.75)",
                24, 38, skia.Font(TYPEFACES["mono_bold"], 16), skia.Paint(Color=skia.ColorSetARGB(255, 110, 225, 250), AntiAlias=True),
            )
            for r_idx, (slbl, fr_list) in enumerate(filmstrip_rows):
                ry = 64 + r_idx * (th + 26)
                fc.drawString(slbl, 24, ry + th * 0.54, skia.Font(TYPEFACES["mono_bold"], 15),
                              skia.Paint(Color=skia.ColorSetARGB(255, 230, 235, 245), AntiAlias=True))
                for c_idx, fr in enumerate(fr_list[:4]):
                    rx = 90 + c_idx * (tw + 14)
                    rgba = np.dstack([fr, np.full(fr.shape[:2], 255, dtype=np.uint8)])
                    img = skia.Image.frombytes(rgba.tobytes(), (fr.shape[1], fr.shape[0]),
                                               skia.kRGBA_8888_ColorType, skia.AlphaType.kUnpremul_AlphaType)
                    fc.drawImageRect(img, skia.Rect.MakeXYWH(rx, ry, tw, th),
                                     skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
                    fc.drawRect(skia.Rect.MakeXYWH(rx, ry, tw, th),
                                skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=1.0, Color=skia.ColorSetARGB(120, 140, 160, 190)))
            filmstrip_path.write_bytes(bytes(fs_surf.makeImageSnapshot().encodeToData(skia.EncodedImageFormat.kPNG, 92)))
        else:
            filmstrip_path = None

        # =====================================================================
        # COMPUTE OBJECTIVE SCORES (80 POINTS: D1=20, D2=15, D3=20, D4=15, D5=10)
        # =====================================================================
        # D1: Spatial & Typography Safety (20 pts)
        d1_pen = (
            d1_overlaps_norm * 4.0
            + d1_overlaps_stress * 2.0
            + d1_overflows_stress * 1.5
            + d1_margin_violations * 2.0
            + d1_zorder_violations * 5.0
        )
        d1_score = round(max(0.0, 20.0 - d1_pen), 2)

        # D2: OOXML, Codec & Playback Integrity (15 pts)
        d2 = 0.0
        if n_slides == 9:
            d2 += 2.0
        if xml_errors == 0:
            d2 += 3.0
        if total_editable_tboxes >= 20:
            d2 += 2.0
        elif total_editable_tboxes >= 12:
            d2 += 1.0
        d2 += 2.0 * min(1.0, notes_count / max(1, n_slides))
        if video_metrics:
            good_codec = sum(1 for v in video_metrics if v["ok"] and v["is_h264"] and v["is_yuv420p"] and not v["has_audio"] and v["fps"] >= 59.0)
            good_play = sum(1 for v in video_metrics if v["auto_play"] and v["indef_loop"])
            good_delay = sum(1 for v in video_metrics if (not v["on_morph_slide"]) or (v["delay_ms"] >= 800))
            nv = len(video_metrics)
            d2 += 2.0 * (good_codec / nv)
            d2 += 2.0 * (good_play / nv)
            d2 += 1.0 * (good_delay / nv)
            if has_mp4_ct:
                d2 += 1.0
        d2_score = round(min(15.0, d2), 2)

        # D3: Motion Physics, Seamlessness & Morph Discipline (20 pts)
        d3 = 0.0
        nv = len(video_metrics)
        # Up to 6 pts for >= 3 cinema 60fps clips spanning acts
        d3 += 6.0 * min(1.0, nv / 3.0)
        if nv > 0:
            avg_energy = float(np.mean([v["motion_energy"] for v in video_metrics]))
            avg_loop = float(np.mean([v["loop_mae"] for v in video_metrics]))
            avg_seam = float(np.mean([v["border_seam_mae"] for v in video_metrics]))
            # Rich continuous motion energy (ideal 1.5 .. 30.0 MAE)
            e_pts = 4.0 if (1.5 <= avg_energy <= 35.0) else (2.0 if avg_energy >= 0.4 else 0.0)
            # Seamless loop continuity (<= 3.5 MAE full 3 pts)
            l_pts = 3.0 if avg_loop <= 3.5 else (1.5 if avg_loop <= 10.0 else 0.0)
            # Zero-border background blend (<= 5.0 MAE full 3 pts)
            s_pts = 3.0 if avg_seam <= 5.0 else (1.5 if avg_seam <= 16.0 else 0.0)
            d3 += e_pts + l_pts + s_pts
        else:
            avg_energy, avg_loop, avg_seam = 0.0, 99.0, 99.0
        # Active motion coverage (up to 2 pts for >= 7/9 slides active)
        d3 += 2.0 * min(1.0, len(active_motion_slides) / 7.0)
        # Morph restraint (2-3 causal Morphs = full 2 pts; 1 or 4 = 1 pt; 0 or >=5 = 0 pts)
        nm = len(morph_slides)
        d3 += 2.0 if nm in (2, 3) else (1.0 if nm in (1, 4) else 0.0)
        d3_score = round(min(20.0, d3), 2)

        # D4: Multi-Style Visual Diversity & Anti-AI-Slop (15 pts)
        d4 = 0.0
        act_dist_min = 0.0
        if len(bg_rgbs) >= 9:
            a1 = np.mean(bg_rgbs[0:3], axis=0)
            a2 = np.mean(bg_rgbs[3:6], axis=0)
            a3 = np.mean(bg_rgbs[6:9], axis=0)
            d12 = float(np.linalg.norm(a1 - a2))
            d23 = float(np.linalg.norm(a2 - a3))
            d13 = float(np.linalg.norm(a1 - a3))
            act_dist_min = min(d12, d23, d13)
            # Strong distinct act palettes (>= 60 RGB Euclidean distance between every pair of acts)
            d4 += 6.0 * min(1.0, act_dist_min / 60.0)
        # Typography richness (multiple families + clear size spread)
        d4 += 3.0 * min(1.0, len(font_families_seen) / 3.0)
        sz_spread = (max(font_sizes_seen) - min(font_sizes_seen)) if len(font_sizes_seen) >= 2 else 0.0
        d4 += 2.0 * min(1.0, sz_spread / 22.0)
        # Layout diversity across slides (distinct textbox grid footprints)
        per_slide_sets = []
        for s_i in range(1, n_slides + 1):
            per_slide_sets.append(frozenset((gx_i, gy_i) for (si, gx_i, gy_i) in layout_signatures if si == s_i))
        unique_layouts = len(set(per_slide_sets))
        d4 += 4.0 * min(1.0, unique_layouts / 6.0)
        d4_score = round(min(15.0, d4), 2)

        # D5: Content Grounding & Factual Completeness (10 pts)
        corpus = "\n".join(all_text_corpus).lower()
        found_facts = []
        missing_facts = []
        fact_groups = required_facts if required_facts is not None else DEFAULT_REQUIRED_FACT_GROUPS
        for fname, pats in fact_groups:
            if all(re.search(pat, corpus) for pat in pats):
                found_facts.append(fname)
            else:
                missing_facts.append(fname)
        d5_score = round(10.0 * (len(found_facts) / len(fact_groups)), 2) if fact_groups else 10.0

        obj_total = round(d1_score + d2_score + d3_score + d4_score + d5_score, 2)

        report = {
            "label": label,
            "pptx": str(pptx_path),
            "bytes": pptx_path.stat().st_size,
            "slides": n_slides,
            "notes": notes_count,
            "xml_errors": xml_errors,
            "editable_textboxes": total_editable_tboxes,
            "morph_slides": morph_slides,
            "active_motion_slides": sorted(active_motion_slides),
            "videos_count": nv,
            "scores": {
                "D1_spatial_typography_20": d1_score,
                "D2_ooxml_codec_playback_15": d2_score,
                "D3_motion_seam_morph_20": d3_score,
                "D4_style_diversity_antislop_15": d4_score,
                "D5_content_grounding_10": d5_score,
                "OBJECTIVE_TOTAL_80": obj_total,
            },
            "diagnostics": {
                "overlaps_1x": d1_overlaps_norm,
                "overlaps_stress22": d1_overlaps_stress,
                "overflows_stress22": d1_overflows_stress,
                "margin_violations": d1_margin_violations,
                "zorder_violations": d1_zorder_violations,
                "avg_motion_energy": round(avg_energy, 3),
                "avg_loop_mae": round(avg_loop, 3),
                "avg_border_seam_mae": round(avg_seam, 3),
                "min_act_rgb_distance": round(act_dist_min, 1),
                "unique_font_families": sorted(font_families_seen),
                "font_size_spread_pt": round(sz_spread, 1),
                "unique_slide_layouts": unique_layouts,
                "facts_found": len(found_facts),
                "facts_total": len(fact_groups),
                "missing_facts": missing_facts,
                "missing_glyphs": missing_glyph_count,
                "missing_glyph_chars": sorted(missing_glyph_chars),
                "d1_issues": d1_issues[:20],
            },
            "videos": video_metrics,
            "contact_sheet": str(contact_path),
            "motion_filmstrip": str(filmstrip_path) if filmstrip_path else None,
        }
        (out_dir / f"{label.lower()}_audit.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        return report


def main() -> None:
    ap = argparse.ArgumentParser(description="Neutral OOXML + CV Arena Judge")
    ap.add_argument("pptx", type=Path)
    ap.add_argument("out_dir", type=Path)
    ap.add_argument("--label", default="DECK")
    args = ap.parse_args()
    rep = evaluate_pptx(args.pptx, args.out_dir, label=args.label)
    print(json.dumps(rep["scores"], indent=2))
    print(json.dumps(rep["diagnostics"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
