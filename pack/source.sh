#!/bin/bash
# Puts the source code of what pack/qemu.sh packs in a folder, for the release: about 1 GB. Usage: pack/source.sh FOLDER
# What was downloaded stays in build/source, so it can be started again. README.md says where it comes from.
set -euo pipefail

mkdir -p "$1"
out=$(cd "$1" && pwd)
cd "$(dirname "$0")/.."
read -r _ name <qemu.sha256
release=${name%-windows-amd64.zip}

sources=()
while read -r sum file; do
  pack/get.sh build/source "https://repo.msys2.org/mingw/sources/$file" "$sum"
  sources+=("$file")
done < <(awk -F'\t' '!/^#/ && !seen[$4]++ {print $3, $4}' pack/dlls.txt)
tar -cf "$out/$release-source.tar" -C build/source "${sources[@]}"
cp pack/dlls.txt "$out/$release-dlls.txt"
ls -l "$out"
