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
# Only read the motion skill's JSON inputs, never its shell or TSX examples.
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

create_project stretch-row-repeater "$work/titles"
create_project morph-text "$work/loop" --inputs "$work/copy.json"
if grep -Eq '^[[:space:]]+tools[[:space:]]' help.txt; then
  "$mont" tools --help
  run_json tools list > /dev/null
  run_json tools show corner-bubble > /dev/null
fi
