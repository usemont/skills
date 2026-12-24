#!/usr/bin/env bash
set -euo pipefail

deps=$(mktemp -d)
trap 'rm -rf "$deps"' EXIT
if command -v uv >/dev/null; then
  install=(uv --no-config pip install --python "$(command -v python3)")
else
  install=(python3 -Im pip --isolated install --disable-pip-version-check)
fi
cat > "$deps/requirements.txt" <<'REQUIREMENTS'
github-slugger==0.0.3 --hash=sha256:2d531ff0e439762900bf0ec3be10771b1d3635a6d4486113f1352fa19c091a91
jschon==0.11.1 --hash=sha256:2350e8b6747b17358022960f91208bea70de448b914827af3184d30e20500f0f
markdown-it-py==4.4.0 --hash=sha256:54aabf22be5c222fb6267aa11bed4c616658c7cee1ba0dc9bd87a1e3258395ad
mdurl==0.1.2 --hash=sha256:84008a41e51615a49fc9966191ff91509e3c40b939176e643fd50a5c2196b8f8
rfc3986==2.0.0 --hash=sha256:50b1502b60e289cb37883f3dfd34532b8873c7de9f49bb546641ce9cbd256ebd
ruamel.yaml==0.19.1 --hash=sha256:27592957fedf6e0b62f281e96effd28043345e0e66001f97683aa9a40c667c93
REQUIREMENTS
"${install[@]}" --target "$deps" --only-binary=:all: --require-hashes -r "$deps/requirements.txt"

export PYTHONPATH="$deps"
python3 -BS ci/test_validate.py
python3 -BS ci/test_release.py
python3 -BS ci/validate.py
