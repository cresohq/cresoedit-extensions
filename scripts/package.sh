#!/usr/bin/env bash
# Builds one extension, or all of them, as the ZIP that CresoEdit installs on this machine.
#
# Usage: scripts/package.sh [--sdk <CresoEdit checkout>] <name|all> [output-dir]
#
# The default output is target/packages. --sdk builds with an unreleased SDK.
# Published packages are built by the "Publish Submission" workflow of cresohq/cresoedit-addons, not here.
set -euo pipefail
caller="$PWD"
root="$(cd "$(dirname "$0")/.." && pwd)"
# shellcheck source=scripts/modern-python.sh
. "$root/scripts/modern-python.sh"
# shellcheck source=scripts/windows-python.sh
. "$root/scripts/windows-python.sh"
# shellcheck source=scripts/windows-static-crt.sh
. "$root/scripts/windows-static-crt.sh"
# shellcheck source=scripts/sdk.sh
. "$root/scripts/sdk.sh"
cd "$root"

# The packager comes from a CresoEdit release, like in the template for new extensions.
packager_ref=v5.0.0
packager_sha256=a98774df0581b445118cc25e5b2cacea3a85b6f9205bc8733b93c7093e5f5a27

if [ "${1:-}" = --sdk ]; then
    use_sdk "${2:-}"
    shift 2
fi
if [ "$#" -lt 1 ] || [ "$#" -gt 2 ]; then
    echo "usage: $0 [--sdk <CresoEdit checkout>] <name|all> [output-dir]" >&2
    exit 2
fi
names=("$1")
if [ "$1" = all ]; then
    names=()
    for manifest in "$root"/extensions/*/extension.toml; do
        names+=("$(basename "$(dirname "$manifest")")")
    done
fi
for name in "${names[@]}"; do
    if [ ! -f "$root/extensions/$name/extension.toml" ]; then
        echo "There is no extension \`$name\` in extensions/." >&2
        exit 2
    fi
done

export MACOSX_DEPLOYMENT_TARGET="${MACOSX_DEPLOYMENT_TARGET:-13.0}"
packages=()
for name in "${names[@]}"; do packages+=(--package "creso-$name"); done
run build ${locked[@]+"${locked[@]}"} --release "${packages[@]}"

target="$(run metadata --no-deps --format-version 1 \
    | python3 -I -c 'import json, sys; sys.stdout.write(json.load(sys.stdin)["target_directory"])')"
output="${2:-$target/packages}"
case "$output" in /* | [A-Za-z]:*) ;; *) output="$caller/$output" ;; esac

sha256_of() { python3 -I -c 'import hashlib, sys; print(hashlib.sha256(open(sys.argv[1], "rb").read()).hexdigest())' "$1" | tr -d '\r'; }
packager="$target/package-addon-$packager_ref.py"
if [ ! -f "$packager" ] || [ "$(sha256_of "$packager")" != "$packager_sha256" ]; then
    curl -fsSL --retry 3 -o "$packager.part" \
        "https://raw.githubusercontent.com/cresohq/cresoedit/$packager_ref/scripts/package-addon.py"
    if [ "$(sha256_of "$packager.part")" != "$packager_sha256" ]; then
        echo "The packager of CresoEdit $packager_ref does not have the expected checksum." >&2
        exit 1
    fi
    mv "$packager.part" "$packager"
fi

suffix=""
case "$OSTYPE" in msys* | cygwin*) suffix=.exe ;; esac
for name in "${names[@]}"; do
    folder="$root/extensions/$name"
    archive="$(python3 -I "$packager" "$folder/extension.toml" "$output" \
        --native "$target/release/creso-$name$suffix" | tr -d '\r')"
    echo "$archive"
    # Notices of bundled libraries travel next to the package (PDF Viewer: PDFium).
    if [ -f "$folder/THIRD_PARTY_NOTICES.txt" ]; then
        cp "$folder/THIRD_PARTY_NOTICES.txt" "${archive%.zip}-NOTICES.txt"
    fi
done
