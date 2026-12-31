---
title: Generate PDFs in n8n from HTML, Markdown or invoice JSON
description: Download a self-hosted n8n PDF node and three workflows. Create a binary PDF from HTML, Markdown or invoice data, or return a PDF from a webhook.
---

# Generate PDFs in n8n

Turn each workflow item into a PDF that an email or storage node can use.
For self-hosted n8n, install **Fullbleed PDF** and render on the same host.
If you prefer built-in nodes, [try the invoice webhook](#return-an-invoice-from-a-webhook)
with a separate renderer.

[Download the node and workflows](https://github.com/fullbleed-engine/fullbleed-node/releases/download/n8n-v0.1.0/fullbleed-n8n-0.1.0.zip){ .md-button .md-button--primary }
[View the source](https://github.com/fullbleed-engine/fullbleed-node/tree/n8n-v0.1.0/extensions/n8n){ .md-button }

## Try the PDF node

The ZIP includes a [custom node for self-hosted n8n](https://docs.n8n.io/integrations/creating-nodes/deploy/install-private-nodes/),
its runtime and three workflows with fictional data. The examples run manually
and send nothing. The node is unavailable on n8n Cloud.

1. Check the ZIP against [SHA256SUMS](https://github.com/fullbleed-engine/fullbleed-node/releases/download/n8n-v0.1.0/SHA256SUMS) and extract it.
   For a fresh local demo, open a terminal in `fullbleed-n8n-0.1.0`.
   With Docker Compose v2, run `docker compose -p fullbleed-n8n-demo up -d`.
2. Open [localhost:5678](http://localhost:5678) and finish local setup.
   Create a workflow. In its menu, choose **Import** then **From file**.
   Open `workflows/invoice.json` and skip the optional connector prompt.
3. Run the workflow. Select **Fullbleed PDF**, open **Binary** and download
   `data`. The invoice total is **$434.50**.
4. Open **Sample data**, change the first quantity from 12 to 2 and run it
   again. Check for **$249.50** in the new PDF.
5. Stop the demo with `docker compose -p fullbleed-n8n-demo down`. Your demo
   account and workflows stay in the local volume.

[View the workflow](https://github.com/fullbleed-engine/fullbleed-node/releases/download/n8n-v0.1.0/workflow.png) · [See the download panel](https://github.com/fullbleed-engine/fullbleed-node/releases/download/n8n-v0.1.0/attachment.png)

The demo uses loopback HTTP with secure cookies disabled. Keep it private.
For an existing instance, [install the extension](https://github.com/fullbleed-engine/fullbleed-node/tree/n8n-v0.1.0/extensions/n8n#install-in-an-existing-instance)
on the n8n host and each worker, then restart them. Review the source first.
A custom node runs with the permissions of your n8n process.

## Map your data

Import another workflow or replace **Sample data** with your own input.
In **Fullbleed PDF**, choose a **Document** type and map its input.

- **Invoice (USD)** · [A4 invoice](https://github.com/fullbleed-engine/fullbleed-node/releases/download/n8n-v0.1.0/invoice.pdf)<br>
  Open `invoice.json` and set **Invoice JSON** to `{{ $json.invoice }}`.
- **Markdown** · [Letter report](https://github.com/fullbleed-engine/fullbleed-node/releases/download/n8n-v0.1.0/markdown.pdf)<br>
  Open `markdown.json` and set **Markdown** to `{{ $json.output }}`.
- **HTML** · [4 × 6 inch pass](https://github.com/fullbleed-engine/fullbleed-node/releases/download/n8n-v0.1.0/html.pdf)<br>
  Open `html.json` and set **HTML** to `{{ $json.html }}`.

For the [USD invoice](https://github.com/fullbleed-engine/fullbleed-node/tree/n8n-v0.1.0/extensions/n8n#choose-what-to-print), use integer quantities and
decimal strings such as `"18.50"` for unit prices. The template sums up to
100 lines in cents. For other currencies, taxes or discounts, supply your
own totals in a trusted HTML template. Use **Print CSS** to style HTML or
Markdown. The pass sets `@page { size: 4in 6in }`. Remote assets are not fetched.

Set **File Name** to `{{ $json.fileName }}` or a name like `report.pdf`.
Each successful item keeps its JSON and existing files. Choose an unused
**Output Binary Field** and enter the same name in the next node's attachment
field. The default is `data`. With **Continue** enabled, route `json.error`
items away from delivery and check that the file exists. Review n8n's execution
history and file retention before processing private data.

[Verification results](https://github.com/fullbleed-engine/fullbleed-node/releases/download/n8n-v0.1.0/verification.json) cover n8n 2.50.22 and 3.7.8.
The checks import and execute the workflows in disconnected containers, read
the files with **Extract From File**, check an edited invoice and reject a
fractional cent. The node uses `fullbleed@0.25.0` with engine 2.5.51.

## Return an invoice from a webhook

This separate example uses built-in n8n nodes and a Python renderer. Send
invoice JSON in a POST request and get the PDF in the response. The webhook
kit has its own input format and uses `pdf` as the binary field. Stop the
node demo first to free port 5678.

[Download the webhook kit](../assets/n8n-starter/project.zip){ .md-button .md-button--primary }
[Download workflow JSON](../assets/n8n-starter/invoice-webhook.json){ .md-button download="invoice-webhook.json" }
[Open the sample PDF](../assets/n8n-starter/invoice.pdf){ .md-button }

[![A Northstar Studio invoice with cream paper, green typography, an orange accent, and a total of USD 1,870.00.](../assets/n8n-starter/invoice.png)](../assets/n8n-starter/invoice.pdf)

### Run the complete example

Use Docker with Linux containers and Docker Compose v2. Extract the ZIP, open
`fullbleed-n8n-starter`, and start the two services:

```sh
docker compose up --build -d
```

Open `http://localhost:5678` and create your local n8n owner account. Create a
workflow, choose **Import from File** in its menu, and select
`workflows/invoice-webhook.json`. Save and publish it.

Send the included fictional invoice from the extracted directory:

```sh
python post_invoice.py sample.json output/invoice.pdf
```

Open the PDF, change `sample.json`, and send another invoice using a new output
filename. The client saves only a successful PDF response. It does not overwrite
an existing file.

The kit publishes n8n on loopback only. Its renderer is available at
`http://renderer:8000/invoices` inside the private Compose network.
The workflow's webhook has no authentication; keep this local example private.
An owner-account login does not authenticate an unprotected webhook.

Stop the services with `docker compose down`. n8n's account and workflow settings
remain in its named volume for your next session.

### Follow the binary data

The workflow uses built-in nodes:

| Node | What it does |
| --- | --- |
| Receive invoice | Accepts one invoice in a POST request body |
| Render PDF | Sends that body as JSON to the renderer; stores the response in binary field **pdf** |
| PDF received? | Requires HTTP 200 and a PDF content type |
| Return PDF | Returns the **pdf** binary field as an attachment |
| Return validation error | Returns a JSON error for rejected input or an unexpected response |
| Return service error | Returns HTTP 502 when the renderer cannot be reached |

The HTTP Request node uses **Response Format: File**, **Put Output in Field: pdf**,
and **Include Response Headers and Status**. Its **Never Error** option lets the
following condition inspect rejected HTTP responses. Transport failures use its
separate error output. The workflow does not pass those errors into the PDF branch.
These controls are described in n8n's
[HTTP Request documentation](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.httprequest/)
and [Respond to Webhook documentation](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.respondtowebhook/).

To upload or deliver the document, connect your destination node to the successful
branch and select **pdf** as its binary input. Configure its credentials in your
n8n instance. No email, storage account, or other destination is configured by
this example.

### Customize the invoice

Edit `renderer/templates/invoice.html` and `invoice.css`, then rebuild with the
same Compose command. Fonts and licenses are included under `renderer/fonts`.
Tables can span pages, repeat their header, and use page counters.

Each invoice has `number`, `customer`, `issued`, `due`, and `items`. Prices are
decimal strings and quantities are integers:

```json
{
  "number": "INV-1042",
  "customer": "Maple & Finch",
  "issued": "2026-10-01",
  "due": "2026-10-31",
  "items": [
    {"description": "Design workshop", "quantity": 8, "unit_price": "125.00"}
  ]
}
```

The renderer escapes input text, validates dates and field types, accepts up to
100 line items, and bounds request and output size. The README gives every field
limit. This sample calculates line totals and their sum; it has no tax, discounts,
currency conversion, or payment processing.

### Connect an existing installation

Import the workflow JSON and set the renderer URL to an endpoint reachable from
your n8n server. An n8n Cloud instance cannot reach the kit's private local network.
Keep this destination under workflow-author control; do not accept an arbitrary
renderer URL or template from a caller.

Before handling real records, authenticate the trigger, authorize invoice access,
configure TLS and limits, and protect the renderer endpoint. Use n8n's credential
store for secrets and your own execution/binary-data retention policy. The local
kit disables saved execution data. The renderer uses an internal network;
n8n also has an ordinary network for its loopback port and outbound integrations.

For durable background jobs, add persistent job/output storage, retries, and
idempotency based on the invoice and template version. A repeated webhook call
renders again. It does not prevent duplicate downstream delivery.

### What is checked

The [download verifier](https://github.com/fullbleed-engine/docs/blob/main/tools/verify_n8n_starter.py)
imports the exact workflow into n8n 2.42.5, publishes it, and sends synthetic
requests through the real webhook. It checks returned PDF bytes and filenames,
decimal totals, escaped text, multi-page invoices, concurrent requests, invalid
input, renderer unavailability, and recovery. Independent PDF readers check
content and page geometry and rasterize the outputs. The browser check opens the
imported workflow in the n8n editor.

The renderer uses Fullbleed 2.5.20. Both container images are pinned by digest.
This is a local integration example; the checks do not establish production
capacity, hosted delivery, or n8n marketplace approval.

[Runnable source](https://github.com/fullbleed-engine/docs/tree/main/examples/n8n-pdf)
· [Source manifest](../assets/n8n-starter/source.json)
· [Documentation CI](https://github.com/fullbleed-engine/docs/actions/workflows/docs.yml)
· [Python in Docker](python-docker.md)
· [AWS Lambda](aws-lambda-pdf.md)

This Fullbleed example was written with AI coding assistance. It is not affiliated
with or endorsed by n8n.
