---
title: Generate PDFs in Python with HTML/CSS or components
description: Create your first PDF from HTML/CSS or Python components. Copy either complete example, use bundled fonts, and render the same invoice.
search:
  boost: 2
---
# Create your first PDF in Python

[Download the 16-page Python handbook](https://github.com/fullbleed-engine/fullbleed-official/releases/download/mkdocs-fullbleed-v0.1.0/python-guide.pdf)
for offline reading, or [build a PDF from your own MkDocs site](../guides/mkdocs-pdf.md).

Generate a sample invoice on Windows, macOS or Linux with
[uv](https://docs.astral.sh/uv/). Run this in an empty folder.

```sh
uvx --default-index https://docs.fullbleed.dev/simple fullbleed@2.5.72 demo
```

Open `fullbleed-demo/output/invoice.pdf`.
[Edit the data, template and colors](../cli/commands.md#demo) or
[restyle the invoice in VS Code, Codex or Claude Code](../guides/ai-agents.md#editor-setup).

Prefer to try it before setting up Python? [Open the browser playground](../playground.md)
to edit HTML/CSS and download a PDF or runnable project. Use the
[invoice notebook](notebook.md) to work with Python data in Colab, or
[make an invoice](../invoice-generator.md) and download its Python project.

Choose **HTML/CSS** to bring a template, or **Python components** to compose
a document with functions. Both examples below use the stable API, embed
the bundled Inter font, and write the same one-page invoice.

Install [Fullbleed from the wheel index](installation.md#wheel-index) in
your [virtual environment](installation.md#use-a-virtual-environment).
If you [created the Conda environment](../conda.md), activate
it and skip this pip command.

```bash
python -m pip install -i https://docs.fullbleed.dev/simple fullbleed==2.5.72
```

Choose one tab and save its complete example as `hello.py`. These examples are
checked with Fullbleed **2.5.72**.

=== "HTML/CSS"

    ```python
    from importlib.resources import files
    from pathlib import Path
    import fullbleed

    font = files("fullbleed_assets").joinpath("fonts/Inter-Variable.ttf")
    engine = fullbleed.PdfEngine(font_files=[str(font)])
    html = '<h1 class="invoice-title">Invoice INV-1042</h1><p>Consulting: USD 1,200.00</p>'
    css = """
    @page { size: A4; margin: 20mm; }
    body { font-family: Inter; color: #203a36; }
    .invoice-title { color: #175c52; }
    """
    pdf = engine.render_pdf(html, css)
    Path("invoice.pdf").write_bytes(pdf)
    ```

=== "Python components"

    ```python
    from importlib.resources import files
    from pathlib import Path
    import fullbleed
    from fullbleed.ui import Document, Heading, Paragraph

    @Document(
        title="Invoice INV-1042",
        styles={
            "@page": {"size": "A4", "margin": "20mm"},
            "body": {"font_family": "Inter", "color": "#203a36"},
            ".invoice-title": {"color": "#175c52"},
        },
    )
    def Invoice(number, description, amount):
        return (
            Heading("Invoice ", number, level=1, class_name="invoice-title"),
            Paragraph(description, ": ", amount),
        )

    font = files("fullbleed_assets").joinpath("fonts/Inter-Variable.ttf")
    engine = fullbleed.PdfEngine(font_files=[str(font)])
    invoice = Invoice("INV-1042", "Consulting", "USD 1,200.00")
    Path("invoice.pdf").write_bytes(invoice.render_pdf(engine))
    ```

In the component example, `Invoice(...)` receives ordinary Python arguments. `@Document(styles=...)`
attaches the stylesheet to its result. The heading's
`class_name="invoice-title"` matches the `.invoice-title` rule; the HTML/CSS
example uses the same class and values.

Run it and open the resulting file:

```bash
python hello.py
python -m fullbleed inspect pdf invoice.pdf --json
```

For a PNG preview of the finalized PDF, continue to the [font and preview walkthrough](first-pdf.md).

Continue with [reusable components, lists, and styles](../guides/python-components.md)
or the [designed HTML/CSS invoice](../guides/invoices.md). The separate
[component alpha](../guides/component-preview-11.md) adds portable component
styles, themes, named parts, and styled/unstyled HTML export. It has its own
explicit installation instructions; the examples above use the stable
`fullbleed.ui` API. The [release-status guide](../guides/component-status.md)
explains the distinction and the remaining stabilization work.

## Print a 4 × 3 inch receipt

[![Northstar Studio receipt for three archival prints, USD 48.00.](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.56/fullbleed-2.5.56-receipt.png){ width="288" }](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.56/fullbleed-2.5.56-receipt.pdf)

[Download the receipt examples](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.56/fullbleed-2.5.56-receipt.zip){ .md-button }
[Open the PDF](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.56/fullbleed-2.5.56-receipt.pdf)

Compare the HTML and CSS in `receipt.py` with the Python functions in
`component.py`. The component sets `class_name="total"` to pick up the
`.total` rule from the document stylesheet.
The three examples produced the same PDF bytes with
[Fullbleed 2.5.56 on Windows](https://github.com/fullbleed-engine/fullbleed-official/releases/tag/v2.5.56).

Run `python receipt.py` or `python component.py` from the extracted folder.
Change `USD 48.00` and run it again to update `receipt.pdf`.

## Print a 300-line invoice { #long-invoice }

[Open the 12-page PDF](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.60/print_run.pdf) · [Download print_run.py](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.60/print_run.py)

Save `print_run.py` in an empty folder and run `python print_run.py` with
the environment above. Open `print_run.pdf`. Page 2 starts with job
**P0023** and the column headings repeat. The final page ends with
**P0300** and a total of **$54,060.00**.

To print your own data, replace the loop that builds `jobs` with a list of
descriptions, quantities and unit prices in cents. For example, try
`jobs = [("Folded map", 100, 85), ("Postcard", 50, 45)]`. Run the script
again. Both jobs now fit on one page and the total is **$107.50**.

The template uses a single HTML table. Put the column labels in `<thead>`
and the jobs in `<tbody>`. Use `border-collapse: collapse` to share the
rules between rows. The `@page` rule adds the invoice number and page
count. The total follows the table so it prints once.
[Check that every job printed once](../guides/invoices.md#check-jobs)
with a short Python script.

## Print a 4 × 6 inch pickup ticket { #pickup-ticket }

[Open the PDF](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.59/pickup.pdf) · [Download ticket.py](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.59/ticket.py) · [Compare 2.5.58 and 2.5.59](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.59/fullbleed-2.5.59-layouts.html)

Save `ticket.py` in a new folder. With the same Python environment, run
`python ticket.py` and open `pickup.pdf`. Print at actual size on 4 × 6 inch
paper. To reuse the template, edit the customer, pickup window and items
at the end of the file and run it again.

The shop name and status share a flex row. The badge fills its own container
with `width: 100%`. The customer block uses `height: fit-content` to reserve
space for the pickup window before the order lines begin.

## Print a folder of PNG images

[Make a PDF contact sheet](../guides/png-contact-sheet.md) with numbered
captions and six images per page. The Python example keeps transparent
pixels and adds pages as you add files.

## Print an itinerary from JSON

[Download a six-stop ride card](../guides/printable-itinerary.md). Change
the times and distances in a JSON file, then render a one-page A5 schedule.
The example uses nested flex columns to keep the regrouping note below
the last row.

## Start with a complete project

For a component-based report with vendored assets and verification output, run these commands in a new directory:

```bash
mkdir my-report
cd my-report
python -m fullbleed init .
python report.py
```

Open `output/report.pdf`. The project includes Python components, CSS, bundled Inter, Bootstrap assets, a PNG preview, and structured diagnostics. Read its `SCAFFOLDING.md` before reorganizing the project.

The first command creates an editable invoice project. The second renders it.
The [demo command](../cli/commands.md#demo) combines both steps starting in 2.5.55.

```bash
python -m fullbleed new local invoice my-invoice
python my-invoice/report.py
```

Open `my-invoice/output/invoice.pdf`. Edit `my-invoice/data.json` to change the
company, customer, dates, and line items, then rerun the script. Edit the HTML
and CSS in `my-invoice/templates` to change the design. The starter calculates
amounts, embeds Inter, and writes PNG previews. Its README explains decimal
rounding and the standard-library `${placeholder}` template syntax.

For an account statement or an accessibility-first document:

```bash
python -m fullbleed new local statement my-statement
python my-statement/report.py
python -m fullbleed new local accessible my-accessible-document
python my-accessible-document/report.py
```

The statement also has editable `data.json`. The accessible starter uses Python
components and writes its PDF, previews, and internal validation reports into
`my-accessible-document/output`. Those checks support authoring and debugging;
they do not establish independent PDF/UA certification.

Have a logo or chart in memory? [Use image bytes for both a PDF and a PNG preview](../guides/bundled-assets.md) and limit local image access for each render.

Printing several orders? [Share one engine across worker threads](../guides/python-concurrency.md) and compare each PDF with a single-worker run.

## Bring your own HTML and CSS

```bash
python -m fullbleed render --html invoice.html --css invoice.css --out invoice.pdf
```

Use explicit local assets. See [supported CSS and known gaps](../css-coverage.md) when adapting an existing template.

If your HTML already contains `<style>` elements, see
[render a complete HTML document](../guides/complete-html.md). Fullbleed 2.5.26
adds embedded stylesheet support, including print-media rules and page settings.

Printing labels or signs? [Set custom paper sizes in CSS](../guides/custom-paper-sizes.md)
with a complete shelf-card project and checks of the actual PDF dimensions.

## Other installation options { #install-from-github-releases }

The commands above use the 2.5.72 GitHub wheels. To keep using PyPI,
[install 2.5.66](installation.md#python-stable). Both releases can print
this invoice. Use 2.5.72 to [check Hindi text](../guides/hindi-pdf.md#copy-text),
[time nested HTML](../guides/performance.md#nested-templates),
[compare PDF sizes](../guides/pdf-size.md),
[print a wide appendix](../guides/portrait-and-landscape-pdf.md),
[print a survey with running headers](../guides/running-headers-and-footnotes.md),
[print fractions and an answer key](../guides/fraction-worksheet.md)
or [write equations with MathML](../guides/mathml-pdf.md).

[Examples and generated PDFs](../examples.md) · [Web framework examples](../guides/web-frameworks.md) · [Python API](../engine/pdf-engine.md) · [CLI reference](../cli/commands.md)

Ask a question or share a document in [GitHub Discussions](https://github.com/fullbleed-engine/fullbleed-official/discussions/6).
