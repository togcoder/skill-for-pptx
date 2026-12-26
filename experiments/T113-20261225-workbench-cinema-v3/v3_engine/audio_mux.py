"""Domain-agnostic 48 kHz WAV normalization and AAC media verification helper.

Provides safe peak limiting, smooth anti-click fade envelopes, stereo/mono WAV writing,
and OOXML + ffprobe auditing for slides with optional synchronized audio tracks.
"""
from __future__ import annotations

import json
import subprocess
import wave
import zipfile
from pathlib import Path
from typing import Any

import imageio_ffmpeg
import numpy as np

SR_HZ = 48000


def apply_fade(sig: np.ndarray, sr: int = SR_HZ, fade_ms: float = 25.0) -> np.ndarray:
    """Apply smooth raised-cosine fade-in/out to prevent loop or onset clicks."""
    out = np.asarray(sig, dtype=np.float64).copy()
    n_fade = min(int(sr * fade_ms / 1000.0), len(out) // 4)
    if n_fade > 1:
        ramp = 0.5 * (1.0 - np.cos(np.pi * np.linspace(0.0, 1.0, n_fade)))
        out[:n_fade] *= ramp
        out[-n_fade:] *= ramp[::-1]
    return out


def normalize_peak(sig: np.ndarray, peak_db: float = -1.5) -> np.ndarray:
    """Normalize waveform peak to target dBFS (default -1.5 dBFS headroom)."""
    arr = np.asarray(sig, dtype=np.float64)
    mx = float(np.max(np.abs(arr))) if arr.size else 0.0
    if mx <= 1e-12:
        return np.zeros_like(arr)
    target = 10.0 ** (peak_db / 20.0)
    return arr * (target / mx)


def write_wav_pcm16(path: Path, sig: np.ndarray, sr: int = SR_HZ, peak_db: float = -1.5, fade_ms: float = 25.0) -> Path:
    """Normalize, fade, and write a 16-bit PCM WAV ready for ffmpeg AAC muxing."""
    clean = apply_fade(normalize_peak(sig, peak_db=peak_db), sr=sr, fade_ms=fade_ms)
    pcm = np.clip(np.round(clean * 32767.0), -32768, 32767).astype(np.int16)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    return path


def audit_pptx_audio(pptx_path: Path) -> dict[str, Any]:
    """Audit embedded MP4 audio streams and OOXML <p:cMediaNode mute="0"> nodes."""
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    mp4_total = 0
    mp4_with_aac = 0
    unmuted_nodes = 0
    with zipfile.ZipFile(pptx_path, "r") as zf:
        for name in zf.namelist():
            if name.startswith("ppt/slides/slide") and name.endswith(".xml"):
                xml_txt = zf.read(name).decode("utf-8", errors="ignore")
                if 'cMediaNode' in xml_txt and 'mute="0"' in xml_txt:
                    unmuted_nodes += 1
            if name.startswith("ppt/media/") and name.endswith(".mp4"):
                mp4_total += 1
                data = zf.read(name)
                proc = subprocess.run(
                    [ffmpeg_exe, "-i", "pipe:0", "-f", "null", "-"],
                    input=data, capture_output=True
                )
                err = proc.stderr.decode("utf-8", errors="ignore")
                if "Audio: aac" in err:
                    mp4_with_aac += 1
    return {
        "mp4_total": mp4_total,
        "mp4_with_aac_audio": mp4_with_aac,
        "ooxml_unmuted_media_nodes": unmuted_nodes,
    }
