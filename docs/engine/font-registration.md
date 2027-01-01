# Registering font families and weights

The [Chinese-text guide](../guides/chinese-pdf.md) includes a runnable bilingual invoice with a pinned static font. The [Arabic and English invoice](../guides/arabic-pdf.md) includes regular and bold Noto Sans Arabic files with a font manifest and glyph checks.

This guide covers [Fullbleed 2.5.53](https://github.com/fullbleed-engine/fullbleed-official/blob/v2.5.53/docs/font-registration.md). Check the installed runtime for your exact version.

Register the font files your document uses with `PdfEngine(font_files=[...])`,
`font_dirs=[...]`, or an `AssetBundle`. Fullbleed reads these assets directly;
it does not search system fonts.

When regular and italic faces share a family name, normal text selects the
regular face even if the italic file was registered first. The default family
face prefers upright fonts, then the CSS weight-400 fallback order: 400 through
500, lighter weights descending, and heavier weights ascending. Both legacy
and typographic family names are recognized.

For example, after registering `DMSerifDisplay-Regular.ttf` and
`DMSerifDisplay-Italic.ttf` from this repository's
[`design_showcase/fonts`](https://github.com/fullbleed-engine/fullbleed-official/blob/d08164f42657de0cdc9373adaabd7632795ca301/examples/design_showcase/fonts):

```css
body { font-family: "DM Serif Display"; font-style: normal; }
em { font-style: italic; }
```

For a working example with one bundled font, [download the delivery
slips](../guides/weasyprint-to-fullbleed.md#migrating-a-fixed-header).
The packing note uses `em { font-style: italic; }`. Compare it with the
same note after registering an italic face for your chosen family.

Use explicit `@font-face` mappings when a document needs to choose exact source
faces, including fonts whose variant names differ from the family name:

```css
@font-face {
  font-family: "Brand";
  src: local("DMSerifDisplay-Regular");
  font-style: normal;
  font-weight: 400;
}
@font-face {
  font-family: "Brand";
  src: local("DMSerifDisplay-Italic");
  font-style: italic;
  font-weight: 400;
}
body { font-family: "Brand"; }
```

Here, `local()` refers to a font already registered with the engine. PostScript
names, full face names, and supplied source aliases remain available for exact
selection. Duplicate explicit aliases and equally ranked family faces retain
the first registration. Directory entries are processed in sorted path order;
use an explicit file list when duplicate fonts need a particular priority.

Starting with 2.5.8, documents that accidentally used an italic or bold family
default can change appearance and line breaks when the regular face is also
registered. Review existing PDF baselines when upgrading. To intentionally use
italics, set `font-style: italic` or map the exact face with `@font-face`.

The installed-wheel [family smoke check](https://github.com/fullbleed-engine/fullbleed-official/blob/d08164f42657de0cdc9373adaabd7632795ca301/tools/smoke_font_families.py)
compares embedded face names, extracted text, and native/PDFium previews against
explicit-face controls for file, directory, bundle, fixed-template, and reflow
rendering. This is a focused regression check, not a claim of complete CSS font
matching conformance.

## Numeric weights and variable fonts

Starting with 2.5.52, Fullbleed selects registered static faces by the requested numeric
`font-weight`, including 500 and 600, using CSS fallback ordering when an exact
weight is unavailable. This addresses the static-weight portion of
[issue #159](https://github.com/fullbleed-engine/fullbleed-official/issues/159);
2.5.51 can still select the regular face for those weights.
On that older release, use explicit `@font-face` mappings to the registered PostScript
names, as in the example above, with a separate mapping for each weight.

Register every static face you need. For example, with Pretendard Regular,
Medium, SemiBold, and Bold registered, 2.5.52 selects those faces for
`font-family: Pretendard` with weights 400, 500, 600, and 700 respectively.
An explicit PostScript name selects that particular face instead of the family.

### Use one file for several weights

In **2.5.53**, register [Noto Sans KR](https://github.com/google/fonts/tree/4efc2774c63917927efe769ca845def6bd6debae/ofl/notosanskr)
once. Download `NotoSansKR[wght].ttf` into the working directory, install
the package with `python -m pip install fullbleed==2.5.53` and run this example.

```python
from pathlib import Path
import fullbleed

engine = fullbleed.PdfEngine(font_files=["NotoSansKR[wght].ttf"])
html = "".join(
    f'<p style="font-weight:{w}">서울에서 보낸 편지 · {w}</p>'
    for w in (400, 500, 600, 700)
)
css = """
@page { size: A5; margin: 18mm }
body { font-family: "Noto Sans KR"; font-size: 16pt; font-synthesis: none }
"""
pdf, missing = engine.render_pdf_with_glyph_report(html, css)
if missing:
    raise ValueError(missing)
Path("weights.pdf").write_bytes(pdf)
```

Select the family in CSS. On first use, the engine creates a static face for
each requested weight. Reuse the engine across documents to reuse those faces.
An exact match from a registered static face takes priority.

This works for a **single** `wght` axis, simple TrueType outlines and `gvar` data
at weights 100 through 900 in steps of 100 within the font's range. With
composite glyphs, CFF2 outlines, multiple axes, other weight steps or older
versions of Fullbleed, prepare static faces for predictable results. Inspect
the embedded fonts in your PDF when you switch families.

### Prepare static faces

Use the publisher's static files or prepare them once with the optional
FontTools package. For example, to pin the same four weights ahead of time,
run the following in the directory containing the variable font.

```python
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

with TTFont("NotoSansKR[wght].ttf") as variable:
    for weight in (400, 500, 600, 700):
        instance = instantiateVariableFont(
            variable, {"wght": weight},
            inplace=False, static=True, updateFontNames=True,
        )
        instance.save(f"NotoSansKR-{weight}.ttf")
        print(weight, instance["name"].getDebugName(6))
```

The printed PostScript names identify the generated faces for explicit
`@font-face` mappings. Do not assume a file's name is also its internal font
name. Use `font-synthesis: none` when checking that the chosen static outlines,
rather than a synthesized style, provide the requested weight.

## Check for synthetic bold

If a heading looks heavier than expected, print the same line twice with
the same font family. Add `no-synthesis` to the second heading.

```css
.heading {
  font-weight: bold;
}
.heading.no-synthesis {
  font-synthesis-weight: none;
}
```

If the second line gets lighter, Fullbleed was adding a stroke to simulate
bold. The second rule turns off that stroke while leaving italic synthesis
available. To use the type designer's bold shapes, register a bold face
alongside the regular one and select the family in CSS.

With just the regular face registered in the
[two-line test](https://github.com/gastongouron/ironpress/blob/0d1e53b6d8174d0a5059a8696c24e62759381f6d/tests/parity/cases/fonts-advanced/fonts-advanced-font-synthesis-none.html),
the line that disables synthesis printed exactly like `font-weight: 400`.
On the line that allows synthetic bold, the [CSS comparison](../css-coverage.md)
reports a difference in 2.5.53. The example passes in 2.5.54. See the
[work order](../guides/python-components.md#print-a-work-order) to try a
rotated, translucent stamp with a regular font file.

Fullbleed 2.5.70 compresses the drawing commands for synthetic bold glyphs.
[Compare three documents before and after compression](../guides/pdf-size.md)
and check their text and page images.

## Check the text in a saved PDF

This invoice uses the regular Noto Sans face bundled with the Python
package. The heading requests a weight of 700. Run the example in an
empty directory. It writes `invoice-heading.pdf` and checks that a reader
can find **Invoice 1042** exactly once on the page.

```python
from importlib.resources import files
from pathlib import Path

import fullbleed

font = files("fullbleed_assets").joinpath("fonts/NotoSans-Regular.ttf")
engine = fullbleed.PdfEngine(font_files=[str(font)])
html = "<h1>Invoice 1042</h1><p>Payment due in 30 days</p>"
css = """
    @page { size: A5; margin: 15mm }
    body { font: 12pt 'Noto Sans' }
    h1 { font-size: 24pt; font-weight: 700 }
"""

pdf = Path("invoice-heading.pdf")
pdf.write_bytes(engine.render_pdf(html, css))
report = fullbleed.extract_pdf_page_texts(str(pdf))
assert report["ok"]
[page] = report["pages"]
assert page["text"].count("Invoice 1042") == 1
print(page["text"])
```

Open the PDF and try copying the invoice number in the viewer your
customers use. Readers can infer different line breaks. The assertion
checks the extracted heading. To check the weight, compare the printed
heading with and without synthesis as shown above.

The [Acme invoice](https://github.com/fullbleed-engine/fullbleed-official/tree/f1aa9b22a14bcc330170d226aa88a07d4e831209/examples/acme_invoice)
shows why the reader matters. With the previous development build,
pypdf put each letter of `INVOICE` on a separate line. After the
[PDF writer change](https://github.com/fullbleed-engine/fullbleed-official/pull/189),
pypdf 6.19.0 returned `INVOICE` as one word and kept
`DESCRIPTION QTY RATE AMOUNT` on one line. Fullbleed, MuPDF and
PDFium each returned the same text before and after.

## Fonts in page headers and footers

Starting with 2.5.48, page-margin text uses registered `@font-face` aliases too:

```css
@page {
  @bottom-center {
    content: "Page " counter(page) " of " counter(pages);
    font-family: "Brand", "Noto Sans";
    font-size: 10pt;
  }
}
```

The `Brand` mapping above selects the supplied display face. Register any
fallback fonts you want to use as well. A page inherits its typography from
`html`; `@page` overrides that root style, and each margin box can override
the page. A family set only on `body` does not set the page's family.
An inherited alias is matched again when a page or margin box changes
`font-weight`, so its corresponding registered source can be selected.

The [margin-font check](https://github.com/fullbleed-engine/fullbleed-official/blob/d08164f42657de0cdc9373adaabd7632795ca301/tools/smoke_page_margin_fonts.py) compares aliases
with explicit-face controls in ordinary, fixed-template and reflow PDFs,
including fallback lists, named pages and font-face `size-adjust`.

## Controlling synthetic styles

When the selected registered face lacks a requested bold or slanted style,
`font-synthesis` controls which approximations Fullbleed may draw:

```css
/* Permit artificial italics, but keep the regular face's weight. */
.label { font-weight: 700; font-style: italic; font-synthesis: style; }

/* Keep bold synthesis while disabling artificial italics. */
.total { font-weight: 700; font-style: italic; font-synthesis: weight; }

/* Disable all synthetic variants, or override just one control. */
.exact { font-synthesis: none; }
.upright { font-synthesis-style: none; }
```

The shorthand independently sets `weight`, `style`, `small-caps`, and `position`;
omitted controls become `none`. The longhands `font-synthesis-weight`,
`font-synthesis-style`, `font-synthesis-small-caps`, and `font-synthesis-position`
accept `auto` or `none`. The style longhand also accepts `oblique-only`, which
permits a synthetic `font-style: oblique` but does not synthesize an italic
request. These properties inherit. `initial` restores all synthesis controls;
`auto` is a longhand value, not a valid shorthand value.

The controls do not suppress a real bold or italic face already selected by
font matching. SVG text inherits the document's weight/style controls and
supports overrides in its own inline and embedded CSS. Small-cap controls govern
HTML's existing synthetic small caps; position controls govern the default
footnote-call superscript fallback. They do not add general OpenType small-cap
or positional-substitution support. Synthetic small caps with fixed binding
slots remain unsupported; use compiled reflow for those templates.
The finalized-PDF preview reader can also omit the synthetic-bold stroke on
fixed binding slots; inspect the emitted PDF in an independent viewer when
using that combination.

The [synthesis smoke check](https://github.com/fullbleed-engine/fullbleed-official/blob/d08164f42657de0cdc9373adaabd7632795ca301/tools/smoke_font_synthesis.py) registers a known
regular font and compares each combination with explicit style controls in
ordinary, fixed, and reflow output. It retains PDFs, extracted text, and native,
finalized, and PDFium previews; small-cap positive controls cover ordinary and
reflow output. CI runs this check on Windows and Linux. The comparisons verify
the named controls, not complete CSS Fonts conformance.

## Retained synthesis evidence

The [2.5.16 release notes](https://github.com/fullbleed-engine/fullbleed-official/releases/tag/v2.5.16), [executable evidence bundle](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.16/fullbleed-2.5.16-font-synthesis-evidence.zip), and [verification record](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.16/fullbleed-2.5.16-verification.json) retain the original Windows and Linux checks for the named synthesis controls. They do not establish complete CSS Fonts conformance.
