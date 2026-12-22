---
title: Searchable PDFs from HTML in JavaScript for html2pdf.js users
description: Compare two PDFs made from the same HTML. Keep your paper size and margins, copy a working download button and search the exported text in your PDF reader.
---

# How to keep HTML text searchable in a PDF

A customer has a workshop pass and needs the booking code. They can see
`INK-2048` on the page. Can they find it with **Ctrl+F** or **⌘F**, then
copy it into a message?

[Search both PDFs](https://fullbleed-engine.github.io/fullbleed-node/html2pdf/){ .md-button .md-button--primary }
[Download the offline example](https://fullbleed-engine.github.io/fullbleed-node/html2pdf/searchable-pdf.zip){ .md-button }

Try `sketchbook` to jump to the second page. Open the original files in
your reader to compare selection, zoom and search.

| Export of the same HTML | Search results for `INK-2048` |
| --- | --- |
| [html2pdf.js PDF](https://fullbleed-engine.github.io/fullbleed-node/html2pdf/html2pdf.pdf) | The code is visible in the image on each page. Neither reader extracted text. |
| [Fullbleed PDF](https://fullbleed-engine.github.io/fullbleed-node/html2pdf/fullbleed.pdf) | Both readers extracted the code once on each of the two pages. |

[html2pdf.js renders the content as an image](https://github.com/eKoopmans/html2pdf.js#known-issues).
Some readers use optical character recognition (OCR) to search pictures.
Fullbleed lays out the original text again for print. Start from the HTML
if you have it. This approach cannot recover text from an existing scan.

## Try a working button

Unzip the example, open `workshop.html` and change the booking to `INK-3051`.
Choose **Download PDF** and search for the new code. The two scripts in
the folder include the engine, fonts and a small migration helper.

For a smaller example, save this as `ticket.html` beside `fullbleed.js`
and `searchable-pdf.js`. Open it from disk and choose **Save ticket**.
Only the article goes into the PDF.

```html
<!doctype html>
<html lang="en">
<meta charset="utf-8">
<title>Studio booking</title>
<article id="ticket" style="border-top: 6px solid #e45336; padding: 20px">
  <h1>Print your first zine</h1>
  <p>Studio B · Booking <strong>INK-3051</strong></p>
</article>
<button id="save">Save ticket</button>
<p id="message" role="status"></p>
<script src="fullbleed.js"></script>
<script src="searchable-pdf.js"></script>
<script>
  const button = document.querySelector('#save');
  const message = document.querySelector('#message');
  button.addEventListener('click', async () => {
    button.disabled = true;
    message.textContent = 'Preparing the ticket…';
    try {
      await SearchablePdf.save(document.querySelector('#ticket'), {
        filename: 'ticket.pdf',
        margin: 12,
        jsPDF: { unit: 'mm', format: 'a5', orientation: 'landscape' },
      });
      message.textContent = 'Search ticket.pdf for INK-3051.';
    } catch (error) {
      message.textContent = error.message;
    } finally {
      button.disabled = false;
    }
  });
</script>
</html>
```

## Move an existing html2pdf.js export

If your download handler already uses
`html2pdf().set(options).from(element).save()`, keep the element and
the paper settings. Remove canvas, image encoding and compression options.
The example helper checks the keys and reports unsupported settings.

```js
// Inside your async download handler, after loading both scripts
const element = document.querySelector('#pass');
const options = {
  filename: 'workshop.pdf',
  margin: [12, 12],
  jsPDF: { format: 'a5', orientation: 'landscape', unit: 'mm' },
};
await SearchablePdf.save(element, options, {
  css: '.next { break-before: page }',
});
```

`SearchablePdf` ships in the example. For a new project you can use
[the Fullbleed browser API directly](browser-pdf.md#add-a-pdf-download-button-to-an-html-page).
In React, [point a button at a component ref](react-pdf.md#print-an-existing-react-component).

### Keep margins on the correct side

The helper accepts A4, A5, US Letter and Legal, in portrait or landscape.
Choose millimetres (`mm`), centimetres (`cm`), inches (`in`) or points (`pt`).
Pass a single margin for all sides or a pair for vertical and horizontal margins.

With four numbers the [html2pdf.js order](https://github.com/eKoopmans/html2pdf.js#options)
is **top, left, bottom, right**. CSS goes clockwise from the top.
For a binding margin on the left, `[12, 24, 12, 8]` in millimetres
corresponds to `margin: 12mm 8mm 12mm 24mm`. Use
`SearchablePdf.pageCss(options)` to inspect the generated rule in points.

### Check the print layout

- Move page-break selectors into print CSS. The example also recognizes
  an element with the class `html2pdf__page-break` as a break after that element.
- [Selected page styles](browser-pdf.md#reuse-the-pages-styles) carry over
  by default. Review the longest lines and the last row on each page.
  To use a dedicated stylesheet across screen sizes, pass
  `{ copyStyles: false, css: printCss }` as the third argument.
- Copy form values into text. Mark omissions with `data-fullbleed-skip`
  and keep private data outside the printable element. Use inline images
  or supply assets. Keep an image export when the exact screen or a
  canvas drawing is the intended result.

## How to check the comparison

Both downloads came from the same article in one Chrome session with
12 mm margins on landscape A5 paper. The image export used html2canvas
scale 2. The Fullbleed export copied selected styles and specified a page
break in print CSS. Font metrics and line breaks can differ.

PDFium rendered each saved file and recorded the position of each character.
A second reader, pypdf, checked text and page counts independently.
The comparison searches those extracted lines without OCR.
[Inspect the versions, text positions and file hashes](https://fullbleed-engine.github.io/fullbleed-node/html2pdf/results.json)
or [run the comparison from source](https://github.com/fullbleed-engine/fullbleed-node/tree/main/examples/html2pdf).
