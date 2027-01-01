---
title: Mix portrait and landscape pages in one PDF with Python
description: Print a portrait summary and a wide table in one HTML to PDF render. Use CSS named pages, repeat the table header and keep page numbers continuous.
---

# Mix portrait and landscape pages in one PDF

The Finch Valley report starts on a portrait sheet. Its appendix needs room
for twelve months of counts across 36 sites. One stylesheet turns just the
appendix sideways and keeps page numbers running across the whole document.

[Open the three-page PDF](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.69/finch-valley.pdf){ .md-button .md-button--primary }
[Download the editable Python project](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.69/fullbleed-2.5.69-finch-valley.zip){ .md-button }

[![Portrait summary with trail artwork, a chart of monthly crossings and a footnote](../assets/finch-valley/cover.png){ width="420" }](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.69/finch-valley.pdf)

## Run the report

Extract the ZIP in a new folder. From that folder in a Python 3.10+
virtual environment, run

```sh
python -m pip install -i https://docs.fullbleed.dev/simple fullbleed==2.5.69
python trails.py
```

Open `finch-valley.pdf`. Find January's 328 crossings for site A01 at the top
of page 2. The month headings repeat on page 3, above site D01. Look for
F06 at the bottom of that sheet.

[![Landscape table with site IDs and all twelve month headings](../assets/finch-valley/table.png)](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.69/finch-valley.pdf#page=2)

In [`trails.py`](https://github.com/fullbleed-engine/fullbleed-official/blob/v2.5.69/examples/mixed_pages/trails.py), change the first
number in `season` from 41 to 42. Run the script again. A01 should now read
336 for January and the annual total should rise from 525,551 to 526,094.
To use your own data, replace `counts()` with 36 rows of twelve monthly values.

## Rotate only the appendix

Name a page with `@page ledger`, then assign it to the wrapper around
the table with `page: ledger`. The first section keeps the default A4
size. A single `thead` supplies the labels on both landscape sheets.

This shorter example uses the same technique with two columns.
Save it as `report.py` in the environment above and run `python report.py`.
It uses [a worker with a timeout](python-pdf-timeout.md) so a stalled render
can be stopped.

```python
from pathlib import Path
from fullbleed.isolated import render_pdf

rows = "".join(
    f"<tr><td>Site {i:02}</td><td>{i * 15}</td></tr>"
    for i in range(1, 37)
)
html = f"""
<h1>Trail counts</h1>
<p>36 sites<span class="note">Fictional readings for this example.</span></p>
<section class="ledger">
  <table>
    <thead><tr><th>Location</th><th>Crossings</th></tr></thead>
    <tbody>{rows}</tbody>
  </table>
</section>
"""
css = """
@page {
  size: A4; margin: 48pt;
  @bottom-right { content: counter(page) " / " counter(pages) }
}
@page ledger { size: A4 landscape }
body { font: 11pt/15pt Helvetica; margin: 0 }
.note { float: footnote }
.ledger { page: ledger }
table { width: 100%; border-collapse: collapse }
th, td { padding: 5pt 10pt; text-align: left }
th { color: white; background: #103c36 }
tr:nth-child(even) { background: #eff5f0 }
"""
Path("report.pdf").write_bytes(render_pdf(html, css, timeout=15))
```

In `report.pdf`, look for the note on the first sheet, Site 01 under
the headings on page 2, and Site 36 on page 3. To try US Letter, change
both `size` declarations to `Letter` and `Letter landscape` respectively.
Check the breaks again after changing paper size, margins or fonts.

## Check that the rows are visible

Earlier builds could paint rows below the first page after a footnote.
A text search might still find those rows. Use [2.5.69 from the wheel
index](../getting-started/installation.md#wheel-index) or [Conda](../conda.md)
for this example. The [pagination tests](https://github.com/fullbleed-engine/fullbleed-official/blob/v2.5.69/tests/test_fullbleed_footnote_pagination.py)
compare the position of each printed character with the sheet edges.

For a report with a new heading on each section, see
[running headers and footnotes](running-headers-and-footnotes.md).
