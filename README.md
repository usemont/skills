<p><a href="https://usemont.com"><img src="https://raw.githubusercontent.com/usemont/.github/main/assets/logo.svg" alt="Mont" width="150" height="40"></a></p>

# Mont agent skills

Write the animation in native Mont TSX. Let the person choosing the final cut adjust it in **`mont edit`**. These seven skills teach Claude Code, Codex and Cursor to author a `defineSpanScene` scene, expose controls on the timeline and render the approved project to MP4.

> Make a three-second title that reads “PICK A CUT”. Let me change the words, pick the ink color and slow the rise with a slider. Open the project for me and wait for approval before rendering.

[Read the TSX](skills/mont-motion-design/examples/title.tsx) · [See how the slider is wired](skills/mont-motion-design/examples/title.jq) · [Install the skills](#install)

<table>
  <tr>
    <td width="33%"><a href="https://github.com/usemont/workflows/tree/main/templates/kinetic/stretch-row-repeater"><img src="https://raw.githubusercontent.com/usemont/workflows/main/assets/previews/stretch-row-repeater-square.gif" alt="Stretch Row Repeater animation" width="100%"></a></td>
    <td width="33%"><a href="https://github.com/usemont/workflows/tree/main/templates/kinetic/letter-inflate-swell"><img src="https://raw.githubusercontent.com/usemont/workflows/main/assets/previews/letter-inflate-swell-square.gif" alt="Letter Inflate Swell animation" width="100%"></a></td>
    <td width="33%"><a href="https://github.com/usemont/workflows/tree/main/templates/kinetic/spiral-type"><img src="https://raw.githubusercontent.com/usemont/workflows/main/assets/previews/spiral-type-square.gif" alt="Spiral Type animation" width="100%"></a></td>
  </tr>
  <tr>
    <td align="center"><a href="https://github.com/usemont/workflows/tree/main/templates/kinetic/stretch-row-repeater">Stretch Row Repeater</a></td>
    <td align="center"><a href="https://github.com/usemont/workflows/tree/main/templates/kinetic/letter-inflate-swell">Letter Inflate Swell</a></td>
    <td align="center"><a href="https://github.com/usemont/workflows/tree/main/templates/kinetic/spiral-type">Spiral Type</a></td>
  </tr>
</table>

Native Mont renders · [Templates and workflow quickstart](https://github.com/usemont/workflows)

## Install

The skills supply instructions and examples, **not the Mont executable**. Install [Mont CLI](https://github.com/usemont/mont-cli/blob/main/docs/install.md) separately, then check `mont --version` and `mont --help` in your agent's shell. Local editing and export need no Mont account.

- **Apple Silicon, macOS 14+:** for the slider example, use the [npm install instructions](https://github.com/usemont/mont-cli/blob/main/docs/install.md#npm--npx) for `usemont@0.1.0-preview.18` with Node.js 22+ and optional dependencies enabled. The example also supports preview.17, which needs FFmpeg and ffprobe for media.
- **Linux:** use the [signed Debian 12 amd64/arm64 package or verified archive](https://github.com/usemont/mont-cli/blob/main/docs/install.md#linux), FFmpeg, ffprobe and Vulkan. Preview.8 supports native rendering but has no `mont edit` or `templates create`. [Start on Linux](#linux-preview8).
- For file review on either platform, install FFmpeg and ffprobe.

Choose **one** route per agent, then start a fresh session.

### Claude Code

```sh
claude plugin marketplace add usemont/skills
claude plugin install mont@mont
claude plugin list
```

Look for `mont@mont` enabled. Start the title request above with `/mont:mont-motion-design`.

### Codex

```sh
codex plugin marketplace add usemont/skills
codex plugin add mont@mont
codex plugin list --marketplace mont
```

Ask for `mont:mont-motion-design` in your new session. The marketplace comes from this GitHub repository.

### Cursor and individual skills

From the project directory, with Node.js 22.20+, use this form for agents, CI or any shell without a TTY:

```sh
npx --yes skills add usemont/skills --agent cursor --skill '*' --copy --yes
```

This installs the seven skills in `.agents/skills/` for Cursor. It does not depend on a public Cursor Marketplace listing. This repository also includes a [single-plugin Cursor manifest](.cursor-plugin/plugin.json).

The first `--yes` lets npm start the installer; the last accepts the project scope without prompting. Replace `cursor` with `codex` or `'*'` with a skill name for a narrower install. Check for `.agents/skills/mont/SKILL.md` if you installed `mont`: an unanswered prompt can exit successfully without installing anything. Avoid installing standalone copies alongside the plugin in the same agent.

## From TSX to a timing slider

The [title scene](skills/mont-motion-design/examples/title.tsx) uses Mont's scene clock. In `defineSpanScene`, `riseMs: numberVar(600, { min: 200, max: 1200, step: 50 })` sets how long the title takes to settle. The [project recipe](skills/mont-motion-design/examples/title.jq) connects `/variables/riseMs` to a `stepSlider` with the same range. The text field and color picker change the same scene without rewriting its animation.

Ask the agent to follow [the motion skill](skills/mont-motion-design/SKILL.md#author-a-native-title). Or start at the root of a fresh clone of this repository with `jq` and `mont` on `PATH`. Run the following blocks in the same shell so `$out` points to the new directory throughout:

```sh
set -eu
example="$PWD/skills/mont-motion-design/examples"
out=$(mktemp -d "$PWD/mont-title.XXXXXX")
jq -n --rawfile source "$example/title.tsx" -f "$example/title.jq" > "$out/create.json"
mont --json init "$out/title"
mont --json -C "$out/title" dispatch "$out/create.json"
mont --json -C "$out/title" validate
```

**On macOS preview.17 or preview.18**, open the project for adjustments. On Linux preview.8, skip this command and go straight to rendering: that release doesn't preserve the slider panel.

```sh
mont edit --web "$out/title"
```

Keep the command running. Select the title span, open **Title**, and compare the rise at 300 and 1000 ms. Save your choice, close the editor and stop the command. In the same shell, render the saved project:

```sh
mont --json -C "$out/title" validate
mont --json -C "$out/title" render --output "$out/title.mp4" --fps 30
```

Keep `$out/title/` for revisions. The MP4 is a separate, flattened export; [review the 90 frames](skills/mont-video-review/SKILL.md) before delivery. Frame 0 intentionally shows only the background as the title fades in. On macOS, `mont edit --web ./scene.tsx` edits the defaults of a writable TSX file instead. That does not update an already-created project.

### Linux preview.8

Try the [pinned native TSX render](skills/mont-motion-design/SKILL.md#linux-preview8-direct-native-tsx-without-the-live-catalog) or the [bundled offline animation](skills/mont/SKILL.md#first-linux-video-no-external-assets). The live catalog can return `invalidTemplate` on this version. [Check for B-frames](skills/mont/SKILL.md#check-compressed-inputs-before-import) before importing footage: preview.8 can reorder them.

## Choose a skill

| Skill | Example request |
| --- | --- |
| [mont-motion-design](skills/mont-motion-design/SKILL.md) | Write a native title scene and give me controls for timing, copy and color. |
| [mont](skills/mont/SKILL.md) | Check my CLI, revise an existing project and deliver an editable bundle and an MP4. |
| [mont-recording](skills/mont-recording/SKILL.md) | Inset my camera over the screen capture, keeping the screen's audio. |
| [mont-product-launch](skills/mont-product-launch/SKILL.md) | Storyboard a launch from this README and assemble the three approved clips. |
| [mont-from-hyperframes](skills/mont-from-hyperframes/SKILL.md) | Add a native target marker over my rendered progress animation. |
| [mont-from-remotion](skills/mont-from-remotion/SKILL.md) | Render a React composition with these props and add an editable finish line. |
| [mont-video-review](skills/mont-video-review/SKILL.md) | Decode the final cut and check a contact sheet on both sides of each transition. |

HyperFrames and Remotion keep their own source. Mont imports the rendered clip; it does not translate React or HTML into native layers. Keep the original project for revisions. Review trusted inputs and workflow code before execution. Portable projects contain originals, even when cropped or muted.

For a visual reference, see the [recording layout gallery](https://github.com/usemont/workflows/tree/2a20637be83f21ee82f8caa7e06ba9e8abae7e7c/templates/tools), [animated layout example](https://github.com/usemont/workflows/blob/2a20637be83f21ee82f8caa7e06ba9e8abae7e7c/templates/launch-videos/feature-launch/recording-layouts.tsx) and [18-second preview](https://raw.githubusercontent.com/usemont/workflows/2a20637be83f21ee82f8caa7e06ba9e8abae7e7c/assets/previews/recording-layouts-launch.mp4). These use synthetic footage. Review and sanitize your own tracks locally before giving them to an agent.

[Apache-2.0 license](LICENSE) · [Contribute](CONTRIBUTING.md) · [Security](SECURITY.md)
