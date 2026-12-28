# Northstar invoices and the Common Ground report

Run these commands in the extracted folder with Node.js 22 or later. The first
command installs Fullbleed 0.20.0 and its dependencies from the npm lockfile.
Rendering runs locally with the bundled 2.5.51 engine and fonts.

```sh
npm ci --ignore-scripts
npm run render
```

Open `output/invoice/invoice.pdf` and `page-1.png` in the same directory.
If you exported this ZIP from the editor, **invoice.json contains your data**.
Review it before sharing the folder. Keep the preview images private as well.

## Change an invoice

Edit `invoice.json` and run `npm run render` again. The command writes the
PDF and one PNG per page. Use the page count in the output if the new invoice
is shorter than the old one. Save a different order to a fresh directory with
`node render.mjs output/revised orders/june.json`.

- Set `customer` and `reference` to the values to print.
- Add 1–50 entries to `items`. Each has a `title`, optional `note`, whole
  `hours` from 1 to 999 and `rateCents` from 0 to 999999. For $95.50 per hour
  use `9550`. The example accepts totals below $1 million.
- Run `npm run render:long` to print the 24 items in `launch.json` to
  `output/launch/invoice.pdf`. It has a separate output folder.

The studio details, issue and due dates, currency (USD) and zero-tax line
are fictional template text in `invoice.html`. Change them there before use.
`invoice.css` sets the print styles. Change `#17382e` in `make-invoice.mjs`
to replace the `{{ink}}` color. `invoice.js` escapes text and adds integer
cent amounts before formatting. Review every page after changing the layout.

## Generate a PDF in an application

Import `makeInvoice` from this folder. It takes an order object and returns
the PDF bytes and total. Pass `{ previewDpi: 96 }` for PNG previews.

```js
import { makeInvoice } from './make-invoice.mjs';

const result = await makeInvoice({
  customer: 'June & Oak',
  reference: 'NS-1044',
  items: [{ title: 'Cover artwork', hours: 4, rateCents: 9550 }],
});
console.log(result.total, result.pdf.length);
```

## Print the report

Run `npm run render:report`. Open `output/report/report.pdf` and the three
PNG previews. Edit `report.html` and `report.css` to customize it.

The sample and engine are MIT licensed. The package includes separate font
licenses. See the [Node guide](https://docs.fullbleed.dev/getting-started/node/)
and the [invoice editor](https://docs.fullbleed.dev/assets/json-invoice/).
