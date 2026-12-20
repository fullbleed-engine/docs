---
title: "Migrate wkhtmltopdf and Python pdfkit to Fullbleed"
description: "Try a static report with wkhtmltopdf page settings, replace Python pdfkit calls and export editable @page CSS. Compare two saved PDFs offline."
---

# Migrate wkhtmltopdf and Python pdfkit to Fullbleed

If your application already produces **static HTML**, you can try its page
settings with Fullbleed and keep the template. Start with a local report.
For a live page, a login session or a chart drawn by JavaScript, use a
[browser](comparison.md).

[Download the migration kit](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.55/fullbleed-2.5.55-pdfkit-migration.zip){ .md-button .md-button--primary }
[Read the Python source](https://github.com/fullbleed-engine/fullbleed-official/tree/307b0e94ecffeabbcf521851903ea9ca1b4e0cb2/examples/pdfkit_migration){ .md-button }

## Compare the PDFs before installing anything

Extract the ZIP and open **`match/review.html`** in a browser. It works offline.
The two PDFs show the same fictional shoreline survey. On page one, check how
the sentence above the illustration wraps. Select **Wipe** and drag the
divider. On page two, compare the **+6** total and where the field notes end.

The first run caught a small difference that matters for a fixed form.
Open `review/review.html` to see why it flagged both pages.

| Page setting | Width in points | Height in points |
| --- | ---: | ---: |
| wkhtmltopdf A5 | 420 | 595 |
| Fullbleed A5 in `print.css` | 419.528 | 595.276 |
| Fullbleed with `match.css` | 420 | 595 |

To match this particular PDF, we changed one declaration in `print.css`
from `size: A5 portrait;` to `size: 420pt 595pt;`. Keep A5 if you need
the standard paper size. Use the old PDF's actual dimensions if you need
to align a preprinted form.

Matching the page boxes lets the viewer compare pixels. Each page retained
the same text after normalizing whitespace. At 120 dpi, 27.48% of pixels
changed on page one and 23.92% on page two. Select **Changes** to see where.
The renderer, font and layout all affect this measure.

## Try your existing command

Work in the extracted folder. The ZIP includes `report.html` and a
[single Python file](https://github.com/fullbleed-engine/fullbleed-official/blob/307b0e94ecffeabbcf521851903ea9ca1b4e0cb2/examples/pdfkit_migration/fullbleed_pdfkit.py).
Use trusted local files only. Both engines can read files on your computer.

Here is the original [wkhtmltopdf command](https://wkhtmltopdf.org/usage/wkhtmltopdf.txt)
for reference. You can skip it and use the saved comparison.

```sh
wkhtmltopdf -s A5 -T 13 -R 13 -B 16 -L 13 --footer-right "Page [page] / [topage]" report.html original.pdf
```

With Python 3.10 or newer, install the version used in the kit. Keep the
page flags and choose a new output file.

```sh
python -m pip install fullbleed==2.5.55
python fullbleed_pdfkit.py -s A5 -T 13 -R 13 -B 16 -L 13 --footer-right "Page [page] / [topage]" report.html survey.pdf
```

Or run the second command with `uv run` in place of `python`.
Open `survey.pdf`. Check for **57** sea stars on the first page and
**Page 2 / 2** on the second.

## Replace Python pdfkit calls

Copy `fullbleed_pdfkit.py` beside the code that calls
[Python pdfkit](https://pypi.org/project/pdfkit/). For a single file or
HTML string, change the import and remove any `configuration=` argument
that locates the old executable.

```python
from pathlib import Path
import fullbleed_pdfkit as pdfkit

options = {
    "page-size": "A5",
    "margin-top": "13mm",
    "margin-right": "13mm",
    "margin-bottom": "16mm",
    "margin-left": "13mm",
    "footer-right": "Page [page] / [topage]",
}
html = Path("report.html").read_text(encoding="utf-8")
pdf = pdfkit.from_string(html, False, options=options)
assert pdf.startswith(b"%PDF-")
pdfkit.from_file("report.html", "field-notes.pdf", options=options)
```

Omit the output path or pass `False` to get bytes for an
[HTTP response](web-frameworks.md). Supplying a path creates a new file
and returns `True`. Existing files raise `FileExistsError`.

| Existing setting | How to carry it over |
| --- | --- |
| Paper and orientation | Use A3, A4, A5, Letter or Legal with Portrait or Landscape. Default is A4 portrait. |
| Four margins | Use mm, cm, in, pt or px. Bare numbers mean mm. The example defaults to 10mm on each side. |
| Text headers and footers | Choose left, center or right. Use `[page]` and `[topage]`. Leave room for the 10pt label. |
| Stylesheets | Use `css="custom.css"` in Python, or `--user-style-sheet custom.css` on the command line. Replace stylesheet links. |
| Images | Use data URLs or paths beside the HTML file. For HTML strings, relative image paths start in the working directory. |

The adapter accepts a subset of options and raises errors for unknown ones.
Use UTF-8 and move `pdfkit-*` metadata into the options dictionary. It has
no URL capture, cookies, script execution, automatic contents page or cover
mode. See the [complete option list](https://github.com/fullbleed-engine/fullbleed-official/tree/307b0e94ecffeabbcf521851903ea9ca1b4e0cb2/examples/pdfkit_migration#what-carries-over).

## Export the page CSS and remove the adapter

For page settings alone, Python's standard library is enough. Run this in
the extracted folder with no input or output filenames.

```sh
python fullbleed_pdfkit.py -s A5 -T 13 -R 13 -B 16 -L 13 --footer-right "Page [page] / [topage]" --print-css
```

The output is the `print.css` included in the ZIP. You can also get it
with `pdfkit.page_css(options)`.

```css
@page {
  size: A5 portrait;
  margin: 13mm 13mm 16mm 13mm;
  @bottom-right { content: "Page " counter(page) " / " counter(pages); font-size: 10pt; }
}
```

With [Fullbleed Print](html-to-pdf-cli.md#install-fullbleed-print), use
the two stylesheets directly. These commands need no Python environment.

```sh
fullbleed-print report.html standard.pdf --css print.css
fullbleed-print report.html fixed.pdf --css match.css
```

Before switching a real job, [compare your two saved PDFs](weasyprint-to-fullbleed.md#check-a-report-from-your-application).
Check your longest tables and labels, totals, logos, page breaks and
missing glyphs.

## Reproduce the example

The Windows x64 test used wkhtmltopdf 0.12.6 with patched Qt, Python
pdfkit 1.0.0, Fullbleed 2.5.55 and Fullbleed Print 0.2.0.
`provenance.json` identifies the inputs and hashes. Each viewer has an
adjacent `checks.json` containing the measured page dimensions and text results.
The embedded reference images let you inspect the older rendering without
installing the archived executable.

The [ZIP](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.55/fullbleed-2.5.55-pdfkit-migration.zip)
has this SHA-256 digest.

```text
2249492545f50cd1b27a48a38301d41c6807d878d96498929b4c39ea288db1e3
```
