#!/usr/bin/env python3
"""
QA SHEETS GENERATOR (v2.1) — Automates mandatory Gate 2 & Gate 3 visual contact sheets:
  - gate2-sheet : Runs `hyperframes snapshot` across strategic timestamps and tiles them into a
                  numbered #01..#24 contact sheet (respects 9:16, 16:9, or 1:1 aspect ratio)
  - gate3-sheet : Extracts N (default 24) evenly/strategically distributed frames directly from
                  the final graded MP4 (`out_master.mp4`)
  - gate3-seams : Extracts 4 sequential active frames straddling each transition cut timestamp
                  directly from `out_master.mp4` for Gate 3 transition continuity auditing
"""

import argparse
import json
import os
import subprocess
import tempfile
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

MONO_FONTS = [
    "/usr/share/fonts/opentype/urw-base35/NimbusMonoPS-Bold.otf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Courier New Bold.ttf",
]


def find_mono(size: int):
    for p in MONO_FONTS:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def tile_images(items: list[tuple[str, Image.Image]], out_path: Path, cols: int = 6):
    if not items:
        raise RuntimeError("No frames to tile.")
    w0, h0 = items[0][1].size
    is_wide = w0 > h0
    cols = min(cols, 4 if is_wide else 6)
    tw = 320 if is_wide else 210
    th = int(round(tw * h0 / w0))
    lbl_h = 26
    rows = (len(items) + cols - 1) // cols

    sheet = Image.new("RGB", (cols * tw + 12, rows * (th + lbl_h) + 12), (18, 18, 20))
    draw = ImageDraw.Draw(sheet)
    font = find_mono(13)

    for i, (label, im) in enumerate(items):
        r, c = divmod(i, cols)
        x = c * tw + 6
        y = r * (th + lbl_h) + 6
        resized = im.convert("RGB").resize((tw - 6, th - 4), Image.Resampling.LANCZOS)
        sheet.paste(resized, (x + 3, y + lbl_h))
        draw.text((x + 5, y + 5), label[:32], font=font, fill=(245, 225, 118))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, quality=90)
    return {"saved": str(out_path), "frames": len(items), "size": f"{sheet.width}x{sheet.height}"}


def read_frame_rgb(cap: cv2.VideoCapture, idx0: int):
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    idx0 = max(0, min(n - 1, idx0))
    cap.set(cv2.CAP_PROP_POS_FRAMES, idx0)
    ok, bgr = cap.read()
    if not ok:
        return None
    return Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))


def cmd_gate2_sheet(args):
    if args.from_dir:
        pngs = sorted(Path(args.from_dir).glob("*.png"))
        items = [(f"#{i + 1:02d} {p.stem}", Image.open(p)) for i, p in enumerate(pngs)]
        print(json.dumps(tile_images(items, Path(args.output), cols=args.cols), indent=2))
        return

    times = [t.strip() for t in args.times.split(",") if t.strip()]
    with tempfile.TemporaryDirectory() as tmpdir:
        cmd = [
            "npx", "-y", "hyperframes", "snapshot", str(args.project),
            "--at", ",".join(times), "--no-end", "-o", tmpdir,
        ]
        subprocess.run(cmd, check=True)
        pngs = sorted(Path(tmpdir).glob("*.png"))
        items = []
        for i, p in enumerate(pngs):
            ts_lbl = f"t={times[i]}s" if i < len(times) else p.stem
            items.append((f"#{i + 1:02d} · {ts_lbl}", Image.open(p)))
        res = tile_images(items, Path(args.output), cols=args.cols)
        print(json.dumps(res, indent=2))


def cmd_gate3_sheet(args):
    cap = cv2.VideoCapture(str(args.video))
    if not cap.isOpened():
        raise FileNotFoundError(f"Could not open video: {args.video}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    if args.times:
        times = [float(t.strip()) for t in args.times.split(",") if t.strip()]
        idxs = [int(round(t * fps)) for t in times]
    else:
        idxs = [int(x) for x in np.linspace(1, max(1, n - 2), args.count)]

    items = []
    for i, fidx in enumerate(idxs):
        im = read_frame_rgb(cap, fidx)
        if im is not None:
            items.append((f"#{i + 1:02d} · t={fidx / fps:.2f}s · F{fidx + 1}", im))
    cap.release()
    print(json.dumps(tile_images(items, Path(args.output), cols=args.cols), indent=2))


def cmd_gate3_seams(args):
    cap = cv2.VideoCapture(str(args.video))
    if not cap.isOpened():
        raise FileNotFoundError(f"Could not open video: {args.video}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    vw = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)) or 720
    vh = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) or 1280
    cuts = [float(t.strip()) for t in args.cuts.split(",") if t.strip()]

    step = args.step
    offsets = [-2 * step, -step, 0, step]
    is_wide = vw > vh
    tw = 320 if is_wide else 210
    th = int(round(tw * vh / vw))
    row_h = th + 36
    sheet = Image.new("RGB", (4 * tw + 16, len(cuts) * row_h + 12), (16, 16, 18))
    draw = ImageDraw.Draw(sheet)
    font = find_mono(14)

    for ri, cut_t in enumerate(cuts):
        base_f = int(round(cut_t * fps))
        y0 = ri * row_h + 6
        draw.text((8, y0 + 2), f"SEAM #{ri + 1:02d} @ t={cut_t:.2f}s (F{base_f + 1})", font=font, fill=(245, 225, 110))
        for ci, off in enumerate(offsets):
            fidx = base_f + off
            im = read_frame_rgb(cap, fidx)
            if im is None:
                continue
            x0 = ci * tw + 8
            sheet.paste(im.resize((tw - 6, th - 4), Image.Resampling.LANCZOS), (x0 + 3, y0 + 24))
            tag = f"{off:+d}f · t={max(0, fidx) / fps:.2f}s"
            draw.text((x0 + 8, y0 + 28), tag, font=font, fill=(255, 255, 255))

    cap.release()
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=90)
    print(json.dumps({"saved": str(out), "seams": len(cuts), "step_frames": step}, indent=2))


def main():
    p = argparse.ArgumentParser(description="Gate 2 & Gate 3 Visual QA Contact Sheet Generator (v2.1)")
    sub = p.add_subparsers(dest="cmd", required=True)

    g2 = sub.add_parser("gate2-sheet", help="Capture HyperFrames snapshots and tile Gate 2 24-frame sheet")
    g2.add_argument("output", help="Output PNG/JPG path (e.g. audit/gate2_sheet.png)")
    g2.add_argument("--project", default=".", help="HyperFrames project directory")
    g2.add_argument("--times", default="", help="Comma-separated timestamps in seconds")
    g2.add_argument("--from-dir", default=None, help="Optional folder of existing snapshot PNGs to tile")
    g2.add_argument("--cols", type=int, default=6)
    g2.set_defaults(func=cmd_gate2_sheet)

    g3 = sub.add_parser("gate3-sheet", help="Extract 24 labeled frames directly from final graded MP4")
    g3.add_argument("video", help="Final graded MP4 path")
    g3.add_argument("output", help="Output PNG/JPG path (e.g. audit/gate3_sheet.png)")
    g3.add_argument("--count", type=int, default=24)
    g3.add_argument("--times", default="", help="Optional comma-separated timestamps")
    g3.add_argument("--cols", type=int, default=6)
    g3.set_defaults(func=cmd_gate3_sheet)

    gs = sub.add_parser("gate3-seams", help="Extract 4 sequential frames straddling each cut timestamp")
    gs.add_argument("video", help="Final graded MP4 path")
    gs.add_argument("output", help="Output PNG/JPG path (e.g. audit/gate3_seams.png)")
    gs.add_argument("--cuts", required=True, help="Comma-separated transition cut timestamps in seconds")
    gs.add_argument("--step", type=int, default=3, help="Frame step between seam samples (3 for 10fps Look A, 2 for 12fps Look B)")
    gs.set_defaults(func=cmd_gate3_seams)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
