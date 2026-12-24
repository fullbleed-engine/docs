---
title: Generate PDFs from HTML and Markdown in Node.js
description: Generate a PDF with one npx command. Edit a working invoice or convert Markdown and HTML to PDF using local fonts, images and CSS.
search:
  boost: 2
---
# Generate PDFs in Node.js

With **Node.js 22 or newer**, you can make your first PDF from the terminal.
Fullbleed renders static HTML and CSS locally using a bundled WebAssembly engine
and fonts. This guide uses **Node package 0.16.0** and **Fullbleed 2.5.51**.

Starting with a spreadsheet? [Print selected columns from CSV or TSV](../guides/csv-to-pdf.md)
with `npx fullbleed@0.17.0 csv orders.csv` or the `prepareCsv` API.
For an address list, [print mailing labels from CSV](../guides/mailing-labels.md).
For a class list, [generate one certificate per person](../guides/bulk-certificates.md) and keep the Node.js project.
With a `resume.json` file, [generate a résumé PDF from Node.js](../guides/json-resume-pdf.md#run-the-same-project-with-nodejs).

Have an array of records? [Print a table and repeat its headers](../guides/tanstack-table-pdf.md#print-an-array-in-nodejs)
or [try the interactive example](https://fullbleed-engine.github.io/fullbleed-node/table/).

Using Tailwind CSS? [Preview your HTML](https://fullbleed-engine.github.io/fullbleed-node/tailwind/)
in the browser or [print a label or a React certificate](../guides/tailwind-pdf.md)
with the bundled compiler.

Have a Markdown file? [Open a public GitHub file](../guides/markdown-pdf.md#print-a-github-readme-as-a-pdf),
[print your README](../guides/markdown-pdf.md#print-a-readme-from-the-terminal)
in one command, [convert it in JavaScript](../guides/markdown-pdf.md#convert-markdown-in-javascript)
or [preview the PDF in VS Code](../guides/markdown-pdf.md#convert-markdown-to-pdf-in-vs-code).

For pull requests, [download a GitHub Actions workflow](../guides/markdown-pdf.md#print-on-github-actions)
that prints your README or an HTML invoice and attaches the PDF for review.

## Try the invoice

```sh
npx fullbleed@0.16.0 demo
```

If npm asks to install `fullbleed@0.16.0`, confirm to continue.
Open `fullbleed-demo/invoice.pdf` or [see the same PDF here](../assets/node/invoice.pdf).
The new directory also contains a PNG preview, HTML, CSS, a Node script and
`package.json`. If the directory already exists, give the demo a new name
with `npx fullbleed@0.16.0 demo my-invoice`.

Replace `Maple` with `Pine` in `invoice.html` or change the green background of
`.invoice .total` in `invoice.css`. From the directory where you ran the demo,
save a second PDF for comparison.

```sh
cd fullbleed-demo
npx fullbleed@0.16.0 render invoice.html --css invoice.css -o revised.pdf
```

To regenerate the original filenames after editing, run `npm install` once
inside `fullbleed-demo`, then `npm start`. The [Node script](https://github.com/fullbleed-engine/fullbleed-node/blob/v0.16.0/examples/invoice.mjs)
writes `invoice.pdf` and one `page-N.png` per page. Use this script as a starting
point for passing in your own data.

If you see `invalid choice: 'demo'`, the Python CLI ran. Use `npm prefix` to
check which project npm found. If it points to the `fullbleed-node` source
checkout, run the demo in a separate project with its own `package.json`.

### Render your own HTML

```sh
npx fullbleed@0.16.0 render letter.html
```

This writes `letter.pdf` beside the input. Use `-o` to pick a different filename.
The command protects existing files by default. Add `--force` to replace a PDF.
Pass a stylesheet with `--css print.css` or put the CSS inside a `<style>` block.

Use `--asset logo.svg=brand.svg` for `<img src="assets/logo.svg">` and
`--font Brand.ttf` for a local font. Paths on the command line start at the
working directory. The renderer does not download images or execute page scripts.
See [the CLI options](https://github.com/fullbleed-engine/fullbleed-node/blob/v0.16.0/docs/cli.md)
for pipes and [the HTML migration guide](../guides/node-html-to-pdf.md)
for a long table and a Puppeteer comparison.

For a downloadable PDF on pull requests, use the
[GitHub Actions workflow](../guides/markdown-pdf.md#print-on-github-actions).
It accepts Markdown or HTML and installs the renderer separately from your app.

### Run a PDF job in a separate process

When a job feeds an email or a print queue, check the command's exit status
before sending the file. From inside `fullbleed-demo`, try the same invoice
with a one-page limit and a 30-second deadline.

```sh
npx fullbleed@0.16.0 render invoice.html --css invoice.css --isolation process --max-pages 1 --timeout-ms 30000 -o checked.pdf
```

The CLI writes `checked.pdf` only after the child exits successfully. Try
adding a second page to `invoice.html` and running the command again with
`--force`. The page limit rejects that render and leaves the previous PDF
in place. A file can still exist after a failed job.

The default worker avoids the cost of starting a new process. Both modes
default to 1,000 pages and 30 seconds. The page check happens after layout
and the timer starts after input is read. For untrusted input, apply system
resource limits and sandbox the job. See [process isolation in the Node API](#contain-render-process-failures).

## Create your first PDF

To generate PDFs in an application, install the [npm package](https://www.npmjs.com/package/fullbleed) in that project.

```bash
npm install --save-exact fullbleed@0.16.0
```

This pins the version used below. The npm tarball contains the same verified
bytes as the [0.16.0 GitHub release](https://github.com/fullbleed-engine/fullbleed-node/releases/tag/v0.16.0).

Save this as `invoice.mjs` and run `node invoice.mjs`:

```javascript
import { writeFile } from 'node:fs/promises';
import { renderPdf } from 'fullbleed';

const result = await renderPdf({
  html: '<h1>Invoice NS-1042</h1><p>Consulting: USD 1,200.00</p>',
  css: '@page { size: A4; margin: 20mm } h1 { color: #175c52 }',
  previewDpi: 96,
});

await writeFile('invoice.pdf', result.pdf);
await writeFile('invoice.png', result.previews[0]);
console.log(`${result.pages} page; engine ${result.engineVersion}`);
```

Open `invoice.pdf` or `invoice.png`. Inter is the default font, and previews come
from the finalized PDF. `result.pdf` is a Node `Buffer` that you can also return
from an HTTP handler or write to your storage.

CommonJS applications can use `const { renderPdf } = require('fullbleed')`.
TypeScript declarations are included for both module styles.

??? example "Prefer JavaScript components? Generate the same invoice"

    Save this alternative as `invoice.mjs` and run it with the same installation.
    It produces the same PDF and PNG as the HTML/CSS example above; React and a
    JSX compiler are not required.

    ```javascript title="invoice.mjs · fullbleed 0.16.0"
    import { writeFile } from 'node:fs/promises';
    import { renderPdf } from 'fullbleed';
    import { Document, Heading, Paragraph, StyleSheet } from 'fullbleed/ui';

    const styles = new StyleSheet({
      '.invoice-title': { color: '#175c52' },
    });
    const invoice = Document(
      {
        title: 'Invoice NS-1042',
        pageStyle: { size: 'A4', margin: '20mm' },
        styles, includeComponentStyles: false,
      },
      Heading({ level: 1, className: 'invoice-title' }, 'Invoice NS-1042'),
      Paragraph('Consulting: USD 1,200.00'),
    );
    const result = await invoice.renderPdf(renderPdf, { previewDpi: 96 });

    await writeFile('invoice.pdf', result.pdf);
    await writeFile('invoice.png', result.previews[0]);
    console.log(`${result.pages} page; engine ${result.engineVersion}`);
    ```

    `className` adds a CSS class; it does not create styling by itself. The
    `.invoice-title` rule lives in the `StyleSheet` attached to `Document.styles`.
    `pageStyle` supplies the `@page` rule for paper size and margins.
    `includeComponentStyles: false` omits the component library's default CSS so
    this example keeps the HTML/CSS version's layout. Rendering still uses the
    package's normal document defaults, including Inter.

    For standalone HTML, use `invoice.toHtml({ includeStyles: true })` to embed
    styles or `invoice.toHtml({ includeStyles: false })` to export without them.
    Component text is escaped automatically. See
    [JavaScript components and JSX](../guides/javascript-components.md) for
    reusable functions, tables, layouts and the HTML export options.

For React, [print an existing component](../guides/react-pdf.md#print-an-existing-react-component)
with `PdfDownloadButton` in a browser or `renderReactPdf` on Node.js.
For a plain HTML page, [add a PDF download button with one script](../guides/browser-pdf.md#add-a-pdf-download-button-to-an-html-page).
For a bundled web app, [use the browser entry and starter](../guides/browser-pdf.md#try-the-browser-starter).
For Cloudflare Workers, [use the Workers adapter and invoice endpoint](../guides/cloudflare-pdf.md)
introduced in package 0.8.0 and included in 0.16.0.

For many records sharing one design, [generate a combined PDF batch](../guides/node-pdf-batches.md).
That guide uses package 0.9.0 and covers variable page counts and per-record reports.

## Export a design from the playground

For Markdown, [open the Markdown editor](https://fullbleed-engine.github.io/fullbleed-node/).
Choose **Export project** and follow the
[Node.js instructions for that ZIP](../guides/markdown-pdf.md#generate-the-next-pdf-in-nodejs).
The steps below apply to the HTML/CSS playground.

[Open the playground](../playground.md), edit an example or open your own HTML,
CSS, images, and fonts. Choose **Node.js** under **Project language**, then select
**Download project**. The ZIP contains your current source, selected assets,
bundled fonts and licenses, a locked npm dependency, and `render.mjs`. Extract it
and run:

```bash
npm ci --ignore-scripts
npm run render
```

Open `output/document.pdf` and the previews in `output/preview/`. Edit
`input.html` or `style.css` and run the renderer again. These playground exports
use **Node package 0.9.5** with the same **2.5.51** engine. Their renderer sets
[`defaultStyles: false`](https://github.com/fullbleed-engine/fullbleed-node/blob/v0.9.5/docs/default-styles.md)
to preserve font inheritance and CSS layers exactly as entered in the playground.

## Start with a designed invoice

The downloadable invoice and report share a project that pins
**Node package 0.9.0** and **Fullbleed 2.5.46**. Its lockfile keeps both
examples reproducible.

[![Northstar Studio invoice generated by the Node package, with cream paper, serif typography, a green total panel, and orange accents.](../assets/node/invoice.png)](../assets/node/invoice.pdf)

[Download the Node invoice project](../assets/node/project.zip){ .md-button .md-button--primary }
[Open its generated PDF](../assets/node/invoice.pdf){ .md-button }

Extract the project and run these commands in its directory:

```bash
npm ci --ignore-scripts
npm run render
```

Open `output/invoice/invoice.pdf` and `output/invoice/page-1.png`. Edit the
`customer` value in `render.mjs` or change the HTML/CSS. The script escapes the
customer name before inserting it into the document. All example data is fictional.
The lockfile pins the npm package version and its integrity hash.

The layout uses the bundled Inter, DM Serif Display, and Bebas Neue families.

## Style a report with gradients

[![Report page with serif headings, large summary figures, gradient chart bars, and a numbered footer.](../assets/node/report-2.png)](../assets/node/report.pdf)

The same project ZIP includes the three-page Common Ground report. After
extracting the project and running `npm ci --ignore-scripts`, render it with:

```bash
npm run render:report
```

Open `output/report/report.pdf` and `output/report/page-2.png`. Edit `report.html`
and `report.css` to adapt its layout and fictional data. The chart uses CSS
`linear-gradient(180deg, #d9bc77, #a9b884)`; the image above is a native preview
of the finalized PDF. Fullbleed 2.5.5 fixes gradient fills that were missing from
these PNG previews in earlier releases.

[Open the report PDF](../assets/node/report.pdf){ .md-button }
[Explore its HTML and CSS](https://github.com/fullbleed-engine/fullbleed-node/tree/v0.9.0/examples/browser/src){ .md-button }

## Bring fonts and image assets

Use the actual family name for normal/italic CSS selection, or a PostScript name
for an explicit face. Review appearance and line breaks when upgrading; the
[font-family guide](../engine/font-registration.md) explains font selection.

Pass additional font bytes through `fonts`, and use their actual family names
in CSS. Pass images through `assets`, mapping relative names to `Buffer` or
`Uint8Array` values. For example, an asset named `brand/logo.svg` is available as
`assets/brand/logo.svg` in your HTML.

The engine uses an in-memory filesystem for the supplied inputs and does not
fetch remote URLs. Data URIs also work for document images. The
[package API reference](https://github.com/fullbleed-engine/fullbleed-node/tree/v0.16.0#fonts-and-assets)
includes a complete font and asset example.

With **package 0.8.5 or newer**, you can preserve the filename used by a CSS
`@font-face` rule. Supply the font as `{ name, data }`:

```javascript
import { readFile } from 'node:fs/promises';
import { renderPdf } from 'fullbleed';

const result = await renderPdf({
  html: '<p class="brand">Your document, your typography.</p>',
  css: '@font-face { font-family: Brand; src: url("Brand.ttf"); } .brand { font-family: Brand; }',
  fonts: [{ name: 'Brand.ttf', data: await readFile('Brand.ttf') }],
  defaultStyles: false,
});
```

Use a `.ttf` or `.otf` filename without folders. Filenames must be unique;
existing font-byte inputs remain supported. Playground exports preserve these
names automatically.

### Fonts in page headers and footers

Custom `@font-face` aliases in page headers and footers require **Node package
0.9.1 or newer** (first included with engine **2.5.48**). The **0.16.0** installation
above includes that fix. When upgrading an older project, use:

```sh
npm install --save-exact fullbleed@0.16.0
```

Register the named font bytes as above, then use `font-family: Brand` in a
margin box or in `@page`. To share the font with the document, set it on `html`
and use `defaultStyles: false`. Page typography inherits from `html` through
`@page` to each margin box; a family set only on `body` does not set the page font.
The [font registration guide](../engine/font-registration.md#fonts-in-page-headers-and-footers)
shows the CSS and explains fallback families and weight selection.

The [0.9.1 release](https://github.com/fullbleed-engine/fullbleed-node/releases/tag/v0.9.1)
retains the font comparisons. The invoice and report downloads above keep their
tested 0.9.0 dependency pins and use explicit family names.

Unembedded PDF Standard 14 faces now have bundled substitutes for native PNG
previews. The PDF keeps its original font resources, text, and advances; a PDF
reader can use a different substitute design. Register your chosen font when
the exact branded appearance matters. See the
[preview comparison and font limits](https://github.com/fullbleed-engine/fullbleed-node/blob/v0.9.0/docs/standard-font-previews.md).

## Use it in an application

For a working web-app integration, use the [Next.js PDF download starter](../guides/nextjs-pdf.md).
It includes an App Router handler, designed invoice, bundled-asset configuration
and an isolated check of the production standalone server.

By default, rendering runs in a worker, with separate document state for concurrent calls.
The promise waits for its worker to exit, including after failure, timeout, or
cancellation. Sequential `await renderPdf()` calls therefore do not overlap
worker lifetimes. If a worker exit triggers `WORKER_FAILED`, `error.exitCode`
records its status. A timeout or abort starts termination and the promise
settles after the worker stops.

Use `timeoutMs`, `maxPages`, and an `AbortSignal` to bound a job. Limit concurrent
calls to fit your server's memory; each worker's WebAssembly memory ceiling is
512 MiB. Preview images can use more memory than PDF-only rendering.

On a server, share one [render queue](../guides/node-render-queue.md)
across request handlers. In Node package 0.19.0, you can set `isolation: 'process'`
once on the queue and share the same limits across tables, HTML and batches.
[Run the dispatch example](../guides/node-render-queue.md#queue-tables-html-and-batches)
to generate a ledger, a receipt and two pick lists from fictional orders.

Rendering errors reject with a `FullbleedError` and a code such as `INVALID_INPUT`,
`MISSING_GLYPHS`, `PAGE_LIMIT`, `TIMEOUT`, or `ABORTED`. Invalid font data is
rejected. Use registered font families: unavailable CSS families can fall back,
and the engine's glyph report does not establish visual correctness. Review the
final PDF and previews when adapting a design.

### Contain render-process failures

On a Node host that permits child processes, use `isolation: 'process'` to run
each request's engine and worker in a fresh process:

```javascript
const result = await renderPdf({
  html: '<h1>Monthly statement</h1>',
  isolation: 'process',
  timeoutMs: 10_000,
  maxPages: 20,
});
```

The caller does not compile WebAssembly or create render workers in this mode.
The promise waits for process exit and IPC disconnection before settling, even
after success. A failed child exit rejects with `PROCESS_FAILED`; available
`exitCode` and `signal` fields describe the exit. Timeouts and aborts terminate
the child before rejecting. A PDF received before a failed shutdown is not
returned as a successful result.

Process startup adds latency and memory use. There is no process pool or
automatic retry; keep concurrency bounded. Application startup flags and
`NODE_OPTIONS` are not replayed in the child. This option requires a normal
Node executable and is not an operating-system security sandbox. See the
[process isolation guide](https://github.com/fullbleed-engine/fullbleed-node/blob/v0.19.0/docs/process-isolation.md)
for deployment details and the tested failure paths. The Next.js starter uses
this mode for its PDF route.

An intermittent process crash on Linux with Node 24.21.0 was observed with
`fullbleed@0.1.2`; [issue #7](https://github.com/fullbleed-engine/fullbleed-node/issues/7)
remains open. Version 0.1.3 fixes worker shutdown timing, but has not established
that this native crash is resolved. See the
[runtime investigation](https://github.com/fullbleed-engine/fullbleed-node/blob/main/docs/runtime-diagnostics.md)
for the observed scope and synthetic diagnostic. A process crash can occur
before JavaScript can return an error in worker mode. Process isolation contains
tested child failures; it does not establish a fix for that native crash.

This first Node API covers ordinary PDF rendering and previews. Use the
[Python API](../engine/pdf-engine.md) or [Rust crate](rust.md) for profiles,
template overlays, and compiled variable-data workflows. Unknown Node options
are rejected. For JavaScript execution or live website behavior, use a browser.

## Verification and source

The [0.16.0 release report](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.16.0/release-verification.json)
includes the demo PDF and PNG hashes for Node 22, 24 and 26 on Windows, Linux
and macOS. For this invoice, the default render, the isolated render and the
generated Node project produced the same PDF as the demo.

The quickstart's HTML/CSS and component examples were executed from this page
with public package **0.16.0**, engine **2.5.51**, and Node **24.21.0** on Windows.
Their PDFs and PNG previews matched byte for byte. The checks also covered
CommonJS, named fonts and process isolation. These results apply to the
examples on this page.

The older 0.9.0 release evidence checks real document output, failure recovery,
ESM/CommonJS, and TypeScript. It compares retained native and WebAssembly fixtures
and installs the same tarball across Node 22, 24, and 26 on Windows, Linux, and
macOS. These are scoped engineering checks, not PDF standards certification.

Version 0.8.7 fixes radial gradients that change color or opacity at the final
stop. Earlier long-code wrapping and `pre-line` whitespace fixes remain included,
with explicit no-wrap controls preserved. See the
[preformatted-text checks](https://github.com/fullbleed-engine/fullbleed-node/blob/v0.9.0/docs/preformatted-whitespace.md)
for the tested cases.

The [0.9.0 release verification](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.9.0/release-verification.json)
retains native/Wasm comparisons, installed-package queue and recovery checks,
and browser downloads in Chrome, Firefox and Playwright WebKit. Its
[pagination checks](https://github.com/fullbleed-engine/fullbleed-node/blob/v0.9.0/docs/pagination.md)
use independent PDF readers to check row preservation, repeated table headings,
page bounds and footnote placement, with the previous release as a failing control.

The invoice and report on this page were rendered with package 0.8.7 / engine
2.5.43. The [download manifest](../assets/node/project.json) records the public
package integrity and exact PDF/preview hashes. The downloadable projects retain
their **0.9.0 / 2.5.46** pins; see their
[0.9.0 guide verification](../assets/node/guide-verification.json). These older
assets are separate from the 0.16.0 quickstart and the 0.9.5 playground exports.

[Package source and API](https://github.com/fullbleed-engine/fullbleed-node) ·
[npm package](https://www.npmjs.com/package/fullbleed) ·
[Versioned release and evidence](https://github.com/fullbleed-engine/fullbleed-node/releases/tag/v0.16.0) ·
[CSS coverage](../css-coverage.md) · [Examples](../examples.md)

Ask a question or share a document in [GitHub Discussions](https://github.com/fullbleed-engine/fullbleed-official/discussions/6).
