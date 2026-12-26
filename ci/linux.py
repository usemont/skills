"""Exercise the Linux recipes against a trusted Mont installation."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


REVIEW = Path("skills/mont-video-review/scripts/review.py").resolve()
SCENE = ("https://raw.githubusercontent.com/usemont/workflows/"
         "17f3c6c5aa3003349f7dcc070c2692cf85b3cd88/templates/kinetic/stretch-row-repeater/scene.tsx")


def mont(*args, envelope=None, allow_invalid_template=False):
    command = ["mont", "--json", *map(str, args)]
    print(*command, flush=True)
    proc = subprocess.run(command, text=True, stdout=subprocess.PIPE,
                          input=json.dumps(envelope) if envelope else None)
    response = json.loads(proc.stdout)
    if (allow_invalid_template and proc.returncode > 0 and response["ok"] is False
            and response["error"]["code"] == "invalidTemplate"):
        print("Known preview.8 limitation: live catalog returned invalidTemplate")
        return None
    if proc.returncode or response["ok"] is not True or response.get("result") is None:
        raise SystemExit(f"Mont exited {proc.returncode}: {response}")
    return response["result"]


def validate(project):
    result = mont("-C", project, "validate")
    if result["valid"] is not True:
        raise SystemExit(f"Invalid project {project}: {result}")
    return result["projectRevision"]


def review(video, width, height, count, samples):
    sheet = video.with_suffix(".png")
    report = json.loads(subprocess.check_output([
        sys.executable, REVIEW, video, sheet, "--at", *map(str, samples),
    ]))
    print(video.name, report, flush=True)
    stream = report["video"]
    if ((stream["width"], stream["height"]) != (width, height) or report["audio"] != []
            or report["fps"] != 12 or report["decodedFrames"] != count
            or float(stream["duration"]) != count / 12
            or not set(samples).issubset(report["frames"]) or not sheet.stat().st_size):
        raise SystemExit(f"Expected silent {width}x{height}, {count} frames at 12 fps: {video}")


def check_cut(video):
    review(video, 640, 360, 72, range(32, 40))
    # (128,128) is inside both rectangles. Keep presentation order, including
    # any early change or flash back, and tolerate YUV/H.264 rounding.
    pixels = subprocess.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", video, "-vf", "crop=2:2:128:128",
        "-fps_mode", "passthrough", "-pix_fmt", "rgb24", "-f", "rawvideo", "-",
    ])
    for n in range(72):
        expected = (64, 219, 181) if n < 36 else (185, 146, 255)
        rgb = tuple(pixels[n * 12:n * 12 + 3])
        if any(abs(a - b) > 24 for a, b in zip(rgb, expected, strict=True)):
            raise SystemExit(f"{video.name} frame {n}: expected RGB near {expected}, got {rgb}")


def render(project, video):
    revision = validate(project)
    result = mont("-C", project, "render", "--output", video, "--fps", "12")
    if result["projectRevision"] != revision:
        raise SystemExit(f"Rendered a different revision of {project}: {result}")


def shapes(out, workflow):
    run = mont("-C", out, "workflows", "run", workflow)
    if run["status"] != "succeeded":
        raise SystemExit(f"Bundled workflow status: {run['status']}")
    # Only the native source is reliable on preview.8, not its B-frame reimports.
    source = out / "source-project"
    validate(source)
    bundle = out / "shapes"
    mont("-C", source, "export", "--bundle", bundle)
    render(bundle, out / "shapes.mp4")
    check_cut(out / "source.mp4")
    check_cut(out / "shapes.mp4")


def title(out):
    # A valid project can still fail at render time, e.g. resolving a TSX font weight.
    example = Path("skills/mont-motion-design/examples")
    command = subprocess.check_output([
        "jq", "-n", "--rawfile", "source", example / "title.tsx", "-f", example / "title.jq",
    ])
    project = out / "title"
    video = out / "title.mp4"
    mont("init", project)
    mont("-C", project, "dispatch", "-", envelope=json.loads(command))
    render(project, video)
    review(video, 1920, 1080, 36, [0, 3, 6, 9, 35])


def ribbons(out, version):
    name = "stretch-row-repeater"
    template = mont("templates", "show", name, allow_invalid_template=version == "mont 0.1.0-preview.8")
    if template is not None and template.get("id") != name:
        raise SystemExit(f"Unexpected template: {template}")

    # Independently exercise mont-motion-design's pinned Linux sourceTsx recipe.
    source = subprocess.check_output(["curl", "-fsSL", "--proto", "=https", SCENE], text=True)
    project = out / "ribbons"
    mont("init", project)
    for axis, value in (("width", 320), ("height", 180)):
        mont("-C", project, "dispatch", "-", envelope={"commandId": axis, "command": {
            "type": "setProjectValue", "pointer": "/scene" + axis.title(), "value": value,
        }})
    request = {
        "requestedId": name,
        "placement": {"startMs": 0, "durationMs": 1000, "trackId": "kinetic", "layer": 0},
        "capability": {"kind": "programmatic.scene", "version": 1, "state": {
            "sourceTsx": source,
            "variables": {"width": 320, "height": 180, "text": "MAKE ROOM",
                          "alternateText": "FOR THE UNEXPECTED", "stretch": 0.48},
            "frame": {"x": 0, "y": 0, "width": 320, "height": 180},
        }},
        "interaction": {"selectable": True},
        "producer": {"kind": "programmatic", "id": "mont-kinetic-typography", "version": "1"},
    }
    mont("-C", project, "dispatch", "-", envelope={"commandId": "add-ribbons", "command": {
        "type": "user_intent:programmatic_span.create", "request": request,
    }})
    render(project, out / "ribbons.mp4")
    review(out / "ribbons.mp4", 320, 180, 12, [0, 6, 11])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("share", type=Path)
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    workflow = args.share / "example/video-workflow.mont.json"
    if not workflow.is_file():
        parser.error(f"Missing bundled Linux example: {workflow}")
    version = subprocess.check_output(["mont", "--version"], text=True).strip()
    print(version, flush=True)
    for command in ("", "init", "dispatch", "import", "asset add", "status", "diff", "history",
                    "validate", "export", "render", "templates show", "workflows run",
                    "workflows runs", "workflows status", "workflows resume"):
        subprocess.run(["mont", *command.split(), "--help"], stdout=subprocess.DEVNULL, check=True)
    with TemporaryDirectory(prefix="mont-linux-") as temp:
        out = Path(temp)
        shapes(out, workflow)
        title(out)
        if args.live:
            ribbons(out, version)


if __name__ == "__main__":
    main()
