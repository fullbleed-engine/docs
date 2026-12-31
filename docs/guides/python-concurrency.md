---
title: Generate multiple PDFs in parallel with Python threads
description: Share a configured Fullbleed engine across four Python worker threads. Print four nursery pick lists from one CSV and check every row against the original order.
---

# Print four PDFs from one Python engine

A nursery has four orders ready for dispatch. Each greenhouse needs a page
listing the plants to pull, a tray count and space to sign off. The office
needs one PDF per order. A pool of Python threads can handle the four orders
with one set of fonts and one `PdfEngine`.

[Download the Python project](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.64/fullbleed-2.5.64-python-threads.zip){ .md-button .md-button--primary }
[Open the five-page order](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.64/dispatch-41.pdf){ .md-button }

[![First page of the Beacon Hill pick list with rows for greenhouse A, quantities and checkboxes](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.64/dispatch-41.png){ width="420" }](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.64/dispatch-41.pdf)

## Run the pick lists

Extract the ZIP. Open a terminal next to `print_orders.py` in a Python 3.10+
virtual environment and run

```sh
python -m pip install --only-binary=:all: --index-url https://docs.fullbleed.dev/simple fullbleed==2.5.64
python print_orders.py --preview
python check_orders.py
```

The `dispatch` directory contains four five-page PDFs, a first-page preview for
each and a JSON file with the output hashes. The checker reads the PDFs and
compares all 480 lines and the greenhouse totals with `orders.csv`.

To see what changes, find `41,A,Sweet basil,72,8` in the CSV and change the
last number to `12`. Run `python print_orders.py --out revised --preview` and
`python check_orders.py revised`. Greenhouse A should pick four more trays
for order 41. The other orders should be identical. Choose a new output
directory for each run to keep the originals.

## Try a minimal thread pool

Here is the same pattern without the CSV and layout code. Save it as
`orders.py` and run `python orders.py` in an empty folder. The workers return
PDF bytes. The main thread writes a file named for each order.

```python
from concurrent.futures import ThreadPoolExecutor
from html import escape
from importlib.resources import files
from pathlib import Path

from fullbleed import PdfEngine

font = files("fullbleed_assets").joinpath("fonts/Inter-Variable.ttf")
engine = PdfEngine(font_files=[str(font)], document_title="Dispatch notes")
css = """
    @page { size: A5; margin: 18mm }
    body { font: 12pt Inter; color: #163933 }
    h1 { font-size: 28pt; border-top: 4pt solid #137763; padding-top: 8pt }
"""
orders = [(41, "Cedar"), (42, "Juniper"), (43, "Maple & Pine"), (44, "Alder")]


def render(order):
    number, customer = order
    html = f"<h1>Order {number}</h1><p>Ship to {escape(customer)}</p>"
    return number, engine.render_pdf(html, css)


with ThreadPoolExecutor(max_workers=4) as pool:
    for number, pdf in pool.map(render, orders):
        with Path(f"order-{number}.pdf").open("xb") as output:
            output.write(pdf)
```

## Decide what to share

- Configure assets and metadata before launching the pool. Supply the HTML
  and CSS separately for each document. The project uses
  `render_pdf_with_glyph_report` to flag missing fonts before saving an order.
- Changing a setting during a render raises `RuntimeError`. Use separate
  engines for different document titles or font sets. Give file-writing
  methods distinct paths, including preview and hash destinations.
- Start with a small pool. Each document needs memory for layout and output.
  Measure time and peak memory on your workload before adding workers.
- On Fullbleed 2.5.63 or earlier, give each worker its own engine or render
  one document at a time. Sharing one can raise an “already in use” error.

## Check a batch against a serial run

With the same CSV, template and fonts, run the project with one worker and
then four. The sample fixes the document timestamp so you can compare bytes.

```sh
python print_orders.py --workers 1 --out one
python print_orders.py --workers 4 --out four
python check_orders.py one --compare four
```

The last command reads both batches, checks their contents and compares
the SHA-256 hashes. Review the layout separately when changing `print.css`
or adding longer product names.

To stop a slow job after a deadline, [run each PDF in a separate Python process](python-pdf-timeout.md).
For one PDF that combines many records, see [statements and notices](bank-statements.md).
For details on concurrent reads and overlapping configuration changes, see the
[regression tests](https://github.com/fullbleed-engine/fullbleed-official/blob/v2.5.64/tests/test_fullbleed_concurrent_rendering.py).
