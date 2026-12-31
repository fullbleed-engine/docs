---
title: Export AG Grid Community to PDF in JavaScript
description: Print filtered, sorted or selected rows across AG Grid pages. Download a TypeScript starter with a local PDF preview, formatted prices and repeated column headers.
---

# Export AG Grid Community to PDF

The packing list shows eight lots on screen. **All matches** prints all 60
on two A4 pages and repeats the column headings on page two. Bay codes help
the warehouse team find the crates. They stay out of the customer’s PDF.

[Try the packing list](https://fullbleed-engine.github.io/fullbleed-node/ag-grid/){ .md-button .md-button--primary }
[Download the TypeScript project](https://fullbleed-engine.github.io/fullbleed-node/ag-grid/ag-grid-fullbleed.zip){ .md-button }
[Open the two-page PDF](https://fullbleed-engine.github.io/fullbleed-node/ag-grid/packing-list.pdf){ .md-button }

## Print a selection across pages

1. Choose **Harbor**. The PDF now contains 20 matching lots.
2. Select one lot, advance the grid one page and select another.
3. Choose **Selected** above the preview. Both lots appear in grid sort order.
4. Clear **Show prices** and download the PDF. Check the last column. It
   should say **Crates**.

Type a lot number in the search box. A selected row that no longer matches
the filters drops out of the PDF. If no selected rows match, the download
stays unavailable until you change the selection or filters.

| Choose | The PDF contains |
| --- | --- |
| All matches | Every filtered row across grid pages |
| This page | Only the rows on the current grid page |
| Selected | Selected rows that match the filters, across grid pages |

The buttons below the table move through the grid. The arrows above the
preview move through the printed pages. Click a preview to enlarge it.

## Run the starter

Extract the ZIP and run these commands in its directory with Node.js 22.13 or later.

```sh
npm ci --ignore-scripts
npm run check
npm run build
npm start
```

Open <http://127.0.0.1:4173/>. Change a quantity in `lots.ts`, run
`npm run build` in a second terminal and refresh. The starter pins AG Grid
Community 37.0.0 and Fullbleed 0.25.0, which bundles engine 2.5.51.
The preview and PDF are created in the browser.

## Add a PDF button to an existing grid

[Download agGridPdf.ts](https://fullbleed-engine.github.io/fullbleed-node/ag-grid/agGridPdf.ts)
and place it beside your grid code. This example uses `AllCommunityModule` and
the flat client-side row model. Install Fullbleed and copy its assets into the
folder your app serves.

```sh
npm install --save-exact fullbleed@0.25.0
npx fullbleed-browser-assets public/fullbleed
```

Call this function from your button handler with the API from `onGridReady`
or `createGrid`. Replace the column IDs with yours. Await the result and
show any errors next to the button.

```ts
import type { GridApi } from 'ag-grid-community';
import { downloadGridPdf } from './agGridPdf';

export function printOrders(api: GridApi) {
  return downloadGridPdf(api, {
    assetBaseUrl: '/fullbleed/',
    fileName: 'orders.pdf',
    columns: ['lot', 'variety', 'store', { id: 'crates', align: 'right' }],
    scope: 'all',
    title: 'Packing list',
    compact: true,
  });
}
```

Serve the worker, WebAssembly, fonts and notices together on your app’s origin
over HTTPS or localhost. Adjust `assetBaseUrl` to the directory URL, including
the trailing slash. [See browser hosting requirements](browser-pdf.md).

## Control what prints

The helper reads committed values through the [AG Grid API](https://www.ag-grid.com/javascript-data-grid/grid-api/).
It visits rows after filtering and sorting, so rows outside the rendered
viewport can print. Finish active edits before exporting. The helper skips
pinned rows. For grouped, tree, pivoted or server-side data, collect the
intended flat records and [prepare a table directly](tanstack-table-pdf.md#print-an-array-in-nodejs).

**Choose columns by ID.** Only listed, visible columns print. Their order
comes from the grid, including moves and pinned columns. In the example, `bay`
is visible and omitted from the list. The computed `total` column is listed
and prints only while visible.

**Choose the text.** The helper uses the grid’s formatted value. Buttons,
icons and custom cell markup do not appear. A grid formatter that returns
`null` can expose the underlying value. Exclude private columns altogether.
To substitute text for a specific printable column, use a `value` override.
Here `null` deliberately leaves a blank.

```ts
import type { PrintColumn } from './agGridPdf';

type Order = { lot: string; note: string; publish: boolean };
const columns: PrintColumn<Order>[] = [
  'lot',
  { id: 'note', header: 'Public note', value: row => row.publish ? row.note : null },
];
```

**Customize the page.** Use `orientation: 'landscape'` for wider tables.
The helper also accepts `paper: 'Letter'`, `columnsPerPage` and `repeatColumns`.
For a preview, [see how the starter](https://github.com/fullbleed-engine/fullbleed-node/blob/main/examples/ag-grid/app.ts)
passes the rows and headings from `readGrid` to `prepareTable`, then saves the
same render it previews. [Table styles and size limits](https://github.com/fullbleed-engine/fullbleed-node/blob/v0.25.0/docs/tables.md#columns-pages-and-styles).

Using React with a different grid? See [MUI Data Grid](mui-data-grid-pdf.md)
or [TanStack Table](tanstack-table-pdf.md).
