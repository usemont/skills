---
name: mont-from-remotion
description: Move a Remotion React composition into a Mont timeline as an editable media clip. Select an entry point, composition ID and props, render locally, add native graphics, and check the exported MP4 against the original.
license: Apache-2.0
---

# From Remotion to Mont

**Example:** “Render the `Sprint` composition with a coral runner. Give me an editable Mont project where the finish line appears in the final second.” Remotion owns the React code and props. Mont owns the imported clip, its timeline placement and a separate native finish line. The runner is part of the rendered video, not a converted React layer.

## Confirm the handoff

- Prefer an approved local MP4 if available. Otherwise identify the project root, entry point, composition ID, input props, assets and expected sound. Reviewing or listing compositions can execute code. Inspect the project and config first; use a trusted environment with compatible packages and browser already available. Do not install dependencies, download browsers, expose environment secrets or use a hosted renderer without permission. If the environment is unavailable, ask for a local render.
- Use the [public Mont CLI](https://github.com/usemont/mont-cli/blob/main/docs/install.md), FFmpeg, ffprobe and a working render backend (Vulkan on Linux). Signed Linux preview.8 supports the following commands; no Mont TSX support or browser editor is needed. Stop if the installed command surface differs.
- Use one shell from the Remotion project root. Set `OUT_BASE` to an approved existing absolute output directory **outside** the project. Stop on errors and retain partial results. Never initialize over another workspace or overwrite source files.

```sh
set -eu
mont --version
mont --help
for cmd in init dispatch import validate render; do mont "$cmd" --help; done
ffmpeg -version
ffprobe -version
out=$(mktemp -d "${OUT_BASE:?Set an absolute output directory}/mont-remotion.XXXXXX")
ws="$out/project"
src="$out/sprint.mp4"
```

For an existing render, set `src` to its absolute filename and skip the Remotion step. For real projects use their actual settings and visual checkpoints below, not the example's numbers. Only add the example graphic when requested.

## Render the right composition

Use the user's existing entry point or try this small example in a fresh, prepared Remotion project. Save these **new** files in the project root. The [entry point](https://www.remotion.dev/docs/register-root) `sprint.ts` registers a root separately from its [composition](https://www.remotion.dev/docs/composition):

```ts
import {registerRoot} from 'remotion';
import {SprintRoot} from './SprintRoot';
registerRoot(SprintRoot);
```

`SprintRoot.tsx` uses [zero-based frames](https://www.remotion.dev/docs/use-current-frame) for deterministic motion. The runner starts blue so a missed props override is visible.

```tsx
import {AbsoluteFill, Composition, useCurrentFrame} from 'remotion';

const Runner = ({color}: {color: string}) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{backgroundColor: '#112136'}}>
      <div style={{position: 'absolute', top: 178, left: 56, width: 528,
        height: 4, backgroundColor: '#46607b'}} />
      <div style={{position: 'absolute', top: 148, left: 48 + 5 * frame,
        width: 64, height: 64, borderRadius: '50%', backgroundColor: color}} />
    </AbsoluteFill>
  );
};

export const SprintRoot = () => (
  <Composition id="Sprint" component={Runner} width={640} height={360}
    fps={30} durationInFrames={90} defaultProps={{color: '#489bff'}} />
);
```

Run the project's local CLI. [List compositions](https://www.remotion.dev/docs/cli/compositions) with the **same props** used for [rendering](https://www.remotion.dev/docs/cli/render): props may change the resolved dimensions or duration. Only proceed when `Sprint` resolves to 640×360, 30 fps, 90 frames. Use JSON files rather than interpolating arbitrary user props into shell commands.

If the prepared project uses an existing Chromium installation rather than Remotion's managed browser, set `BROWSER_EXE` to its absolute executable path before running these commands.

```sh
rem=./node_modules/.bin/remotion
"$rem" versions
"$rem" render --help
printf '%s\n' '{"color":"#ff765c"}' > "$out/props.json"
"$rem" compositions sprint.ts --props="$out/props.json" ${BROWSER_EXE:+"--browser-executable=$BROWSER_EXE"}
"$rem" render sprint.ts Sprint "$src" --props="$out/props.json" --codec=h264 --overwrite=false \
  ${BROWSER_EXE:+"--browser-executable=$BROWSER_EXE"}
```

## Import the clip and add an independent finish line

Check the actual MP4 before placing it. This example is opaque and silent, three seconds long. For full compositions compare the measured duration to `durationInFrames / fps`; for a partial render record its source frame range. Do not assume alpha or separate audio stems survive an MP4 handoff.

```sh
probe() {
  ffprobe -v error -show_entries stream=codec_type,codec_name,width,height,avg_frame_rate,nb_frames,duration:format=duration -of json "$1"
}
probe "$src"
```

**Linux preview.8:** imported B-frames can play out of order. For this SDR example, use the following before import. It preserves the original for comparison. For other footage get approval before re-encoding; request a compatible export if the input has HDR, alpha or additional tracks. Check the copy's timing, dimensions and audio. Other releases can use the original when verified.

```sh
clip="$src"
if [ "$(mont --version)" = "mont 0.1.0-preview.8" ] && [ "$(uname -s)" = Linux ]; then
  bframes=$(ffprobe -v error -select_streams v:0 -show_entries stream=has_b_frames -of csv=p=0 "$src")
  if [ "${bframes%%,*}" != 0 ]; then
    clip="$out/mont-input.mp4"
    ffmpeg -nostdin -v error -xerror -n -i "$src" -map 0:v:0 -map '0:a:0?' \
      -c:v libx264 -bf 0 -crf 12 -fps_mode passthrough -c:a copy "$clip"
    probe "$clip"
  fi
fi
```

Require exit zero and `ok: true` for every Mont JSON response. Match the canvas before import. `-C` selects the workspace, not the shell directory. Use unique command IDs for distinct edits.

```sh
mont --json init "$ws"
mont --json -C "$ws" dispatch - <<'JSON'
{"commandId":"sprint-width","command":{"type":"setProjectValue","pointer":"/sceneWidth","value":640}}
JSON
mont --json -C "$ws" dispatch - <<'JSON'
{"commandId":"sprint-height","command":{"type":"setProjectValue","pointer":"/sceneHeight","value":360}}
JSON
mont --json -C "$ws" import "$clip"
```

Record `result.spanId`, `assetId`, `startMs` and `durationMs`. Expect one media clip from 0 to 3000 ms. `asset add` alone does not place a clip. Frame 60 is 2000 ms, so the finish line belongs on its own layer for 1000 ms, not for 1000 frames:

```sh
mont --json -C "$ws" dispatch - <<'JSON'
{"commandId":"add-sprint-line","command":{
  "type":"user_intent:programmatic_span.create","request":{
    "requestedId":"sprint-line",
    "placement":{"startMs":2000,"durationMs":1000,"trackId":"guides","layer":10},
    "capability":{"kind":"shape.rect","version":1,"state":{
      "frame":{"x":496,"y":116,"width":8,"height":128},
      "fill":"#62f6bf","rotationDegrees":0,"cornerRadius":0}},
    "interaction":{"selectable":true},
    "producer":{"kind":"programmatic","id":"sprint-guide","version":"1"}
  }}}
JSON
mont --json -C "$ws" validate
mont --json -C "$ws" render --output "$out/finished.mp4" --fps 30
```

## Review the motion and edit boundary

Require `result.valid: true` and a completed render. Confirm `mont.json` contains the imported span ID and a distinct `sprint-line`. Probe the export, fully decode both videos and inspect both strips:

```sh
probe "$out/finished.mp4"
for view in source finished; do
  file="$src"
  if [ "$view" = finished ]; then file="$out/finished.mp4"; fi
  ffmpeg -nostdin -v error -xerror -i "$file" -map 0:v:0 -map '0:a?' -f null -
  ffmpeg -nostdin -v error -n -i "$file" -vf "select='eq(n,59)+eq(n,60)+eq(n,84)',tile=3x1" \
    -frames:v 1 "$out/$view.png"
done
```

Both videos should be 640×360 with 90 frames at 30 fps. The coral disk moves right in both. The mint line is absent from the source and from Mont frame 59, appears at frame 60, and crosses the disk's center at frame 84 (x = 80 + 5 × 84 = 500). For actual inputs also check cuts, framing, sound and sync. Report visual checks only if the frames were opened.

Return the workspace, MP4, strips, clip ID, tool versions and observed results. Keep the source revision, entry point, ID, approved props, lockfile, referenced assets and render settings externally for reproduction. Never put secrets into props or reports. React, sequences and props do not round-trip. To revise them, render a new file in Remotion and review it in a fresh Mont workspace. Another import appends a clip; it does not refresh the old one or automatically carry edits forward.
