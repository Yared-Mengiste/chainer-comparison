#!/bin/sh
# Use each chainer's pinned MeTTa host. A system SWI also works.
set -eu
root=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
prefix="$root/.runtime/usr"
if [ -x "$prefix/bin/swipl" ]; then
    export PATH="$prefix/bin:$PATH"
    export SWI_HOME_DIR="$prefix/lib/swi-prolog"
    export LD_LIBRARY_PATH="$SWI_HOME_DIR/lib/x86_64-linux:$prefix/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
fi
case "$1" in
    patrick) host=patrick ;;
    roman) host=roman-petta ;;
    roman-fork)
        # The host accepts one entry file. Use the fork's documented working directory.
        [ "$#" -eq 2 ] || { echo "roman-fork takes one .metta file" >&2; exit 2; }
        input=$(realpath "$2")
        cd "$root/chainers/roman-fork/pettachainer/metta"
        exec sh "$root/chainers/roman-fork-petta/run.sh" "$input" -s ;;
    *) echo "usage: sh tests/petta.sh {patrick|roman|roman-fork} FILE.metta ..." >&2; exit 2 ;;
esac
shift
exec sh "$root/chainers/$host/run.sh" "$@" -s
