#!/bin/sh
# Hosted RafGitTools consumer; Termux owns the controller implementation.
set -eu
export LC_ALL=C
[ "$#" -eq 1 ] || { echo 'usage: sh scripts/termux/build_bootstrap_ninja.sh TERMUX_CHECKOUT' >&2; exit 64; }
root=$(CDPATH= cd -- "$1" && pwd)
pin=09c0160cc245fd6c7c2e362480cc7c3f4a2f5b4e
[ "$(git -C "$root" rev-parse HEAD)" = "$pin" ] || { echo "BLOCKED: expected Termux candidate $pin" >&2; exit 65; }
# The checkout must be clean across all tracked source and build inputs.
[ -z "$(git -C "$root" status --porcelain --untracked-files=all)" ] || { echo 'BLOCKED: dirty Termux checkout' >&2; exit 65; }
# Never allow inherited dry-run / ignore-errors flags to masquerade as a build.
unset MAKEFLAGS MFLAGS GNUMAKEFLAGS MAKEFILES
make -C "$root" -f Makefile.freestanding bootstrap-ninja
# Read back the same binaries that were statically verified, without publishing them.
printf 'TERMUX_SOURCE=%s\n' "$pin"
for abi in aarch64 arm; do
    f="$root/bin/freestanding-ninja/$abi/raf-bootstrap-ninja"
    [ -s "$f" ] || exit 66
    sha256sum "$f"
done
printf '%s\n' 'STATIC_BUILD_ONLY; DEVICE_RUNTIME=TOKEN_VAZIO; claim_allowed=false'
