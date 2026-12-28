---
title: Static Bootstrap components for Python, PDF and HTML
description: Try an experimental Python component kit with Bootstrap 5.0.0 cards, tables, forms and layout. Export styled or unstyled HTML and render PDFs from the same component tree.
---

# Bootstrap components, authored in Python

!!! info "Choose your component version"
    [Check the stable and alpha release status](component-status.md).
    The downloadable kits on this page retain their original version pins and evidence.
    See the [namespace and migration guide](component-preview-12.md) for
    `fullbleed.components`.


Build an order summary with a card, a data table and a status badge. Export it
as HTML or render it as a PDF. The component supplies its structure and default
styling; your Python supplies the content.

!!! warning "Opt-in alpha 2.6.0a6"
    This guide uses **Fullbleed 2.6.0a6**, with experimental APIs under
    `fullbleed.ui.experimental`. Install the alpha explicitly; a normal stable
    installation does not select it. Names and behavior may change. Use the
    [released component guide](python-components.md) for the stable API.

[Download the Bootstrap kit](../assets/bootstrap-alpha6/project.zip){ .md-button .md-button--primary }
[Open the report PDF](../assets/bootstrap-alpha6/report.pdf){ .md-button }
[Browse the HTML catalog](../assets/bootstrap-alpha6/catalog.html){ .md-button }

[Try the component notebook](../getting-started/component-notebook.md) to edit
data and styles in Colab or Jupyter, then download a PDF and both HTML exports.

For a complete custom design, [recreate Northstar and Common Ground](showcase-authoring.md)
with either HTML/CSS or Python components and compare the matching PDF pages.

All Bootstrap components are **static, including HTML export**. There is no
Bootstrap JavaScript. Tabs show the selected panel, carousels show the selected
item, and overlays appear in document flow. Ordinary HTML form controls retain
their native browser behavior; PDF controls show printed values and selections.

## A production report in components

<div class="showcase-entry" markdown>
<figure markdown>
[![A Northstar production report with three metric cards, a striped revenue table, two explanatory cards and a progress bar.](../assets/bootstrap-alpha6/report-page-1.png)](../assets/bootstrap-alpha6/report.pdf)
</figure>
<div markdown>

**Northstar production report · One A4 page**

Grid columns, metric cards, formatted table columns, badges and a progress bar
compose a single document. Its content is fictional. The kit includes the
complete Python source, and this image is rendered from the downloadable PDF
with PDFium.

[Open the styled HTML](../assets/bootstrap-alpha6/report.styled.html){ .md-button }
[Compare unstyled HTML](../assets/bootstrap-alpha6/report.unstyled.html)

</div>
</div>

## Install the alpha

Use CPython 3.10 or later and create an isolated environment:

```console
python -m venv .venv
```

Activate it with `.venv\Scripts\Activate.ps1` in Windows PowerShell, or
`source .venv/bin/activate` on macOS/Linux. Then run:

```console
python -m pip install --pre "fullbleed==2.6.0a6"
fullbleed new remote python-components my-report --version 0.1.2
cd my-report
python first_document.py
python examples/component_bootstrap/main.py --out output --catalog-pdfs
```

The CLI downloads the pinned project and verifies its SHA-256 before extracting
the files. Choose a new or empty target directory. You can discover the available
component projects with `fullbleed new search components`.

If you downloaded the [kit ZIP](../assets/bootstrap-alpha6/project.zip) instead,
enter its `fullbleed-bootstrap-alpha6` folder and skip the `new remote` and
`cd my-report` steps. The same Python commands render the document and catalog.

Open `order.pdf` and `order.html`, then `output/report.pdf` and
`output/catalog.html`. The kit's `requirements.txt` pins the same alpha version.
Compatible Windows, macOS and Linux wheels need no Rust build. On other platforms,
pip may build the source distribution, which needs Rust/Cargo and native build tools.
See the [alpha release](https://github.com/fullbleed-engine/fullbleed-official/releases/tag/v2.6.0a6).

The [alpha 3 kit](../assets/bootstrap-alpha3/project.zip) and earlier
[pinned preview kit](../assets/bootstrap-preview/project.zip) retain their original installers.

The [alpha 1 kit](../assets/bootstrap-alpha/project.zip) and
[alpha 2 kit](../assets/bootstrap-alpha2/project.zip) are historical snapshots.
**Their pinned releases are no longer on PyPI.** Use the kit above for this
guide or [start with the stable API](python-components.md). For reproducibility,
the [archive checks](https://github.com/fullbleed-engine/docs/blob/main/tools/bootstrap_archive.py)
use the original GitHub release wheels and verify their recorded SHA-256 hashes.

## Compose content, then choose an output

The first example uses no HTML strings. `Card` owns its heading, body, header
and footer; `DataTable` owns the table structure. Each `Column` defines a header
and a function that reads a row. Save this as `first_document.py`:

```python
from pathlib import Path
from fullbleed.ui.experimental import Document, style
from fullbleed.ui.experimental import bootstrap as bs

rows = [{"item": "Studio notebook", "quantity": 24, "amount": "$360.00"}]
card = bs.Card(
    bs.DataTable(
        rows,
        columns=[
            bs.Column("Item", lambda row: row["item"]),
            bs.Column("Quantity", lambda row: row["quantity"], align="right"),
            bs.Column("Amount", lambda row: row["amount"], align="right"),
        ],
        striped=True,
    ),
    title="Ready to ship",
    header="ORDER / 1048",
    footer=bs.Badge("Approved", variant="success"),
    class_name="mb-3",
).with_parts(title=style(color="#205b47"))

document = Document(card, title="Order summary")
Path("order.html").write_text(document.to_html(include_styles=True), encoding="utf-8", newline="\n")
Path("order.unstyled.html").write_text(document.to_html(include_styles=False), encoding="utf-8", newline="\n")
```

That block runs by itself and writes both HTML files. Add this to render a PDF
with the bundled Inter font; the downloadable `first_document.py` includes both
blocks:

```python
from importlib.resources import files
from fullbleed.ui.experimental import Renderer, Theme, pt

document = Document(card, title="Order summary", theme=Theme(text=style(font_family="Inter", font_size=pt(11))))
font = files("fullbleed_assets").joinpath("fonts/Inter-Variable.ttf")
renderer = Renderer(font_files=[str(font)], document_timestamp="2026-04-30T00:00:00Z")
Path("order.pdf").write_bytes(document.render_pdf(renderer))
```

Ordinary Python functions, conditions, lists and generators compose components.
Strings become escaped text. Components are immutable values; methods such as
`.with_style(...)` return a changed copy. The optional `@component` decorator
gives diagnostics a useful component name and source location.

`Theme(text=style(font_family="Inter", ...))` sets inherited typography.
`Renderer(font_files=[...])` supplies the actual PDF font program; a family name
does not load a font file. Styled HTML keeps the CSS family but does not embed
the renderer's font files. A browser host supplies its own font, such as through
`@font-face`. Unstyled HTML leaves font selection to the host CSS.

## How `class_name` applies styling

The Python spelling is **`class_name`**. It labels the generated element with
literal CSS classes. It does not look up a Python variable or search for CSS
files. Bootstrap components carry the pinned Bootstrap stylesheet with them,
and a document collects that dependency once.

| What you want | Use |
| --- | --- |
| A supported component variation | `bs.Badge("Paid", variant="success", pill=True)` |
| An existing Bootstrap utility | `class_name="mb-3 text-secondary"` |
| Checked utility names and breakpoints | `class_name=bs.utilities(p=3, mt={"md": 2})` |
| An explicit style on one root element | `style=style(border_color="#b8cec4")` or `.with_style(...)` |
| A card's title or body appearance | `.with_parts(title=style(...), body=style(...))` |
| A custom CSS class | A literal `class_name` plus a rule in `Document(styles=...)` |

For a custom class, connect the label and rule explicitly:

```python
note = bs.Alert("Please retain this copy.", class_name="order-note")
styled_document = Document(
    note,
    styles={".order-note": style(color="#304f45", border_color="#b8cec4")},
)
Path("custom-class.html").write_text(styled_document.to_html(include_styles=True), encoding="utf-8", newline="\n")
```

Normal CSS specificity applies. Bootstrap utilities using `!important` can
override normal inline declarations; avoid assigning conflicting values through
both. `bs.classes(...)` combines literal strings, ordered collections and
conditional mappings. `bs.utilities(...)` checks names against the actual 5.0.0
compiled stylesheet, including supported breakpoint variants.

Use `styled(bs.Card, ...)` to define reusable root defaults. `style(...)` checks
a vocabulary of common properties; additional declarations use the explicit
`css(...)` helper, such as `css("box-shadow: inset 4px 0 0 0 #205b47;")`.
Compose it with `.with_style(...)` or a named-part style. The
[styling guide](https://github.com/fullbleed-engine/fullbleed-official/blob/v2.6.0a6/docs/component-bootstrap.md#how-styling-works)
includes a complete reusable-card example.

Cards expose `header`, `body`, `title`, `subtitle` and `footer` as style parts.
Changing a card's title part affects its own heading, preserving nested cards'
headings. Optional sections stay absent until you provide content. For manual
structure, use `Card(body=False)` with `CardBody`, `CardTitle` and the other
section components.

Custom components declare required targets with `parts=(...)` and conditional
targets with `optional_parts=(...)`. A parent exposes a selected child part with
`.forward_parts(heading="label")`. Missing required targets produce a diagnostic
when the component is created; child implementation details stay private. The
[part-styling guide](https://github.com/fullbleed-engine/fullbleed-official/blob/v2.6.0a6/examples/component_recipes/README.md#customize-a-root-or-an-exposed-part)
shows reusable components and forwarding through containers.

## Export whole documents or fragments

| Call | Result |
| --- | --- |
| `document.to_html(include_styles=True)` | Complete HTML with collected CSS in the head |
| `document.to_html(include_styles=False)` | HTML without generated or inline styles; class names remain |
| `card.to_html(include_styles=True)` | A component fragment with its CSS |
| `card.to_html(include_styles=False)` | An unstyled component fragment |
| `document.to_html()` and `document.to_css()` | Separate markup and CSS, preserving the existing API |

Styled export embeds CSS, not font or image files. Provide asset URLs appropriate
to your web application. HTML export does not create a PDF renderer; it still
requires the installed Fullbleed distribution. The alpha is not a separate
HTML-only package.

Bootstrap CSS includes global reset and typography rules. A styled Bootstrap
fragment brings those rules into the host page. If your application already
loads its stylesheet, export the fragment with `include_styles=False` and let
the application's CSS apply to the retained class names.

`render_pdf`, `prepare` and `render_image_pages` automatically choose the static
print representation. Use `document.compile(target="pdf")` to inspect that
source, or `target="html"` for ordinary HTML controls.

## Explore the component catalog

The [HTML catalog](../assets/bootstrap-alpha6/catalog.html) shows all 23
Bootstrap 5.0.0 component families, plus four groups for layout, forms, content
and utilities. The source is in `examples/component_bootstrap/catalog.py`.

| Area | Included families and helpers |
| --- | --- |
| Content and status | Alerts, badges, cards, list groups, progress, static spinners, toasts |
| Navigation | Breadcrumbs, navs/tabs, navbar, pagination, static scrollspy |
| Grouped state | Accordion, collapse, carousel |
| Actions and overlays | Buttons, button groups, close button, dropdowns, modal, offcanvas, popovers, tooltips |
| Layout and content | Containers, rows/columns, gutters, headings, images/figures, tables, ratios, visually hidden helper |
| Forms | Inputs, textareas, selects, checks/radios/switches, ranges, input groups, floating labels and feedback |

Group helpers derive child IDs from a single group ID and optional item keys.
Set `active`, `open`, `value`, `checked` and selected options to author the
state. Hidden panels remain hidden in unstyled HTML.

PDF controls print values and selections, including masked passwords and
selected options. They do not become fillable PDF fields. Compare the
[form PDF](../assets/bootstrap-alpha6/forms.pdf) and
[form preview](../assets/bootstrap-alpha6/forms-page-1.png) with the HTML catalog.

## What has been checked

The source implementation has focused tests for the component and export
contracts. Its native catalog contains 27 one-page specimens; a separate
80-row table checks pagination and repeated headers. Browser checks exercise
authored states and styled/unstyled HTML at desktop and mobile widths.
The [download manifest](../assets/bootstrap-alpha6/source.json) pins source
files and wheel hashes. The [output verification record](../assets/bootstrap-alpha6/verification.json)
records the published documents and checks.

Alpha 6 includes the stable inline-spacing and rich-table tagging fixes.
Components such as `Strong(...)` can own their content inside table cells without
overlapping marked-content IDs. The [accessible showcase](accessible-showcase.md)
uses this in its program schedule and retains validation of the actual PDF.

Long text cells aligned at the top or baseline, and top-aligned list cells,
can continue across pages. The retained checks cover visible page margins,
repeated headings, and content preserved through direct rendering, prepared
documents, and both HTML exports. Rich-cell continuation with middle or bottom
alignment remains unsupported; layout errors retain the component source ID.
This alpha 6 kit retains the earlier PDF/UA-2 caption-containment limitation.
The [alpha 7 accessible showcase](accessible-showcase.md) includes the correction
and retains validation for both PDF/UA profiles. These specimen checks do not
establish general table conformance.

Document class rules, inherited colors and named-part opacity reach supported
inline SVG content. Isolated translucent groups apply opacity once in saved-PDF
previews. See the [SVG styling contract](https://github.com/fullbleed-engine/fullbleed-official/blob/v2.6.0a6/docs/embedded-stylesheets.md)
for the supported behavior.

Card root styles, custom class rules and named body parts share the corrected
inset-shadow rendering in PDFs and styled HTML exports. Explicit theme and
component font choices take precedence over Bootstrap's variable-based default.
Inline flex items retain their own spacing, and paragraph and heading components
honor authored flex or grid layouts while preserving semantic tags.

This is a bounded catalog, not exhaustive verification of every Bootstrap
combination. Interactive Bootstrap behavior, Sass compilation, browser pixel
parity and accessibility conformance are outside this alpha. PDF layout uses
the engine's print-media/page-width behavior. JavaScript and C# authoring APIs
do not yet include this Bootstrap kit.

Try adding a column, rebranding a card or changing a selected state before
reading the implementation. If a task requires generated HTML or an internal
selector, that is useful feedback for the API design.

[Share an editing task in the design discussion](https://github.com/fullbleed-engine/fullbleed-official/discussions/86){ .md-button }
[Read the complete API guide](https://github.com/fullbleed-engine/fullbleed-official/blob/9da6a672e81fabebb5733aadcdd932355188bac5/docs/component-bootstrap.md)
· [Read the implementation review](https://github.com/fullbleed-engine/fullbleed-official/blob/9da6a672e81fabebb5733aadcdd932355188bac5/docs/component-authoring-next-iteration.md)
· [Review the draft PR](https://github.com/fullbleed-engine/fullbleed-official/pull/85)

The [alpha 4 guide](https://github.com/fullbleed-engine/docs/blob/fff03de311627b15291a527996b94fd3626cd79d/docs/guides/bootstrap-components-preview.md) and [source kit](../assets/bootstrap-alpha4/project.zip) remain available with their original runtime pin and verification records.

The [alpha 5 guide](https://github.com/fullbleed-engine/docs/blob/9aa0b2d9b26d398df58f55c8dd3b240a2457e96e/docs/guides/bootstrap-components-preview.md) retains its original runtime pins and download links.
