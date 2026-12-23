"""Decode a local Mont MP4 and emit a frame-indexed PNG contact sheet."""

import argparse
import json
from fractions import Fraction
from pathlib import Path
from subprocess import check_output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("sheet", type=Path)
    parser.add_argument("--at", type=int, nargs="+", default=[], metavar="FRAME")
    parser.add_argument("--require-audio", action="store_true")
    args = parser.parse_args()
    if not args.video.is_file():
        parser.error("expected a local MP4")
    if args.sheet.suffix.lower() != ".png" or args.sheet.is_symlink() or args.sheet.exists():
        parser.error("choose a new .png path")

    source = ["-protocol_whitelist", "file", "-f", "mov", "-i", str(args.video.resolve())]
    streams = json.loads(check_output([
        "ffprobe", "-v", "error", *source, "-show_entries",
        "stream=codec_type,codec_name,width,height,avg_frame_rate,duration,nb_frames,channels,sample_rate",
        "-of", "json",
    ]))["streams"]
    video = next((s for s in streams if s["codec_type"] == "video"), None)
    audio = [s for s in streams if s["codec_type"] == "audio"]
    if not video or not video.get("nb_frames") or int(video["nb_frames"]) < 1:
        parser.error("expected a Mont video with a known positive frame count")
    if args.require_audio and not audio:
        parser.error("expected audio but found no audio stream")
    total = int(video["nb_frames"])
    if any(n < 0 or n >= total for n in args.at):
        parser.error(f"frame indices must be between 0 and {total - 1}")
    frames = sorted({round(i * (total - 1) / 5) for i in range(6)} | set(args.at))
    if len(frames) > 24:
        parser.error("use at most 24 distinct frames per sheet including the six defaults")

    # The null output continues to EOF even after the contact sheet is full.
    select = "+".join(f"eq(n,{n})" for n in frames)
    cols = min(3, len(frames))
    rows = (len(frames) + cols - 1) // cols
    filters = (f"select='{select}',scale=384:384:force_original_aspect_ratio=decrease,"
               f"tile={cols}x{rows}:nb_frames={len(frames)}:padding=2")
    progress = check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-n", "-progress", "pipe:1", *source,
        "-map", "0:v:0", "-map", "0:a?", "-fps_mode", "passthrough", "-f", "null", "-",
        "-map", "0:v:0", "-vf", filters, "-frames:v", "1", "-update", "1", str(args.sheet.absolute()),
    ], text=True)
    decoded = int(dict(line.split("=", 1) for line in progress.splitlines())["frame"])
    if decoded != total or not args.sheet.is_file():
        parser.error(f"incomplete render or sheet: decoded {decoded} of {total} frames")
    print(json.dumps({"video": video, "audio": audio, "fps": float(Fraction(video["avg_frame_rate"])),
                      "decodedFrames": decoded, "sheet": str(args.sheet), "frames": frames}))


if __name__ == "__main__":
    main()
