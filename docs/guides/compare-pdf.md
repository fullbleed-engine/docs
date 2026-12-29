---
title: Compare two PDF files online and highlight changes
description: See what moved between two PDF revisions in your browser. Compare pages side by side, highlight changes and download a PDF report. Files stay on your device.
---

# Compare two PDF files

[Open the PDF comparison tool](https://fullbleed-engine.github.io/fullbleed-node/compare/){ .md-button .md-button--primary }
[Get the source project](https://fullbleed-engine.github.io/fullbleed-node/compare/compare-project.zip){ .md-button }

Compare two exports of a report, check a new print stylesheet against
the approved PDF, or try the example estimate. The comparison runs in
your browser. The site serves the application, fonts and example files.
It does not upload your documents.

## Find the change

1. Choose the **Original** and **Revision** PDFs or drop them on their respective cards.
2. Select a page in the results. **Changes** highlights pixels that differ. **Side by side** shows both originals in color. Drag the divider in **Wipe** to check alignment.
3. Choose **Download report** to save a PDF with page results and annotated previews of changed pages. Use **JSON** for page dimensions, pixel counts and change locations.
4. Choose **Clear** to remove the loaded documents and results from the tool.

In the example, the print run increases from **120** to **180** copies.
Inspect the amount on the first page, then compare the delivery date on
the third. Page two stays the same.

[Original estimate](https://fullbleed-engine.github.io/fullbleed-node/compare/original.pdf) ·
[Revised estimate](https://fullbleed-engine.github.io/fullbleed-node/compare/revision.pdf)

## Compare an HTML template with an existing PDF

Choose the approved PDF as the original and select **Edit HTML**.
Paste your document and print CSS. Fullbleed renders the revision locally.
Change the example quantity or a CSS rule and select **Render revision**.
Download the revision and compare it with the original in the same tab.

The editor accepts static markup and uses the bundled fonts. Use
[self-contained images](browser-pdf.md) and keep external resources
out of the template. If your application depends on JavaScript or custom
assets, render it in your usual environment and compare the two finished PDFs.

## Read the results

The tool pairs pages by number, aligns their top left corners and uses
[PDF.js](https://mozilla.github.io/pdf.js/examples/) to paint each visible
page on white at 108 dpi. It counts pixels where any red, green or blue
channel differs by more than the chosen tolerance. Nearby pixels are grouped
into areas to help you find edits. A single word can produce several areas.
The count of areas is not a count of words or edits.

A page size change is reported separately. A blank page added to the end
also counts as a change. An insertion in the middle can make every
subsequent pair look different. Inspect the page numbers before drawing
conclusions.

- Each file can contain up to 25 pages and weigh up to 20 MiB. Oversized
  page canvases and password prompts stop the comparison.
- Reports include visible document content. Review the report before sharing it.
- A visual match applies to these rendered pixels. Check text extraction,
  links, reading order, accessibility and print requirements separately.

For repeatable checks on your own generated documents, use the
[PDF regression project](pdf-regression-ci.md). For renderer migrations see
[WeasyPrint and Fullbleed](weasyprint-to-fullbleed.md) and
[Puppeteer and Fullbleed](node-html-to-pdf.md).
