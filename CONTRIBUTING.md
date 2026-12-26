# Contributing

Open an issue for bugs or skill proposals; submit a pull request for a focused change. Include the Mont version, OS, exact command, expected behavior, and observed result. Redact credentials and private project material. Do not attach user media without permission.

Contribute only original material you can license under Apache-2.0. No private Mont source, internal executables, copied third-party skills, or unlicensed media. User assets are not relicensed by a recipe.

For instruction changes, run the documented commands with the supported release executable and a new output directory. For video workflows, validate the resulting project, inspect the MP4, and fully decode it as documented in [video review](skills/mont-video-review/SKILL.md). Record the exact binary version and result. If you cannot run it, say so; do not substitute mock CLI output. Do not commit generated workspaces, bundles, logs, or binaries.

Keep examples within the current CLI contract. Use native Mont workflows for repeatable video generation; contribute workflow and template assets to [usemont/workflows](https://github.com/usemont/workflows), not a second copy here.

## Distribution checks

From the repository root, with Git, Python 3.12, Node.js 24, npm, FFmpeg and ffprobe on PATH, run:

```sh
bash ci/validate.sh
bash ci/install.sh
python3 ci/release.py --base "$(git merge-base origin/main HEAD)"
```

The version check compares committed changes. The installer uses temporary homes and pinned clients to check Claude Code and Codex plugins and standalone Codex and Cursor skills. The separate daily compatibility workflow checks the external CLI, native title project and workflow catalog.

## Releases

Increase `version` in `plugin.json`, `.claude-plugin/plugin.json` and `.cursor-plugin/plugin.json` together to a higher stable `X.Y.Z` in the same PR as any change to `plugin.json`, `.agents/plugins/`, `.claude-plugin/`, `.cursor-plugin/`, `skills/` or `assets/`. Leave it alone for CI or documentation outside those paths. GitHub installs use the default branch directly; a release records a tested version, not a separate upload.

After both gates pass on `main`, **Release** tags the checked tip `vX.Y.Z`, generates GitHub release notes and runs `bash ci/install.sh usemont/skills` on a fresh runner. An unchanged version on a push skips publication and the public smoke test. Never move a tag: if publication failed after tagging, retry on the same `main` commit; if `main` has moved, use a new version.

To retry, run `gh workflow run release.yml --ref main` in this repository. **This publishes if a new version is pending.** For an already published version, expect `action=published` and the current tag in the `plan` log, `publish` skipped and `public-install` green. Inspect the run in Actions or with `gh run list --workflow release.yml --limit 1` and `gh run view RUN_ID`. For a public installation check alone, run `bash ci/install.sh usemont/skills` from a matching checkout.

For security concerns, follow [SECURITY.md](SECURITY.md), not a public issue.
