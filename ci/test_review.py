"""Exercise the installed review helper in the disposable project."""

import json
import subprocess as sp
import sys
from pathlib import Path


def check_review(script):
    video = "silent.mp4"
    sheet = Path("review.png")
    sp.run([
        "ffmpeg", "-nostdin", "-v", "error", "-n", "-f", "lavfi", "-i",
        "testsrc2=size=96x64:rate=11:duration=1", "-c:v", "mpeg4", video,
    ], check=True)
    review = [sys.executable, script, video]
    result = json.loads(sp.check_output([*review, sheet, "--at", "7", "5", "6"]))
    if (result["decodedFrames"] != 11 or result["fps"] != 11 or result["audio"]
            or result["frames"] != [0, 2, 4, 5, 6, 7, 8, 10] or Path(result["sheet"]) != sheet):
        raise SystemExit(f"Incorrect review for silent 11-frame clip: {result}")
    codec = sp.check_output([
        "ffprobe", "-v", "error", "-show_entries", "stream=codec_name", "-of", "csv=p=0", sheet,
    ], text=True).strip()
    if codec != "png":
        raise SystemExit(f"Expected a PNG contact sheet, got {codec}")

    rejected = Path("rejected.png")
    for options in (["--require-audio"], ["--at", "11"]):
        attempt = sp.run([*review, rejected, *options])
        if attempt.returncode != 2 or rejected.exists():
            raise SystemExit(f"Expected review to reject {options} without writing a sheet")
    print("Installed review helper decoded 11 frames, sampled exact indices and rejected invalid requests")
