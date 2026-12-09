#!/usr/bin/env python3
"""
STYLE GRADE (v2.1 Forensically Calibrated) — Applies the exact decoded finishing looks:
  - Look A (Editorial Archival CRT — 10fps):
      * Posterize Time = 10 fps (in 30fps container)
      * Optical micro-softening (sigma=0.38px) + CRT 240p sinusoidal scanlines (period = H/238, 13.8% p2p)
      * Sub-pixel Radial/Horizontal RGB Chromatic Aberration (R left, B right)
      * Highlight Halation / Soft Bloom (>185/255, sigma=7px) + Fine 35mm film grain (sigma=3.4)
  - Look B (Vintage Parchment Scrapbook — 12fps):
      * Posterize Time = 12 fps (zero scanlines, zero RGB split)
      * Warm Sepia-Amber Lift-Gamma-Gain grading (R*1.07, G*0.97, B*0.83)
      * Heavy radial corner vignette (ratio ~0.35) + optional paper Multiply overlay
  - Look C (Editorial Broadsheet / Microfilm — 10fps):
      * Posterize Time = 10 fps (zero electronic CRT scanlines/RGB split)
      * Subtle warm archival print grade (slight desaturation, crisp print contrast, mild vignette ~0.78)
      * Fine print paper grain (sigma=2.6) + optional paper Multiply overlay
  - Supports Chapter-Split Hybrid via --split-at <sec> --split-look <A|B|C>
"""

import argparse
import math
import subprocess
from pathlib import Path
import numpy as np
import cv2


def build_look_assets(H: int, W: int):
    # 1. Look A: Exact FFT-measured CRT 240p sinusoidal scanline mask
    period = H / 238.0
    y = np.arange(H, dtype=np.float32)[:, None]
    scan_1d = 1.0 - 0.132 * 0.5 * (1.0 + np.sin(2.0 * math.pi * y / period))
    scan_mask = np.repeat(scan_1d[:, :, None], W, axis=1).astype(np.float32)

    # 2. Look A: Sub-pixel radial-horizontal RGB chromatic aberration maps (scaled by frame width)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - W / 2.0) / (W / 2.0)
    ny = (yy - H / 2.0) / (H / 2.0)
    r = np.sqrt(nx * nx + ny * ny)
    r2 = nx * nx + ny * ny
    scale_w = min(W, H) / 720.0
    shift_mag = (0.55 + 1.15 * np.clip(r, 0.0, 1.25)) * scale_w
    map_r_x = np.clip(xx + shift_mag, 0, W - 1).astype(np.float32)
    map_b_x = np.clip(xx - shift_mag, 0, W - 1).astype(np.float32)

    # 3. Vignette masks (Look A ~0.94, Look B ~0.35, Look C ~0.78)
    vig_a = np.clip(1.0 - 0.06 * r2, 0.88, 1.0)[:, :, None].astype(np.float32)
    vig_b = np.clip(1.0 - 0.46 * (r2 ** 1.12), 0.32, 1.0)[:, :, None].astype(np.float32)
    vig_c = np.clip(1.0 - 0.16 * (r2 ** 1.08), 0.72, 1.0)[:, :, None].astype(np.float32)

    return scan_mask, (map_r_x, map_b_x, yy), vig_a, vig_b, vig_c


def apply_look_a(frame_bgr: np.ndarray, rng: np.random.Generator,
                 scan_mask: np.ndarray, rgb_maps, vig_a: np.ndarray) -> np.ndarray:
    """Look A: Editorial Archival CRT (10fps)."""
    map_r_x, map_b_x, yy = rgb_maps
    f = frame_bgr.astype(np.float32)
    f = cv2.GaussianBlur(f, (0, 0), sigmaX=0.38, sigmaY=0.38)
    b = cv2.remap(f[:, :, 0], map_b_x, yy, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    g = f[:, :, 1]
    r = cv2.remap(f[:, :, 2], map_r_x, yy, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    f = np.stack([b, g, r], axis=2)

    lum = 0.114 * f[:, :, 0] + 0.587 * f[:, :, 1] + 0.299 * f[:, :, 2]
    hi = np.clip((lum - 185.0) / 70.0, 0.0, 1.0)[:, :, None] * f
    bloom = cv2.GaussianBlur(hi, (0, 0), sigmaX=7.0, sigmaY=7.0)
    f = f + bloom * 0.20

    f = f * scan_mask
    f = f * vig_a
    grain = rng.normal(0, 3.4, f.shape[:2]).astype(np.float32)[:, :, None]
    return np.clip(f + grain, 0, 255).astype(np.uint8)


def apply_look_b(frame_bgr: np.ndarray, rng: np.random.Generator,
                 vig_b: np.ndarray, paper_tex: np.ndarray = None) -> np.ndarray:
    """Look B: Vintage Parchment Scrapbook (12fps, zero scanlines, zero RGB split)."""
    f = frame_bgr.astype(np.float32) / 255.0
    gray = (0.114 * f[:, :, 0] + 0.587 * f[:, :, 1] + 0.299 * f[:, :, 2])[:, :, None]
    f = f * 0.78 + gray * 0.22
    gain = np.array([0.83, 0.97, 1.07], dtype=np.float32)[None, None, :]
    lift = np.array([0.015, 0.030, 0.040], dtype=np.float32)[None, None, :]
    f = np.clip(f * gain + lift, 0.0, 1.0)
    f = np.clip((f - 0.5) * 1.12 + 0.5, 0.0, 1.0)

    if paper_tex is not None:
        f = f * (0.85 + 0.15 * paper_tex)
    f = f * vig_b
    grain = rng.normal(0, 0.012, f.shape[:2]).astype(np.float32)[:, :, None]
    return np.clip((f + grain) * 255.0, 0, 255).astype(np.uint8)


def apply_look_c(frame_bgr: np.ndarray, rng: np.random.Generator,
                 vig_c: np.ndarray, paper_tex: np.ndarray = None) -> np.ndarray:
    """Look C: Editorial Broadsheet / Microfilm Print (10fps, warm matte print, crisp highlights)."""
    f = cv2.GaussianBlur(frame_bgr.astype(np.float32), (0, 0), sigmaX=0.28, sigmaY=0.28) / 255.0
    gray = (0.114 * f[:, :, 0] + 0.587 * f[:, :, 1] + 0.299 * f[:, :, 2])[:, :, None]
    f = f * 0.86 + gray * 0.14
    gain = np.array([0.94, 0.99, 1.03], dtype=np.float32)[None, None, :]
    lift = np.array([0.008, 0.012, 0.014], dtype=np.float32)[None, None, :]
    f = np.clip(f * gain + lift, 0.0, 1.0)
    f = np.clip((f - 0.5) * 1.09 + 0.5, 0.0, 1.0)

    if paper_tex is not None:
        f = f * (0.90 + 0.10 * paper_tex)
    f = f * vig_c
    grain = rng.normal(0, 0.010, f.shape[:2]).astype(np.float32)[:, :, None]
    return np.clip((f + grain) * 255.0, 0, 255).astype(np.uint8)


def grade_video(inp: Path, out: Path, look: str = "A", posterize: bool = True,
                split_at: float = None, split_look: str = None,
                paper_path: Path = None, phase: int = 0):
    cap = cv2.VideoCapture(str(inp))
    if not cap.isOpened():
        raise FileNotFoundError(f"Could not open video: {inp}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    scan_mask, rgb_maps, vig_a, vig_b, vig_c = build_look_assets(H, W)
    paper_tex = None
    if paper_path and paper_path.exists():
        pt = cv2.imread(str(paper_path))
        pt = cv2.resize(pt, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
        paper_tex = pt

    out.parent.mkdir(parents=True, exist_ok=True)
    tmp_vid = out.with_suffix(".tmp_novideo.mp4")
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "bgr24", "-r", f"{fps:.6f}",
        "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "medium",
        "-movflags", "+faststart",
        str(tmp_vid)
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    rng = np.random.default_rng(1337)
    last_held = None
    last_bucket = -1
    prev_look = None
    idx = 0

    other_look = split_look or ("B" if look == "A" else "A")
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        t = idx / fps
        cur_look = (look if t < split_at - 1e-4 else other_look) if split_at is not None else look
        target_fps = 12.0 if cur_look == "B" else 10.0
        bucket = int(math.floor(((idx + phase) / fps) * target_fps + 1e-6))

        if (not posterize) or (bucket != last_bucket) or (cur_look != prev_look) or (last_held is None):
            if cur_look == "A":
                processed = apply_look_a(frame, rng, scan_mask, rgb_maps, vig_a)
            elif cur_look == "B":
                processed = apply_look_b(frame, rng, vig_b, paper_tex)
            else:
                processed = apply_look_c(frame, rng, vig_c, paper_tex)
            last_held = processed
            last_bucket = bucket
            prev_look = cur_look

        proc.stdin.write(last_held.tobytes())
        idx += 1

    cap.release()
    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg encoding failed with exit code {proc.returncode}")

    probe_a = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=codec_type", "-of", "csv=p=0", str(inp)],
        capture_output=True, text=True
    )
    if "audio" in probe_a.stdout:
        subprocess.run([
            "ffmpeg", "-y", "-v", "error",
            "-i", str(tmp_vid), "-i", str(inp),
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest",
            str(out)
        ], check=True)
        tmp_vid.unlink(missing_ok=True)
    else:
        tmp_vid.rename(out)

    print(f"[style_grade] Graded {idx} frames (look={look}, split={split_at}->{other_look if split_at else '-'}, posterize={posterize}, phase={phase}) -> {out}")


def main():
    p = argparse.ArgumentParser(description="Apply forensically calibrated Look A (10fps CRT), Look B (12fps Parchment), or Look C (10fps Broadsheet)")
    p.add_argument("input")
    p.add_argument("output")
    p.add_argument("--look", choices=["A", "B", "C"], default="A")
    p.add_argument("--split-at", type=float, default=None, help="Timestamp (seconds) to switch to --split-look")
    p.add_argument("--split-look", choices=["A", "B", "C"], default=None, help="Target look after --split-at (default toggles A<->B)")
    p.add_argument("--no-posterize", action="store_true")
    p.add_argument("--phase", type=int, default=0, help="Frame phase offset for Posterize Time (use 1 to align updates on idx%%3==2)")
    p.add_argument("--paper", type=str, default=None, help="Optional parchment/paper texture image for Look B/C Multiply overlay")
    args = p.parse_args()
    grade_video(
        Path(args.input),
        Path(args.output),
        look=args.look,
        posterize=not args.no_posterize,
        split_at=args.split_at,
        split_look=args.split_look,
        paper_path=Path(args.paper) if args.paper else None,
        phase=args.phase,
    )


if __name__ == "__main__":
    main()
