#!/usr/bin/env bash
# All checks of this repository, the same on every system and in CI.
#
#   ./scripts/check.sh                    everything, with the SDK from crates.io
#   ./scripts/check.sh --sdk <checkout>   with the SDK of a CresoEdit checkout, to try SDK changes
#                                         before they are published
set -euo pipefail
caller="$PWD"
cd "$(dirname "$0")/.."
# shellcheck source=scripts/modern-python.sh
. scripts/modern-python.sh
# shellcheck source=scripts/windows-python.sh
. scripts/windows-python.sh

sdk=()
locked=(--locked)
case "${1:-}" in
    "") ;;
    --sdk)
        path="$(cd "$caller" && cd "${2:?--sdk needs a CresoEdit checkout}/crates/creso-extension-api" && pwd)"
        case "$OSTYPE" in msys* | cygwin*) path="$(cygpath -m "$path")" ;; esac
        sdk=(--config "patch.crates-io.creso-extension-api.path=\"$path\"")
        # The other SDK gets into Cargo.lock for the time of the check only.
        locked=()
        saved_lock="$(mktemp)"
        cp Cargo.lock "$saved_lock"
        trap 'cp "$saved_lock" Cargo.lock; rm -f "$saved_lock"' EXIT
        # Cargo ignores a patch whose version does not fit, so make sure that it is used.
        cargo "${sdk[@]}" update --package creso-extension-api
        if ! cargo "${sdk[@]}" tree --package creso-hex-editor --depth 1 | tr '\\' '/' | grep -qF "crates/creso-extension-api"; then
            echo "The extensions do not accept the SDK in $path. Raise \`creso-extension-api\` in Cargo.toml." >&2
            exit 1
        fi
        ;;
    *)
        echo "usage: $0 [--sdk <CresoEdit checkout>]" >&2
        exit 2
        ;;
esac
run() { cargo ${sdk[@]+"${sdk[@]}"} "$@"; }

echo "==> Checking sources and versions"
python3 -I scripts/check-sources.py
python3 -I scripts/test-check-versions.py
python3 -I scripts/check-versions.py
cargo fmt --all -- --check

echo "==> Running Clippy"
run clippy ${locked[@]+"${locked[@]}"} --workspace --all-targets -- -D warnings

echo "==> Checking Rust documentation"
RUSTDOCFLAGS="-D warnings" run doc ${locked[@]+"${locked[@]}"} --workspace --no-deps --document-private-items

echo "==> Running tests"
run test ${locked[@]+"${locked[@]}"} --workspace

echo "==> Checking dependencies"
if [ "${#sdk[@]}" -gt 0 ]; then
    echo "NOTE: Skipped with another SDK, because Cargo.lock names the published one."
elif command -v cargo-deny >/dev/null 2>&1; then
    cargo deny --locked --log-level error check -D unmatched-skip -D unnecessary-skip
elif [ -n "${CI:-}" ]; then
    echo "NOTE: cargo-deny has a CI job of its own."
else
    echo "WARNING: cargo-deny is missing (cargo install --locked cargo-deny --version 0.22.2). Skipping." >&2
fi

echo "CHECKS PASSED."
