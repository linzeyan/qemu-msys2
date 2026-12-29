#!/bin/bash
# Downloads QEMU for Windows from MSYS2 and packs the files of it that are in dlls.txt, on Linux or on a Mac. Usage: pack/qemu.sh OUT.zip
# For another QEMU, change the version in ../qemu.sha256 and run pack/dlls.py. This then tells the new SHA-256 for that file.
set -euo pipefail

out=$1
cd "$(dirname "$0")/.."
read -r out_sum _ <qemu.sha256

mkdir -p "$(dirname "$out")"
temp=$(mktemp -d)
trap 'rm -rf "$temp"' EXIT

while IFS=$'\t' read -r sum package _ _ _ files; do
  pack/get.sh build/packages "https://repo.msys2.org/mingw/clang64/$package" "$sum"
  pack/unpack.sh "build/packages/$package" "$temp" $(printf 'clang64/%s ' $files)
done < <(sed '/^#/d' pack/dlls.txt)
# Another version of Go may compress differently.
GOTOOLCHAIN=go1.27.5 go run ./pack "$temp/clang64" "$out.part"
echo "$out_sum  $out.part" | shasum -a 256 --check >/dev/null || { echo "$out.part should have the SHA-256 $out_sum but has $(shasum -a 256 <"$out.part")" >&2; exit 1; }
mv "$out.part" "$out"
