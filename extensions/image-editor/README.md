# Image Editor

Install **Image Editor** under **Extensions** (search for `image`). To try a build of your own,
run `./scripts/package.sh image-editor`, then choose the ZIP from `target/packages` under
**Extensions → Install Trusted Native ZIP…**. PNG and JPEG files keep opening in the built-in
viewer; its toolbar then shows **Edit in Image Editor**, and **Open With → Image Editor** in the
Explorer and tab menus opens the same tab. Scroll and zoom as in any canvas tab.

- **Crop** shows a frame around the whole image: drag its edges or corners inward and press
  Enter or **Apply Crop**. Escape or **Cancel** leaves without cropping.
- **Rotate Left**, **Rotate Right**, **Flip Horizontal** and **Flip Vertical** apply at once.
- **Annotate**: choose an arrow, rectangle, or circle and a color, then drag to add each shape.
- **Resize & Compress…** asks for the size as a percentage and, for JPEG, the quality. At 100 %
  only the encoding changes, and saving fails when the file would not get smaller. PNG files use
  lossless compression. The status bar shows both file sizes after saving.
- ⌘Z and ⇧⌘Z undo and redo every edit. ⌘S saves the file; **Save As…** writes a copy in the
  same format and continues in it. Both keep the image's color profile, and a copy gets normal
  file permissions.

Refreshing or changing other extensions keeps unsaved edits. After an update of Image Editor, a
crash, or turning it off and on, the tab keeps its edits and offers to restore them when
**Settings → Editor → Extension editors → Recover unsaved edits** is on (it applies to tabs opened
after turning it on).

Image Editor 2.0 is a regular extension with a [canvas editor](https://github.com/cresohq/cresoedit/blob/main/docs/extension-api.md#canvas-editors).
Version 1.0 used the retired `image-tool` kind; CresoEdit reports it as replaced by a newer
version, and CresoEdit 3.0 keeps installing 1.0 (see [the catalog lists](https://github.com/cresohq/cresoedit/blob/main/docs/extension-catalog.md#catalog-schema)).
