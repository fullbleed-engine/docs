---
title: Word to PDF in the browser and Node.js
description: Convert a DOCX to PDF on your device. Try an editable Word itinerary, preview three print styles and download a reusable Node.js project.
---

# Convert Word to PDF

Open a `.docx` and give it a new print layout. Fullbleed reads the file and
builds the PDF in your browser. Your document stays on your device.

[Open the DOCX converter](https://fullbleed-engine.github.io/fullbleed-node/docx/){ .md-button .md-button--primary }
[Get the Word sample](https://fullbleed-engine.github.io/fullbleed-node/docx/alder-island.docx){ .md-button }
[View the PDF](https://fullbleed-engine.github.io/fullbleed-node/docx/alder-island.pdf){ .md-button }

## Try it with the island walk

1. Open the Word sample. In the timetable, change the stop at Cedar Cove
   from **12:00** to **12:30** and save the file.
2. In the converter, select **Choose a Word file** and open your edited copy.
3. Switch between **Atlas**, **Studio** and **Ink**. Choose A4 or Letter,
   adjust the text size and decide whether to show page numbers.
4. Check the map and the new time in the preview. Review any warnings,
   then select **Download PDF** to save the pages you see.

Fullbleed reflows the content. Fonts, spacing, picture placement and page
breaks can differ from Word. If the original layout matters, compare the
preview with the original before you share it.

## Print a DOCX in Node.js

[Download the Node.js starter](https://fullbleed-engine.github.io/fullbleed-node/docx/fullbleed-docx.zip){ .md-button }

The starter above uses the default settings. To keep your choices, select
**Download Node.js starter** in the converter. Both ZIPs contain the example
itinerary. Your own Word file stays out of the ZIP.

Extract the starter, open a terminal in that folder and use Node.js 22 or newer.

```sh
npm ci --ignore-scripts
node render.mjs alder-island.docx walk.pdf
```

Open `walk.pdf` to check the result. For your next run, replace
`alder-island.docx` with the path to your draft and pick a new output
filename. Edit `settings.json` to change the defaults or `layout.mjs` to
adjust the print CSS.

## Use the reader in your own script

Save this as `app.mjs` beside `render.mjs` and run `node app.mjs`.
The script prints the itinerary on Letter paper in the Studio style.

```js
import { readFile, writeFile } from 'node:fs/promises';
import { inflateRawSync } from 'node:zlib';
import { renderPdf } from 'fullbleed';
import { readDocx } from './docx.mjs';
import { stylesheet } from './layout.mjs';

const file = await readFile('alder-island.docx');
const { html, assets, notices } = await readDocx(file,
  (data, size) => inflateRawSync(data, { maxOutputLength: Math.max(1, size) }));
for (const message of notices) console.warn(message);
const css = stylesheet({ paper: 'Letter', theme: 'studio' });
const { pdf } = await renderPdf({ html, css, assets, maxPages: 50 });
await writeFile('itinerary.pdf', pdf, { flag: 'wx' });
```

The starter provides `readDocx` and `stylesheet`. The reader turns body
content into HTML, collects the embedded pictures and reports any warnings.
The `fullbleed` npm package provides `renderPdf`. If your input is already
HTML, [print it directly with Node.js](node-html-to-pdf.md).

## What carries over from Word

Use a trusted, unencrypted DOCX file up to 8 MiB. The reader handles
headings, paragraphs, inline emphasis, simple lists, page breaks, tables
and embedded PNG and JPEG pictures. Links become plain text.

Accept tracked changes and check field values in Word first. Fields can
show old results. Headers, footers, notes, comments, equations, charts,
nested tables and floating layouts fall outside this reader's scope.

The starter also limits expanded files to 32 MiB, text to 120,000 characters
and output to 50 pages. See the [full limits and example source](https://github.com/fullbleed-engine/fullbleed-node/tree/main/examples/docx/START.md#what-to-check).
To use one stylesheet for DOCX, ODT and Markdown, [convert with Pandoc](pandoc-pdf.md).
