#!/usr/bin/env bash
# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

set -euo pipefail

root_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." >/dev/null && pwd)

export GIT_DIR="$root_dir/.git"
export GIT_WORK_TREE="$root_dir"

# find all files that are not lf
mapfile -d '' files < <(
    git grep -I --null --files-with-matches --no-color \
    --perl-regexp '\r' -- ':/')

if (( ${#files[@]} == 0 )); then
    echo "all files are lf"
    exit 0
fi

# output detected non-lf files
printf '%s\n' "${files[@]}"

# if we have any local lf files, ask to confirm conversions
read -r -p "Convert these ${#files[@]} file(s)? [y/N] " rsp
if [[ ! "$rsp" =~ ^[Yy]$ ]]; then
    exit 0
fi

# convert the files to lf
(cd -- "$root_dir" && dos2unix -- "${files[@]}")
