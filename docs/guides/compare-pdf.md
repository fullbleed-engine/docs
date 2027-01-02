---
title: Compare two PDF files online and highlight changes
description: Compare PDF revisions in a browser or terminal. Match inserted pages, highlight edits, and download a PDF or JSON report. Browser files stay on your device.
---

# Compare two PDF files

[Open the PDF comparison tool](https://fullbleed-engine.github.io/fullbleed-node/compare/){ .md-button .md-button--primary }
[Get the source project](https://fullbleed-engine.github.io/fullbleed-node/compare/compare-project.zip){ .md-button }

Compare two exports of a report, check a new print stylesheet against
the approved PDF, or try the example estimate. The comparison runs in
your browser. The site serves the application, fonts and example files.
It does not upload your documents.

If you want one file with pages from both versions, [merge the PDFs](merge-pdf.md).

## Find the change

1. Choose the **Original** and **Revision** PDFs or drop them on their respective cards.
2. Select a page in the results. **Changes** highlights pixels that differ. **Side by side** shows both originals in color. Drag the divider in **Wipe** to check alignment.
3. Choose **Download report** to save a PDF with page results and annotated previews of changed pages. Use **JSON** for page dimensions, pixel counts and change locations.
4. Choose **Clear** to remove the loaded documents and results from the tool.

In the example, the print run increases from **120** to **180** copies.
Inspect the amount on the first page, then compare the delivery date on
the third. Page two stays the same. In the [downloaded report](https://fullbleed-engine.github.io/fullbleed-node/compare/price-report.pdf),
look above each highlighted page for a detail of the largest compact
edit. The two views show **12 September** and **18 September** side by side.

[Original estimate](https://fullbleed-engine.github.io/fullbleed-node/compare/original.pdf) ·
[Revised estimate](https://fullbleed-engine.github.io/fullbleed-node/compare/revision.pdf)

## Find an inserted page

[Try the four-page revision](https://fullbleed-engine.github.io/fullbleed-node/compare/#insert){ .md-button }

The printer added a color proof after the first page. With **Match pages**
set to **By content**, the result is **1 added · 3 unchanged**. Select
**A2 → B3** and choose **Side by side**. The same specifications appear
on page 2 of the original and page 3 of the revision.

Switch to **By number**. Two pages now show changes and the last page
appears new. Use this setting when position matters, such as a report
that must always print a signature block on the second sheet.

[PDF with the extra sheet](https://fullbleed-engine.github.io/fullbleed-node/compare/insert.pdf) ·
[Comparison report](https://fullbleed-engine.github.io/fullbleed-node/compare/insert-report.pdf) ·
[JSON results](https://fullbleed-engine.github.io/fullbleed-node/compare/insert-report.json)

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

**By content** compares small previews and pairs similar pages in order.
Check the suggested pairs when layouts repeat, many pages are blank or
sections have moved. Every page appears once in the results.

For each pair, the tool aligns the top left corners and uses
[PDF.js](https://mozilla.github.io/pdf.js/examples/) to paint each visible
page on white at 108 dpi. It counts pixels where any red, green or blue
channel differs by more than the chosen tolerance. Nearby pixels are grouped
into areas to help you find edits. A single word can produce several areas.
The count of areas is not a count of words or edits.

Added, removed and resized pages count even when blank. A new or removed
page appears in its original colors. JSON records the comparison row as
`number`. The source page numbers, `originalPage` and `revisionPage`, start
at 1. A missing page has the value `null`.

- Each file can contain up to 25 pages and weigh up to 20 MiB. Oversized
  page canvases and password prompts stop the comparison.
- Reports include visible document content. Review the report before sharing it.
- A visual match applies to these rendered pixels. Check text extraction,
  links, reading order, accessibility and print requirements separately.

## Compare PDFs from a terminal

Download the [source ZIP](https://fullbleed-engine.github.io/fullbleed-node/compare/compare-project.zip)
and unzip it. From that folder, use Node.js 22.13 or newer with npm and
the optional native canvas dependency installed by the lockfile.

```sh
npm ci --ignore-scripts --include=optional
npm run sample
node check.mjs revisions/original.pdf revisions/insert.pdf --out review
```

Expect **exit code 1** for this example. Open `review/comparison.pdf`
and `review/comparison.json`. For a passing check, run this command.

```sh
node check.mjs revisions/original.pdf revisions/original.pdf
```

Use any two local PDFs in place of the sample paths. Choose a new output
folder each time or omit `--out` for just the terminal results. Use
`--pairing number` to compare fixed page positions or `--tolerance 0`
to count every RGB difference. Pixel counts can vary between renderers.

| Exit code | Meaning |
| --- | --- |
| 0 | The rendered pages match at the selected tolerance. |
| 1 | The comparison found at least one difference. |
| 2 | The check failed. Check the paths, files and options. |

[Run a visual check on pull requests](pdf-regression-ci.md#compare-visible-changes).

For repeatable checks on your own generated documents, use the
[PDF regression project](pdf-regression-ci.md). For renderer migrations see
[WeasyPrint and Fullbleed](weasyprint-to-fullbleed.md) and
[Puppeteer and Fullbleed](node-html-to-pdf.md).
