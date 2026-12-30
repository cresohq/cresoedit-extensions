# GitHub Stars

Install **GitHub Stars** under **Extensions** (search for `stars`). To try a build of your own, run
`./scripts/package.sh github-stars`, then choose the ZIP from `target/packages` under
**Extensions → Install Trusted Native ZIP…**. In a project with a GitHub remote, the status bar
then shows a star and the repository's current star count; the tooltip has the exact number, and
a click opens the repository on GitHub (after CresoEdit 4.4.0; older versions show the exact
number in the status bar). The
repository comes from the project's Git remotes, chosen like `gh` does: a default set with
`gh repo set-default` first, then the remotes `upstream`, `github`, and `origin`. HTTPS and SSH
remotes on github.com both work. In an SSH project the remotes are read with `ssh` in batch mode,
so the badge appears only for hosts that accept your key without a prompt.

The count is read with `gh api` (the GitHub CLI must be installed and signed in) when the badge
first appears and about every ten minutes while it is visible. Right-click the status bar and
untick **GitHub Stars** to hide it for the open project; other projects keep their own choice.

GitHub Stars is a regular Rust extension ([source](src/main.rs)): one status view
served over the session protocol. CresoEdit starts its program only while the badge is visible
and stops it when the badge is hidden, the project has no GitHub remote, or the extension is
disabled. Local test packages that enabled the built-in badge are listed as retired
until you install the standalone extension.
