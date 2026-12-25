#!/bin/bash
# add.sh FOLDER [PS2IMPORT.cpp]: puts into a port's folder what makes the game's files from the player's disc: disc.sh,
# ps2disc and, for a game that needs them converted, its ps2import. The ports' pack.sh call it.
# CXX: the compiler (default aarch64-linux-gnu-g++; on an aarch64 machine g++ or clang++)
set -e
here=$(cd "$(dirname "$0")" && pwd)
build() { # without any library of the system
  local from; from=$(realpath "$1")
  $cxx -std=c++17 -O2 -static -s -pthread -DDISC_IMAGE="\"$here/image.h\"" -ffile-prefix-map="$(dirname "$from")=." \
    -ffile-prefix-map="$here=." -o "$2" "$from" "$work"/*.o
  chmod 755 "$2"
}
to=$(realpath "$1") cxx=${CXX:-aarch64-linux-gnu-g++} chdr=$here/libchdr lzma=$here/libchdr/deps/lzma-26.02
work=$(mktemp -d); trap 'rm -r "$work"' EXIT
options=(-O2 -w "-I$chdr/include" "-I$lzma/include" -DWANT_RAW_DATA_SECTOR=1 -DWANT_SUBCODE=1 -DVERIFY_BLOCK_CRC=1 "-ffile-prefix-map=$here=.")
case $($cxx -dumpmachine) in
  aarch64*) $cxx -c -o "$work/lzma.o" "$lzma/Asm/arm64/LzmaDecOpt.S"; options+=(-DZ7_LZMA_DEC_OPT) ;; # twice as fast
esac
$cxx -x c "${options[@]}" -c -o "$work/chdr.o" "$chdr/unity.c"
cp "$here/disc.sh" "$to/"
mkdir -p "$to/licenses"
{ cat "$chdr/LICENSE.txt"; printf '\n==== LZMA ====\n'; cat "$lzma/LICENSE"; printf '\n==== miniz, Zstandard, dr_flac ====\n'; cat "$chdr/OTHERS.txt"; } > "$to/licenses/libchdr.txt"
build "$here/ps2disc.cpp" "$to/ps2disc"
[ -z "$2" ] || build "$2" "$to/ps2import"
