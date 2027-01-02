---
title: Add HTML and CSS to an existing PDF with pdf-lib
description: Place rich text on a PDF page or append a multi-page HTML report in JavaScript. Try a live editor and download a working Node.js and browser example.
---

# Add HTML to an existing PDF with pdf-lib

Have an HTML string from a rich-text editor and a PDF you need to keep?
Fullbleed lays out the HTML and print CSS. [pdf-lib](https://pdf-lib.js.org/)
places the rendered content in your existing document.

[Try the editor](https://fullbleed-engine.github.io/fullbleed-node/pdf-lib/){ .md-button .md-button--primary }
[Download the project](https://fullbleed-engine.github.io/fullbleed-node/pdf-lib/pdf-lib-project.zip){ .md-button }

Switch on **Show original** to see the blank area under the mountain illustration.
Switch it off and change **From the trail** in the HTML. Open **CSS** to change
the color of the note. **Download PDF** saves the result locally.

[Original field guide](https://fullbleed-engine.github.io/fullbleed-node/pdf-lib/original.pdf)
· [Finished PDF](https://fullbleed-engine.github.io/fullbleed-node/pdf-lib/field-guide.pdf)
· [JavaScript source](https://github.com/fullbleed-engine/fullbleed-node/tree/main/examples/pdf-lib)

## Append an HTML section in Node.js

Choose this approach when the content can grow. The original pages stay first.
Each new page keeps its own paper size and margins. Install both packages in
your project with Node.js 22.13 or newer.

```sh
npm install fullbleed@0.16.0 pdf-lib@1.17.1
```

Save the following as `append.mjs` beside `report.pdf`. You can use the original
field guide above as the input. Run `node append.mjs` and open `revised.pdf`.

```js
import { readFile, writeFile } from 'node:fs/promises';
import { PDFDocument } from 'pdf-lib';
import { renderPdf } from 'fullbleed';

const report = await PDFDocument.load(await readFile('report.pdf'), {
  updateMetadata: false,
});
const { pdf } = await renderPdf({
  html: '<h1>Field notes</h1><p>Cross the <strong>west ridge</strong> before noon.</p>',
  css: '@page { size: A5; margin: 16mm } h1 { color: #165f55 }',
  maxPages: 20,
});
const notes = await PDFDocument.load(pdf);
const pages = await report.copyPages(notes, notes.getPageIndices());
for (const page of pages) report.addPage(page);
await writeFile('revised.pdf', await report.save({ updateFieldAppearances: false }), {
  flag: 'wx',
});
```

The `wx` flag protects an existing output file. To read a longer section from
your own file, replace the `html` value with `await readFile('notes.html', 'utf8')`.
Supply the editor's CSS along with the markup. A class name alone provides no
formatting.

## Place rich text in a reserved area

For a fixed space, use [`embedPage`](https://pdf-lib.js.org/docs/api/classes/pdfdocument#embedpage)
and [`drawPage`](https://pdf-lib.js.org/docs/api/classes/pdfpage#drawpage).
The [drawHtml helper](https://github.com/fullbleed-engine/fullbleed-node/blob/main/examples/pdf-lib/insert.mjs)
handles the difference between top-left layout coordinates and PDF coordinates,
including cropped and rotated pages.

Copy `insert.mjs` into your project. In the script above, replace the block from
`const { pdf }` through the `for` loop with the following code. Use the original
field guide as `report.pdf` for these dimensions.

```js
import { drawHtml } from './insert.mjs';

await drawHtml(report.getPage(0), renderPdf, {
  html: '<h2>From the trail</h2><p>Pack a layer for the pass.</p>',
  css: 'h2 { margin: 0; color: #165f55 } p { font-size: 11pt }',
  left: 28,
  top: 355,
  width: 364,
  height: 139,
});
```

Distances start at the top left of the visible page, in PDF user units
(normally points). Choose a clear area. A stamp draws over existing content
and cannot reflow the original text. The helper rejects a box outside the page
or content that generates a second page. For a long note, choose **Append pages**.
Inspect fixed-height blocks and wide images for clipping.

## Use the same code in a browser

The [browser SDK](browser-pdf.md#add-the-browser-sdk-to-an-existing-app)
loads local worker, font and WebAssembly files. Pass its `renderPdf` method
to the helper in place of the Node function.

```js
import { PDFDocument } from 'pdf-lib';
import { createRenderer } from 'fullbleed/browser';
import { appendHtml } from './insert.mjs';

const renderer = createRenderer({ assetBaseUrl: new URL('./fullbleed/', location.href) });

export async function withNotes(file, editorHtml) {
  const report = await PDFDocument.load(await file.arrayBuffer(), { updateMetadata: false });
  await appendHtml(report, options => renderer.renderPdf(options), {
    html: editorHtml,
    css: '@page { size: A4; margin: 20mm }',
  });
  return new Blob([await report.save({ updateFieldAppearances: false })], {
    type: 'application/pdf',
  });
}
```

In the [complete example](https://github.com/fullbleed-engine/fullbleed-node/blob/main/examples/pdf-lib/app.js),
PDF.js draws the preview from the final PDF. The download contains the PDF
bytes directly. Try selecting the words **west ridge** in the finished file.

To assemble several finished files, [merge PDF pages and add a linked table of contents](merge-pdf.md).
You can choose pages and reverse their order without drawing each page as an image.

## What to check before sharing

- Start with a trusted, unsigned and unencrypted file. Editing can invalidate
  signatures. Opening and saving a PDF does not sanitize it.
- Check form fields in your viewer. The [example tests](https://github.com/fullbleed-engine/fullbleed-node/blob/main/examples/pdf-lib/insert.test.mjs)
  verify a text field can be edited after adding a note and two pages.
- An embedded page supplies artwork. Its original links, annotations and
  form controls do not become interactive on the destination page. Copying pages
  does not merge document-level outlines or tag trees. Check accessibility and
  any required print profile on the final file.
