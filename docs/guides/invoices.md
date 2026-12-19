---
description: Generate PDF invoices from JSON or CSV in Python with Fullbleed. Download a sample PDF and run its complete source.
---
# Generate PDF invoices from Python data

For an editable Letter invoice on Linux or macOS, run `uvx fullbleed@2.5.56 demo` with uv.
On Windows, use the [2.5.56 wheel instructions](../getting-started/installation.md#windows-256).
Open `fullbleed-demo/output/invoice.pdf`, then [change its data or
styles](../cli/commands.md#demo) and run the Python script again.

Enter line items and tax in the [free invoice generator](../invoice-generator.md).
Choose [Download Python project](../invoice-generator.md#run-the-same-template-in-python)
to keep the A4 template, fonts, and data. Edit the HTML and CSS or call
`render_pdf(data)` from your own application.

[Make an invoice](../invoice-generator.md){ .md-button .md-button--primary }
[Download the Python web starter](../assets/python-web/project.zip){ .md-button }

To edit the layout in the [HTML/CSS playground](../playground.md), change the sample customer name in the HTML editor, select
**Render PDF**, and download the result. It needs no account or installation.
On a phone, select **Edit source** first. Under **Files and projects**, choose
Python or Node.js, then **Download project** to save the edited HTML/CSS, fonts,
and a renderer so you can continue locally.

The playground's sample amounts are static text. For calculated totals and a
PDF response from your application, follow the
[Python starter's FastAPI, Flask, or Django setup](web-frameworks.md#set-up-the-examples).
That download includes the source, templates, fonts, and fictional records.

To change Python data in a notebook, [try the invoice notebook](../getting-started/notebook.md)
in Colab or local Jupyter. For JSON and CSV input, use the examples below.

For a bilingual layout, download the [Arabic and English invoice](arabic-pdf.md)
with its fonts included, or the [Chinese and English example](chinese-pdf.md).

## A compact JSON invoice

The [agent-workflow invoice](https://github.com/fullbleed-engine/fullbleed-official/tree/v2.4.0/examples/agent_workflows) loads JSON, escapes text, builds an HTML table, embeds Inter, writes a PDF, and checks that the invoice ID, customer, and total survived rendering.

[Open the PDF](../assets/examples/invoice.pdf) · [View its HTML](../assets/examples/invoice.html) · [View its CSS](../assets/examples/invoice.css)

To run the complete example suite:

```bash
git clone https://github.com/fullbleed-engine/fullbleed-official.git
cd fullbleed-official
python -m pip install fullbleed
python examples/agent_workflows/run_examples.py --out output/examples --json
```

The invoice is written to `output/examples/invoice/document.pdf`. Change the sample data in `examples/agent_workflows/data/invoice.json` and rerun.

## A styled CSV invoice

The [Acme invoice project](https://github.com/fullbleed-engine/fullbleed-official/tree/v2.4.0/examples/acme_invoice) separates the header, body, footer, CSS, and CSV input. Its application code calculates line amounts and totals using Python `Decimal`.

![Generated Acme invoice with four line items and a total.](../assets/examples/acme-invoice.png){ width="440" }

[Download the PDF](../assets/examples/acme-invoice.pdf) · [Read the data contract](https://github.com/fullbleed-engine/fullbleed-official/blob/v2.4.0/examples/acme_invoice/README.md)

From the repository checkout:

```bash
cd examples/acme_invoice
python report.py
```

Open `output/acme_sample_invoice.pdf`. Edit `data/invoice.csv`, then inspect the regenerated PNG and component diagnostics before delivery.

## Scale to multiple invoices

[Open the bulk invoice generator](../bulk-invoice-generator.md) to group spreadsheet rows by invoice number. Review a PDF for each customer and download the Python or Node.js code to repeat the batch locally.

Use ordinary rendering when document structure changes substantially. Use [compiled bindings](bank-statements.md) when you have a family of documents with repeatable structure. Choose the reflow API if text or table length can change pagination.

## Ask about your invoice

[Ask a usage question in Q&A](https://github.com/fullbleed-engine/fullbleed-official/discussions/new?category=q-a)
with your data source, language or framework, and the change you are trying to
make. Include a small fictional example and the expected result. For a rendering
error, [open a bug report](https://github.com/fullbleed-engine/fullbleed-official/issues/new?template=bug_report.yml)
with the package version and platform.
