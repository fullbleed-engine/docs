---
title: Convert CSV and TSV to PDF with Node.js or in your browser
description: Print CSV and TSV files as searchable PDF tables. Choose columns by name, repeat headings, keep leading zeros and apply print CSS with the Fullbleed CLI or JavaScript.
---

# Convert CSV and TSV to PDF

For a one-off export, [open the spreadsheet editor](https://fullbleed-engine.github.io/fullbleed-node/csv/)
and paste a range from Excel or Google Sheets. For a report you run every
week, save your sheet as UTF-8 CSV or TSV and run this command with Node.js 22
or newer.

```sh
npx fullbleed@0.17.0 csv orders.csv
```

Open `orders.pdf` beside the original file. This command prints **every column**.
To keep internal fields off a shared report, select the headings you want to print.

Printing addresses? [Make mailing labels from your spreadsheet](mailing-labels.md).
You can skip used positions and print a test sheet before loading label stock.

## Make a pick list without prices

The sample print shop tracks six fields. The packer needs the order number,
print, size, paper and quantity. The unit cost stays in the spreadsheet.

[Download the example](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.17.0/pick-list.zip){ .md-button .md-button--primary }
[Open the PDF](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.17.0/pick-list.pdf){ .md-button }

Extract the ZIP and run this from its folder. The command creates `new-list.pdf`
so you can compare it with the included `pick-list.pdf`.

```sh
npx fullbleed@0.17.0 csv press.csv --title "Print room pick list" --css press.css --column Order --column Print --column Size --column Paper --column Qty -o new-list.pdf
```

Check the first line for order **0007**, the print **Low tide, Étretat** and
a quantity of **4**. The quotes in [press.csv](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.17.0/press.csv)
keep the comma inside the name. Search the PDF for `46.75`, the first unit
cost. It should be absent.

[![Print room pick list with seventeen orders, a right-aligned quantity column and spaces for two signatures](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.17.0/pick-list.png){ width="520" loading=lazy }](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.17.0/pick-list.pdf)

Try changing just the first unit cost and printing under a fresh name.
The two PDFs should match. Then change the quantity to `6` and print again.
This time the first row updates. When using real orders, share the finished
PDF and keep the source files private.

### Keep the right fields next week

- Repeat `--column` for each heading in print order. Use quotes around names
  with spaces. Match the spelling, case and spaces in the header row.
- Source columns can move. A missing selection, repeated heading, blank
  heading or row with the wrong field count stops the export.
- Fullbleed detects commas, tabs and semicolons from the header. If the
  header mixes separators, choose `--delimiter comma`, `--delimiter tab` or
  `--delimiter semicolon`. Double a literal quote inside a quoted field.
- Save to a new filename or use `--force` to replace an existing PDF after a
  successful render. Use `-` as input and `-o result.pdf` to read a pipeline.

### Change the look

Edit [press.css](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.17.0/press.css)
to change the running header, type and table rules. For example, the following
selectors refer to the fifth **printed** column. It stays right aligned when
someone moves `Qty` to the start of the source file.

```css
th.fb-col-5 { background: #a83b24; }
.fb-col-5 { text-align: right; }
td.fb-col-5 { font-weight: bold; }
```

For a wider sheet, try `--landscape --paper Letter --compact`. Headings
repeat on the next page. Fullbleed splits wide tables into groups of five
columns in portrait or seven in landscape. The first column repeats in each
group so you can follow the same order across pages. Change the group size
with `--columns-per-page` or repeat two identifiers with `--repeat-columns 2`.

## Print the same list from JavaScript

The ZIP includes [pick-list.mjs](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.17.0/pick-list.mjs).
From the extracted folder, run these commands to create `from-api.pdf`.
Use `--prefix .` to keep the install in this folder even if a parent
directory has its own `package.json`.

```sh
npm install --prefix . --save-exact fullbleed@0.17.0
node pick-list.mjs
```

The script reads `press.csv` and `press.css` as UTF-8. The same authoring
step works with CSV text from a browser file input.

```js
import { prepareCsv } from 'fullbleed/table';

const documentInput = prepareCsv(source, {
  columns: ['Order', 'Print', 'Size', 'Paper', 'Qty'],
  title: 'Print room pick list',
  css,
});
```

In Node.js, pass `documentInput` to `renderPdf` from `fullbleed`. With the
[browser SDK](browser-pdf.md#add-the-browser-sdk-to-an-existing-app), use
`await file.text()` for `source` and pass the result of `prepareCsv` to
`renderer.renderPdf`. Omit `columns` only when you want all fields.

The CLI and `prepareCsv` accept one heading row and up to 10,000 data rows
with up to 64 columns. Each cell can contain up to 480 UTF-16 code units.
The CLI reads up to 4,000,000 bytes of CSV and CSS together.
Generated HTML and CSS also have a 4,000,000-byte limit. Long tables may need
smaller batches. The interactive spreadsheet editor has separate limits.

[See the input limits and CLI flags](https://github.com/fullbleed-engine/fullbleed-node/blob/v0.17.0/docs/cli.md#print-csv-and-tsv)
or start with [JavaScript records](tanstack-table-pdf.md#print-an-array-in-nodejs),
[a pandas DataFrame](pandas-to-pdf.md) or
[one invoice per spreadsheet row](../bulk-invoice-generator.md).
