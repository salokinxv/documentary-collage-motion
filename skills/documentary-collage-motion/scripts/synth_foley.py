#!/usr/bin/env python3
"""
FOLEY SFX SYNTH (v2.1) — Procedural documentary Foley generator driven by a JSON cue sheet:
  Types: whoosh, whoosh_short, typewriter, shutter, camera_click, thud, pop, pen,
         page_flip, zipper, crinkle, paper_rip, brass_clank, stamp_slam, marker_slash,
         coin_clink, sonar_ping, burn_crackle, riser.
  Supports 48kHz broadcast WAV + optional stereo width (--stereo) and --no-underscore.
"""

import argparse
import json
import wave
from pathlib import Path
import numpy as np
from scipy.signal import butter, lfilter

SR = 48000


def bandpass(sig, low, high, order=2):
    b, a = butter(order, [max(20, low) / (SR / 2), min(SR / 2 - 500, high) / (SR / 2)], btype="band")
    return lfilter(b, a, sig)


def lowpass(sig, cutoff, order=2):
    b, a = butter(order, min(SR / 2 - 500, cutoff) / (SR / 2), btype="low")
    return lfilter(b, a, sig)


def add_event(buf, t_sec, sig, gain=1.0):
    i0 = int(t_sec * SR)
    i1 = min(len(buf), i0 + len(sig))
    if 0 <= i0 < len(buf) and i1 > i0:
        buf[i0:i1] += sig[: i1 - i0] * gain


def make_whoosh(dur=0.42, f0=180, f1=1500, seed=101):
    n = int(SR * dur)
    t = np.linspace(0, 1, n)
    noise = np.random.default_rng(seed).normal(0, 1, n)
    env = np.maximum(np.sin(np.pi * t), 0.0) ** 1.8
    return (bandpass(noise, f0, f0 * 2.4) * (1.0 - t) + bandpass(noise, f1 * 0.4, f1) * t) * env


def make_typewriter(seed=1):
    n = int(SR * 0.045)
    t = np.linspace(0, 0.045, n)
    burst = np.random.default_rng(seed).normal(0, 1, n) * np.exp(-t * 140.0)
    return bandpass(burst, 1200, 6500) + np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 220.0) * 0.35


def make_camera_click(seed=250):
    n = int(SR * 0.11)
    t = np.linspace(0, 0.11, n)
    rng = np.random.default_rng(seed)
    c1 = bandpass(rng.normal(0, 1, n), 1800, 8200) * np.exp(-t * 180.0)
    c2 = bandpass(rng.normal(0, 1, n), 1200, 5600) * np.exp(-np.maximum(0, t - 0.032) * 160.0) * (t >= 0.032)
    return c1 * 0.9 + c2 * 0.65


def make_thud(dur=0.35, f_start=140, f_end=38, seed=77):
    n = int(SR * dur)
    t = np.linspace(0, dur, n)
    freq = f_end + (f_start - f_end) * np.exp(-t * 18.0)
    body = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t * 11.0)
    slap = lowpass(np.random.default_rng(seed).normal(0, 1, n), 450) * np.exp(-t * 55.0) * 0.4
    return body + slap


def make_pop(f=500):
    n = int(SR * 0.09)
    t = np.linspace(0, 0.09, n)
    freq = f * (1.0 + 0.65 * np.exp(-t * 60.0))
    return np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t * 48.0)


def make_pen_scratch(dur=0.36, seed=303):
    n = int(SR * dur)
    t = np.linspace(0, dur, n)
    noise = np.random.default_rng(seed).normal(0, 1, n)
    return bandpass(noise, 2400, 7200) * (0.5 + 0.5 * np.sin(2 * np.pi * 16 * t)) * (np.sin(np.pi * t / dur) ** 0.7)


def make_page_flip(dur=0.18, seed=404):
    n = int(SR * dur)
    t = np.linspace(0, dur, n)
    noise = np.random.default_rng(seed).normal(0, 1, n)
    return bandpass(noise, 900, 5200) * np.exp(-((t - dur * 0.35) ** 2) / (2 * (dur * 0.18) ** 2))


def make_zipper(dur=0.45, seed=505):
    n = int(SR * dur)
    t = np.linspace(0, dur, n)
    teeth_rate = 110 + 180 * (t / dur)
    pulse = (np.sin(2 * np.pi * np.cumsum(teeth_rate) / SR) > 0.65).astype(np.float64)
    noise = bandpass(np.random.default_rng(seed).normal(0, 1, n), 2200, 8000)
    return noise * (0.35 + 0.65 * pulse) * (np.sin(np.pi * t / dur) ** 0.5)


def make_paper_crinkle(dur=0.48, seed=606):
    n = int(SR * dur)
    t = np.linspace(0, dur, n)
    rng = np.random.default_rng(seed)
    noise = bandpass(rng.normal(0, 1, n), 1400, 7800)
    mod = np.abs(lowpass(rng.normal(0, 1, n), 28))
    return noise * mod * (np.sin(np.pi * t / dur) ** 0.6) * 2.2


def make_paper_rip(dur=0.38, seed=707):
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    env = np.minimum(1.0, t / 0.025) * np.exp(-t * 4.5)
    rip_mod = 0.65 + 0.35 * np.sin(2 * np.pi * 42 * t + 3 * np.sin(2 * np.pi * 11 * t))
    raw = np.random.default_rng(seed).normal(0, 1, n) * rip_mod * env
    return bandpass(raw, 900, 5800) * 1.15 + lowpass(raw, 420) * 0.45


def make_brass_clank(dur=0.68, seed=808):
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    ring = np.zeros(n)
    for freq, amp, dec in [(612, 1.0, 7.5), (1294, 0.68, 10.5), (2185, 0.45, 14.0), (3410, 0.25, 19.0)]:
        ring += amp * np.sin(2 * np.pi * freq * t) * np.exp(-t * dec)
    impact = make_thud(min(dur, 0.24), 175, 44, seed=seed)
    out = ring * 0.55
    out[: len(impact)] += impact * 0.95
    rattle = bandpass(np.random.default_rng(seed + 1).normal(0, 1, n), 3400, 8200) * np.exp(-np.maximum(0, t - 0.05) * 10) * (t > 0.04) * 0.22
    return out + rattle


def make_coin_clink(dur=0.45, seed=820):
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    ring = np.zeros(n)
    for freq, amp, dec in [(3120, 1.0, 9.0), (5480, 0.72, 12.0), (7920, 0.4, 16.0)]:
        ring += amp * np.sin(2 * np.pi * freq * t) * np.exp(-t * dec)
    hit = bandpass(np.random.default_rng(seed).normal(0, 1, n), 2500, 9000) * np.exp(-t * 140.0) * 0.5
    return ring * 0.6 + hit


def make_sonar_ping(dur=0.85, freq=1180.0):
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    env = np.minimum(1.0, t / 0.008) * np.exp(-t * 4.2)
    return (np.sin(2 * np.pi * freq * t) + 0.22 * np.sin(2 * np.pi * freq * 2.0 * t)) * env


def make_burn_crackle(dur=0.45, seed=880):
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    rng = np.random.default_rng(seed)
    pops = (rng.random(n) > 0.996).astype(np.float64) * rng.uniform(0.4, 1.0, n)
    hiss = bandpass(rng.normal(0, 1, n), 1600, 6800) * 0.35
    env = np.sin(np.pi * t / dur) ** 0.7
    return (bandpass(pops, 1200, 9000) * 4.5 + hiss) * env


def make_riser(dur=0.65, seed=920):
    n = int(SR * dur)
    t = np.linspace(0, 1, n)
    noise = np.random.default_rng(seed).normal(0, 1, n)
    low_band = bandpass(noise, 180, 650) * (1.0 - t)
    high_band = bandpass(noise, 800, 4200) * (t ** 1.6)
    return (low_band + high_band) * (t ** 1.8) * np.clip((1.0 - t) / 0.06, 0, 1)


def make_stamp_slam(dur=0.26, seed=909):
    th = make_thud(dur, 185, 40, seed=seed)
    cl = make_typewriter(seed=seed + 1)
    th[: len(cl)] += cl * 0.65
    return th


def make_marker_slash(dur=0.26, seed=950):
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    env = np.maximum(np.sin(np.pi * (t / dur)), 0.0) ** 1.1
    return bandpass(np.random.default_rng(seed).normal(0, 1, n), 1400, 4800) * env


BUILDERS = {
    "whoosh": lambda ev, i: make_whoosh(ev.get("dur", 0.42), ev.get("f0", 180), ev.get("f1", 1500), seed=100 + i),
    "whoosh_short": lambda ev, i: make_whoosh(ev.get("dur", 0.22), ev.get("f0", 260), ev.get("f1", 2100), seed=150 + i),
    "typewriter": lambda ev, i: make_typewriter(seed=200 + i),
    "shutter": lambda ev, i: make_camera_click(seed=250 + i),
    "camera_click": lambda ev, i: make_camera_click(seed=260 + i),
    "thud": lambda ev, i: make_thud(ev.get("dur", 0.35), seed=300 + i),
    "pop": lambda ev, i: make_pop(ev.get("freq", 500)),
    "pen": lambda ev, i: make_pen_scratch(ev.get("dur", 0.36), seed=400 + i),
    "page_flip": lambda ev, i: make_page_flip(ev.get("dur", 0.18), seed=500 + i),
    "zipper": lambda ev, i: make_zipper(ev.get("dur", 0.45), seed=600 + i),
    "crinkle": lambda ev, i: make_paper_crinkle(ev.get("dur", 0.48), seed=700 + i),
    "paper_rip": lambda ev, i: make_paper_rip(ev.get("dur", 0.38), seed=750 + i),
    "brass_clank": lambda ev, i: make_brass_clank(ev.get("dur", 0.68), seed=800 + i),
    "coin_clink": lambda ev, i: make_coin_clink(ev.get("dur", 0.45), seed=820 + i),
    "sonar_ping": lambda ev, i: make_sonar_ping(ev.get("dur", 0.85), ev.get("freq", 1180.0)),
    "burn_crackle": lambda ev, i: make_burn_crackle(ev.get("dur", 0.45), seed=880 + i),
    "riser": lambda ev, i: make_riser(ev.get("dur", 0.65), seed=920 + i),
    "stamp_slam": lambda ev, i: make_stamp_slam(ev.get("dur", 0.26), seed=850 + i),
    "marker_slash": lambda ev, i: make_marker_slash(ev.get("dur", 0.26), seed=900 + i),
}


def render_cues(cues: dict, out_path: Path, force_no_underscore: bool = False, stereo: bool = False):
    dur = float(cues.get("duration", 12.0))
    n_samples = int(SR * dur)
    buf_l = np.zeros(n_samples, dtype=np.float64)
    buf_r = np.zeros(n_samples, dtype=np.float64)

    use_under = cues.get("underscore", True) and not force_no_underscore
    if use_under:
        bpm = float(cues.get("bpm", 112.0))
        t_all = np.arange(n_samples) / SR
        pad = (0.04 * np.sin(2 * np.pi * 73.42 * t_all) + 0.022 * np.sin(2 * np.pi * 110.0 * t_all))
        pad *= np.clip(t_all / 0.5, 0, 1) * np.clip((dur - t_all) / 0.8, 0, 1)
        buf_l += pad
        buf_r += pad
        notes = [293.66, 349.23, 329.63, 261.63, 293.66, 440.00, 392.00, 329.63]
        beat = 60.0 / bpm
        for b in range(int(dur / beat)):
            tt = np.linspace(0, 0.28, int(SR * 0.28))
            f = notes[b % len(notes)]
            pluck = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 14.0)
            add_event(buf_l, b * beat, pluck, gain=0.085)
            add_event(buf_r, b * beat, pluck, gain=0.085)

    for i, ev in enumerate(cues.get("events", [])):
        fn = BUILDERS.get(ev.get("type", ""))
        if fn:
            sig = fn(ev, i)
            gain = float(ev.get("gain", 0.25))
            pan = float(ev.get("pan", 0.0))  # -1.0 left .. +1.0 right
            g_l = gain * (1.0 - max(0.0, pan) * 0.45) if stereo else gain
            g_r = gain * (1.0 - max(0.0, -pan) * 0.45) if stereo else gain
            add_event(buf_l, float(ev["t"]), sig, gain=g_l)
            add_event(buf_r, float(ev["t"]), sig, gain=g_r)

    buf_l = np.tanh(np.nan_to_num(buf_l, nan=0.0, posinf=0.0, neginf=0.0) * 1.15)
    buf_r = np.tanh(np.nan_to_num(buf_r, nan=0.0, posinf=0.0, neginf=0.0) * 1.15)
    peak = max(float(np.max(np.abs(buf_l))), float(np.max(np.abs(buf_r))), 1e-6)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_path), "wb") as wf:
        if stereo:
            inter = np.empty(n_samples * 2, dtype=np.int16)
            inter[0::2] = (buf_l / peak * 0.85 * 32767.0).astype(np.int16)
            inter[1::2] = (buf_r / peak * 0.85 * 32767.0).astype(np.int16)
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes(inter.tobytes())
        else:
            pcm = (buf_l / peak * 0.85 * 32767.0).astype(np.int16)
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes(pcm.tobytes())

    ch_txt = "stereo" if stereo else "mono"
    print(f"[synth_foley] Wrote {out_path} ({dur:.2f}s @ {SR}Hz {ch_txt}, {len(cues.get('events', []))} SFX events)")


def main():
    p = argparse.ArgumentParser(description="Render documentary Foley WAV track from a JSON cue sheet (v2.1)")
    p.add_argument("cues_json", help="Path to JSON cue file")
    p.add_argument("output_wav", help="Path to output WAV file")
    p.add_argument("--no-underscore", action="store_true", help="Disable procedural sine underscore (use when mixing real music)")
    p.add_argument("--stereo", action="store_true", help="Export 48kHz stereo WAV honoring per-event 'pan' (-1..1)")
    args = p.parse_args()
    cues = json.loads(Path(args.cues_json).read_text())
    render_cues(cues, Path(args.output_wav), force_no_underscore=args.no_underscore, stereo=args.stereo)


if __name__ == "__main__":
    main()
