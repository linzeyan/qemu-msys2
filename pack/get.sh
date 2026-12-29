#!/bin/bash
# Downloads a file and checks it, unless it is there already. Usage: pack/get.sh FOLDER URL SHA256
set -euo pipefail

file=$1/${2##*/}
right() {
  echo "$1  $file" | shasum -a 256 --check >/dev/null 2>&1
}

right "$3" && exit
mkdir -p "$1"
echo "$file"
curl -fL# --retry 3 -o "$file" "$2"
right "$3" || { echo "$file should have the SHA-256 $3 but has $(shasum -a 256 <"$file")" >&2; exit 1; }
