---
title: Tiptap to PDF in React and Node.js
description: Add a PDF download button to a Tiptap editor or print saved JSON in Node.js. Try an editable React example with a table, tasks, a picture and a page break.
---

# Export Tiptap to PDF

Give someone a PDF to read and keep the editable draft as Tiptap JSON.
You can print from a live editor in the browser or use that saved JSON
to generate the document again on a server.

[Open Tiptap JSON or try the sample](https://fullbleed-engine.github.io/fullbleed-node/tiptap/){ .md-button .md-button--primary }
[Download the React starter](https://fullbleed-engine.github.io/fullbleed-node/tiptap/tiptap-starter.zip){ .md-button }
[View the PDF](https://fullbleed-engine.github.io/fullbleed-node/tiptap/garden.pdf){ .md-button }

Using Quill? [Print a Quill editor or a saved Delta](quill-pdf.md).

## Open your own Tiptap JSON

Choose **Open JSON** and select a file containing the document returned by
`editor.getJSON()`. The editor checks the file and tries printing it before
replacing the current draft. If you have edits to keep, choose **Cancel** and
then **Save JSON**. Starting a document gives it a fresh undo history.

To try this without an existing project, choose **New**, type a heading and a
paragraph, then **Save JSON**. Choose **Sample** to bring the field notes back.
**Open JSON** reopens your saved `draft.json`. Style and paper are separate
settings, so select the same ones when you return.

The hosted editor reads files in this tab. It accepts UTF-8 JSON up to 1 MiB,
5,000 nodes and marks, 32 levels of nesting and 12 printed pages. It uses the
[starter’s extensions](https://github.com/fullbleed-engine/fullbleed-node/blob/main/examples/tiptap/editor.mjs)
and its only picture is `garden.png`. For other images, use the
[Node.js example](#print-saved-json-in-nodejs) with local image bytes.

## Try one edit in both places

1. Open the field notes. Change the start time of the Moonflower arch walk
   and check the second task. The preview shows how the changes will print.
2. Leave **Field** and **A4** selected. Choose **Download PDF**, then **Save JSON**.
   The PDF is ready to share. The JSON contains the draft and image names.
3. Unzip the React starter into an empty directory. Put `draft.json` next to
   `print.mjs`. With a current Node.js 22 or 24 release, run these commands there.

```bash
npm ci --ignore-scripts
node print.mjs draft.json revised
```

Open `revised.pdf` and look for the new time and both checked tasks.
The script also writes a PNG for each page. Run `npm run dev` to open
the React project locally. The original sample lives in `garden.json`.

## Add a download button in React

For an existing Tiptap app, install `fullbleed@0.24.0` and pass the editor
from `useEditor` to this button. This version handles text, including
headings, formatted paragraphs, lists and tables. For a draft with images,
also pass the `images` option shown below.

```jsx
import { useState } from 'react'
import { downloadTiptapPdf } from 'fullbleed/tiptap'

export function PrintNotes({ editor }) {
  const [busy, setBusy] = useState(false)
  const [message, setMessage] = useState('')

  async function save() {
    setBusy(true)
    setMessage('')
    try {
      await downloadTiptapPdf(editor, { fileName: 'notes.pdf' })
    } catch (error) {
      setMessage(error.code === 'DOCUMENT_CHANGED'
        ? 'The draft changed. Download again to include your edits.'
        : error.message)
    } finally {
      setBusy(false)
    }
  }

  return <>
    <button type="button" disabled={!editor || busy} onClick={save}>
      {busy ? 'Preparing…' : 'Download PDF'}
    </button>
    <span role="status">{message}</span>
  </>
}
```

The browser helper reads `editor.getJSON()` and renders in a worker.
If the draft changes during rendering, the helper discards the outdated
download. The starter also cancels pending previews when you type or
change the paper. See [React preview handling](react-pdf-preview-lifecycle.md)
for the cancellation and cleanup pattern.

## Print saved JSON in Node.js

Only `fullbleed` is needed here. In the unzipped project, save this as
`export.mjs` and run `node export.mjs` to print the original field notes.
Change `garden.json` to `draft.json` to use your edits.

```js
import { readFile, writeFile } from 'node:fs/promises'
import { renderPdf } from 'fullbleed'
import { prepareTiptap } from 'fullbleed/tiptap'

const draft = JSON.parse(await readFile('garden.json', 'utf8'))
const input = prepareTiptap(draft, {
  paper: 'A4',
  theme: 'field',
  images: { 'garden.png': await readFile('public/garden.png') },
})
const { pdf } = await renderPdf(input)
await writeFile('field-notes.pdf', pdf, { flag: 'wx' })
```

The key `garden.png` matches the image node’s `src` exactly. The value
contains the actual picture bytes. The formatter never fetches URLs
from a draft. Supply PNG or JPEG data for every image you use.

## Choose a print layout

- Set `paper` to `A4` or `Letter`. Choose `field`, `studio` or `ink` for
  the theme. These settings are separate from the JSON. Use the same
  settings and image bytes in the browser and on the server.
- Customize the theme with print CSS such as
  `css: 'h2 { color: #914126; }'`. The print stylesheet controls
  line breaks and column widths independently of the editor’s CSS.
- Choose **+ Page** in the example to add a section. Its `pageBreak` node
  is defined in `editor.mjs`. Your editor must register a matching extension
  to edit those breaks.
- Link labels print as text. An unsupported node or mark raises an error
  naming its location. Check the [supported Tiptap content](https://github.com/fullbleed-engine/fullbleed-node/blob/v0.24.0/docs/tiptap.md)
  before connecting a custom schema.

For documents built from application data, see [printing a React component](react-pdf.md).
For text files, see [Markdown to PDF](markdown-pdf.md).
