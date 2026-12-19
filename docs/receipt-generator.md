---
title: Free thermal receipt generator for PDF and PNG
description: Make a variable-length receipt at 384 or 576 dots wide. Save a searchable PDF, a 203 dpi PNG and a working Python project with the same design and data.
hide:
  - navigation
  - toc
search:
  boost: 2
---

<link rel="stylesheet" href="../assets/receipt-generator/editor.css">

<div id="roll">
  <div class="r-head">
    <div>
      <h1>Thermal receipt generator</h1>
      <p>Make a receipt that fits the order. Your data stays in this tab. <a href="#receipt-python">Use it in Python</a></p>
    </div>
    <div class="r-tools">
      <button type="button" id="r-open" disabled>Open JSON</button>
      <input hidden id="r-file" type="file" accept=".json,application/json" aria-label="Saved receipt">
      <button type="button" id="r-save" disabled>Save JSON</button>
    </div>
  </div>
  <p id="r-notice" role="alert" hidden></p>
  <div class="r-layout">
    <div id="r-editor" spellcheck="false" role="region" aria-label="Edit receipt">
      <div class="r-tools">
        <h2>Order details</h2>
        <button id="r-clear" class="r-text" disabled>Start blank</button>
        <button id="r-sample" class="r-text" disabled>Use sample</button>
      </div>
      <fieldset id="r-fields" disabled>
        <div class="r-grid">
          <label>Shop name<input name="shop" maxlength="36" autocomplete="off"></label>
          <label>Location (optional)<input name="place" maxlength="56" autocomplete="off"></label>
          <label>Receipt number<input name="number" maxlength="10" autocomplete="off"></label>
          <label>Date<input name="date" type="date" autocomplete="off"></label>
        </div>
        <h2>Items</h2>
        <div class="r-row r-labels" aria-hidden="true"><span>Description</span><span>Qty</span><span>Unit price</span></div>
        <div id="r-items"></div>
        <button type="button" id="r-add">+ Add item</button>
        <template id="r-row">
          <div class="r-row">
            <input name="description" maxlength="80" autocomplete="off">
            <input name="quantity" inputmode="numeric" maxlength="2" autocomplete="off">
            <input name="price" inputmode="decimal" maxlength="7" autocomplete="off">
            <button type="button" class="r-remove">×</button>
          </div>
        </template>
        <div class="r-grid">
          <label>Currency<select name="currency"></select></label>
          <label>Tax (%)<input name="tax_percent" inputmode="decimal" maxlength="7" autocomplete="off"></label>
          <label class="r-span">Footer (optional)<input name="note" maxlength="100" autocomplete="off"></label>
        </div>
        <div class="r-tools r-bottom">
          <label><input type="checkbox" name="mark"> Show citrus mark</label>
          <a href="#r-preview" class="r-jump">See preview ↓</a>
          <output id="r-total" aria-label="Total"></output>
        </div>
      </fieldset>
    </div>
    <div id="r-preview" role="region" aria-label="Receipt preview">
      <div class="r-tools">
        <h2>Print width</h2>
        <div class="r-width" role="group" aria-label="Print head width">
          <button data-dots="384" aria-pressed="false" disabled>384 dots</button>
          <button data-dots="576" aria-pressed="true" disabled>576 dots</button>
        </div>
      </div>
      <div class="r-stage" role="region" tabindex="0" aria-label="Scroll to see the full receipt">
        <img id="r-paper" alt="Receipt rendered from the saved PDF" hidden>
        <p id="r-wait">Loading the receipt editor…</p>
      </div>
      <p role="status" id="r-status"></p>
      <div class="r-tools r-downloads">
        <button type="button" id="r-pdf" disabled>Download PDF</button>
        <button type="button" id="r-png" disabled>PNG</button>
        <button type="button" id="r-python" disabled>Python ZIP</button>
        <button type="button" id="r-retry" hidden>Try again</button>
      </div>
    </div>
  </div>
  <noscript>Enable JavaScript to edit a receipt here or use the Python download below.</noscript>
</div>
<script type="module" src="../assets/receipt-generator/app.js"></script>

[Download the sample Python project](assets/receipt-generator/fullbleed-receipt.zip){ .md-button }
[Open the sample PDF](assets/receipt-generator/sample.pdf){ .md-button }

## Choose the width for your thermal printer

Check your printer's **printable dots per line**. Roll width includes the
unprinted edges. For example, a 58 mm roll might have a 384-dot head and an
80 mm roll might have a 576-dot head. This generator uses **203 dpi**.

| Head | Width of the PDF page | Width of the PNG |
| --- | ---: | ---: |
| 384 dots | 48.05 mm | 384 pixels |
| 576 dots | 72.07 mm | 576 pixels |

Save the PDF for selectable text or use the PNG with your printer software.
Check the result at actual size on your hardware. Your driver may need to
convert the image to black and white. This page generates files without
connecting to a printer.

Edit up to 32 items. Use whole quantities and prices with up to two decimal
places. Tax is applied once to the subtotal and rounded to the nearest cent,
with halves rounded up. The currency sets the label. For a document with
due dates and payment instructions, use the [invoice generator](invoice-generator.md).

## Generate variable-length receipts in Python { #receipt-python }

Choose **Python ZIP** to download your data, HTML templates, CSS, fonts
and a runnable script. The [sample project](assets/receipt-generator/fullbleed-receipt.zip)
works without opening the editor. Extract either ZIP and run these commands
there in a [virtual environment](getting-started/installation.md#use-a-virtual-environment).

```sh
python -m pip install -r requirements.txt
python render.py
```

Open `output/receipt.pdf` and `output/receipt.png`. To print a different
order, change `data.json`. Or import the renderer in a script beside `render.py`.

```python
import json
from pathlib import Path
from render import render

order = json.loads(Path("data.json").read_text(encoding="utf-8"))
order["dots"] = 384
order["items"].append({"description": "Market bag", "quantity": "1", "price": "2.50"})
pdf, png = render(order)
Path("order.pdf").write_bytes(pdf)
Path("order.png").write_bytes(png)
```

**How does the paper length change?** The helper in `paper.py` uses Fullbleed's
pagination trace to measure the bottom edge of the layout. It checks that the
content still fits on one page at that height, writes the PDF and makes a PNG
from the saved file. That avoids drawing a full roll image to find the last
line. The maximum height is 4,096 PDF points.

To change the design, edit `receipt.txt`, `item.txt` and `receipt.css` in the
ZIP. Keep content in normal flow with padding inside the main block. The
measurement covers layout boxes. Ink from transforms or content positioned
outside them can extend beyond the sheet. For a fixed label size, see
[custom paper sizes](guides/custom-paper-sizes.md).

The browser uses Fullbleed 2.5.51 in a worker. The Python project pins
2.5.54. Their file bytes can differ. Editing stays local to the tab.
Save the JSON to reopen it here later. The JSON and ZIP include order
details, so keep them private.
