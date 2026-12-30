#!/usr/bin/env python3
"""Check that every changed extension has a version above its published one (Python 3.11+).

`submissions/creso.<name>.toml` in cresohq/cresoedit-addons names the commit of this repository
that each published extension was built from. When the files of an extension changed since then,
its version must have gone up as well, or the change could never be published.

    check-versions.py             fail when a version still has to go up
    check-versions.py --list      also list what waits to be published
    check-versions.py --submissions <folder>   read the submissions from a checkout
"""

import argparse
import os
from pathlib import Path
import re
import subprocess
import sys
import tomllib
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parent.parent
SUBMISSIONS = "https://raw.githubusercontent.com/cresohq/cresoedit-addons/main/submissions"
# Crates of this repository that end up in an extension.
SHARED = {"tables": ["crates/creso-workbook"]}
VERSION = re.compile(r"(\d+)\.(\d+)\.(\d+)")


class CheckError(Exception):
    """The check cannot give an answer."""


def git(*args, root=ROOT):
    result = subprocess.run(["git", "-C", str(root), *args], capture_output=True)
    if result.returncode:
        raise CheckError(result.stderr.decode(errors="replace").strip())
    return result.stdout.decode("utf-8")


def version_key(version):
    match = VERSION.fullmatch(version)
    if match is None:
        raise CheckError(f"`{version}` is not a version like 1.2.3")
    return tuple(int(part) for part in match.groups())


def read_submission(ident, folder):
    """The text of the submission of `ident`, or None when it was never published from here."""
    if folder is not None:
        path = folder / f"{ident}.toml"
        return path.read_text(encoding="utf-8") if path.is_file() else None
    try:
        with urllib.request.urlopen(f"{SUBMISSIONS}/{ident}.toml", timeout=20) as response:
            return response.read().decode("utf-8")
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise


def changed_since(commit, name, root):
    """Files of the extension that differ from `commit`; texts for readers do not count."""
    paths = ["--", f"extensions/{name}", *SHARED.get(name, []), ":(exclude)*.md"]
    listed = git("diff", "--name-only", commit, *paths, root=root)
    listed += git("ls-files", "--others", "--exclude-standard", *paths, root=root)
    return sorted(set(listed.split()))


def programs(name, lock, manifests, workspace):
    """What `Cargo.lock` and the release profile put into an extension: crates and versions.

    `manifests` maps crates of this repository to their Cargo.toml. Crates only their tests use do
    not count.
    """
    packages = {}
    for package in tomllib.loads(lock)["package"]:
        packages.setdefault(package["name"], []).append(package)
    found, queue = set(), [f"creso-{name}"]
    while queue:
        wanted = queue.pop().split(" ")
        for package in packages.get(wanted[0], []):
            if len(wanted) > 1 and package["version"] != wanted[1]:
                continue
            key = (package["name"], package["version"], package.get("checksum"))
            if key in found:
                continue
            found.add(key)
            tests = set()
            if package["name"] in manifests:
                manifest = tomllib.loads(manifests[package["name"]])
                used = set(manifest.get("dependencies", {})) | set(manifest.get("build-dependencies", {}))
                for target in manifest.get("target", {}).values():
                    used |= set(target.get("dependencies", {}))
                tests = set(manifest.get("dev-dependencies", {})) - used
            queue += [item for item in package.get("dependencies", []) if item.split(" ")[0] not in tests]
    crates = {(crate, version, checksum) for crate, version, checksum in found if crate not in manifests}
    return crates, tomllib.loads(workspace).get("profile", {}).get("release")


def changed_programs(commit, name, root):
    """Crates that differ from `commit`, or the release profile, as readable names."""
    local = {f"creso-{name}": f"extensions/{name}/Cargo.toml"}
    local |= {Path(path).name: f"{path}/Cargo.toml" for path in SHARED.get(name, [])}

    def read(at):
        return programs(name, at("Cargo.lock"), {crate: at(path) for crate, path in local.items()}, at("Cargo.toml"))
    before, profile_before = read(lambda path: git("show", f"{commit}:{path}", root=root))
    after, profile_after = read(lambda path: (root / path).read_text(encoding="utf-8"))
    changed = sorted({f"The crate {crate}" for crate, _, _ in before ^ after})
    if profile_before != profile_after:
        changed.append("[profile.release]")
    return changed


def check(name, submission, root=ROOT):
    """Returns (what waits to be published or None, error or None)."""
    folder = root / "extensions" / name
    version = tomllib.loads((folder / "extension.toml").read_text(encoding="utf-8"))["version"]
    cargo = tomllib.loads((folder / "Cargo.toml").read_text(encoding="utf-8"))["package"]["version"]
    if cargo != version:
        return None, f"{name}: Cargo.toml has version {cargo}, extension.toml {version}"
    if submission is None:
        return f"{name}: unpublished → {version}", None
    commit = tomllib.loads(submission)["commit"]
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise CheckError(f"{name}: the submission has no full commit")
    published = tomllib.loads(git("show", f"{commit}:extensions/{name}/extension.toml", root=root))["version"]
    if version_key(version) > version_key(published):
        return f"{name}: {published} → {version}", None
    if version_key(version) < version_key(published):
        return None, f"{name}: version {version} is below the published {published}"
    changed = changed_since(commit, name, root) or changed_programs(commit, name, root)
    if changed:
        return None, (
            f"{name}: {changed[0]} changed since {published} was published. "
            "Raise the version in extension.toml and Cargo.toml."
        )
    return None, None


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--list", action="store_true", help="also list what waits to be published")
    parser.add_argument("--submissions", type=Path, help="submissions folder of a cresoedit-addons checkout")
    args = parser.parse_args()
    failed = False
    for manifest in sorted((ROOT / "extensions").glob("*/extension.toml")):
        name = manifest.parent.name
        ident = tomllib.loads(manifest.read_text(encoding="utf-8"))["id"]
        try:
            submission = read_submission(ident, args.submissions)
        except (urllib.error.URLError, TimeoutError) as error:
            message = f"Cannot read the published versions: {error}"
            if os.environ.get("CI"):
                raise CheckError(message) from error
            print(f"WARNING: {message}. Skipping this check.", file=sys.stderr)
            return 0
        waiting, error = check(name, submission)
        if waiting and args.list:
            print(waiting)
        if error:
            print(f"ERROR: {error}", file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except CheckError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(2)
