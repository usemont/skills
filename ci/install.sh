#!/usr/bin/env bash
set -euo pipefail

if (( $# > 1 )) || [[ $# == 1 && $1 != usemont/skills ]]; then
  echo 'usage: bash ci/install.sh [usemont/skills]' >&2
  exit 2
fi
repo=$(pwd -P)
source=${1:-$repo}
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
trap 'exit 1' HUP INT TERM

# Run outside the checkout, without inheriting user credentials or client config.
cd "$work"
work=$(pwd -P)
mkdir tmp
env -i PATH="$PATH" HOME="$work" TMPDIR="$work/tmp" npm install \
  --prefix "$work" --ignore-scripts --no-save --no-package-lock --no-audit --no-fund \
  @openai/codex@0.180.0 @anthropic-ai/claude-code@2.1.112 skills@1.12.2

for channel in plugin claude codex cursor; do
  echo "Installing $channel from $source"
  home="$work/$channel/home"
  mkdir -p "$home/.codex" "$channel/project"
  (
    cd "$channel/project"
    env -i PATH="$PATH" HOME="$home" CODEX_HOME="$home/.codex" TMPDIR="$work/tmp" \
      CI=1 DISABLE_TELEMETRY=1 DO_NOT_TRACK=1 CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1 \
      GIT_TERMINAL_PROMPT=0 GIT_ALLOW_PROTOCOL=https \
      python3 -Bu "$repo/ci/installed.py" "$work/node_modules/.bin" "$channel" "$source" </dev/null
  )
done
