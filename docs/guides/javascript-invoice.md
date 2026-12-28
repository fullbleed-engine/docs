---
title: JSON to PDF invoices in JavaScript
description: Turn JSON line items into a PDF invoice in the browser. Try a three-page example, take your order into Node.js or download the offline editor.
---

# Turn JSON into a PDF invoice in JavaScript

Paste an order into the [invoice editor](../assets/json-invoice/index.html) and choose **Render invoice**, or use **Open JSON** to load a file. The browser calculates the total and lays out every page locally. Download the PDF, save the data with **Save JSON** or take the project into Node.js.

[Open the JSON editor](../assets/json-invoice/index.html){ .md-button .md-button--primary }
[View a one-page invoice](../assets/json-invoice/northstar.pdf){ .md-button }
[View all 24 items](../assets/json-invoice/launch.pdf){ .md-button }

[![Northstar invoice data beside the page generated from it.](../assets/json-invoice/editor.png)](../assets/json-invoice/index.html)

## Try a different order

Replace the editor contents with the following JSON. Each hour costs $95.50, so this example totals **$382.00**.

```json
{
  "customer": "June & Oak",
  "reference": "NS-1044",
  "items": [
    { "title": "Print consultation", "hours": 1, "rateCents": 9550 },
    { "title": "Cover artwork", "note": "Two color proofs", "hours": 3, "rateCents": 9550 }
  ]
}
```

The sample accepts 1–50 items, whole hours and rates in US cents. It sums the integer amounts before formatting dollars. The dates, studio address and zero-tax line belong to the fictional Northstar design. Change them in the template before using it for your own work.

Select **24 items** to see how the [larger order](../assets/json-invoice/launch.json) fills three pages. The table headings repeat, the footer counts pages, and the amount due and payment instructions stay together.

## Run the downloaded project

Both ZIPs include your current order. Remove private values before sharing either one.

### Use the order in Node.js

Choose **Node.js ZIP** after rendering. Extract it and run these commands in the project folder with Node.js 22 or newer.

```sh
npm ci --ignore-scripts
npm run render
```

Open `output/invoice/invoice.pdf`. Edit `invoice.json` and run `npm run render` again, or reopen that file in the editor. Use `npm run render:long` for the three-page sample. The ZIP includes [a function for rendering an order in your application](../getting-started/node.md#start-with-a-designed-invoice).

### Keep the editor offline

1. Choose **Browser ZIP** after rendering. The editor will open your order from `current.json`.
2. Extract the ZIP. In its folder, run the command below.
3. Open `http://127.0.0.1:8000/`. You can disconnect from the internet and keep rendering.

```sh
python -m http.server 8000 --bind 127.0.0.1
```

Any local static server works. The browser needs HTTP to load the JavaScript modules and Web Worker. The downloaded folder includes the same runtime as the three starters below, pinned to Fullbleed npm 0.8.4 and engine 2.5.40.

## Generate a PDF from your own code

To use the template without the editor, save this module as `render.js` next to `index.html` in the extracted **Browser ZIP**. Call `renderInvoice(order)` from another module on that page. It returns PDF bytes as a `Uint8Array`.

```js
import { createRenderer } from './fullbleed/client.js';
import { fillInvoice } from './invoice.js';

const renderer = createRenderer({
  assetBaseUrl: new URL('./fullbleed/', import.meta.url),
});

async function source(name) {
  const response = await fetch(new URL(name, import.meta.url));
  if (!response.ok) throw new Error('Could not load ' + name);
  return response.text();
}

const layout = Promise.all([source('invoice.html.txt'), source('invoice.css')]);

export async function renderInvoice(order) {
  const [template, stylesheet] = await layout;
  const { html } = fillInvoice(order, template);
  const css = stylesheet.replaceAll('{{ink}}', '#17382e');
  const { pdf } = await renderer.renderPdf({ html, css, maxPages: 12 });
  return pdf;
}
```

Edit [the HTML template](../assets/json-invoice/invoice.html.txt) for the studio name, payment terms and column labels. Edit [the print stylesheet](../assets/json-invoice/invoice.css) for margins, fonts and the page counter. [The data adapter](../assets/json-invoice/invoice.js) escapes customer and item text and turns the array into table rows.

## Choose a frontend

These projects open on the same Northstar design. Each ZIP contains a complete Vite project with its own dependency lockfile. The first build needs an internet connection.

| Start with | Try the invoice | Get the project |
| --- | --- | --- |
| [Plain JavaScript](browser-pdf.md) | [Open the JavaScript editor](../assets/browser-demo/index.html?design=invoice) | [Download JavaScript](../assets/browser-starter/project.zip) |
| [React and TypeScript](react-pdf.md) | [Open the React editor](../assets/react-demo/index.html?design=invoice) | [Download React](../assets/react-starter/project.zip) |
| [Vue and TypeScript](vue-pdf.md) | [Open the Vue editor](../assets/vue-demo/index.html?design=invoice) | [Download Vue](../assets/vue-starter/project.zip) |

For a spreadsheet with many orders, [make a batch of invoices from CSV](../bulk-invoice-generator.md). For a server process, [generate invoices from JSON with Python](invoices.md).
