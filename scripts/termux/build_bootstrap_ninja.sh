#!/bin/sh
# Hosted RafGitTools consumer; Termux owns the controller implementation.
set -eu
export LC_ALL=C
[ "$#" -eq 1 ] || { echo 'usage: sh scripts/termux/build_bootstrap_ninja.sh TERMUX_CHECKOUT' >&2; exit 64; }
root=$(CDPATH= cd -- "$1" && pwd)
pin=5b1abab199e64a05631baebf77d58026545eff4b
[ "$(git -C "$root" rev-parse HEAD)" = "$pin" ] || { echo "BLOCKED: expected Termux candidate $pin" >&2; exit 65; }
# The checkout must be clean across all tracked source and build inputs.
state=$(git -C "$root" status --porcelain --untracked-files=all)
[ -z "$state" ] || { echo 'BLOCKED: dirty Termux checkout' >&2; exit 65; }
# Never allow inherited dry-run / ignore-errors flags to masquerade as a build.
unset MAKEFLAGS MFLAGS GNUMAKEFLAGS MAKEFILES
# Use a fresh ignored build directory to avoid inheriting stale/tampered Ninja outputs.
mkdir -p "$root/build"
work=$(mktemp -d "$root/build/rafgittools-ninja.XXXXXX")
relative=${work#"$root/"}
make -C "$root" -f Makefile.freestanding NINJA_BUILD_DIR="$relative/obj" NINJA_BIN_DIR="$relative/bin" bootstrap-ninja
# Read back the same binaries that were statically verified, without publishing them.
printf 'TERMUX_SOURCE=%s\nOUTPUT_ROOT=%s\n' "$pin" "$work"
for abi in aarch64 arm; do
    f="$work/bin/$abi/raf-bootstrap-ninja"
    [ -s "$f" ] || exit 66
    sha256sum "$f"
done
printf '%s\n' 'STATIC_BUILD_ONLY; DEVICE_RUNTIME=TOKEN_VAZIO; claim_allowed=false'
