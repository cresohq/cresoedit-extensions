# Joplin

Install **Joplin** under **Extensions**, then open the Joplin icon in the sidebar. In Joplin Desktop, enable the Web Clipper service. Copy the authorization token from the Web Clipper settings into the Joplin panel in CresoEdit and click **Connect**. A token you entered for an earlier version keeps working.

Joplin is a regular `extension` with a document sidebar ([manifest](extension.toml)). To try a build of your own, run `./scripts/package.sh joplin` and choose the ZIP from `target/packages` under **Extensions → Install Trusted Native ZIP…**. Only install code you trust. Installed 1.0.0 packages, which used a document-provider format of their own, are listed as retired and stay on disk until you update or remove them.

Pick a notebook or enter a search query and press Enter. Clicking a note opens its text as an editor tab. Saving follows the IDE setting **Instant autosave** (otherwise `⌘S`). Joplin Desktop must be running and handles sync. If the note text changed in Joplin since you opened it, CresoEdit reports a conflict and keeps your local edits in the tab.

Use **New Notebook** and each entry's **⋯** menu to [organize notes and notebooks](https://github.com/cresohq/cresoedit/blob/main/docs/user/extensions.md#organizing-joplin-notes).
