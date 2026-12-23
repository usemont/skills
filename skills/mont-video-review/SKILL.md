---
name: mont-video-review
description: Verify a completed Mont MP4 or compare revisions before delivery. Decode video and audio, make a contact sheet with exact frame numbers, check cut boundaries and text, and report actionable timing or framing defects.
license: Apache-2.0
---

# Review the exported file, not just the timeline

Start with the exact local MP4, intended dimensions, frame rate, duration, audio expectation and any specific edits. If a Mont workspace was provided, check `mont --version` and `mont --json -C "$ws" validate`; require `ok` and `result.valid`. Compare the export receipt's `projectRevision` with the revision intended for delivery. Do not modify the project during review. Never upload media or frames without approval.

## Make an evidence sheet

Use Python 3.9+, FFmpeg and ffprobe. Resolve `scripts/review.py` relative to this SKILL.md, not the project. Set `review` to its absolute path. Choose a **new** PNG in an approved directory. The helper is for local, constant-frame-rate Mont MP4s, not playlists or remote URLs.

```sh
python3 "$review" ./cut.mp4 ./cut-review.png --require-audio --at 29 30 31
```

`--at` adds zero-based frame numbers. Omit `--require-audio` for intentionally silent clips. The helper decodes the video and any audio, checks decoded frame count against the container, and prints JSON with dimensions, frame rate, duration, audio metadata and sampled indices. Errors or missing expected audio block delivery. Presence of an audio stream does not prove speech is audible or synchronized.

**Example:** For the Linux CLI's bundled `video-workflow.mont.json`, compare the native `source.mp4` to the reimported `revised.mp4` in the workflow output directory:

```sh
python3 "$review" source.mp4 source.png --at 32 33 34 35 36 37 38 39
python3 "$review" revised.mp4 revised.png --at 32 33 34 35 36 37 38 39
```

Expect 640×360, 12 fps, 72 frames and no audio. Open both PNGs. Read left to right, then top to bottom in the reported order; unused trailing cells are black. Only the revision has the top bar. The main shape should change from mint at frame 35 to violet at 36 without flashing back. **Linux preview.8 can reorder imported B-frames**: flag early changes or reversals even if both files fully decode. Request a fresh import without B-frames, not a transcode of the damaged result. For a recording with camera moves, see the [layout example](https://github.com/usemont/workflows/tree/main/templates/launch-videos/feature-launch#mont-recording-layouts-example).

## Inspect the moments that matter

1. Compare actual resolution, duration, frame count, fps and sound to the brief and render receipt. Explain any rounding at frame boundaries. For a cut at `t` seconds, inspect the frames before and after `ceil(t × fps)` within the clip. Add the midpoint of each short title. Inspect first and final frames for black flashes or clipped exits.
2. Look at the sheet. Check for frozen motion, unintended gaps, stretched imagery, missing fonts, occlusion, unsafe crops, illegible captions and discontinuities. Check the original frames at full size for small text. Example for frame 36:

   ```sh
   ffmpeg -nostdin -v error -xerror -n -i revised.mp4 -vf 'select=eq(n\,36)' -frames:v 1 frame-36.png
   ```

3. Listen at dialogue starts, cuts and the tail. Check that the right mic plays once, music does not bury speech, and visible actions line up with sound. If playback is unavailable, state that listening and sync are unverified. Sparse frames do not prove continuous motion.
4. Return a verdict, the evidence sheet, measured values and timestamped observations: **frame/time → observed vs expected → proposed fix**. Distinguish intentional design from a defect. If edits are authorized, change the relevant span, render to a fresh filename and compare the same anchors. Do not label an unseen export visually approved.
