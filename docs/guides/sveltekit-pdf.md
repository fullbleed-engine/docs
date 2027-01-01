---
title: SvelteKit PDF download with Svelte 5, live preview and a Node endpoint
description: Generate a PDF from a Svelte component. Preview and download it in the browser or return an attachment from a SvelteKit POST endpoint. Try the working starter.
---

# Generate a PDF from a Svelte component

Use the same Svelte 5 component for two downloads. In the browser,
`renderElement` gives you a PDF and a preview in one call. On Node,
`render` from `svelte/server` produces the HTML for a SvelteKit endpoint.
Both use the same print stylesheet.

[Make your program](https://fullbleed-engine.github.io/fullbleed-node/svelte/){ .md-button .md-button--primary }
[Download the SvelteKit starter](https://fullbleed-engine.github.io/fullbleed-node/svelte/fullbleed-sveltekit.zip){ .md-button }

Try the fictional Imprint print fair. Pick **Vermilion**, switch the first
workshop to **Paper marbling** and download the A5 program. You can select
the workshop names in the [sample PDF](https://fullbleed-engine.github.io/fullbleed-node/svelte/sample.pdf).
The public editor runs in your browser.

## Run both downloads locally

Unzip the starter, open `fullbleed-sveltekit` and use Node.js 22.17 or newer.
The lockfile includes `fullbleed@0.27.0`, Svelte 5 and SvelteKit 3.

```sh
npm ci
npm run dev
```

Open the local URL printed by Vite. **Download PDF** saves the current
preview's PDF. **Download via server** sends the name, ink color and four
workshop choices to `POST /program.pdf`. Use the server path for documents
you generate from records held by your application.

## What goes in the component?

Give the document its own component. Pass data as props and use ordinary
Svelte expressions for text. Keep the form, buttons and preview in the
parent page. For example, a small workshop card might look like this.

```svelte
<!-- src/lib/Card.svelte -->
<script lang="ts">
  let { name, workshop }: { name: string; workshop: string } = $props();
</script>

<article class="card">
  <h1>{workshop}</h1>
  <p>Reserved for {name}</p>
</article>
```

The starter's [Program.svelte](https://github.com/fullbleed-engine/fullbleed-node/blob/main/examples/svelte/src/lib/Program.svelte)
adds a session table and a two-color illustration. Change the workshop data
in [program.ts](https://github.com/fullbleed-engine/fullbleed-node/blob/main/examples/svelte/src/lib/program.ts).

## Where do styles go?

Put the rules for paper in a separate CSS file. Import it with
[Vite's `?raw` suffix](https://vite.dev/guide/assets.html#importing-asset-as-string)
so both renderers receive the actual CSS text. A class on a component
identifies the element to style. The editor's compiled CSS stays on screen.

```css
/* src/lib/card.css */
@page { size: A5; margin: 12mm }
.card { font: 12pt Inter; border-top: 4pt solid #2424bb }
.card h1 { color: #2424bb; font: 26pt "DM Serif Display" }
```

[See the full print stylesheet](https://github.com/fullbleed-engine/fullbleed-node/blob/main/examples/svelte/src/lib/program.css).
When adding a font, pass the same font bytes to both render calls and check
the names you expect to print.

## Download from the browser

For a simple button, install `fullbleed@0.27.0` and use the card and CSS above
with this page. Bind an HTML element around the component. Import the browser
helper inside the click handler so it runs after the page mounts.

```svelte
<!-- src/routes/+page.svelte -->
<script lang="ts">
  import Card from '../lib/Card.svelte';
  import css from '../lib/card.css?raw';

  let sheet: HTMLDivElement;
  let busy = $state(false);
  let error = $state('');

  async function save() {
    busy = true;
    error = '';
    try {
      const { downloadPdf } = await import('fullbleed/download');
      await downloadPdf(sheet, { css, fileName: 'workshop.pdf' });
    } catch {
      error = 'Could not print the card. Try again.';
    } finally {
      busy = false;
    }
  }
</script>

<div bind:this={sheet}>
  <Card name="Maya Chen" workshop="Letterpress basics" />
</div>
<button onclick={save} disabled={busy}>Download PDF</button>
<p role="status">{error}</p>
```

For a live preview, the [starter page](https://github.com/fullbleed-engine/fullbleed-node/blob/main/examples/svelte/src/routes/%2Bpage.svelte)
calls `renderElement(sheet, { css, previewDpi: 144, maxPages: 1, signal })`
after edits. Show `result.previews[0]` as a PNG and save `result.pdf` when
the user clicks. Cancel the previous render on every edit and release old
object URLs when replacing them.

## Return a PDF from SvelteKit

Use a Node deployment for this route. These imports and the queue belong
in the server module. The fixed sample data makes the endpoint easy to try.

```typescript
// src/routes/card.pdf/+server.ts
import { createRenderQueue } from 'fullbleed';
import { render } from 'svelte/server';
import Card from '../../lib/Card.svelte';
import css from '../../lib/card.css?raw';
import type { RequestHandler } from './$types';

const queue = createRenderQueue({ isolation: 'process', concurrency: 1, maxQueue: 4 });

export const GET: RequestHandler = async ({ request }) => {
  const props = { name: 'Maya Chen', workshop: 'Letterpress basics' };
  const { body } = await render(Card, { props });
  const { pdf } = await queue.renderPdf({
    html: body, css, maxPages: 1, signal: request.signal
  });
  return new Response(new Uint8Array(pdf), {
    headers: {
      'content-type': 'application/pdf',
      'content-disposition': 'attachment; filename="workshop.pdf"',
      'cache-control': 'private, no-store'
    }
  });
};
```

Open `/card.pdf` on the local server. The [Svelte server API](https://svelte.dev/docs/svelte/svelte-server)
renders the component and the [SvelteKit route](https://svelte.dev/docs/kit/routing#server)
returns a PDF attachment. Keep `fullbleed` installed on the server.

For editable documents, see the starter's [POST handler](https://github.com/fullbleed-engine/fullbleed-node/blob/main/examples/svelte/src/routes/program.pdf/%2Bserver.ts).
It limits the JSON body to 2 KiB, checks the choices and keeps the HTML,
print CSS and artwork under application control. Add authentication, record
access checks and rate limits before exposing a private document service.

For a plain JavaScript page, see [PDF downloads from HTML](javascript-pdf-download.md).
For server setup, see [Fullbleed for Node.js](../getting-started/node.md).
