---
title: Markdown and HTML to PDF in VS Code with live preview
description: Export Markdown with TeX math or HTML with print CSS from VS Code. Preview unsaved changes, choose paper size and save a PDF offline with Fullbleed.
---

# Export a PDF from VS Code

Open your source on one side and the printed page on the other. The
Fullbleed extension follows unsaved edits. **Save PDF…** writes the PDF
you previewed.

[Download the VSIX](https://github.com/fullbleed-engine/fullbleed-node/releases/download/vscode-v0.3.0/fullbleed-markdown-pdf.vsix){ .md-button .md-button--primary }
[See a worksheet PDF](https://github.com/fullbleed-engine/fullbleed-node/releases/download/vscode-v0.3.0/physics.pdf){ .md-button }
[Try it in your browser](https://fullbleed-engine.github.io/fullbleed-node/#math){ .md-button }

## Install the extension

1. Download Fullbleed 0.3.0 above. Review the [release notes](https://github.com/fullbleed-engine/fullbleed-node/releases/tag/vscode-v0.3.0)
   and [checksums](https://github.com/fullbleed-engine/fullbleed-node/releases/download/vscode-v0.3.0/SHA256SUMS.txt).
2. In desktop VS Code 1.101 or newer, open **Extensions**. From the
   **…** menu, choose **Install from VSIX…** and select
   `fullbleed-markdown-pdf.vsix`.
3. Open the Command Palette with `Ctrl+Shift+P` or `Cmd+Shift+P` on
   macOS. Type `Fullbleed` to see the samples.

If you have the VS Code command on your path, you can also install from
the folder containing your download.

```sh
code --install-extension ./fullbleed-markdown-pdf.vsix
```

The package includes the engine, fonts and equation converter. In a local
workspace you can print offline without installing Node.js or TeX. In a
remote workspace the extension can run on the remote host.

## Print Markdown with TeX equations

Run **Fullbleed: Try the TeX PDF Sample** to open an editable pendulum
experiment. Change `\frac{L}{g}` to `\frac{2L}{g}` in the first display
equation. Check the numerator in the preview, then undo the edit to match
the original experiment. Choose **Save PDF…**.

[![VS Code preview controls set to Field, A4 and TeX math above a one-page pendulum worksheet.](https://github.com/fullbleed-engine/fullbleed-node/releases/download/vscode-v0.3.0/math-preview-light.png){ width="430" }](https://github.com/fullbleed-engine/fullbleed-node/releases/download/vscode-v0.3.0/physics.pdf)

[Worksheet source](https://github.com/fullbleed-engine/fullbleed-node/releases/download/vscode-v0.3.0/physics.md) · [Dark preview](https://github.com/fullbleed-engine/fullbleed-node/releases/download/vscode-v0.3.0/math-preview-dark.png) · [Print from Node.js](markdown-pdf.md#print-tex-from-the-terminal)

To try a shorter example, paste this into a Markdown editor. Run
**Fullbleed: Preview Markdown as PDF** and select **TeX math**.

```markdown
# Time a swing

Time ten swings of a pendulum. If the total time is $t$, one swing takes

$$
T = \frac{t}{10}
$$

For example, 20.1 seconds for ten swings gives 2.01 seconds per swing.
```

Use `$...$` inline, put `$$` on separate lines for a display equation, or
use a fenced block marked `math`. Keep code in backticks and escape a
literal dollar sign as `\$`. The converter supports common TeX and AMS
expressions. Each file can contain up to 80 equations of up to 1,024
characters each.

Equations print as vector outlines. Keep the Markdown for copying
formulas. Explain important results in words for readers who use
assistive technology.

## Set your Markdown defaults

Use the preview controls to change one document. To use math and US Letter
for new previews and direct exports, add these entries to your VS Code
`settings.json`.

```json
{
  "fullbleed.math": true,
  "fullbleed.paper": "Letter",
  "fullbleed.theme": "studio",
  "fullbleed.printCss": "h2 { color: #23568a }"
}
```

The default for `fullbleed.math` is `false`. **Fullbleed: Export Markdown to PDF…**
uses the current preview for that document when one is open. Otherwise it
uses your settings. Restricted Mode ignores `fullbleed.printCss`.

Compare the same [field guide source](https://github.com/fullbleed-engine/fullbleed-node/releases/download/vscode-v0.3.0/field-guide.md) in
[Field](https://github.com/fullbleed-engine/fullbleed-node/releases/download/vscode-v0.3.0/field.pdf), [Studio](https://github.com/fullbleed-engine/fullbleed-node/releases/download/vscode-v0.3.0/studio.pdf) and [Ink](https://github.com/fullbleed-engine/fullbleed-node/releases/download/vscode-v0.3.0/ink.pdf).
Choose **Fit page** to check the whole sheet. Focus the preview and use
Page Up or Page Down to inspect longer documents.

## Preview HTML and CSS together

Run **Fullbleed: Try the HTML PDF Sample**. The ticket opens in two
editors. Change **After Hours** to **Moonlight** in the HTML, then replace
`#ffb38d` with `#ffdb75` in the CSS. Watch the title and ticket stub change
before saving.

[![After Hours aquarium ticket with a peach stub in the HTML preview.](https://github.com/fullbleed-engine/fullbleed-node/releases/download/vscode-v0.3.0/ticket-preview-dark.png){ width="560" }](https://github.com/fullbleed-engine/fullbleed-node/releases/download/vscode-v0.3.0/ticket.pdf)

[Original PDF](https://github.com/fullbleed-engine/fullbleed-node/releases/download/vscode-v0.3.0/ticket.pdf) · [Edited PDF](https://github.com/fullbleed-engine/fullbleed-node/releases/download/vscode-v0.3.0/moonlight.pdf) ·
[Start with an editable playground link](playground-walkthrough.md#edit-the-ticket-in-vs-code)

For your own HTML, run **Fullbleed: Preview HTML as PDF**. Choose **+ CSS**
to follow an open stylesheet or select a CSS file. Use `@page` to set
paper size and margins. The renderer lays out static HTML and CSS. It
doesn't run JavaScript or fetch external stylesheets.

## Fix a preview

| Symptom | What to check |
| --- | --- |
| TeX appears as text | Check **TeX math** in a Markdown preview. Use paired delimiters outside code spans. |
| The preview reports an equation number | Correct the expression or split a long formula into smaller display blocks. Wait for **PDF ready** before saving. |
| A picture prints as text | Choose **+ Images**. For `![Sales](charts/sales.png)` in a saved file, select the matching local file. In an unsaved tab use just `sales.png`. |
| A character is missing | Choose **+ Body font** and select a TTF or OTF that includes it. |
| The export exceeds a limit | Use up to 50 pages, 200 KiB of source and 32 KiB of extra CSS. Selected files can total 20 MiB, including up to 12 images. |

For longer automated runs, [print Markdown from the terminal](markdown-pdf.md#print-a-readme-from-the-terminal)
or [generate PDFs in Node.js](../getting-started/node.md).
