# CresoEdit extensions

The extensions made by [CresoEdit](https://github.com/cresohq/cresoedit). They use only what every other developer has: the [extension SDK](https://crates.io/crates/creso-extension-api) from crates.io. Build them, change them, or start your own from one of them.

**Let your coding agent build one.** Paste this prompt into Claude Code, Codex, or another agent and say what the extension should do:

```text
Read https://edit.creso.dev/extension-skill.md and build a CresoEdit extension that …
```

| Extension | What it does | Shows how to build |
| --- | --- | --- |
| [Color Picker](extensions/color-picker) | Swatches and a picker for color literals | a language tool |
| [GitHub Stars](extensions/github-stars) | The star count of the open project in the status bar | a status view that runs `gh` |
| [Hex Editor](extensions/hex-editor) | Opens binary files of any size as hex | a grid editor with saving and recovery |
| [Image Editor](extensions/image-editor) | Crops, rotates, annotates, and resizes PNG and JPEG | a canvas editor |
| [Joplin](extensions/joplin) | Your Joplin notes in the sidebar | a document sidebar with a credential |
| [PDF Viewer](extensions/pdf-viewer) | Reads, searches, highlights, and rearranges PDFs | a canvas editor with a native library |
| [Tables](extensions/tables) | CSV, TSV, and Excel files as a grid | a text buffer editor and a grid editor |

Install them in CresoEdit under **Extensions**. [What each one can do](https://github.com/cresohq/cresoedit/blob/main/docs/user/extensions.md#official-extensions) is in the user guide.

## Build one and load it into CresoEdit

You need [rustup](https://rustup.rs) (it picks the right compiler by itself), Python 3.11 or newer, `curl`, and a C compiler: Xcode Command Line Tools on macOS, `build-essential` or `base-devel` on Linux, Visual Studio Build Tools and Git Bash on Windows. No checkout of CresoEdit is needed.

```sh
git clone https://github.com/cresohq/cresoedit-extensions.git
cd cresoedit-extensions
./scripts/package.sh hex-editor        # or: all
```

In CresoEdit, choose **Extensions → Install Trusted Native ZIP…** and pick the ZIP from `target/packages`. It replaces the installed version; installing the one from the list brings the published version back.

## Test

```sh
cargo test -p creso-hex-editor         # one extension
./scripts/check.sh                     # everything CI checks
```

The first build of PDF Viewer downloads PDFium once and checks its [checksum](extensions/pdf-viewer/README.md#pdfium-build).

To try a change of the SDK before it is on crates.io, pass a checkout of CresoEdit: `./scripts/check.sh --sdk ../cresoedit`, and the same for `package.sh`.

## Write your own extension

- [Developer guide](https://edit.creso.dev/docs/rust-extensions/) and [template](https://github.com/cresohq/cresoedit/tree/main/crates/creso-extension-api/template)
- [SDK on crates.io](https://crates.io/crates/creso-extension-api) and its [examples](https://github.com/cresohq/cresoedit/tree/main/crates/creso-extension-api/examples), under `MIT OR Apache-2.0`
- [Catalog of extensions](https://github.com/cresohq/cresoedit-addons), where you can submit yours

## Problems and changes

Report a problem with one of these extensions [here](https://github.com/cresohq/cresoedit-extensions/issues), and one with CresoEdit or the extension system [there](https://github.com/cresohq/cresoedit/issues). [AGENTS.md](AGENTS.md) has the rules for changes and how a new version is published.

## License

[GPL-3.0-or-later](LICENSE). If you want another license for your own extension, start from the SDK examples or the template. PDF Viewer contains PDFium, whose notices are in [THIRD_PARTY_NOTICES.txt](extensions/pdf-viewer/THIRD_PARTY_NOTICES.txt).

The history before December 30, 2026 comes from `cresohq/cresoedit`. Its commits have only the files of the extensions, so they do not build on their own.
