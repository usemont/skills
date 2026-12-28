---
name: mont-motion-design
description: Author native Mont TSX motion graphics with defineSpanScene, from kinetic typography to timed reveals and loops. Use for custom scenes, template controls, retiming or handing off sliders in mont edit, then validate and review the render.
license: Apache-2.0
---

# Design motion in Mont

Decide what the viewer should read first, where the eye should land next, and how long the final pose needs to hold. Get the target aspect ratio, duration, delivery frame rate and approved copy. For example, “Make PICK A CUT land softly, then underline CUT” calls for two staggered actions, not a continuous camera move.

Use the [official Mont CLI](https://github.com/usemont/mont-cli/blob/main/docs/install.md). Check `mont --version`, `mont --help` and each needed command's `--help`. Use fresh, authorized destinations; start in an empty working directory unless noted otherwise. Stop on a failed command or `ok: false`. Don't overwrite existing work, install software, fetch assets or publish without authorization. For revisions, read `project.json`, `status` and `diff`, close other editors and preserve unrelated edits, span IDs and originals.

## Author a native title

Use the local [TSX scene](examples/title.tsx) and [project command generator](examples/title.jq) with `jq`. Use macOS preview.17 or preview.18 for the slider handoff. Linux preview.8 can render the title but drops the custom panel; skip the editor and go to [render and review](#render-and-review) after validation. This is a three-second, 1920 × 1080 native `defineSpanScene`, not React. A group rises 48 px, then a rule starts drawing at 400 ms. `time.ms` is scene time. Keep stable element IDs and compute motion from that clock, not wall time.

Check `mont init --help`, `mont dispatch --help` and, on macOS, `mont edit --help`. Run the block below from the root of the skills repository. For an installed skill, work in a writable directory and replace the `example` assignment with the absolute path to `examples` beside this `SKILL.md`. Keep the same shell for handoff and rendering so `$out` still points to the new directory.

For a custom title, copy both files to a fresh working directory and point `example` in the block below to that copy. Keep TSX defaults, the initial `$vars` in `title.jq`, and the numeric validation bounds in sync. The example uses the released `sourceTsx` envelope. Don't assume another CLI version uses the same scene field.

```sh
set -eu
example="$PWD/skills/mont-motion-design/examples"
out=$(mktemp -d "$PWD/mont-title.XXXXXX")
jq -n --rawfile source "$example/title.tsx" -f "$example/title.jq" > "$out/create.json"
mont --json init "$out/title"
mont --json -C "$out/title" dispatch "$out/create.json"
mont --json -C "$out/title" validate
```

Require `result.valid` to be true. The workspace now owns the embedded scene; changing the loose file won't revise it. Never replay a create to revise a span. Keep the scene size, canvas and placement frame in sync. For longer copy, use the [measured glyph layout](https://github.com/usemont/workflows/blob/main/templates/kinetic/bottom-up-letters/scene.tsx) with permission: scale both axes equally and allow time for the last glyph to settle.

### Hand off the controls

With permission, run `mont edit --web "$out/title"` and keep it running. Ask the user to select the title span and open **Title**. The project binds the text field, color picker and timing slider to `/variables/title`, `/variables/ink` and `/variables/riseMs`. The `stepSlider` has explicit bounds of 200–1200 ms in 50 ms steps. A larger value slows the rise without extending the clip. Compare 300 and 1000 ms at the same 400 ms playhead position.

Wait for the user to save and close the editor; stop the command before CLI writes. Validate and render the **saved workspace**, not a new project made from the original defaults. For a source-only request, `mont edit --web "$example/title.tsx"` on a writable working copy edits the loose file's defaults instead. It doesn't load the project's custom controls.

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

For the title, run this block in the same shell as the creation step. For the macOS morph template, replace the first two lines with `project="$PWD/loop"` and `video="$PWD/review.mp4"`. If you already rendered the Linux ribbons, use the last decode check on `ribbons.mp4` instead. Media work on Linux and macOS preview.17 needs external FFmpeg/ffprobe.

```sh
project="$out/title"
video="$out/title.mp4"
mont --json -C "$project" validate
mont --json -C "$project" render --output "$video" --fps 30
ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=width,height,avg_frame_rate,nb_read_frames:format=duration "$video"
ffmpeg -v error -xerror -i "$video" -f null -
```

Inspect frames, not just exit codes. For the title, expect 90 frames. Frame 0 intentionally shows only the background; the title fades in as it rises. Compare 0.4, 0.75, 1.2 and 2.9 s: no clipping, missing glyphs, misaligned rule or drift during the hold. For the default morph timing, inspect 0.75, 2, 2.75 and 12 s and play across the seam twice. Fix the smallest responsible input, render to a fresh filename and compare the same moments. Report version, project and MP4 paths, measured duration and frame count, visual checks and any unverified capability.
