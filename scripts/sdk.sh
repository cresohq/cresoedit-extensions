# shellcheck shell=bash
# Sourced by check.sh and package.sh, in the root of this repository, with the folder of the caller
# in $caller. `use_sdk <checkout>` builds with the SDK of a CresoEdit checkout; without it, `run`
# is cargo with the SDK from crates.io.
sdk=()
locked=(--locked)
run() { cargo ${sdk[@]+"${sdk[@]}"} "$@"; }

use_sdk() {
    local path
    path="$(cd "$caller" && cd "${1:?--sdk needs a CresoEdit checkout}/crates/creso-extension-api" && pwd)"
    case "$OSTYPE" in msys* | cygwin*) path="$(cygpath -m "$path")" ;; esac
    sdk=(--config "patch.crates-io.creso-extension-api.path=\"$path\"")
    # The other SDK gets into Cargo.lock until the script ends.
    locked=()
    saved_lock="$(mktemp)"
    cp Cargo.lock "$saved_lock"
    trap 'cp "$saved_lock" Cargo.lock; rm -f "$saved_lock"' EXIT
    # Cargo ignores a patch whose version does not fit, so make sure that it is used.
    run update --package creso-extension-api
    if ! run tree --package creso-hex-editor --depth 1 | tr '\\' '/' | grep -F "crates/creso-extension-api" >/dev/null; then
        echo "The extensions do not accept the SDK in $path. Raise \`creso-extension-api\` in Cargo.toml." >&2
        exit 1
    fi
}
