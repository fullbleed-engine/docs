---
title: Export MUI Data Grid to PDF in React
description: Add a PDF button to MUI X Community with TypeScript. Keep the grid's sort order, export filtered or selected rows across pages, and exclude hidden fields.
---

# Export MUI Data Grid to PDF in React

The sample grid shows seven sightings at a time. Its PDF contains all 48
records on two sheets, with headings repeated on the second sheet. Try
**Salt Marsh** to print the 12 matching records, then uncheck **Show counts**
to drop a column from the report.

[Try the React grid](https://fullbleed-engine.github.io/fullbleed-node/mui/){ .md-button .md-button--primary }
[Download the project](https://fullbleed-engine.github.io/fullbleed-node/mui/mui-grid-project.zip){ .md-button download="mui-grid-project.zip" }
[Open the sample PDF](https://fullbleed-engine.github.io/fullbleed-node/mui/shorebird-survey.pdf){ .md-button }

To run the project locally, extract the ZIP, run `npm ci --ignore-scripts`,
`npm run build` and `npm start`. Open `http://127.0.0.1:4173/`. The starter uses
Node 22.13+, React 19.3.1, MUI X Data Grid Community 9.20.0 and Fullbleed 0.16.0.
It runs the renderer in a browser worker using local fonts.

For other grids, see [AG Grid Community](ag-grid-pdf.md)
and [TanStack Table](tanstack-table-pdf.md).

## Add a button to an existing grid

Download [gridPdf.ts](https://fullbleed-engine.github.io/fullbleed-node/mui/gridPdf.ts){ download="gridPdf.ts" }
beside your React component. In a project that already uses
`@mui/x-data-grid`, install Fullbleed and copy its matching worker,
WebAssembly and fonts into your public directory.

```sh
npm install fullbleed@0.16.0
npx fullbleed-browser-assets public/fullbleed
```

Pass the grid's API ref to `downloadGridPdf` in a click handler.
Here’s a complete client component. Each row has an extra field that
stays on screen. The PDF only includes columns from the print list.

```tsx
'use client';

import { useState } from 'react';
import { DataGrid, useGridApiRef } from '@mui/x-data-grid';
import { downloadGridPdf } from './gridPdf';

const rows = [
  { id: 'A12', item: 'Map case', qty: 4, bin: 'North' },
  { id: 'B16', item: 'Lens cap', qty: 2, bin: 'South' },
];
const columns = [
  { field: 'id', headerName: 'Code' },
  { field: 'item', headerName: 'Item', width: 160 },
  { field: 'qty', headerName: 'Units', type: 'number' as const },
  { field: 'bin', headerName: 'Bin', disableExport: true },
];

export default function PackingList() {
  const apiRef = useGridApiRef();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  async function save() {
    setBusy(true);
    setError('');
    try {
      await downloadGridPdf(apiRef, {
        fields: ['id', 'item', 'qty'],
        scope: 'selected',
        title: 'Packing list',
        fileName: 'packing-list.pdf',
        assetBaseUrl: new URL('/fullbleed/', location.origin),
      });
    } catch (e) {
      setError(e instanceof Error ? e.message : 'PDF export failed.');
    } finally {
      setBusy(false);
    }
  }

  return <>
    <div style={{ height: 300 }}>
      <DataGrid apiRef={apiRef} rows={rows} columns={columns} checkboxSelection />
    </div>
    <button disabled={busy} onClick={save}>Save selected rows</button>
    {error && <p role="alert">{error}</p>}
  </>;
}
```

Select **B16** and save. The PDF should show **Lens cap** and **2**.
It should omit the other row and the **Bin** column. With no selection,
the button reports that a row is required. If your application runs under
a path prefix, change `/fullbleed/` to match the public asset directory.

## Choose which rows to print

| Scope | What the PDF contains |
| --- | --- |
| `'all'` | Filtered rows from every loaded page, in grid sort order |
| `'page'` | Only rows on the current grid page |
| `'selected'` | Selected rows that match the filter, including selections on other pages |

The helper reads [MUI's row selectors](https://mui.com/x/react-data-grid/export/#exported-rows)
so virtualized rows can print even when they are outside the viewport. It
asks the grid whether each row is selected. This also handles **Select all**
followed by unchecking a few rows.

This example uses a flat, client-side grid. For server-side pagination, the
browser only has the rows it received. Authorize and run the filtered query
on your server and [print the result with Node.js](tanstack-table-pdf.md#print-an-array-in-nodejs)
to include records outside that set.

## Format cells and control what leaves the grid

- **Columns.** List the fields the recipient may see. The helper keeps
  visible columns in grid order, ignores action columns and respects
  `disableExport`. Hidden fields remain out even if listed.
- **Values.** Use `valueGetter` to compute a value and `valueFormatter` to
  supply its printed text. A React `renderCell` can mask data on screen
  while the underlying value remains available. Exclude sensitive fields
  explicitly and review any formatter that reads other fields.
- **Appearance.** The grid and PDF have separate layouts. Use `orientation: 'landscape'`,
  `columnsPerPage` and `repeatColumns` for wide reports. The
  [starter's print CSS](https://github.com/fullbleed-engine/fullbleed-node/blob/main/examples/mui/app.tsx)
  styles the table, page margins and running labels.

For a live preview, call `prepareGridPdf` with the same fields, scope and
print options. Pass its HTML and CSS to the [browser renderer](browser-pdf.md#add-the-browser-sdk-to-an-existing-app)
with `previewDpi: 96`. The [preview hook](https://github.com/fullbleed-engine/fullbleed-node/blob/main/examples/mui/usePreview.ts)
cancels the previous request when the grid changes, so the preview and
download belong to the same view.
