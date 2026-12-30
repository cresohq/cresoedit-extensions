#!/usr/bin/env python3
"""Source rules that the compiler does not check: file sizes and forbidden shortcuts."""

from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
MAX_LINES = 800
MAX_INLINE_TESTS = 100
FORBIDDEN = {
    "`#[allow(…)]`: use `#[expect(…, reason = …)]`": re.compile(r"#!?\[allow\("),
    "a print macro: stdout belongs to the protocol": re.compile(r"^\s*e?print(ln)?\s*!"),
}
INLINE_TESTS = re.compile(r"^#\[cfg\(test\)\]\n(?:#\[.*\n)*mod \w+ \{\n(.*?)^\}", re.MULTILINE | re.DOTALL)


def problems(name, text):
    lines = text.splitlines()
    if len(lines) > MAX_LINES:
        yield f"{name} has {len(lines)} lines (at most {MAX_LINES}). Split it into modules."
    for match in INLINE_TESTS.finditer(text):
        size = match.group(1).count("\n")
        if size > MAX_INLINE_TESTS:
            yield f"{name} has {size} lines of inline tests (at most {MAX_INLINE_TESTS}). Move them to tests.rs."
    for number, line in enumerate(lines, 1):
        for label, pattern in FORBIDDEN.items():
            if pattern.search(line):
                yield f"{name}:{number} uses {label}."


def main():
    found = [
        problem
        for folder in ("crates", "extensions")
        for path in sorted((ROOT / folder).rglob("*.rs"))
        for problem in problems(path.relative_to(ROOT).as_posix(), path.read_text(encoding="utf-8"))
    ]
    for problem in found:
        print(f"ERROR: {problem}", file=sys.stderr)
    return int(bool(found))


if __name__ == "__main__":
    sys.exit(main())
