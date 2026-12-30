# Creso Tables

Install **Creso Tables** under **Extensions** (search for `tables`). To try a build of your own,
run `./scripts/package.sh tables` and choose the ZIP from `target/packages` under
**Extensions → Install Trusted Native ZIP…** ([manifest](extension.toml)).
Only install code you trust. CresoEdit marks local manifest-only test packages as
retired and keeps them on disk until you remove or replace them.

Local CSV and TSV files (`.csv`, `.tsv`, `.tab`) open in a grid. Use **Edit as Text** and
**Show as Table** or the **Toggle Extension Editor / Text** command to switch views.
Both views use the [same text buffer and undo history](https://github.com/cresohq/cresoedit/blob/main/docs/extension-api.md#text-buffer-editors).
Without the extension these files open as text.

- Press Enter or F2 to edit a cell, type to replace it, or use Delete to clear the selection.
  Arrow keys move the cursor and Shift extends a selection. Copy, cut and paste work on blocks.
- Change the detected delimiter or header in the toolbar. Add or remove rows and columns,
  sort by the active column, filter rows or use Find to search visible cells.
  Values such as `007` and `=A1` stay as written.
- In wide files, switch between groups of 256 columns with the toolbar or Tab.
  Find searches across groups. Use the text editor for edits larger than the 4 MiB
  message limit. Paste or edit as text for multiline values or fields
  longer than 1024 bytes. Switching back to the grid resets the filter and cursor.

Local Excel workbooks (`.xlsx`, `.xlsm`) open in the workbook editor. Select a sheet
in the toolbar. For more than five sheets, click the sheet name and enter a number or name.
Use **Go to** for a cell address, including columns beyond the current 256-column page.
The grid shows saved formula results. The status line and edit field show the formula.

Enter numbers, `TRUE` or `FALSE`, dates (`2026-12-13`), or formulas (`=…`). Start with
`'` to keep text as written. The toolbar sets bold, italic and underline, sorts rows,
inserts a row and filters. Undo and redo follow changes across sheets.

Save preserves untouched parts including macros. Excel recalculates formulas when
it opens the saved workbook. Edits that could break references are refused with a reason.
Protected sheets, Strict Open XML workbooks and legacy `.xls` files are read-only.
If another program changes a workbook on disk, use **Save As** to keep both versions
or save again to replace that version.
