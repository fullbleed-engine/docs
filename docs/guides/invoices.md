---
description: Generate PDF invoices from JSON or CSV in Python with Fullbleed. Download a sample PDF and run its complete source.
---
# Generate PDF invoices from Python data

For an editable Letter invoice, run the following command with uv in an empty folder.
The [pip instructions](../getting-started/installation.md#python-stable) use the same release.

```sh
uvx --default-index https://docs.fullbleed.dev/simple fullbleed@2.5.60 demo
```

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
in Colab or local Jupyter. For a large order, [print a multi-page table](#long-table) from one CSV file.

For a bilingual layout, download the [Arabic and English invoice](arabic-pdf.md)
with its fonts included, or the [Chinese and English example](chinese-pdf.md).

## A compact JSON invoice

The [agent-workflow invoice](https://github.com/fullbleed-engine/fullbleed-official/tree/v2.4.0/examples/agent_workflows) loads JSON, escapes text, builds an HTML table, embeds Inter, writes a PDF, and checks that the invoice ID, customer, and total survived rendering.

[Open the PDF](../assets/examples/invoice.pdf) · [View its HTML](../assets/examples/invoice.html) · [View its CSS](../assets/examples/invoice.css)

Run the example suite from the repository root.

```bash
git clone https://github.com/fullbleed-engine/fullbleed-official.git
cd fullbleed-official
python -m pip install -i https://docs.fullbleed.dev/simple fullbleed==2.5.60
python examples/agent_workflows/run_examples.py --out output/examples --json
```

The invoice is written to `output/examples/invoice/document.pdf`. Change the sample data in `examples/agent_workflows/data/invoice.json` and rerun.

## A styled CSV invoice

The [Acme invoice project](https://github.com/fullbleed-engine/fullbleed-official/tree/v2.4.0/examples/acme_invoice) separates the header, body, footer, CSS, and CSV input. Its application code calculates line amounts and totals using Python `Decimal`.

![Generated Acme invoice with four line items and a total.](../assets/examples/acme-invoice.png){ width="440" }

[Download the PDF](../assets/examples/acme-invoice.pdf) · [Read the data contract](https://github.com/fullbleed-engine/fullbleed-official/blob/v2.4.0/examples/acme_invoice/README.md)

Run the following commands from the repository root.

```bash
cd examples/acme_invoice
python report.py
```

Open `output/acme_sample_invoice.pdf`. Edit `data/invoice.csv`, then inspect the regenerated PNG and component diagnostics before delivery.

## Print a multi-page table from CSV { #long-table }

[Open a 300-job invoice](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.60/print_run.pdf) · [Download print_run.py](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.60/print_run.py)

[Install Fullbleed](../getting-started/installation.md#python-stable), save
`print_run.py` and run `python print_run.py`. In `print_run.pdf`, the
column headings appear on all 12 pages. The total follows the final job.

To use your own jobs, save this example as `jobs.csv` beside the Python file.
The unit price is in cents. Enter `85` for a map that costs $0.85.

```csv
description,quantity,unit_cents
"Folded map, 2 colors",100,85
Postcard,50,45
```

Replace the block from `products = [` through `jobs.append(...)` with
the following code. Keep the indentation inside the `if __name__` block.

```python
    import csv

    with Path("jobs.csv").open(encoding="utf-8-sig", newline="") as source:
        jobs = [
            (row["description"], int(row["quantity"]), int(row["unit_cents"]))
            for row in csv.DictReader(source)
        ]
```

Run the script again. The example now fits on one page and totals **$107.50**.
To add rows, append them to the CSV. Use positive integer quantities and
nonnegative integer prices. The template escapes descriptions and calculates
the total in integer cents.

### Keep headings and page numbers in place

- Put labels in `<thead>` and the jobs in `<tbody>`. Fullbleed repeats
  the heading when the table continues onto another page.
- Use `border-collapse: collapse` to give neighboring rows one shared rule.
  Set `break-inside: avoid` on `tr` to keep a job together when it fits.
- Put the grand total after the closing `</table>`. A repeating table footer
  would show it on every page.
- In `@page` use `counter(page)` and `counter(pages)` for the current page
  and total page count. See [page footers](numbered-reports.md#table-rows-and-page-footers).

### Check the printed job numbers { #check-jobs }

A page count alone can miss a dropped or duplicated row. With the original
300-job example, save this as `check_jobs.py` beside `print_run.pdf` and run
`python check_jobs.py`. It reads the text back from the finished PDF.

```python
import re

from fullbleed import extract_pdf_page_texts

result = extract_pdf_page_texts("print_run.pdf")
if not result["ok"]:
    raise ValueError("Could not read the invoice")

pages = [" ".join(page["text"].split()) for page in result["pages"]]
printed = re.findall(r"\bP[0-9]{4}\b", "\n".join(pages))
expected = [f"P{n:04d}" for n in range(1, 301)]
if printed != expected:
    raise ValueError("A job is missing, repeated or out of order")
for number, text in enumerate(pages, 1):
    if "Job Print & finishing Qty Unit price Amount" not in text:
        raise ValueError(f"Missing column headings on page {number}")
print(f"Jobs checked = {len(printed)}, pages = {len(pages)}")
```

You should see `Jobs checked = 300, pages = 12`. The list comparison
preserves duplicates and order. For the two-row CSV, use `range(1, 3)`.
For your own invoices, compare the printed IDs with the IDs in your source
data. This checks the text. Open the PDF to check spacing and clipping.

### How long does a large invoice take?

Fullbleed 2.5.60 reuses column widths and interior row heights when
paginating tables with collapsed borders. We compared the release wheels
on one Linux x86-64 machine using the [Fagus test invoice](https://github.com/nforst/fagus/blob/1e1286d9104592f25a47b08b92e4b5431b15a9f7/tools/gen.py).
That template produces 19 pages at 300 lines. The print shop example above
uses a more compact layout.

| Lines | Pages | 2.5.59 median | 2.5.60 median |
| ---: | ---: | ---: | ---: |
| 1 | 1 | 52.4 ms | 52.7 ms |
| 30 | 3 | 344.1 ms | 164.0 ms |
| 60 | 5 | 708.4 ms | 230.5 ms |
| 150 | 10 | 2,847.4 ms | 532.4 ms |
| 300 | 19 | 9,467.6 ms | 1,045.1 ms |

Each column uses five runs on CPython 3.10.12 under WSL 2.
We alternated version order, warmed up each engine with one line and
timed `render_pdf` with the same Inter fonts and HTML. At each size, both
versions produced identical PDF bytes. Your timings will depend on the
template, fonts and hardware.

[Inspect the raw timings and hashes](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.60/release-verification.json)
under `measurements`. To measure a separate, self-contained example on
your own machine, download [benchmark_table_pagination.py](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.60/benchmark_table_pagination.py)
and run it with either installed version.

```sh
python benchmark_table_pagination.py --rows 30 150 300 --repeats 5
```

## Scale to multiple invoices

[Open the bulk invoice generator](../bulk-invoice-generator.md) to group spreadsheet rows by invoice number. Review a PDF for each customer and download the Python or Node.js code to repeat the batch locally.

Use ordinary rendering when document structure changes substantially. Use [compiled bindings](bank-statements.md) when you have a family of documents with repeatable structure. Choose the reflow API if text or table length can change pagination.

## Ask about your invoice

[Ask a usage question in Q&A](https://github.com/fullbleed-engine/fullbleed-official/discussions/new?category=q-a)
with your data source, language or framework, and the change you are trying to
make. Include a small fictional example and the expected result. For a rendering
error, [open a bug report](https://github.com/fullbleed-engine/fullbleed-official/issues/new?template=bug_report.yml)
with the package version and platform.
