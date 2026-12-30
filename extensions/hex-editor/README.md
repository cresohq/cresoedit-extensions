# Hex Editor

Install **Hex Editor** under **Extensions** (search for `hex`). To try a build of your own, run
`./scripts/package.sh hex-editor`, then choose the ZIP from `target/packages` under
**Extensions → Install Trusted Native ZIP…**. Files that look binary and that no other tab type recognizes
(images, PDFs, and videos keep their own tabs) then open as hex, and **Open With → Hex Editor**
in the Explorer and tab context menus opens any local file that way.

The tab shows offsets, hex bytes, and printable characters side by side. Arrow keys, Page Up and
Page Down, Home and End move the cursor (Shift selects), ⌘↑ and ⌘↓ jump to the start and end,
Tab switches between the hex and text columns, ⌘G goes to an offset (decimal, `0x1F`, or `1Fh`),
and ⌘F searches for hex bytes or text (**Text** and **Aa** in the toolbar switch the query to
text and match case). Typing overwrites bytes; the Insert key or the toolbar button switches to
inserting, and Backspace and Delete remove bytes. ⌘Z and ⌘⇧Z undo and redo, ⌘S saves, and
**Save As…** writes a copy. Bytes you did not change are written back exactly.
If another program rewrites the file in place or appends to it, Hex Editor can no longer
verify the original bytes and blocks overwriting. Choose **Reload…** and confirm **Discard
Edits and Reload** to read the current file, or **Cancel** to keep your edits in memory.

Hex Editor is a regular `extension` with one custom editor (`ui.editors`, `binary = true`): a
native process reads only the rows on screen and keeps edits in a piece list
(`src/hex`), so large files open at once. Without it, opening a binary file shows a
hint in the status bar with a link to it; nothing is installed for you. Local manifest-only test
packages that turned on a hex editor built into CresoEdit are reported as retired until you remove
or replace them.
