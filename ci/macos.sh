#!/usr/bin/env bash
set -euo pipefail

case ${1:-} in
  latest|preview) channel=$1 ;;
  *) echo 'Usage: bash ci/macos.sh latest|preview' >&2; exit 2 ;;
esac
if [[ $(uname -sm) != 'Darwin arm64' ]]; then
  echo 'Mont npm requires Apple Silicon macOS' >&2
  exit 1
fi

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
# Read the template inputs without executing Markdown shell examples.
example="$PWD/skills/mont-motion-design/examples"
jq -n --rawfile source "$example/title.tsx" -f "$example/title.jq" > "$work/create.json"
awk '/^```json$/ {copy=1; next} copy && /^```$/ {exit} copy' \
  skills/mont-motion-design/SKILL.md | jq -e 'select(type == "object")' > "$work/copy.json"
cd "$work"
npm install --prefix "$work" --ignore-scripts --include=optional --no-audit --no-fund \
  --no-save --no-package-lock "usemont@$channel"

native=node_modules/@usemont/cli-darwin-arm64/bin/mont
codesign --verify --strict --verbose=2 "$native"
codesign --verify --strict -R=notarized --check-notarization --verbose=2 "$native"
mont="$work/node_modules/.bin/mont"
"$mont" --version
"$mont" --help | tee help.txt
"$mont" templates --help
"$mont" templates create --help
"$mont" edit --help

# No editor, preview or GPU render. Creating and validating projects requires
# neither a media import nor external codecs on either npm channel.
run_json() {
  echo "mont --json $*" >&2
  "$mont" --json "$@" | jq -e 'if .ok == true and .result != null then .result else error(tostring) end'
}

create_project() {
  local name=$1 project=$2
  shift 2
  run_json templates show "$name" > /dev/null
  run_json templates create "$name" "$project" "$@" > /dev/null
  test -s "$project/project.json"
  run_json -C "$project" validate | jq -e '.valid == true'
}

run_json init "$work/title" > /dev/null
run_json -C "$work/title" dispatch "$work/create.json" > /dev/null
run_json -C "$work/title" validate | jq -e '.valid == true'
jq -e '.programmaticSpans[] | select(.id == "cut-title") |
  .interaction.settings as $settings |
  $settings.definitions[] | select(.setting.id == "riseMs") |
  .setting.validation as $bounds |
  $bounds.min < $bounds.max and $bounds.step > 0 and
  .valuePointer == "/variables/riseMs" and
  any($settings.panels[].children[]; .settingId == "riseMs" and .control == "stepSlider")' \
  "$work/title/project.json"

create_project stretch-row-repeater "$work/titles"
create_project morph-text "$work/loop" --inputs "$work/copy.json"
if grep -Eq '^[[:space:]]+tools[[:space:]]' help.txt; then
  "$mont" tools --help
  run_json tools list > /dev/null
  run_json tools show corner-bubble > /dev/null
fi
