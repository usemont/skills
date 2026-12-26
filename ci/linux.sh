#!/usr/bin/env bash
set -euo pipefail

if [[ $# == 2 && $1 == --installed && $2 == /* ]]; then
  exec python3 ci/linux.py "$2"
elif (( $# )); then
  echo "Usage: bash ci/linux.sh [--installed /absolute/path/to/share/mont]" >&2
  exit 2
fi

sudo apt-get update
sudo apt-get install -y --no-upgrade --no-install-recommends ca-certificates curl gpg jq ffmpeg libvulkan1 mesa-vulkan-drivers

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
(
  cd "$tmp"
  repo=https://usemont.github.io/mont-cli/apt
  curl -fsSL --proto '=https' "$repo/mont-archive-keyring.gpg" -o mont.gpg
  echo '7e9adab2f69ebb6c2d293d56ed92a00546e86c1b547274188a2c365b6e561729  mont.gpg' | sha256sum --check
  fingerprint=$(gpg --homedir "$tmp" --batch --with-colons --show-keys mont.gpg | awk -F: '$1 == "fpr" && !seen++ {print $10}')
  if [[ $fingerprint != 0B68A80F5ACD90F631F8BEA961E6F5B061DE5189 ]]; then
    echo 'Unexpected Mont APT signing key; review the official installation instructions.' >&2
    exit 1
  fi

  # Only this signed channel can supply Mont. Use fresh indexes, not a cached
  # candidate or the latest GitHub release (which may be macOS-only).
  echo "deb [signed-by=$tmp/mont.gpg] $repo preview main" > mont.list
  mkdir lists cache
  touch status
  apt=(apt-get -o Dir::Etc::sourcelist="$tmp/mont.list" -o Dir::Etc::sourceparts=-
       -o Dir::State::lists="$tmp/lists" -o Dir::State::status="$tmp/status" -o Dir::Cache="$tmp/cache")
  if ! "${apt[@]}" update --error-on=any || ! "${apt[@]}" download mont; then
    echo 'Cannot fetch the signed Linux preview. Check Mont APT publication, InRelease signature/expiry and package hashes.' >&2
    exit 1
  fi
  version=$(dpkg-deb -f mont_*.deb Version)
  if dpkg --compare-versions "$version" lt '0.1.0~preview.8-1'; then
    echo "Mont APT regressed to $version; expected preview.8 or newer." >&2
    exit 1
  fi
  dpkg-deb -x mont_*.deb package
  cli=${version%-*}
  echo "- checking Mont APT $version"
  [[ $(package/usr/bin/mont --version) == "mont ${cli/\~/-}" ]] || {
    echo "Mont binary version differs from APT package $version" >&2
    exit 1
  }
)
export PATH="$tmp/package/usr/bin:$PATH" XDG_RUNTIME_DIR="$tmp"
python3 ci/linux.py "$tmp/package/usr/share/mont" --live
