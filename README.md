<p><a href="https://usemont.com"><img src="https://raw.githubusercontent.com/usemont/.github/main/assets/logo.svg" alt="Mont" width="150" height="40"></a></p>

# Mont agent skills

Turn recordings, motion graphics and rendered clips into an editable project and a finished MP4. Seven skills for Codex and other agents. The plugin works through your local Mont CLI; it does not install a runtime or start a server.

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

1. Install [Mont CLI](https://github.com/usemont/mont-cli/blob/main/docs/install.md) and check `mont --version` and `mont --help` in the agent's shell.
   - **Linux:** [signed Debian 12 amd64/arm64 package or verified archive](https://github.com/usemont/mont-cli/blob/main/docs/install.md#linux), FFmpeg, ffprobe and Vulkan. Mesa software rendering works on CPU-only machines. The Linux binary is **not** distributed by npm.
   - **Apple Silicon, macOS 14+:** `brew install usemont/tap/usemont` or use the [npm instructions](https://github.com/usemont/mont-cli/blob/main/docs/install.md#npm--npx). Use FFmpeg and ffprobe for file review on either platform.
2. Choose **one** installation route below, then start a fresh agent session.

### Codex plugin

```sh
codex plugin marketplace add usemont/skills
codex plugin add mont@mont
codex plugin list --marketplace mont
```

This uses Mont's public GitHub marketplace. No account or API key is required for local Mont edits. To refresh the marketplace run `codex plugin marketplace upgrade mont`. To uninstall run `codex plugin remove mont@mont` and `codex plugin marketplace remove mont`.

### Individual skills

```sh
npx skills add usemont/skills
# Or install only the core and review skills for Codex:
npx skills add usemont/skills --skill mont mont-video-review --agent codex
```

The skills installer is separate from the Mont executable. If you manually copied the older `mont-project` skill, retire that copy after reviewing its replacement, `mont`.

## Try it

> Check my Mont CLI. Use the local Linux example to make a six-second video in a fresh directory. Bundle the native shapes project, reopen it and compare the cut at three seconds.

**Importing video on Linux preview.8?** Check for [B-frames before import](skills/mont/SKILL.md#check-compressed-inputs-before-import). This release can reorder them. Keep the original and use a verified working copy without B-frames.

On Linux preview.8 the [bundled video workflow](skills/mont/SKILL.md#first-linux-video-no-external-assets) needs neither a network connection nor footage. For editable typography use the [pinned Linux recipe](skills/mont-motion-design/SKILL.md#linux-preview8-direct-native-tsx-without-the-live-catalog). The live template catalog now uses a different format; `templates list` and `workflows list` can fail with `invalidTemplate` on preview.8. It does not include `edit` or `templates create`.

On a current Mac, try “Make a square kinetic title from the morph-text template. Let me revise the copy before exporting.” A preview is not an export: request an explicit render for the MP4.

| Skill | Example request |
| --- | --- |
| [mont](skills/mont/SKILL.md) | Import my recording, revise the project title and deliver an editable bundle and an MP4. |
| [mont-motion-design](skills/mont-motion-design/SKILL.md) | Animate these words in opposing ribbons and inspect the first, middle and last frames. |
| [mont-recording](skills/mont-recording/SKILL.md) | Inset my camera over the screen capture, keeping the screen's audio. |
| [mont-product-launch](skills/mont-product-launch/SKILL.md) | Storyboard a launch from this README and assemble the three approved clips. |
| [mont-from-hyperframes](skills/mont-from-hyperframes/SKILL.md) | Add a native target marker over my rendered progress animation. |
| [mont-from-remotion](skills/mont-from-remotion/SKILL.md) | Render a React composition with these props and add an editable finish line. |
| [mont-video-review](skills/mont-video-review/SKILL.md) | Decode the final cut and check a contact sheet on both sides of each transition. |

HyperFrames and Remotion keep their own source. Mont imports the rendered clip; it does not translate React or HTML into native layers. Keep the original project for revisions. Review trusted inputs and workflow code before execution. Portable projects contain originals, even when cropped or muted.

[Apache-2.0 license](LICENSE) · [Contribute](CONTRIBUTING.md) · [Security](SECURITY.md)
