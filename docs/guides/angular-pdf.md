---
title: Download an Angular template as a PDF with a standalone button
description: Export one element as a searchable PDF in Angular. Style the paper with CSS, print the latest data and try a complete Angular CLI project with an editable workshop pass.
---

# Download a PDF from Angular

Print a single element using its Angular template reference. Try changing the
guest name, then download the pass and search for the new name in the PDF.
One template drives both the preview and the 4 × 6 inch page.

[Edit a workshop pass](https://fullbleed-engine.github.io/fullbleed-node/angular/){ .md-button .md-button--primary }
[Download the Angular project](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.21.0/angular-pass.zip){ .md-button }

[Open the sample PDF](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.21.0/pass.pdf) to see the default design.

## Run the sample project

Extract the ZIP and open the directory containing `package.json`. With Node
24.15 or a newer 24.x release and npm installed, run the following commands.

```sh
npm ci --ignore-scripts
npm start
```

Open [localhost:4200](http://localhost:4200/). Choose **Garden prints** and
enter a name. **Download PDF** creates `fieldwork-02.pdf`. Look for the selected
workshop, the name and a green admission strip at the bottom. The worker, engine
and fonts load from the app. The example keeps the guest name on the device.

## Add a button to your app

In an Angular CLI project that serves `public/` at the application base, run
the following commands. Use Angular 20.3, 21 or 22.

```sh
npm install fullbleed@0.21.0
npx fullbleed-browser-assets public/fullbleed
```

Add `FullbleedDownload` to the component's imports. The button prints the
current contents of `#receipt`, including interpolated text and rows from
`@for`. Leave controls and private notes outside that element.

```ts
import { Component, signal } from '@angular/core';
import { FullbleedDownload } from 'fullbleed/angular';

@Component({
  selector: 'app-receipt',
  standalone: true,
  imports: [FullbleedDownload],
  template: `
    <article #receipt>
      <h1>Studio receipt</h1>
      <p>{{ customer() }} · Paid in full</p>
    </article>
    <button type="button" #pdf="fullbleedDownload"
            [fullbleedDownload]="receipt"
            [fullbleedOptions]="print"
            [disabled]="pdf.loading()">
      {{ pdf.loading() ? 'Preparing…' : 'Download receipt' }}
    </button>
    @if (pdf.error(); as problem) {
      <p role="alert">{{ problem.message }}</p>
    }
  `,
})
export class Receipt {
  readonly customer = signal('Mira Chow');
  readonly print = {
    fileName: 'receipt.pdf',
    css: '@page { size: 4in 6in; margin: 0.3in } h1 { color: #135444 }',
  };
}
```

Use `<app-receipt />` after importing `Receipt` in the parent. For a minimum
setup, drop the `fullbleedOptions` binding. The default filename is `document.pdf`.

### Print selected form values

With Fullbleed 0.28.0 or later, put `data-fullbleed-value` on each printable
input, select or textarea. Add `copyFormValues: true` to the object passed
to `[fullbleedOptions]`. See [the field guide](html-form-to-pdf.md)
for a working form and the rules for omitted controls.

## Style the printed element

Use `css` for paper size, margins and rules scoped to the selected content.
For example, target a class set with `[class.paid]` using `.paid { color: green }`.
To start from selected screen styles, add `copyStyles: true`. Your print CSS
comes last. Text reflows at the paper width.

In the workshop project, edit `src/pass.css` to change the printed design.
The Angular build uses this file for the preview and also imports it as text
for the worker. The `css` option accepts that text. Screen layout and form
styles live in `src/style.css` and stay out of the PDF.

Put the values you need to print in elements such as `<p>`, `<td>` or `<span>`.
Inputs and buttons are omitted. For a screen-only section, add
`data-fullbleed-skip` or keep the section outside `#receipt`. External images
are not fetched. Supply image bytes with `assets` or use a supported image
data URL, as the workshop example does for `src/bloom.svg`.

### Include a canvas chart

With `fullbleed@0.25.0`, set `copyCanvas: true` in the object you pass
to `[fullbleedOptions]`. [See the Chart.js example](javascript-pdf-download.md#export-chartjs-to-pdf).
Enable the button once the chart finishes drawing. Keep the data table
in the template so readers can search for individual values.

## Deploy under a subdirectory

The worker starts in the browser on demand. With `<base href="/shop/">`, put
the copied files under `/shop/fullbleed/`. Refresh them when you upgrade.
Use HTTPS or localhost and serve the Wasm file as `application/wasm`. A missing
file that returns the application HTML can prevent the worker from starting.
For the sample, run `npm run build -- --base-href /shop/` and serve the
contents of `dist/browser/` at `/shop/`.

## Handle edits during a download

The directive checks the selected element before downloading. When you edit
the order while it renders, a `DOCUMENT_CHANGED` error lets you retry with the
updated content. Destroying the button cancels the job. You can also call
`pdf.cancel()`. To show a page count, bind `(fullbleedReady)` and use
`$event.pages`. This event indicates that the browser received a download
request. Saving the file is up to the browser.

Find the remaining options in the
[Angular download guide](https://github.com/fullbleed-engine/fullbleed-node/blob/v0.21.0/docs/angular.md).

## What we verified

The [release checks](https://github.com/fullbleed-engine/fullbleed-node/releases/tag/v0.21.0)
include a server-rendered button, an Angular production build under `/shop/`,
a changed document, cancellation, duplicate clicks and a retry after an invalid
filename. Chrome, Firefox and WebKit produced the same one-page receipt PDF
in that fixture. The browser lays out the editor. Fullbleed lays out the PDF
using its [supported CSS](../css-coverage.md).

For PDF bytes without a download prompt, use the
[browser SDK](browser-pdf.md#add-the-browser-sdk-to-an-existing-app).
