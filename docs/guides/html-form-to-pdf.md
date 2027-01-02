---
title: Save a filled HTML form as a PDF with JavaScript
description: Print current input values, selected labels, checkboxes and multiline notes as searchable PDF text. Try an editable form or download the offline HTML starter.
---

# Save a filled HTML form as a PDF

A customer changes the service from **Annual tune-up** to **Wheel repair**.
The PDF should say **Wheel repair**, even if the original HTML still selects
the tune-up. Fullbleed reads the current controls in the browser when you
ask for a copy. Keep the same form and choose which answers belong on paper.

[Edit the repair ticket](https://fullbleed-engine.github.io/fullbleed-node/forms/){ .md-button .md-button--primary }
[Download the offline starter](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.28.0/repair-ticket.zip){ .md-button }

Change the bike, pick a service and uncheck **Return replaced parts**. Download
the PDF and search for your edits. The shop note stays off the ticket.
For the offline version, unzip the folder and open `index.html`.

[![An A5 repair ticket showing the bike, service, pickup time, requested work and parts choice](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.28.0/repair-ticket.png)](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.28.0/repair-ticket.pdf)

## Copy a button into a plain HTML page

Serve this page over HTTPS or localhost. Edit the bike name before clicking
**Save ticket**. The downloaded file should contain the new name.

```html
<!doctype html>
<html lang="en">
<meta charset="utf-8">
<title>Workshop pickup</title>

<form id="ticket">
  <h1>Workshop pickup</h1>
  <p><label>Bike <input data-fullbleed-value value="Alpine Road 54"></label></p>
  <p><label>Service
    <select data-fullbleed-value>
      <option value="annual">Annual tune-up</option>
      <option value="wheels">Wheel repair</option>
    </select>
  </label></p>
  <p><label>Return parts <input data-fullbleed-value type="checkbox" checked></label></p>
  <p><label>Notes <textarea data-fullbleed-value>Check the chain.</textarea></label></p>
  <p data-fullbleed-skip><label>Shop note <input value="Rack C"></label></p>
</form>

<style id="paper" media="print">
  @page { size: A5; margin: 14mm }
  h1 { color: #16273d; border-bottom: 3pt solid #f36b3d; padding-bottom: 6mm }
  p { margin: 6mm 0 }
  .fullbleed-value { color: #124b45; font-weight: bold }
</style>
<button type="button" data-fullbleed="ticket" data-fullbleed-copy-form-values
        data-fullbleed-style="paper" data-fullbleed-file="pickup.pdf">
  Save ticket
</button>
<script defer src="https://cdn.jsdelivr.net/npm/fullbleed@0.28.0/dist/button.js"
        integrity="sha384-wdfwALXkuFz/maqReq1o/Opr29j1zLRCC6ITue6MqzF1TmL5sPzFYsW3XDT5VjR8"
        crossorigin="anonymous" referrerpolicy="no-referrer"></script>
</html>
```

The script loads the engine and fonts from the pinned npm package. Rendering
runs in a worker on the device. Use the offline starter above to keep all
runtime files together. Keep the version and integrity value paired when
upgrading the script.

## Choose which answers to print

Fullbleed 0.28.0 and later require two choices. Enable form values for the
export and put `data-fullbleed-value` on each printable control. Without the
marker, the label can still print. Use `data-fullbleed-skip` on a wrapper
to leave out the entire row.

| Field | What goes into the PDF |
| --- | --- |
| Input or textarea | Current text, including line breaks. Placeholder text stays out. |
| Select | The displayed label, such as **Wheel repair**. Multiple selections use commas. |
| Checkbox or radio | Yes or No. An indeterminate checkbox prints Mixed. |
| Date, time or number | The control's `.value`, such as `2027-05-14`. |

The exported answers are static text. Users can search and select them in
a PDF reader. This workflow creates no editable PDF fields.

Each answer becomes a fresh `span.fullbleed-value`. Style that class or a
wrapper in the print stylesheet. To print a formatted date, a localized
answer or a single summary of a radio group, put the prepared text in a
print template instead.

!!! warning "Choose a trusted print area"
    Password, hidden and file inputs are omitted. The same applies to fields
    marked with password, one-time-code or credit card autocomplete tokens.
    Disabled and read-only fields can print. Ordinary text and attributes
    around the controls still belong to the snapshot. Keep private values
    outside the container. Treat previews and captured HTML like the PDF.

## Use Vite or webpack

Run `npm install fullbleed@0.28.0`. Keep the form and style element above.
Replace the script and button with `<button type="button" id="save">Save ticket</button>`
and put this code in your JavaScript entry file.

```js
import { downloadPdf } from 'fullbleed/download';

const ticket = document.querySelector('#ticket');
const save = document.querySelector('#save');

save.addEventListener('click', async () => {
  if (!ticket.reportValidity()) return;
  save.disabled = true;
  try {
    await downloadPdf(ticket, {
      copyFormValues: true,
      fileName: 'pickup.pdf',
      css: document.querySelector('#paper').textContent,
    });
  } catch (error) {
    alert(error.code === 'DOCUMENT_CHANGED'
      ? 'The ticket changed. Save again to print the latest answers.'
      : error.message);
  } finally {
    save.disabled = false;
  }
});
```

`downloadPdf` checks the answers again before saving. For a preview, the
[repair ticket source](https://github.com/fullbleed-engine/fullbleed-node/blob/v0.28.0/examples/forms/ticket.js)
cancels outdated work, shows a PNG for each page and saves the PDF from the
same render. See [hosting and worker settings](javascript-pdf-download.md).

## Use the same form in React or Angular

In [React](react-pdf.md), put the ref on the mounted form, write
`data-fullbleed-value=""` on printable controls and pass `copyFormValues`
to `PdfDownloadButton` or `usePdf`. In [Angular](angular-pdf.md), include
`copyFormValues: true` in the object bound to `[fullbleedOptions]`.
Use the browser setup for your framework with Fullbleed 0.28.0 or later.

## Why did the PDF show an old answer?

A text input's HTML `value` attribute can still hold the original value after
an edit. Pass the mounted form to `downloadPdf` or `renderElement`. A string
such as `form.outerHTML` and an inert `<template>` cannot supply live answers.
Check the marker, the export option and any hidden or skipped ancestor if an
answer is missing. For other controls see the
[complete field list](https://github.com/fullbleed-engine/fullbleed-node/blob/v0.28.0/docs/download.md#save-a-filled-form).
