---
title: Download an HTML element as a PDF in JavaScript
description: Add a PDF button in Vite or webpack, reuse selected CSS and keep text searchable. Try the free project estimate maker or get the starter code.
---

# Download an HTML element as a PDF

Give a customer a receipt, quote or invoice they can save. Select just that
part of your page and let Fullbleed lay it out on paper in the browser.
You can keep the text searchable and leave form controls and notes out.

[Make an estimate](https://fullbleed-engine.github.io/fullbleed-node/estimate/){ .md-button .md-button--primary }
[Download the Vite starter](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.22.0/estimate-starter.zip){ .md-button }

Try changing the hourly rate, then download the PDF and search for the
client's name. You can also [open the sample PDF](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.22.0/estimate.pdf).
The editor renders a PNG of the actual PDF page after each edit. It
passes the same template and print CSS to the download button.

## Add a button to an existing app

Install the browser helper with `npm install fullbleed@0.22.0` in your
Vite 7, Vite 8 or webpack 5 app. Add a receipt and a button to your page.

```html
<article id="receipt">
  <h1>Order 1042</h1>
  <p style="color: #175c52">Field journal · $18.00</p>
  <p data-fullbleed-skip>Internal note</p>
</article>
<button id="save" type="button">Download PDF</button>
```

Connect the button in your client module after the receipt is mounted.

```js
import { downloadPdf } from 'fullbleed/download';

document.querySelector('#save').addEventListener('click', async () => {
  await downloadPdf(document.querySelector('#receipt'), {
    fileName: 'order.pdf',
    copyStyles: true,
    css: '@page { size: A5; margin: 15mm }',
  });
});
```

The bundler includes the engine, fonts and notices. The browser loads the
engine and fonts when you render the first document. Open the downloaded
`order.pdf` and search for “Field journal”. The internal note stays on screen.

## Choose what to print

| If you want to… | Use |
| --- | --- |
| Print one section | Pass the mounted element to `downloadPdf`. |
| Leave out a toolbar or note | Add `data-fullbleed-skip` to its outer element. Keep sensitive content outside the receipt. |
| Show a value from a form | Copy it into a text node with `textContent`. Inputs and buttons are omitted. |
| Keep the same layout on mobile and desktop | Use an HTML `<template>` and pass explicit print CSS. Leave `copyStyles` off. |
| Create a PDF from an HTML string | Call `renderPdf({ html, css })` with trusted markup. |
| Add a preview | Call `renderElement` with `previewDpi`. |

### Which styles carry over?

By default, Fullbleed uses the selected markup, inline styles, bundled
fonts and the `css` you pass in. With `copyStyles: true`, it also reads
selected computed styles, including colors, font sizes, padding and
borders. This works with CSS classes and CSS modules. Text reflows to fit
the sheet. Web fonts, shadows and exact screen positions are outside the snapshot.

Use print CSS for page size, margins and pagination. Your rules follow
the generated classes. Normal selector specificity still applies.
For example, `#receipt { padding: 0 }` overrides the copied class padding.

## Preview before downloading

The estimate maker fills an HTML template with text from the form and
imports [its print CSS](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.22.0/estimate.css)
as a string. For the receipt above, use a regular element and put an image
outside the receipt.

```html
<img id="preview" alt="First page of the receipt">
```

```js
import { renderElement } from 'fullbleed/download';

const { previews } = await renderElement(document.querySelector('#receipt'), {
  previewDpi: 96,
  copyStyles: true,
  css: '@page { size: A5; margin: 15mm }',
});
const image = document.querySelector('#preview');
const page = new Blob([previews[0]], { type: 'image/png' });
image.src = URL.createObjectURL(page);
image.addEventListener('load', () => URL.revokeObjectURL(image.src), { once: true });
```

In an editor, cancel the previous render with an `AbortController` when
the form changes. The [starter code](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.22.0/main.js)
shows how to handle edits, validation, errors and a second download.

## Deploy the page

Serve the entire build over HTTPS or localhost, including the license
notices. The browser worker needs WebAssembly, permission to fetch the
assets and permission to run a `blob:` worker. For a separate worker
file, [use the Vite plugin](https://github.com/fullbleed-engine/fullbleed-node/blob/v0.22.0/docs/vite.md). For a page without a bundler,
[use the HTML button](browser-pdf.md).

The [two-file Vite quickstart](https://github.com/fullbleed-engine/fullbleed-node/blob/v0.22.0/docs/download.md)
includes error handling and a link to the notices. The installed package
checks cover Vite 7 and 8 in development and production and webpack 5 in
production. [See release verification](https://github.com/fullbleed-engine/fullbleed-node/releases/tag/v0.22.0).
