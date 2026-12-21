---
title: Numbered PDF reports with HTML and CSS in Python
description: Number chapters, table rows, footnotes and pages in a PDF with Python and print CSS. Download the editable report and try a short footnote example.
---

# Numbered reports with print CSS

Keep chapter and section numbers in the stylesheet. When you add a section or
reorder a chapter, CSS counters assign its number during PDF generation.
This two-page project outline pairs automatic numbering with large Inter
headings, a warm cover panel, a deliverables table, and restrained green and
orange accents.

[Open the PDF](../assets/numbered-report/numbered-report.pdf){ .md-button .md-button--primary }
[Get the editable project](../assets/numbered-report/project.zip){ .md-button }

[![Project outline with a cream title panel, oversized green heading, numbered subsections, and a deliverables table.](../assets/numbered-report/page-1.png)](../assets/numbered-report/numbered-report.pdf)

The fictional report uses **Fullbleed 2.5.18** and the Inter font bundled with
that wheel. These previews come from its saved PDF.
[View page 2](../assets/numbered-report/page-2.png).

## Run and edit

Extract the ZIP, open `fullbleed-numbered-report`, and use Python 3.10 or newer
in a virtual environment:

```sh
python -m pip install -r requirements.txt
python render.py --out output
```

Open `output/numbered-report.pdf`. The directory also contains finalized PDF
previews, a glyph report, and `render.json` with input/font hashes and a repeated
render check. The script requires a fresh output folder.

Edit `report.html` for the content and `report.css` for the design. Change the
palette, type sizes, page margins, or the table's columns. Run again with
`python render.py --out output-edited`. The font is registered explicitly from
the installed wheel; rendering needs no browser or font download.

## Chapters and sections

The headings are siblings inside `main`. A chapter increments one counter and
resets another; subsequent section headings inherit that reset:

```html
<main>
  <h2 class="chapter">Define the work</h2>
  <h3 class="section">Set an outcome</h3>
  <h3 class="section">Agree on the boundaries</h3>
  <h2 class="chapter">Deliver with confidence</h2>
  <h3 class="section">Record the decisions</h3>
</main>
```

```css
main { counter-reset: chapter; }
.chapter { counter-increment: chapter; counter-reset: section; }
.section { counter-increment: section; }
.chapter::before { content: counter(chapter, decimal-leading-zero) " / "; }
.section::before { content: counter(chapter) "." counter(section) "  "; }
```

The section labels become `1.1`, `1.2`, then `2.1`. Keep this sibling structure
when editing the sample: wrapping headings in additional containers changes
counter scope. The second chapter's `.next-page` class forces a page break;
the numbers continue from the document structure.

## Count items in a closing label

In **Fullbleed 2.5.49**, a container's `::after` label includes the increments
from its children. This can print a count at the end of a list:

```html
<section class="lines">
  <p class="line">Design review</p>
  <p class="line">Print preparation</p>
</section>
```

```css
.lines { counter-reset: item; }
.line { counter-increment: item; }
.line::before { content: counter(item) ". "; }
.lines::after { content: counter(item) " line items"; }
```

The items receive labels `1.` and `2.`, followed by `2 line items`.
Counter changes in `::before` and `::after` also affect later labels in the
same counter scope. The downloadable report above remains pinned to 2.5.18;
use 2.5.49 for this closing-label behavior.

## Keep numbering through layout-only wrappers

In **Fullbleed 2.5.50**, a counter first created inside a `display: contents`
wrapper continues into the next wrapper. This lets you group source elements
without restarting the visible numbering:

```html
<article>
  <div class="group"><p class="step">Discovery</p></div>
  <div class="group"><p class="step">Design</p></div>
  <div class="group"><p class="step">Delivery</p></div>
</article>
```

```css
.group { display: contents; }
.step { counter-increment: step; }
.step::before { content: counter(step) ". "; }
```

The labels are `1. Discovery`, `2. Design`, and `3. Delivery`. The first increment
creates the counter. The wrapper still participates in CSS selectors and style
inheritance; its own counter reset, set, and increment declarations have no
effect because it generates no box. An ordinary containing box keeps its own
counter scope.

Try these snippets in the [browser playground](../playground.md), or use
Fullbleed 2.5.50 in your Python or Rust project. Node package 0.9.3 embeds the
same engine. The downloadable report above retains its verified 2.5.18 pin.

The [generated-content guide](https://github.com/fullbleed-engine/fullbleed-official/blob/v2.5.50/docs/generated-content.md)
covers nested counters and the remaining implicit list/footnote limitations.
[Release verification](https://github.com/fullbleed-engine/fullbleed-official/releases/tag/v2.5.50)
includes saved PDFs from ordinary, fixed compiled, repeated and reflow paths.

## Table rows and page footers

The first page's table resets a separate counter on `tbody`, increments it on
each row, and prints it in an empty first cell:

```css
.deliverables tbody { counter-reset: deliverable; }
.deliverables tbody tr { counter-increment: deliverable; }
.deliverables td.number::before {
  content: counter(deliverable, decimal-leading-zero);
}
```

Page numbers use page-margin boxes. They reflect final pagination, including
additional pages caused by longer content:

```css
@page {
  size: A4;
  margin: 17mm 19mm 18mm;
  @bottom-right {
    content: counter(page) " / " counter(pages);
    font-family: Inter;
    font-size: 8pt;
  }
}
```

Set the margin-box font with explicit `font-family` and `font-size`
declarations, as the starter does for both footers. For a short example,
[print a three-page route sheet with a repeating header and page numbers](weasyprint-to-fullbleed.md#print-a-route-sheet-with-a-header-and-page-numbers).

## Repeat the chapter title on continuation pages

When a chapter opens with a large heading, you can leave the top margin
blank on that page and print a small copy of the heading on later pages.
Use `string-set` on the heading to save its text. In the page margin,
`string(aisle, first-except)` hides the label on any page that sets a new
value and carries it forward until the next heading.

This stock sheet treats each aisle as a chapter. It uses the built-in
Helvetica face. [Install Fullbleed](../getting-started/installation.md)
in a fresh environment, save the example as `stock.py` and run `python stock.py`.
The example was checked with 2.5.56.

```python
from pathlib import Path
from fullbleed import PdfEngine

html = ""
for aisle in ("North", "South"):
    html += f"<h2>{aisle} aisle</h2>"
    for n in range(1, 11):
        html += f"<p>Bin {n:02} / Count __________</p>"

css = """
@page {
  size: 300pt 288pt;
  margin: 36pt 24pt;
  @top-left {
    content: string(aisle, first-except);
    font-family: Helvetica;
    font-size: 11pt;
    color: #006b60;
  }
  @bottom-right {
    content: "STOCK CHECK / " counter(page) " of " counter(pages);
    font-family: Helvetica;
    font-size: 9pt;
  }
}
* { margin: 0; box-sizing: border-box }
body { font-family: Helvetica; color: #142d38 }
h2 {
  break-before: page;
  string-set: aisle content(text);
  font-size: 22pt;
  line-height: 40pt;
  color: #006b60;
}
p {
  font-size: 12pt;
  line-height: 34pt;
  border-bottom: 1pt solid #c3d4d2;
  break-inside: avoid;
}
"""
Path("stock-check.pdf").write_bytes(PdfEngine().render_pdf(html, css))
```

Open `stock-check.pdf`. Pages 1 and 3 start with the large titles **North
aisle** and **South aisle**. Pages 2 and 4 show those titles in the top
margin above bin 06. Change `first-except` to `first` to include the
margin label on opening pages too.

On 2.5.56, keep `string-set` on the short `h2`. If you put it on an entire
multi-page section, each fragment can set the title again and suppress the
header. To use a shorter label, give the heading a `data-title` attribute
and use `string-set: aisle attr(data-title)`.

## Check the result

Review both PDF previews after changes. The starter stops before writing a PDF
if the registered font lacks a required glyph. Its repeat check compares bytes
within the same installed runtime; it does not promise identical PDF bytes
across engine versions.

The download is checked with independent PDF readers for section numbers,
table labels, embedded fonts, and page bounds. Its editing check inserts a
section and verifies that the next chapter still begins at `2.1`. These checks
cover this report and the supplied counter patterns, rather than complete CSS
counter or PDF standards conformance.

[Read the verification record](../assets/numbered-report/verification.json) for
the package version, PDF hashes, and scoped checks.

For data-driven documents, see [invoices](invoices.md) and
[variable-data documents](bank-statements.md). For a Markdown content workflow,
start with the [Markdown brief](markdown-pdf.md).

## Add numbered footnotes to a PDF

Put each note immediately after the text it explains. `float: footnote`
leaves a numbered call in the sentence and moves the note to the bottom
of the page. `@footnote` sets the rule and the space above the notes.

Run this standalone Python example to make `survey.pdf`. The numbers in
the sentence and the square brackets come from the same footnote counter.

```python
from pathlib import Path

import fullbleed

html = """
<h1>Harbor survey</h1>
<p>We saw 42 nests<span class="note">North spit.</span>
and 17 chicks<span class="note">June log.</span>
at low tide.<span class="note">Tide table, 08:20.</span></p>
"""
css = r"""
@page {
  size: 240pt 184pt;
  margin: 20pt;
  @footnote { border-top: 1pt solid #14706b; padding-top: 5pt; }
}
* { margin: 0 }
body { font: 12pt/16pt Helvetica; color: #102d42 }
h1 { font-size: 20pt; line-height: 26pt; margin-bottom: 6pt }
p { width: 181pt }
.note {
  float: footnote;
  footnote-display: compact;
  font-size: 10pt;
  line-height: 14pt;
}
.note::footnote-call {
  color: #14706b;
  vertical-align: super;
  font-size: 8pt;
}
.note::footnote-marker {
  content: "\00a0[" counter(footnote) "] ";
  color: #14706b;
}
"""
pdf = fullbleed.PdfEngine().render_pdf(html, css)
Path("survey.pdf").write_bytes(pdf)
```

With `compact`, the first two notes share a row. The tide table starts
the next row. The CSS escape `\00a0` inserts a nonbreaking space before
each bracket. Keep the `r` on the CSS string so Python passes that escape
through to the renderer.

Try either change on its own and run the script again.

| Change | What to look for in `survey.pdf` |
| --- | --- |
| Replace `compact` with `block` | Each of the three notes gets its own row on page 1. |
| Add `max-height: 20pt` inside `@footnote` | The 1pt rule, 5pt padding and one 14pt row fit exactly. The third note moves to page 2 and keeps its number. |

These results were checked with Fullbleed **2.5.56**. On that release,
keep `footnote-display` with `float: footnote` in the same rule and use
`compact` for notes that may need another row. A separate display rule
can be dropped, and `inline` can clip the last note.

## Show a logo once or on every page

For a section that flows across pages, use `background-repeat: no-repeat`
and choose how the section breaks. **`box-decoration-break: slice`** treats
the section as one continuous sheet. A logo at the top appears once.
**`box-decoration-break: clone`** gives each page fragment its own copy of
the background and padding. The catalog title still appears only once
because it is part of the text.

This small print catalog uses the Inter font bundled with the Python package
and a decorative SVG. It needs no external images. Keep the publisher name
and the page number in the page margins so they appear on every page.

Install the version used here with `python -m pip install "fullbleed==2.5.53"`.
Save this as `catalog.py` and run `python catalog.py`.

```python
from html import escape
from importlib.resources import files
from pathlib import Path
from urllib.parse import quote

import fullbleed

titles = [
    "Switchback", "Mount Baker", "Cold Creek", "Foxglove",
    "Daybreak", "Cape Flattery", "Red alder", "Glacier Peak",
    "Twin Falls", "Cedar River", "Sea stacks", "First snow",
]
logo = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40">
  <circle cx="20" cy="20" r="20" fill="#ff5635"/>
  <path d="M3 28 L17 9 L23 18 L27 13 L38 28Z" fill="#231b40"/>
</svg>"""
rows = "".join(
    f"<p><b>FP / {i:02}</b>{escape(title)}</p>"
    for i, title in enumerate(titles, 1)
)
html = f"<html><body><section><h1>Field prints</h1>{rows}</section></body></html>"
css = """
    @page { size: 360px 460px; margin: 28px 26px 42px;
        @bottom-left { content: "RIDGE PRESS"; font-family: Inter; font-size: 10px }
        @bottom-right { content: counter(page) " / " counter(pages);
                        font-family: Inter; font-size: 10px }
    }
    * { margin: 0 }
    body { font: 16px Inter; color: #231b40 }
    section { box-decoration-break: slice; background-color: #faf4e8;
              padding: 22px 74px 22px 18px; background-repeat: no-repeat;
              background-position: right 16px top 18px; background-size: 40px 40px;
              background-image: url("data:image/svg+xml,LOGO") }
    h1 { font-size: 32px; margin-bottom: 20px }
    p { padding: 16px 0; border-top: 1px solid #c8bdad; break-inside: avoid }
    b { display: block; font-size: 10px; color: #883622; margin-bottom: 3px }
""".replace("LOGO", quote(logo))

font = files("fullbleed_assets").joinpath("fonts/Inter-Variable.ttf")
engine = fullbleed.PdfEngine(font_files=[str(font)])
Path("catalog.pdf").write_bytes(engine.render_pdf(html, css))
```

Open `catalog.pdf`, then change `box-decoration-break: slice` to
`box-decoration-break: clone` and run the script again. The second run
replaces the first PDF. In this example, both versions have three pages.

| Setting | Pages with a logo | First print on page 3 |
| --- | --- | --- |
| `slice` | 1 | Sea stacks |
| `clone` | 1, 2, 3 | Cedar River |

The extra top and bottom padding in `clone` moves Cedar River to the third
page. Leave the right padding wide enough for the logo. Use
`break-inside: avoid` to keep each print number with its title.

To reuse finished PDF artwork as a background, see
[personalizing an existing PDF template](pdf-template.md).
