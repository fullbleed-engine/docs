---
title: Export Recharts to PDF in React with vector graphics
description: Download a React chart as a one-page PDF with vector bars, a line and searchable labels. Try the live example, edit the numbers and reprint it with Node.js.
---

# Export Recharts to PDF in React

Pick **Bay Trail** and change **Jan** to **6000**. The first bar rises above
the summer peak. January becomes the busiest month, and the report shows
**42,040** crossings for the year. Download the PDF and zoom in on the
line or search for the new total.

[Edit the chart](https://fullbleed-engine.github.io/fullbleed-node/recharts/){ .md-button .md-button--primary }
[Open the sample PDF](https://fullbleed-engine.github.io/fullbleed-node/recharts/cycling.pdf){ .md-button }
[Download the React project](https://fullbleed-engine.github.io/fullbleed-node/recharts/recharts-project.zip){ .md-button download="recharts-project.zip" }

The sample uses fictional cycling counts. The bars, line and axis labels come
from Recharts. Fullbleed prints them with the totals, illustration and table.
The live example prepares the PDF in a browser worker.

Using Chart.js? Its charts draw on a canvas. Follow the
[Chart.js example](javascript-pdf-download.md#export-chartjs-to-pdf) to include the bitmap and a searchable table.

## Why a chart can disappear

In this example, calling React's `renderToStaticMarkup` on the chart produced a
wrapper without the plotted SVG. The heading and table printed correctly, but
the graph was missing. Wait for the mounted chart to finish drawing and read
the SVG from a ref. Use a print stylesheet for the surrounding page.

## Try it in a React app

Extract the project, open a terminal in its folder and run these commands with
Node.js 22 or newer.

```sh
npm ci --ignore-scripts
npm start
```

Open `http://127.0.0.1:8090/`. Edit `data.js` for different counts and
`report.js` to change the layout. Restart to rebuild. The project pins React
19.3.1, Recharts 3.11.3 and Fullbleed 0.16.0.

For an existing app with React and Recharts, install `fullbleed` and run
`npx fullbleed-browser-assets public/fullbleed`. Serve `public/` from the root
of your site on localhost or HTTPS. Copy
[chart-svg.js](https://github.com/fullbleed-engine/fullbleed-node/blob/main/examples/recharts/chart-svg.js)
from the project. Wrap just the chart in a `div` with a React ref.
Set `isAnimationActive={false}` on each series.

Call this function in the browser once the chart is ready.

```js
import { createRenderer } from 'fullbleed/browser';
import { chartSvg } from './chart-svg.js';

const renderer = createRenderer({ assetBaseUrl: '/fullbleed/' });

export async function chartPdf(ref) {
  const html = chartSvg(ref.current);
  const { pdf } = await renderer.renderPdf({
    html, css: '@page { size: A4; margin: 12mm }',
  });
  return new Blob([pdf], { type: 'application/pdf' });
}
```

The helper copies the SVG and records the baseline of single-line tick labels.
It expects one chart with bar or line marks. The
[complete example](https://github.com/fullbleed-engine/fullbleed-node/blob/main/examples/recharts/app.jsx)
checks for all 12 months before rendering and discards pending downloads
when the reader edits the data.

- Choose explicit chart dimensions that fit the page. The example draws at
  686 by 226 units and scales the on-screen chart down on phones.
- Set fill, stroke and text size on the chart. Page stylesheets and HTML
  tooltips stay in the app. Add a legend and a table from the same data.
- Use trusted chart components. The helper does not sanitize SVG. Check
  custom shapes, multiline labels and the SVG selectors when upgrading Recharts.

## Reprint the chart in Node.js

Choose **Save HTML** in the example and put `cycling.html` in a new directory.
The file includes the chart, data table, illustration and print CSS. Keep it
private if you adapt the example for confidential data.

```sh
npx fullbleed@0.16.0 render cycling.html
```

Open `cycling.pdf`. The CLI uses the saved SVG without running React.
To plot new values, update the data and save another snapshot.

For a dashboard with many records, [export a filtered React table](tanstack-table-pdf.md).
For an invoice or ticket, [print an existing component](react-pdf.md).
