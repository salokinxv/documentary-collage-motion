#!/usr/bin/env python3
"""
AUDIO STUDIO (v2.1) — Broadcast documentary audio pipeline:
  - audition : Render 6 local PT-BR or EN voiceover samples (edge-tts) so the user can pick a voice
  - tts      : Synthesize voiceover MP3 + exact word-by-word timestamps JSON (WordBoundary)
               snapped to 30fps frames & 10fps/12fps Posterize ticks for frame-accurate GSAP sync
  - mix      : Mix VO + sidechain-ducked music + Foley SFX into broadcast -14 LUFS stereo 48kHz audio
"""

import argparse
import asyncio
import json
import subprocess
from pathlib import Path

VOICES_PT = [
    ("01_antonio_grave", "pt-BR-AntonioNeural", "+0%", "-4Hz"),
    ("02_antonio_ritmo", "pt-BR-AntonioNeural", "+8%", "-2Hz"),
    ("03_fabio_doc", "pt-BR-FabioNeural", "+4%", "-2Hz"),
    ("04_donato_editorial", "pt-BR-DonatoNeural", "+4%", "+0Hz"),
    ("05_francisca_clara", "pt-BR-FranciscaNeural", "+4%", "+0Hz"),
    ("06_thalita_dinamica", "pt-BR-ThalitaMultilingualNeural", "+5%", "+0Hz"),
]

VOICES_EN = [
    ("01_andrew_doc", "en-US-AndrewMultilingualNeural", "+2%", "-2Hz"),
    ("02_brian_warm", "en-US-BrianMultilingualNeural", "+4%", "-2Hz"),
    ("03_christopher_deep", "en-US-ChristopherNeural", "+2%", "-4Hz"),
    ("04_ryan_uk", "en-GB-RyanNeural", "+3%", "-2Hz"),
    ("05_emma_editorial", "en-US-EmmaMultilingualNeural", "+4%", "+0Hz"),
    ("06_sonia_uk", "en-GB-SoniaNeural", "+2%", "+0Hz"),
]


async def synth_one(text: str, voice: str, out_mp3: Path, rate: str = "+0%", pitch: str = "+0Hz", words_json: Path = None):
    import edge_tts

    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    comm = edge_tts.Communicate(text, voice=voice, rate=rate, pitch=pitch, boundary="WordBoundary")
    words = []
    with open(out_mp3, "wb") as fp:
        async for chunk in comm.stream():
            ctype = chunk.get("type")
            if ctype == "audio":
                fp.write(chunk["data"])
            elif ctype == "WordBoundary":
                start_s = chunk["offset"] / 1e7
                dur_s = chunk["duration"] / 1e7
                words.append({
                    "word": chunk["text"],
                    "start": round(start_s, 4),
                    "end": round(start_s + dur_s, 4),
                    "dur": round(dur_s, 4),
                    "frame_30": int(round(start_s * 30.0)),
                    "tick_10fps_s": round(int(start_s * 10.0) / 10.0, 4),
                    "tick_12fps_s": round(int(start_s * 12.0) / 12.0, 4),
                })

    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(out_mp3)],
        capture_output=True, text=True
    )
    total_dur = round(float(probe.stdout.strip() or 0.0), 3)

    if words_json:
        words_json.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "voice": voice,
            "rate": rate,
            "pitch": pitch,
            "duration_s": total_dur,
            "word_count": len(words),
            "words": words,
        }
        words_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    return {"file": str(out_mp3), "voice": voice, "duration_s": total_dur, "words": len(words)}


def cmd_audition(args):
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    presets = VOICES_PT if args.lang == "pt" else VOICES_EN

    async def run_all():
        results = []
        for label, voice, rate, pitch in presets:
            mp3 = out_dir / f"{label}.mp3"
            try:
                res = await synth_one(args.text, voice, mp3, rate=rate, pitch=pitch)
                res["label"] = label
                results.append(res)
            except Exception as exc:
                results.append({"label": label, "voice": voice, "error": str(exc)})
        return results

    res = asyncio.run(run_all())
    print(json.dumps(res, indent=2, ensure_ascii=False))


def cmd_tts(args):
    text = Path(args.text_file).read_text(encoding="utf-8").strip() if args.text_file else args.text
    words_p = Path(args.words) if args.words else None
    res = asyncio.run(synth_one(text, args.voice, Path(args.output), rate=args.rate, pitch=args.pitch, words_json=words_p))
    print(json.dumps(res, indent=2, ensure_ascii=False))


def cmd_mix(args):
    """
    Broadcast mix to -14 LUFS (stereo 48kHz):
      - VO gets subtle high-pass (75Hz) + vocal presence boost (+2.5dB @ 3.2kHz) + gentle compression
      - Optional music track is sidechain-ducked automatically whenever VO speaks
      - Optional Foley track is mixed cleanly without crushing peaks
      - Master output passes through loudnorm (I=-14, TP=-1.5, LRA=11)
    """
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)

    inputs = ["-i", str(args.vo)]
    filters = [
        "[0:a]aresample=48000,aformat=channel_layouts=stereo,"
        "highpass=f=75,equalizer=f=3200:t=q:w=1.2:g=2.5,"
        "acompressor=threshold=-18dB:ratio=2.8:attack=8:release=120:makeup=2dB,"
        f"volume={args.vo_db}dB,asplit=2[vo_mix][vo_sc]"
    ]
    mix_labels = ["[vo_mix]"]
    idx = 1

    if args.music:
        inputs += ["-stream_loop", "-1", "-i", str(args.music)]
        filters.append(
            f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,"
            f"volume={args.music_db}dB[mus_raw]"
        )
        filters.append(
            "[mus_raw][vo_sc]sidechaincompress=threshold=0.02:ratio=6:attack=25:release=380:makeup=1[mus_duck]"
        )
        mix_labels.append("[mus_duck]")
        idx += 1
    else:
        filters.append("[vo_sc]anullsink")

    if args.foley:
        inputs += ["-i", str(args.foley)]
        filters.append(
            f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,volume={args.foley_db}dB[fol]"
        )
        mix_labels.append("[fol]")
        idx += 1

    if len(mix_labels) == 1:
        filters.append(f"{mix_labels[0]}alimiter=limit=0.92,loudnorm=I={args.target_lufs}:TP=-1.5:LRA=11[outa]")
    else:
        filters.append(
            f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=first:dropout_transition=0.4:normalize=0,"
            f"alimiter=limit=0.92,loudnorm=I={args.target_lufs}:TP=-1.5:LRA=11[outa]"
        )

    codec_args = ["-c:a", "pcm_s16le"] if out.suffix.lower() == ".wav" else ["-c:a", "aac", "-b:a", "192k"]
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        *inputs,
        "-filter_complex", ";".join(filters),
        "-map", "[outa]",
        "-ar", "48000", "-ac", "2",
        *codec_args,
        str(out),
    ]
    subprocess.run(cmd, check=True)

    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(out)],
        capture_output=True, text=True
    )
    dur = round(float(probe.stdout.strip() or 0.0), 3)
    print(json.dumps({"saved": str(out), "duration_s": dur, "target_lufs": args.target_lufs}, indent=2))


def main():
    p = argparse.ArgumentParser(description="Documentary Collage Broadcast Audio Studio (v2.1)")
    sub = p.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("audition", help="Generate 6 PT-BR or EN voiceover samples to choose from")
    a.add_argument("--text", required=True)
    a.add_argument("--out-dir", required=True)
    a.add_argument("--lang", choices=["pt", "en"], default="pt")
    a.set_defaults(func=cmd_audition)

    t = sub.add_parser("tts", help="Synthesize voiceover MP3 + exact word-boundary timestamps JSON")
    t.add_argument("output", help="Output MP3 path")
    t.add_argument("--text", default="")
    t.add_argument("--text-file", default=None)
    t.add_argument("--voice", default="pt-BR-AntonioNeural")
    t.add_argument("--rate", default="+4%")
    t.add_argument("--pitch", default="-2Hz")
    t.add_argument("--words", default=None, help="Optional JSON path for word-level timestamps")
    t.set_defaults(func=cmd_tts)

    m = sub.add_parser("mix", help="Mix VO + sidechain-ducked music + Foley to -14 LUFS")
    m.add_argument("output", help="Output .m4a / .mp3 / .wav path")
    m.add_argument("--vo", required=True, help="Voiceover track path")
    m.add_argument("--music", default=None, help="Optional background music track path")
    m.add_argument("--foley", default=None, help="Optional Foley WAV track path")
    m.add_argument("--vo-db", type=float, default=0.0)
    m.add_argument("--music-db", type=float, default=-14.0)
    m.add_argument("--foley-db", type=float, default=-6.0)
    m.add_argument("--target-lufs", type=float, default=-14.0)
    m.set_defaults(func=cmd_mix)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
