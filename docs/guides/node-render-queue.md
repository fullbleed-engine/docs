---
title: Queue PDF jobs in Node.js
description: Queue table, HTML and batch PDFs in Node.js. Limit concurrency, isolate each render in a child process, and try a dispatch ledger with 43 orders.
---

# Queue PDF jobs in Node.js

When an order arrives, your server may need a receipt, a pick list and an updated
ledger. Share one `createRenderQueue()` across requests so these jobs use the same
limits. The queue starts work in submission order. When all active and waiting
slots are full, it rejects new jobs with `QUEUE_FULL`.

## Queue tables, HTML and batches

[Download dispatch.mjs](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.19.0/dispatch.mjs){ .md-button .md-button--primary }
[View the ledger](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.19.0/ledger.pdf){ .md-button }

Save the script in an empty directory. In that directory, run these commands
with Node.js 22, 24 or 26.

```sh
npm install --save-exact fullbleed@0.19.0
node dispatch.mjs
```

Open `dispatch/`. The script sends three jobs to one queue with
`concurrency: 1` and `maxQueue: 2`. One job runs while the other two wait.

| Queue method | Input | Output |
| --- | --- | --- |
| `renderTablePdf` | 43 order rows and column definitions | [Four-page ledger](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.19.0/ledger.pdf) and four PNG previews |
| `renderPdf` | HTML and CSS for one sale | [Receipt](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.19.0/receipt.pdf) |
| `renderPdfBatch` | A template and two records | [Two pick lists](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.19.0/notices.pdf) in one PDF |

Change `columnsPerPage` in the script to try a different split across sheets.
The table formats cells when you submit the job. Keep column selectors short.
Their time counts toward `timeoutMs`, and synchronous JavaScript runs to
completion. A full or closed queue rejects the job before reading the rows.

### Keep each render in a separate process

Set `isolation: 'process'` on the queue to start a fresh child process for each
job. If a child exits unexpectedly, that job rejects with `PROCESS_FAILED`.
The caller can handle the error and the queue can run the next job. Starting
a process for each job takes extra time and memory.

A job that requests a different mode from its queue rejects with `INVALID_INPUT`.
Leave the mode off the queue to keep the worker default and choose isolation
per job. See [process isolation](../getting-started/node.md#contain-render-process-failures)
for hosting requirements and the open Linux crash investigation.

For an HTTP endpoint, keep the queue at application scope. A short script
like `dispatch.mjs` can close it after the last job finishes.

## Download the invoice project

The original six-invoice project below pins **Node package 0.8.2** and
**Fullbleed engine 2.5.37**. It shows how to use two active slots and four
waiting slots with custom HTML and CSS. Use the newer package above for
queued tables and a fixed isolation mode.

[Download the batch project](../assets/node-queue/project.zip){ .md-button .md-button--primary }
[Open a generated invoice](../assets/node-queue/NS-1042.pdf){ .md-button }

[![Northstar Studio invoice from the queued batch, with cream paper, green typography and total panel, and orange accents.](../assets/node-queue/NS-1042.png)](../assets/node-queue/NS-1042.pdf)

## Run the batch

Extract the ZIP and open its `node-pdf-queue` directory. Run the following
commands with Node.js 22 or newer.

```sh
npm ci --ignore-scripts
npm run render
```

Open the six PDFs in `output/queued-invoices` and the first invoice's PNG preview.
Edit the customer names in `render.mjs`, or change the HTML and CSS templates.
The script escapes customer names before inserting them. The lockfile pins the
published package and its integrity hash.

## Reuse one queue across callers

In a Node project with `fullbleed@0.8.2` installed, this runnable example writes
three PDFs. In a server, keep the queue at application scope and call its
`renderPdf()` method from each request handler.

```javascript
import { writeFile } from 'node:fs/promises';
import { createRenderQueue } from 'fullbleed';

const documents = createRenderQueue({ concurrency: 2, maxQueue: 4 });
try {
  await Promise.all([1042, 1043, 1044].map(async reference => {
    const result = await documents.renderPdf({
      html: `<h1>Invoice NS-${reference}</h1><p>Consulting: USD 1,200.00</p>`,
      css: '@page { size: A4; margin: 20mm } h1 { color: #175c52 }',
      timeoutMs: 30_000,
      isolation: 'process',
    });
    await writeFile(`invoice-${reference}.pdf`, result.pdf);
  }));
} finally {
  await documents.close();
}
```

The defaults are one active render and sixteen waiting requests. Set `maxQueue`
to zero to reject buffering. Slots remain occupied until each worker or child
process has exited, including when rendering fails or is cancelled. A failed job
releases its slot so later work can proceed. The queue never retries jobs.

## Waiting, cancellation, and shutdown

`timeoutMs` starts at submission, including time in the queue. A waiting request
that expires rejects with `TIMEOUT` without starting a worker. Pass an
`AbortSignal` to cancel waiting or active work. Cancelling a waiting request frees
its waiting slot immediately. Active cancellation waits for cleanup.

Accepted requests copy input asset/font bytes and snapshot HTML/CSS strings, so
later changes to caller-owned objects do not change a waiting document.
Read `activeCount` and `pendingCount` to observe the queue.

`close()` stops admission, cancels unfinished accepted jobs with `QUEUE_CLOSED`,
and resolves after cleanup. It is idempotent. In a server, call it at application
shutdown. If accepted jobs must finish normally,
await those jobs first, then close.

## Choose limits for the application

Create one shared queue per application process. Separate queues, standalone
`renderPdf()` calls, and separate server processes have independent limits.
Size the queue for the available memory. Waiting jobs retain their input
snapshots, and preview images use more memory than PDF-only work.

A web server can map `QUEUE_FULL` to HTTP 503. An automation consumer can wait for
an accepted job to settle before submitting more. Choose limits for the host and
document sizes. Use the application's durable job system for order events,
scheduling, retries, authentication and storage. In-memory jobs disappear when
the process exits.

## Verification

The [0.19.0 release checks](https://github.com/fullbleed-engine/fullbleed-node/releases/tag/v0.19.0)
cover 20 queue tests on Node 22, 24 and 26 across Linux, macOS and Windows.
One test terminates the child rendering a table, then renders an HTML document
and a batch on the same queue. The example ledger and its four PNG previews
matched the 0.18.0 table fixture byte for byte.

The [invoice project checks](../assets/node-queue/verification.json) execute the
invoice ZIP and the three-invoice snippet using the public npm package. They observe the six
render workers, compare replayed PDF/PNG bytes, and read invoice references,
customer names, and totals with independent PDF readers. The package's
[release evidence](https://github.com/fullbleed-engine/fullbleed-node/releases/tag/v0.8.2)
covers admission, overload, cancellation, deadlines, shutdown, and process-failure
recovery across the installed-package platform matrix.

[Node quickstart](../getting-started/node.md) ·
[API and queue details](https://github.com/fullbleed-engine/fullbleed-node/blob/v0.19.0/docs/render-queue.md) ·
[Next.js PDF downloads](nextjs-pdf.md)
