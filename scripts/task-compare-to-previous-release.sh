#!/usr/bin/env bash
# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

set -e

root_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." >/dev/null && pwd)
dist_dir="$root_dir"/dist
mkdir -p "$dist_dir"

# determine latest release archive
RT_API=https://api.github.com/repos/releng-tool/releng-tool/releases/latest

data=$(curl -fsSL "$RT_API")
download_url=$(printf '%s' "$data" | jq -r '
  .assets[]
  | select(.name | startswith("releng_tool-") and endswith(".tar.gz"))
  | .browser_download_url
')

if [ -z "$download_url" ]; then
    echo "(error) failed to query for latest release"
    exit 1
fi

filename="${download_url##*/}"
echo "Latest release package: $filename"

# check if we have a local copy of this release; if not, acquire it
if [ ! -f "$dist_dir/$filename" ]; then
    echo "Downloading.."
    curl -fL# -o "$dist_dir/$filename" "$download_url"
fi

# find all archives in dist/ to compare against each other
archives=("$dist_dir/"*.tar.gz)

if (( ${#archives[@]} < 2 )); then
    echo "(error) need at least two archives in dist/ to compare"
    exit 1
fi

# run the archive comparison
exec tardiff2 "${archives[@]}"
