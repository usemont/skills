---
name: mont-motion-design
description: Author editable Mont TSX motion graphics, kinetic typography, timed reveals and seamless loops. Use for a custom native scene, animation direction, template controls or retiming, then validate the project and review the render.
license: Apache-2.0
---

# Design motion in Mont

Decide what the viewer should read first, where the eye should land next, and how long the final pose needs to hold. Get the target aspect ratio, duration, delivery frame rate and approved copy. For example, “Make PICK A CUT land softly, then underline CUT” calls for two staggered actions, not a continuous camera move.

Use the [official Mont CLI](https://github.com/usemont/mont-cli/blob/main/docs/install.md). Check `mont --version`, `mont --help` and each needed command's `--help`. Use fresh, authorized destinations; the examples assume an empty working directory. Stop on a failed command or `ok: false`. Don't overwrite existing work, install software, fetch assets or publish without authorization. For revisions, read `project.json`, `status` and `diff`, close other editors and preserve unrelated edits, span IDs and originals.

## Choose a motion reference

These are gallery renders, not evidence that a local project rendered:

| Motion | Use it for | Timing to inspect |
| --- | --- | --- |
| [Bottom-up letters · GIF](https://raw.githubusercontent.com/usemont/workflows/main/assets/previews/bottom-up-letters-square.gif) | One line with stagger and a small overshoot | [Defaults](https://github.com/usemont/workflows/tree/main/templates/kinetic/bottom-up-letters): entry at 250 ms, 650 ms rise, 65 ms stagger; exit and blank seam in the last 650 ms of 4.2 s. |
| [Morph text · GIF](https://raw.githubusercontent.com/usemont/workflows/main/assets/previews/morph-text-square.gif) | Five short phrases that flow into each other | [Defaults](https://github.com/usemont/workflows/tree/main/templates/kinetic/morph-text): hold 1.5 s, morph 1 s, return to phrase one by 12.5 s. |

## Adapt a template on current Apple Silicon macOS

Check `mont templates --help`, `mont templates create --help` and `mont edit --help` first. Skip to the pinned Linux route on preview.8. The live catalog and fonts may require network access. Inspect `mont --json templates show morph-text` before setting overrides. Save this as `copy.json`:

```json
{
  "width": 1080, "height": 1080,
  "phrase1": "One take.", "phrase2": "Two angles.", "phrase3": "Find the beat.",
  "phrase4": "Pick a cut.", "phrase5": "Play it back.",
  "background": "#152B38", "ink": "#E9DBB9", "fontSize": 104,
  "holdMs": 1500, "morphMs": 1000
}
```

```sh
mont --json templates create morph-text "$PWD/loop" --inputs "$PWD/copy.json"
```

The square is an override; the scene defaults to 960 × 540. The loop period is `5 × (max(0, holdMs) + max(200, morphMs))` ms. Retiming the loop doesn't resize the span. For a 10 s loop, try 1300 + 700 and set the span to 10 s. Shorten text before shrinking type. Use `mont edit "$PWD/loop"` for interactive revisions if requested; save and close before CLI writes. Preview and editing are not MP4 export.

## Author a native title instead on current macOS

On a TSX-capable release, save this original three-second scene as `title.tsx`. It uses Mont's scene clock and named inputs, not React, CSS or a wall-clock timer. The group rises 48 px and settles; the rule starts 400 ms later. Adjust `ruleX` and `ruleWidth` to the final word after typesetting.

```tsx
export default defineSpanScene({
  id: "cut-title", width: 1920, height: 1080, durationMs: 3000,
  variables: {
    title: stringVar("PICK A CUT"), ink: colorVar("#F5F3EB"),
    accent: colorVar("#C8F27C"), riseMs: numberVar(600),
    ruleX: numberVar(1060), ruleWidth: numberVar(255)
  },
  computeds: {
    enter: computed.number(() => 1 - Math.pow(1 - Math.min(1, Math.max(0, time.ms / Math.max(1, vars.riseMs))), 3)),
    sweep: computed.number(() => Math.max(0, Math.min(1, (time.ms - 400) / 350)))
  },
  render({vars, computed}) {
    return <Scene width={1920} height={1080}>
      <Rect id="paper" width={1920} height={1080} fill="#192724" />
      <Group id="lockup" x={0} y={48 * (1 - computed.enter)}
        width={1920} height={1080} opacity={computed.enter}>
        <Text id="headline" x={120} y={438} width={1680} height={180}
          text={vars.title} fontFamily="Inter" fontWeight={600} size={132}
          color={vars.ink} align="center" />
        <Rect id="rule" x={vars.ruleX} y={610} width={vars.ruleWidth * computed.sweep}
          height={12} fill={vars.accent} />
      </Group>
    </Scene>;
  }
});
```

Use the [public scene placement pattern](https://github.com/usemont/workflows/blob/main/templates/kinetic/bottom-up-letters/verify.py). Check `init` and `dispatch` help. Create a fresh project with `mont --json init "$PWD/title"` and confirm `project.json` has a 1920 × 1080 canvas. If different, set `/sceneWidth` and `/sceneHeight` separately with `setProjectValue` before placing the scene. The following uses `jq` to JSON-encode the source verbatim; use a new command ID per distinct edit and never replay a create to revise an existing span.

```sh
jq -n --rawfile source "$PWD/title.tsx" '{
  commandId:"create-cut-title-1", command:{type:"user_intent:programmatic_span.create", request:{
    requestedId:"cut-title", placement:{startMs:0,durationMs:3000,trackId:"titles",layer:0},
    capability:{kind:"programmatic.scene",version:1,state:{source:$source,variables:{},
      frame:{x:0,y:0,width:1920,height:1080}}}, interaction:{selectable:true},
    producer:{kind:"programmatic",id:"mont-templates",version:"1"}
  }}
}' > "$PWD/title-command.json"
mont --json -C "$PWD/title" dispatch "$PWD/title-command.json"
```

The workspace now owns the embedded source; editing the loose file alone won't update it. Keep the span duration, scene dimensions and placement frame in sync. For animated text of variable length, follow the [measured glyph layout](https://github.com/usemont/workflows/blob/main/templates/kinetic/bottom-up-letters/scene.tsx): `text.glyphs` gives offsets and total advance; scale both axes equally and allow time for the last glyph to settle before the exit.

## Linux preview.8: direct native TSX without the live catalog

The signed Linux CLI has no `templates create` or `edit`, and its catalog reader can reject current templates. It can render this [pinned stretch-row scene](https://github.com/usemont/workflows/blob/17f3c6c5aa3003349f7dcc070c2692cf85b3cd88/templates/kinetic/stretch-row-repeater/scene.tsx) with the [matching `sourceTsx` contract](https://github.com/usemont/workflows/blob/17f3c6c5aa3003349f7dcc070c2692cf85b3cd88/templates/kinetic/stretch-row-repeater/template.mont). Don't infer support for all newer scenes. [Gallery GIF](https://raw.githubusercontent.com/usemont/workflows/main/assets/previews/stretch-row-repeater-square.gif) shows a square variant.

Use a new empty directory, `jq`, `curl`, FFmpeg, ffprobe and Vulkan (software Mesa works). Check `mont dispatch --help` and `mont render --help`. Review the pinned source and authorize the download first. This revision requests Space Grotesk 700; different scripts or missing glyphs may require additional catalog fonts and network access. Check the actual copy, not just the Latin sample. This makes a one-second landscape motion proof, **not** a full loop.

```sh
set -eu
curl -fsSLo scene.tsx https://raw.githubusercontent.com/usemont/workflows/17f3c6c5aa3003349f7dcc070c2692cf85b3cd88/templates/kinetic/stretch-row-repeater/scene.tsx
mont --json init "$PWD/ribbons"
mont --json -C "$PWD/ribbons" dispatch - <<'JSON'
{"commandId":"width","command":{"type":"setProjectValue","pointer":"/sceneWidth","value":320}}
JSON
mont --json -C "$PWD/ribbons" dispatch - <<'JSON'
{"commandId":"height","command":{"type":"setProjectValue","pointer":"/sceneHeight","value":180}}
JSON
jq -n --rawfile source "$PWD/scene.tsx" '{
  commandId:"add-ribbons",command:{type:"user_intent:programmatic_span.create",request:{
    requestedId:"stretch-row-repeater",placement:{startMs:0,durationMs:1000,trackId:"kinetic",layer:0},
    capability:{kind:"programmatic.scene",version:1,state:{sourceTsx:$source,
      variables:{width:320,height:180,text:"MAKE ROOM",alternateText:"FOR THE UNEXPECTED",stretch:0.48},
      frame:{x:0,y:0,width:320,height:180}}},interaction:{selectable:true},
    producer:{kind:"programmatic",id:"mont-kinetic-typography",version:"1"}
  }}
}' > "$PWD/scene-command.json"
mont --json -C "$PWD/ribbons" dispatch "$PWD/scene-command.json"
mont --json -C "$PWD/ribbons" validate
mont --json -C "$PWD/ribbons" render --output "$PWD/ribbons.mp4" --fps 12
ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=width,height,avg_frame_rate,nb_read_frames:format=duration "$PWD/ribbons.mp4"
ffmpeg -v error -xerror -i "$PWD/ribbons.mp4" -vf 'select=eq(n\,0)+eq(n\,6)+eq(n\,11),tile=3x1' -frames:v 1 still.png
```

Expect 12 decoded frames at 320 × 180. Inspect `still.png`: the outer ribbons travel opposite the middle one; letterforms stretch without reversing order. For the official full-length settings, use a fresh directory, change all three dimension pairs (project, variables and frame) to 960 × 540, `durationMs` to 12000 and `--fps` to 24. Control the wave with `stretch` (0 disables deformation, not travel), `phase` in radians and `cycleMs` (default 12000). Check the end against the first frame before promising a seamless loop.

## Render and review

For macOS choose `loop` or `title` below. Linux already rendered above; use the last decode check on `ribbons.mp4` instead. Media work on Linux and macOS preview.17 needs external FFmpeg/ffprobe.

```sh
project="$PWD/title"
mont --json -C "$project" validate
mont --json -C "$project" render --output "$PWD/review.mp4" --fps 30
ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=width,height,avg_frame_rate,nb_read_frames:format=duration "$PWD/review.mp4"
ffmpeg -v error -xerror -i "$PWD/review.mp4" -f null -
```

Inspect frames, not just exit codes. For the title, compare 0, 0.4, 0.75 and 2.9 s: no clipping, missing glyphs, misaligned rule or drift during the hold. For the default morph timing, inspect 0.75, 2, 2.75 and 12 s and play across the seam twice. Fix the smallest responsible input, render to a fresh filename and compare the same moments. Report version, project and MP4 paths, measured duration and frame count, visual checks and any unverified capability.
