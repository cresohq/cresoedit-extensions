#!/usr/bin/env python3
"""Tests of check-versions.py on a small repository."""

from pathlib import Path
import runpy
import subprocess
import tempfile
import unittest

SCRIPT = runpy.run_path(str(Path(__file__).with_name("check-versions.py")))


class CheckVersions(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.git("init", "-q")
        self.write("1.0.0")
        self.file("crates/creso-workbook/src/lib.rs", "// one\n")
        self.file("crates/creso-workbook/Cargo.toml", '[dependencies]\nzip = "9"\n[dev-dependencies]\nproptest = "1"\n')
        self.file("Cargo.toml", "[profile.release]\nlto = true\n")
        self.lock()
        self.published = f'commit = "{self.commit()}"\n'

    def git(self, *args):
        identity = ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false"]
        return subprocess.run(["git", "-C", self.root, *identity, *args], check=True, capture_output=True, text=True).stdout

    def file(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def write(self, version, cargo=None):
        self.file("extensions/tables/extension.toml", f'id = "creso.tables"\nversion = "{version}"\n')
        self.file("extensions/tables/Cargo.toml", f'[package]\nversion = "{cargo or version}"\n')

    def lock(self, **versions):
        crates = {"zip": "9.0.0", "crc32": "1.0.0", "proptest": "1.0.0", "ureq": "3.0.0"} | versions
        needs = {"creso-tables": ["creso-workbook"], "creso-workbook": ["zip", "proptest"], "zip": ["crc32"]}
        everything = {"creso-tables": "1.0.0", "creso-workbook": "0.1.0"} | crates
        self.file("Cargo.lock", "".join(
            f'[[package]]\nname = "{name}"\nversion = "{version}"\ndependencies = {needs.get(name, [])}\n\n'
            for name, version in everything.items()
        ))

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "change")
        return self.git("rev-parse", "HEAD").strip()

    def check(self, submission=None):
        return SCRIPT["check"]("tables", submission or self.published, self.root)

    def test_nothing_changed(self):
        self.assertEqual(self.check(), (None, None))

    def test_texts_for_readers_need_no_version(self):
        self.file("extensions/tables/README.md", "New\n")
        self.assertEqual(self.check(), (None, None))

    def test_changes_need_a_higher_version(self):
        for name in ("extensions/tables/src/main.rs", "crates/creso-workbook/src/lib.rs"):
            with self.subTest(name):
                self.file(name, "// two\n")
                self.assertIn(f"{name} changed since 1.0.0", self.check()[1])
                self.commit()
                self.assertIn(f"{name} changed since 1.0.0", self.check()[1])
                self.git("reset", "-q", "--hard", "HEAD~1")

    def test_new_crates_inside_need_a_higher_version(self):
        self.lock(crc32="1.0.1")
        self.assertIn("The crate crc32 changed", self.check()[1])
        self.lock(proptest="1.1.0", ureq="3.1.0")
        self.assertEqual(self.check(), (None, None), "tests and other extensions use these")
        self.file("Cargo.toml", "[profile.release]\nlto = false\n")
        self.assertIn("[profile.release] changed", self.check()[1])

    def test_a_higher_version_waits_to_be_published(self):
        self.file("extensions/tables/src/main.rs", "// two\n")
        self.write("1.0.10")
        self.assertEqual(self.check(), ("tables: 1.0.0 → 1.0.10", None))

    def test_versions_must_agree_and_never_fall(self):
        self.write("1.1.0", cargo="1.0.0")
        self.assertIn("Cargo.toml has version 1.0.0", self.check()[1])
        self.write("0.9.0")
        self.assertIn("below the published", self.check()[1])

    def test_unpublished(self):
        self.assertEqual(SCRIPT["check"]("tables", None, self.root)[0], "tables: unpublished → 1.0.0")

    def test_an_unknown_commit_is_an_error(self):
        with self.assertRaises(SCRIPT["CheckError"]):
            self.check(f'commit = "{"0" * 40}"\n')


if __name__ == "__main__":
    unittest.main()
