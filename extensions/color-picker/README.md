# Color Picker

Shows a swatch next to every color literal and opens a picker on a click or with **Edit Color Under Cursor**. The macOS app and the Windows packages ship it; elsewhere, install it under **Extensions** (search for `color`).

It is a regular extension with a color [language tool](https://github.com/cresohq/cresoedit/blob/main/docs/extension-api.md#language-tools). The program reports the color literals of open files and formats picked colors in the literal's notation. CresoEdit draws the swatches and the dialog, then applies the change to the matching document revision.

To try a build of your own, run `./scripts/package.sh color-picker`, then choose the ZIP from `target/packages` under **Extensions → Install Trusted Native ZIP…**.

Its [colors](https://github.com/cresohq/cresoedit/blob/main/crates/creso-extension-api/src/language/colors.rs) travel in language tool reports: RGBA values and UTF-8 byte ranges, and `language.format-color` receives the original literal and the new RGBA value. Installed 1.x packages, which used a color protocol of their own, are listed as retired.
