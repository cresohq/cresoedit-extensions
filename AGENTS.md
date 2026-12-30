# AGENTS.md: CresoEdit extensions

Rules for every change in this repository, for people and agents. [README.md](README.md) explains how to build, test, and load an extension.

## Layout
- `extensions/<name>/`: one program per extension, with its `extension.toml`. The package is called `creso-<name>`, its ID `creso.<name>`. The ID never changes: settings, tokens, and recovery data hang on it.
- `crates/creso-workbook/`: Excel workbooks for Tables.
- Other repositories: [`cresoedit`](https://github.com/cresohq/cresoedit) has the editor, the SDK (`crates/creso-extension-api`), and the build and publish scripts. [`cresoedit-addons`](https://github.com/cresohq/cresoedit-addons) has the signed catalog and the published packages.

## Only the public SDK
- The only crate of CresoEdit an extension may depend on is `creso-extension-api` from crates.io, with a normal version, in tests too. No path or Git dependency.
- What other developers could use as well belongs into the SDK, not into two extensions.
- **A change that needs a new SDK takes two pull requests, in this order:** the SDK in `cresoedit` (try it here with `./scripts/check.sh --sdk <checkout>`), its release on crates.io, then the extension here with the raised version in `Cargo.toml`. Published extensions must keep working in the CresoEdit versions people have: new SDK features need a fallback or a CresoEdit release first.

## Code
- No `unsafe` (`forbid`). No `.unwrap()`, `.expect()`, `panic!`, `todo!`, `dbg!`, or slice indexing outside tests. No `#[allow]`; an unavoidable exception is `#[expect(lint, reason = "…")]`. Do not weaken the lints in `Cargo.toml`.
- Never print to stdout: it carries the protocol. stderr goes to the log of the extension.
- Do not drop errors silently: show or log the cause, unless going on without the result is correct.
- Never lose user data: save through the SDK's `files` feature, and treat links, permissions, conflicts, and a crash while writing as normal cases.
- An extension that is not in use costs nothing: no timers and no work without a visible view or an open document.
- Files stay at or below 800 lines, inline test modules at or below 100. Larger suites go into a sibling `tests.rs`.
- Changed logic comes with tests that fail without it. Tests of a whole program use the test host of the SDK (feature `testing`).
- It must work on macOS, Linux, and Windows.

## Before you finish
- `./scripts/check.sh` ends with `CHECKS PASSED.`
- A changed extension has a higher version in `extension.toml` **and** `Cargo.toml` (`scripts/check-versions.py` says when). New versions of the crates inside it count as a change, texts such as READMEs do not.
- What users notice is in [CHANGELOG.md](CHANGELOG.md) under **Unreleased**, as `**<Extension> <version>:** …`. If the behavior in [the user guide](https://github.com/cresohq/cresoedit/blob/main/docs/user/extensions.md) changes, that takes a pull request in `cresoedit`.

## Publish a version
Only when the maintainer asked for it.

1. Merge the change with the raised version into `main` and wait until CI is green on all three systems.
2. In `cresoedit-addons`, open a pull request that sets `commit` in `submissions/creso.<name>.toml` to that commit. One pull request per extension.
3. **Check Submission** builds it on all four platforms. Merging the pull request publishes the packages and signs the catalog.
4. Move the changelog entry under a heading with the date.

`python3 scripts/check-versions.py --list` shows what waits to be published. Before a release of CresoEdit, that list has to be empty.

## Git
- Issues of an extension belong here, issues of the editor or the extension system into `cresoedit`. A change in both takes two pull requests that link to each other.
- Commit with the Git identity configured for this repository, with the no-reply address of GitHub. Never invent one and never fall back to the global one.
- No secrets in the repository. It needs none: signing happens in `cresoedit-addons`.
