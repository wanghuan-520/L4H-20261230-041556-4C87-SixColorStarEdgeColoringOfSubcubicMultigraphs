#!/bin/sh
set -eu
here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
target="$here/../../targets/proposition/Target.lean"
actual=$(shasum -a 256 "$target" | cut -d' ' -f1)
test "$actual" = 62298fcfec8cb8d076b17d377b19c8e10072177e28c97632ec4460b43d04f4db
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp "$target" "$here/PseudoforestLocal.lean" "$here/TwoCactusLocal.lean" "$here/sharpness/DoublePentagon.lean" "$work"
cd "$work"
export LEAN_PATH="$work${LEAN_PATH:+:$LEAN_PATH}"
for module in Target PseudoforestLocal TwoCactusLocal DoublePentagon
do
    lean --trust=0 -j 1 -DwarningAsError=true -o "$module.olean" "$module.lean"
    leanchecker "$module"
done
