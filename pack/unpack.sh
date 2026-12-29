#!/bin/bash
# Unpacks an MSYS2 package, or only some files of it, on Linux or on a Mac. Usage: pack/unpack.sh PACKAGE FOLDER [FILE...]
# It does that with 7-Zip, which it downloads the first time, because tar needs another program for .zst.
set -euo pipefail

package=$1 folder=$2
shift 2
case $(uname -s) in
Darwin) os=mac sum=5ca87677072c59f5602e5c49baa27d4694bacd2259b4e507f0094249d4281480 ;;
*) os=linux-x64 sum=dc99eff5008f1ab79bd7084c68513701547a808a89502bf4133683535ab3c695 ;;
esac
here=$(dirname "$0")
zip7=$here/../build/7zip
"$here/get.sh" "$zip7" "https://github.com/ip7z/7zip/releases/download/26.03/7z2603-$os.tar.xz" "$sum"
[ -x "$zip7/7zz" ] || tar -xJf "$zip7/7z2603-$os.tar.xz" -C "$zip7" 7zz
"$zip7/7zz" x -so -bd "$package" | "$zip7/7zz" x -si -ttar -y -bd -bso0 -o"$folder" "$@"
