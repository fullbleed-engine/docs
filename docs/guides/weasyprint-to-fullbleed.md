---
title: Compare a WeasyPrint template with Fullbleed in Python
description: Check a Python HTML-to-PDF migration locally. Find a table row that moved, inspect repeated headers, and compare two PDFs with a downloadable offline viewer.
---

# Compare a WeasyPrint template with Fullbleed

Both stock transfers have two pages and 24 items. The first page goes to a
picker. On one printout the picker sees **60 nickel binding posts** at the
bottom of the sheet. On the other, that order line has moved to page two.

[Download the offline comparison](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.53/fullbleed-2.5.53-weasyprint-review.zip){ .md-button .md-button--primary }
[See the Python source](https://github.com/fullbleed-engine/fullbleed-official/tree/50960b771be08456fd0a682f7910d8e06e606afa/examples/weasyprint_migration){ .md-button }

Extract the ZIP and open **`sample/before/review.html`** in a browser. No
installation is needed to inspect the samples. Select **0356 Binding posts,
nickel** to jump between pages. Choose **Wipe** to slide one page over the
other, or **Changes** to highlight different pixels in red.

## Try a one-point adjustment

Open **`sample/after/review.html`**. The only change to the Fullbleed render
was reducing the bottom margin from 40 pt to 39 pt. That gave the table room
for one more row without changing the padding on every cell.

```css
@page { margin-bottom: 39pt; }
```

| Render | Items on page 1 | Items on page 2 | Page 1 pixels changed | Page 2 pixels changed |
| --- | ---: | ---: | ---: | ---: |
| WeasyPrint 70.0 reference | 15 | 9 | — | — |
| Fullbleed 2.5.53, original CSS | 14 | 10 | 4.99% | 46.09% |
| Fullbleed 2.5.53, adjusted CSS | 15 | 9 | 5.28% | 5.42% |

Both use the same static A5 template and Noto Sans Regular. The percentages
count pixels with any RGB difference from the reference, rendered by PDFium at
96 dpi. The change helped page two and slightly increased the difference on
page one. Inspect the footer clearance, italic note and last item on each
sheet before accepting this layout. The adjustment is specific to this form.

## Run the comparison locally

Use Python 3.10 or newer in a fresh virtual environment. Run these commands
from the extracted directory. The ZIP includes the WeasyPrint reference.
Pillow and PDFium are dependencies of this example only.

```sh
python -m pip install -r requirements.txt
python review.py weasyprint.pdf --html transfer.html --require-each "Studio transfer" --out before
```

The first comparison **returns 1** because the extracted text changed on
both pages. Open `before/review.html`, then try the extra stylesheet.

```sh
python review.py weasyprint.pdf --html transfer.html --css fit.css --require-each "Studio transfer" --out after
```

The second comparison **returns 0**. The per-page text and page checks
pass. Inspect `after/candidate.pdf` and `after/review.html`. The machine-readable
`after/checks.json` records page sizes, pixel counts, file hashes and package
versions. Use a new output directory for each run or omit `--out`.

## Check a report from your application

1. Keep an approved PDF from your existing renderer. Save the filled-in UTF-8
   HTML with the **same data**, including rows near a page break. Start with
   synthetic data and a short document.
2. Keep the template's print styles and prepare local images. Resolve template
   expressions and application URLs in your application. Relative assets are
   resolved from the HTML directory. Use trusted files only.
3. Pass `--font` once for each [font face](../engine/font-registration.md)
   the report uses. Explicit fonts replace the bundled regular face. Use a
   repeated, case-sensitive heading for `--require-each`.

```sh
python review.py approved.pdf --html report.html --css print.css --font Regular.ttf --font Italic.ttf --require-each "Packing list"
```

If your application already produces both PDFs, compare them directly.

```sh
python review.py approved.pdf --pdf proposed.pdf
```

Both paths run locally. Keep the results private. The HTML report embeds
page images and can contain extracted text. For a long report, compare
representative sections first. The viewer holds all page images in memory.

## Check where the heading prints

A search can find text outside the visible sheet. In a three-page test with
Fullbleed 2.5.53, `position: fixed; top: -24pt` left the heading searchable
with pypdf on every page. No heading appeared in the rendered top margin.
Using a page margin box placed the heading in view.

```css
@page {
  size: 350pt 235pt;
  margin: 35pt 24pt 22pt;
  @top-left { content: "DAILY ROUTE"; font: 10pt "Noto Sans"; }
}
```

For a heading that belongs to the table, use a `<thead>` as in
[the transfer template](https://github.com/fullbleed-engine/fullbleed-official/blob/50960b771be08456fd0a682f7910d8e06e606afa/examples/weasyprint_migration/transfer.html).
For an italic instruction, give `em` an explicit `font-style: italic` and
supply the intended italic face. Inspect the result with the fonts you ship.

## Choose what should fail in CI

The checker returns **1** for different page counts, dimensions outside
0.01 pt, different raster sizes, changed per-page text or a page with no
extractable text. It normalizes Unicode to NFC and collapses whitespace.
A moved-line link appears only for a complete line unique to both documents.
HTML runs also check Fullbleed's missing-glyph report. An input error returns
**2**.

- `--require-each` looks for a match with some contrast inside its text
  rectangle on every candidate page. Another mark can supply that contrast.
  Check clipping, overlap and readability visually.
- `--max-diff 0` fails on a single changed pixel. Without a limit the pixel
  count is informational. Pin fonts, versions and `--dpi` before choosing a
  threshold. Antialiasing can change the count. Unequal raster sizes disable
  the overlay.

After you approve the new layout, [keep a baseline in GitHub Actions](pdf-regression-ci.md).
For a broader evaluation, [compare the same invoice in three renderers](comparison.md#inspect-the-same-invoice-in-three-renderers)
or see [how a Django plugin connects Fullbleed to an existing report generator](community-projects.md#care-report-generator).
