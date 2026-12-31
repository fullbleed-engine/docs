---
title: Export TanStack Table to PDF in React and Node.js
description: Download a PDF of sorted, filtered or selected rows in React. Keep hidden columns out, repeat headings on long tables and run the same example in Node.js.
---

# Export TanStack Table to PDF in React

Try filtering the orders by **Maple**. Sort by **Qty**, uncheck **Show values**
and download the PDF. The three matching products print in the order you chose,
without the price column.

[Try the table](https://fullbleed-engine.github.io/fullbleed-node/table/){ .md-button .md-button--primary }
[Download the React project](https://fullbleed-engine.github.io/fullbleed-node/table/table-project.zip){ .md-button download="table-project.zip" }

The demo uses fictional orders. The table, preview and download run in your
browser. For a file you already have, [open a CSV](https://fullbleed-engine.github.io/fullbleed-node/csv/)
or [print selected columns with `prepareCsv`](csv-to-pdf.md#print-the-same-list-from-javascript).
For an array of records on your server, [start with Node.js](#print-an-array-in-nodejs).

For other grids, [print a filtered MUI X Data Grid](mui-data-grid-pdf.md)
or [export a selection across AG Grid Community pages](ag-grid-pdf.md).

## Choose which rows to print

The example uses TanStack Table 9.3.3 with React 19.3.0 and Fullbleed 0.16.0.
It reads the table's row model, so a virtualized grid can include records
outside the visible screen. Decide what the export button means first.

- **This page** uses `table.getRowModel().rows`.
- **All matches** uses `table.getPrePaginatedRowModel().rows` to keep the sort order across pages.
- **Selected** filters all matches with `row.getIsSelected()`. A selection on another page still counts.

In TanStack Table 8.21.3 use `getPrePaginationRowModel()` for all matches.
With server-side pagination or filtering, the client can only print records
it has received. Run the same query on the server to export additional rows.

## Keep display and print fields separate

Use a list of printable column IDs and intersect it with the current visible
columns. This version handles flat records with a single header row. It keeps
item codes such as `0017` as strings and formats the printed value from two
fields. React cell controls and other record properties stay out of the report.

```js
import { prepareTable } from 'fullbleed/table';

const fields = new Map([
  ['sku', { key: 'sku', header: 'Item' }],
  ['product', { key: 'product', header: 'Product' }],
  ['units', { key: 'units', header: 'Qty', align: 'right' }],
  ['total', {
    header: 'Value', align: 'right',
    value: row => '$' + (row.units * row.cents / 100).toFixed(2),
  }],
]);

function prepareExport(table, scope) {
  if (!['page', 'selected', 'all'].includes(scope)) return null;
  const matches = table.getPrePaginatedRowModel().rows;
  const rows = scope === 'page' ? table.getRowModel().rows
    : scope === 'selected' ? matches.filter(row => row.getIsSelected())
    : matches;
  const columns = table.getVisibleLeafColumns()
    .map(col => fields.get(col.id)).filter(Boolean);
  if (!rows.length || !columns.length) return null;
  return prepareTable(rows.map(row => row.original), {
    title: 'Dispatch sheet', columns,
  });
}
```

Hide the download action when `prepareExport` returns `null`. Check permissions
on the server before sending records to a client. Anyone with access to the
page can inspect the data already delivered to it.

## Create the browser download

In an existing bundled app with a `public` directory, install the renderer
and copy its worker, fonts and engine into the static files.

```sh
npm install fullbleed@0.16.0
npx fullbleed-browser-assets public/fullbleed
```

Add this code to the same module. Call `exportFile(table, 'selected')` from
your event handler. Use `'page'` or `'all'` for the other options. Adjust the
asset URL if the app is served under a path prefix.

```js
import { createRenderer } from 'fullbleed/browser';

const renderer = createRenderer({ assetBaseUrl: '/fullbleed/' });

async function exportFile(table, scope) {
  const input = prepareExport(table, scope);
  if (!input) return null;
  const { pdf } = await renderer.renderPdf(input);
  return new Blob([pdf], { type: 'application/pdf' });
}
```

For a download link, use `URL.createObjectURL(blob)` as the `href` and set
`download="orders.pdf"`. Revoke the URL when you replace or remove the link.
The project includes a React example in `app.jsx` that cancels pending work
when the selection changes and shows a preview of the same PDF.

## Print an array in Node.js

Use Node.js 22 or newer. Install `fullbleed@0.16.0` and save this as
`orders.mjs`. Run `node orders.mjs` in a folder where it can write `orders.pdf`.

```js
import { renderTablePdf } from 'fullbleed';
import { writeFile } from 'node:fs/promises';

const orders = [
  { sku: '0017', name: 'Maple stand', units: 12, cents: 550, cost: 310 },
  { sku: '0024', name: 'Linen apron', units: 8, cents: 2100, cost: 900 },
];
const { pdf, pages } = await renderTablePdf(orders, {
  title: 'Packing list',
  subtitle: 'Harbor Supply Co.   /   North warehouse',
  columns: [
    { key: 'sku', header: 'Item' },
    { key: 'name', header: 'Product' },
    { key: 'units', header: 'Qty', align: 'right' },
    { header: 'Value', align: 'right',
      value: row => '$' + (row.units * row.cents / 100).toFixed(2) },
  ],
  css: 'th { background: #183756; } td.fb-col-4 { font-weight: 700; }',
});
await writeFile('orders.pdf', pdf);
console.log(pages);
```

Check the two printed values, **$66.00** and **$168.00**. The internal
`cost` property does not have a print column.

## Split a wide table across pages

[Open a four-page ledger](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.16.0/dispatch.pdf) ·
[Download its source](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.16.0/dispatch.mjs)

Run `node dispatch.mjs` in a new directory with `fullbleed@0.16.0` installed.
The example prints 43 rows with seven columns. `columnsPerPage: 4` prints
the first four columns together. The next section repeats the item code
alongside the three remaining columns. Each section repeats its header
when rows overflow onto another page. To keep two identifying columns,
set `repeatColumns: 2` and allow space for at least one more column.

See [themes, cell limits and print CSS](https://github.com/fullbleed-engine/fullbleed-node/blob/v0.16.0/docs/tables.md#columns-pages-and-styles)
or [print a React component](react-pdf.md). For a dashboard with both a graph
and its underlying values, [try the Recharts report](recharts-pdf.md).
