---
title: Tailwind CSS to PDF in React and Node.js
description: Paste HTML with Tailwind classes, preview the PDF in your browser and print it again with Node.js. Try an event pass, packing slip or React certificate.
---

# Tailwind CSS to PDF in React and Node.js

[Try your HTML](https://fullbleed-engine.github.io/fullbleed-node/tailwind/){ .md-button .md-button--primary }
[Customize a certificate](#customize-a-react-certificate){ .md-button }

## Print your HTML in the browser

1. Open the editor and change `bg-[#ffd44d]` to `bg-[#9de6dc]` in the event
   pass. Try **Packing slip** for a table on A5 paper.
2. Choose **Your HTML** to paste a template or **Open file** to load a local
   file. Use trusted static HTML up to 128 KiB and 10 pages. The editor
   processes the markup in your browser. Use inline styles for page rules
   and inline SVG for artwork. Linked images and site stylesheets stay out
   of the print.
3. Check each page and choose **Download PDF**. Choose **Save source** to
   keep the markup in `document.txt`. Save any edits before leaving the page.

Run this next to `document.txt` with Node.js 22 or later. If you already
downloaded `document.pdf` to the same folder, choose a new output name.

```sh
npx fullbleed@0.15.0 render document.txt --tailwind -o document.pdf
```

The [editor source](https://github.com/fullbleed-engine/fullbleed-node/tree/main/examples/tailwind)
shows how to compile classes in a worker and cancel a print when the HTML changes.

## Customize a React certificate

[Edit the certificate](https://fullbleed-engine.github.io/fullbleed-node/react/tailwind/){ .md-button }
[Open the sample PDF](https://fullbleed-engine.github.io/fullbleed-node/react/tailwind/certificate.pdf){ .md-button }

Change the name, course and color. Choose **Download PDF** for the finished
certificate or **HTML template** to take the design with you. The editor
renders in your browser. To print the downloaded template again, run this
command beside `certificate.html` with **Node.js 22 or later**.

```sh
npx fullbleed@0.15.0 render certificate.html --tailwind -o reprint.pdf
```

[Download the React project](https://fullbleed-engine.github.io/fullbleed-node/react/fullbleed-react.zip) to see the
[certificate component](https://github.com/fullbleed-engine/fullbleed-node/blob/v0.15.0/examples/react-print/Certificate.jsx)
and the preview controls. Extract it and run `npm ci` and `npm run certificate`
in the `fullbleed-react` folder. The server example writes `certificate.pdf`.

## Print a label from HTML

Save this as [label.html](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.15.0/label.html). The page rule fixes the
paper size. The background uses a custom hex color and `print:hidden`
removes the last line from the PDF.

```html
<!doctype html>
<meta charset="utf-8">
<style>@page { size: 4in 2in; margin: 0 }</style>
<article class="h-[192px] bg-[#113f35] p-6 text-white">
  <p class="text-xs font-bold tracking-widest">FORMA / DESIGN STUDIES</p>
  <h1 class="mt-4 font-serif text-4xl">Marin Ellis</h1>
  <p class="mt-2 text-sm">Type &amp; Identity</p>
  <p class="print:hidden">Screen proof</p>
</article>
```

```sh
npx fullbleed@0.15.0 render label.html --tailwind
```

Compare `label.pdf` with the [4 × 2 inch sample](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.15.0/label.pdf).
Try selecting the recipient’s name. To print a blue version, change
`bg-[#113f35]` to `bg-[#233d98]` and run the command with `-o blue.pdf`.

## Style a React component with className

In an existing React 18.2 or 19 project, install `fullbleed@0.15.0`. Run
this module through your JSX build step on the server. React writes
`className` to the rendered HTML as `class`. With `tailwind: true`, Fullbleed
compiles the classes that are present after rendering, including any you
choose from props.

```jsx
import { writeFile } from 'node:fs/promises';
import { renderReactPdf } from 'fullbleed/react/server';

function Label({ name }) {
  return <article className="h-[192px] bg-[#113f35] p-6 text-white">
    <p className="text-xs font-bold tracking-widest">FORMA / DESIGN STUDIES</p>
    <h1 className="mt-4 font-serif text-4xl">{name}</h1>
    <p className="mt-2 text-sm">Type &amp; Identity</p>
    <p className="print:hidden">Screen proof</p>
  </article>;
}

const { pdf } = await renderReactPdf(<Label name="Marin Ellis" />, {
  tailwind: true, css: '@page { size: 4in 2in; margin: 0 }', maxPages: 1,
});
await writeFile('label.pdf', pdf, { flag: 'wx' });
```

For a mounted component, [set up the browser assets and element ref](react-pdf.md#add-a-download-button-to-your-app).
Pass the `tailwind` prop to `PdfDownloadButton` or set `tailwind: true` in
`usePdf`. The button reads the selected markup. Put any extra print rules
in `css` because the surrounding site stylesheet stays in the browser.

## Which styles print?

- The bundled Tailwind CSS 4.3.5 compiler uses the default theme, the base
  reset and the utilities found in your markup. `font-sans` uses Inter and
  `font-serif` uses DM Serif Display.
- Use plain utilities and `print:` variants. Fullbleed skips `md:`, `hover:`,
  `dark:` and other variants. It does not load your project configuration
  or plugins. Pass extra CSS for custom selectors and page rules.
- With [HTML strings and render queues](https://github.com/fullbleed-engine/fullbleed-node/blob/v0.15.0/docs/tailwind.md),
  keep the HTML and CSS returned by `prepareTailwind` together. The helper
  adds aliases for escaped selectors such as the hex color above.
- Use trusted templates and class names. Insert external data as escaped
  text. Compilation happens before the renderer’s timeout and isolation
  controls. Check the [engine’s CSS coverage](../css-coverage.md) and
  inspect the result with your actual content.
