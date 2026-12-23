---
name: mont-from-hyperframes
description: Bring a HyperFrames HTML or GSAP composition into Mont as an editable video clip. Render locally or use an existing MP4, add native graphics, and compare the Mont export with the source.
license: Apache-2.0
---

# From HyperFrames to Mont

**Example:** “Bring my progress animation into Mont and add an editable target mark at 80%.” HyperFrames renders the page. Mont imports the MP4, not the HTML, CSS, GSAP timeline or variables. The media clip and the target mark are separately editable in Mont; the animated bar is pixels inside the clip.

## Choose the input

- Prefer an approved local MP4 if it already exists. Otherwise confirm the project, root or mounted scene, variables, fonts, media rights and intended audio. Review scripts and resource URLs first: even a browser check executes project code. Use only a trusted, prepared HyperFrames environment. Do not install packages, download browser assets, upload inputs or run untrusted code without authorization. If blocked, request the local render.
- Use the [public Mont CLI](https://github.com/usemont/mont-cli/blob/main/docs/install.md), FFmpeg, ffprobe and a working render backend (Vulkan on Linux). The signed Linux preview.8 supports this path without a browser editor. Check installed capabilities, not just version numbers.
- Use one shell in the source directory. Set `OUT_BASE` to an approved existing absolute output directory **outside** the source. Never overwrite the source or reuse a workspace. Stop on errors, preserve partial outputs and report their locations.

```sh
set -eu
mont --version
mont --help
for cmd in init dispatch import validate render; do mont "$cmd" --help; done
ffmpeg -version
ffprobe -version
out=$(mktemp -d "${OUT_BASE:?Set an absolute output directory}/mont-hyperframes.XXXXXX")
ws="$out/project"
src="$out/progress.mp4"
```

If using an existing render, set `src` to its absolute path and skip the HyperFrames step. For real footage adapt dimensions, frame rate, markers and sample frames below. Do not add demo graphics unless requested.

## Render in HyperFrames

Use the existing project as-is. To try the example instead, use a fresh, prepared project with an authorized local GSAP 3 build at `assets/gsap.min.js` and save this as its new `index.html`. The [paused timeline](https://hyperframes.heygen.com/guides/gsap-animation) shares its key with the root composition.

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=640, height=360">
  <title>Progress</title>
  <script src="assets/gsap.min.js"></script>
  <style>
    body { margin: 0 }
    #root { position: relative; width: 640px; height: 360px; overflow: hidden; background: #101629 }
    #rail { position: absolute; left: 80px; top: 168px; width: 480px; height: 24px; background: #34405b }
    #bar { width: 100%; height: 100%; background: #ffb84c; transform-origin: left center }
  </style>
</head>
<body>
  <div id="root" data-composition-id="progress" data-start="0" data-duration="3"
       data-width="640" data-height="360">
    <div id="rail" class="clip" data-start="0" data-duration="3" data-track-index="0">
      <div id="bar"></div>
    </div>
  </div>
  <script>
    window.__timelines = window.__timelines || {};
    window.__timelines.progress = gsap.timeline({paused: true})
      .fromTo('#bar', {scaleX: 0.25}, {scaleX: 1, duration: 3, ease: 'none'}, 0);
  </script>
</body>
</html>
```

Run the [local render commands](https://hyperframes.heygen.com/guides/rendering) from the project root using the installed CLI. Review lint and browser findings before rendering. For a mounted scene only, use `--composition compositions/intro.html` if supported and that file is actually mounted; its export starts at zero, not the parent timeline offset.

```sh
hf=./node_modules/.bin/hyperframes
"$hf" render --help
"$hf" lint
"$hf" check
"$hf" render --fps 30 --output "$src"
```

## Place the clip and draw the target

Inspect the source first. Expect an opaque, silent 640×360 MP4, 30 fps, three seconds. If the bar is static or assets are missing, fix the source before importing. An MP4 will not preserve a transparent overlay.

```sh
probe() {
  ffprobe -v error -show_entries stream=codec_type,codec_name,width,height,avg_frame_rate,nb_frames,duration:format=duration -of json "$1"
}
probe "$src"
ffprobe -v error -select_streams v:0 -show_entries stream=has_b_frames -of csv=p=0 "$src"
```

On **Linux preview.8**, require zero B-frames: the importer can reorder them. If nonzero, prefer a new compatible export. With approval for a single-video SDR clip with at most one audio track, use `ffmpeg -nostdin -v error -xerror -n -i "$src" -map 0:v:0 -map '0:a:0?' -c:v libx264 -bf 0 -crf 12 -fps_mode passthrough -c:a copy "$out/mont-input.mp4"`. Recheck timing and sound and use that copy **only in the import command**. Keep the original for comparison.

Require exit zero and `ok: true` for each Mont JSON response. Set the canvas before importing; use fresh command IDs for distinct edits. `-C` selects the workspace, not the shell directory.

```sh
mont --json init "$ws"
mont --json -C "$ws" dispatch - <<'JSON'
{"commandId":"progress-width","command":{"type":"setProjectValue","pointer":"/sceneWidth","value":640}}
JSON
mont --json -C "$ws" dispatch - <<'JSON'
{"commandId":"progress-height","command":{"type":"setProjectValue","pointer":"/sceneHeight","value":360}}
JSON
mont --json -C "$ws" import "$src"
```

Record `result.spanId`, `assetId`, `startMs` and `durationMs`. Expect a clip starting at 0 ms for 3000 ms. `import` appends; `asset add` alone would not put it on the timeline. The 80% point on the 480 px rail is x = 80 + 0.8 × 480 = 464. Center an 8 px native marker there:

```sh
mont --json -C "$ws" dispatch - <<'JSON'
{"commandId":"add-progress-target","command":{
  "type":"user_intent:programmatic_span.create","request":{
    "requestedId":"progress-target",
    "placement":{"startMs":0,"durationMs":3000,"trackId":"guides","layer":10},
    "capability":{"kind":"shape.rect","version":1,"state":{
      "frame":{"x":460,"y":148,"width":8,"height":64},
      "fill":"#ffffff","rotationDegrees":0,"cornerRadius":0}},
    "interaction":{"selectable":true},
    "producer":{"kind":"programmatic","id":"progress-guide","version":"1"}
  }}}
JSON
mont --json -C "$ws" validate
mont --json -C "$ws" render --output "$out/finished.mp4" --fps 30
```

## Check the result and hand it back

Require `result.valid: true` and a completed render. Check the imported ID and `progress-target` are separate spans in `mont.json`. Probe the output, fully decode both videos, and open both PNG strips:

```sh
probe "$out/finished.mp4"
for view in source finished; do
  file="$src"
  if [ "$view" = finished ]; then file="$out/finished.mp4"; fi
  ffmpeg -nostdin -v error -xerror -i "$file" -map 0:v:0 -map '0:a?' -f null -
  ffmpeg -nostdin -v error -n -i "$file" -vf "select='eq(n,15)+eq(n,45)+eq(n,75)',tile=3x1" \
    -frames:v 1 "$out/$view.png"
done
```

Both should have 90 frames at 30 fps. At 0.5, 1.5 and 2.5 seconds the amber bar should end near x = 260, 380 and 500 respectively. Only the Mont strip has the white marker: ahead of the fill twice, then behind its leading edge. For actual inputs also check transitions, text clipping, duration and expected sound/sync. A successful decode alone is not visual approval.

Return the workspace, MP4, strips, versions, clip ID and checks actually performed. Keep the HTML project, dependencies, assets, variable settings and render command externally with the source revision; do not copy credentials or private paths into the project. Changing HTML requires a new render and deliberate import into a fresh revision. Importing again appends another clip, not a linked refresh. Mont edits do not update the page.
