---
title: JSON Resume to PDF in the browser and Node.js
description: Turn a resume.json file into a selectable-text PDF. Edit your résumé locally, preview A4 or Letter pages and download the source for another run in Node.js.
---

# Turn JSON Resume into a PDF

Start with a fictional exhibition designer’s résumé, open your own `resume.json`
or choose **Start blank**. Edit the fields, check the actual page breaks and
download the PDF. The editor runs on your device without an account.

[Edit a résumé](https://fullbleed-engine.github.io/fullbleed-node/resume/){ .md-button .md-button--primary }
[Open the example PDF](https://fullbleed-engine.github.io/fullbleed-node/resume/example.pdf){ .md-button }
[Download the Node.js project](https://fullbleed-engine.github.io/fullbleed-node/resume/project.zip){ .md-button }

[![A4 résumé for Mara Ellis, with a small geometric illustration and dates in a right-hand column.](https://fullbleed-engine.github.io/fullbleed-node/resume/example-1.png){ width="470" }](https://fullbleed-engine.github.io/fullbleed-node/resume/example.pdf)

## Try it with your own history

1. Choose **Open JSON** or edit **Basics**. A name is enough to start.
2. In **Experience**, add a position and enter each highlight on its own line.
   Leave the end date blank for a current role. Use **Up** and **Down** to reorder jobs.
3. Choose **Atelier** for an illustrated heading, **Signal** for a blue accent
   or **Classic** for a simple text layout. Pick **A4** or **Letter**.
4. On a phone, switch to **Preview**. Use the arrows to check each page.
   **Download PDF** saves the file behind the preview.

Prefer a text editor? Choose **JSON** and paste a [JSON Resume](https://www.jsonresume.org/docs/guides/getting-started)
document. Replace the sample with the following and try changing the date.

```json
{
  "basics": {
    "name": "Riley Chen",
    "label": "Exhibition designer",
    "email": "riley@example.org"
  },
  "work": [{
    "name": "Tidepool Museum",
    "position": "Designer",
    "startDate": "2023-04",
    "highlights": [
      "Designed a tactile map for the shoreline gallery.",
      "Built a portable model for weekend workshops."
    ]
  }]
}
```

**Save as** offers résumé JSON, styled HTML and a Node project ZIP. Save a JSON
copy before closing the tab. To continue later, reopen it with **Open JSON**.
Paper and design choices travel in the ZIP’s `settings.json`.

## Run the same project with Node.js

Use Node.js 22 or newer. Extract the ZIP, open the folder containing
`package.json` and run the following.

```sh
npm ci --ignore-scripts
npm run pdf
```

Open `resume.pdf` and search for a job title. Edit `resume.json` or put another
file beside it. Supply a fresh output filename to keep the earlier version.

```sh
node render.mjs resume.json revised.pdf
```

The project pins Fullbleed 0.18.0 with engine 2.5.51. After installation it can
render offline. Edit `theme.mjs` to change section order, print CSS or labels.
Its `render(resume)` export also returns standalone HTML. Font selection and
pagination in a web browser can differ from the PDF.

## Check what you share

- **PDF and HTML** include supported text fields from Basics, experience,
  education, skills, projects, languages and the other standard sections.
  The layout prints URLs as text. It skips photos, metadata and custom extensions.
  Inspect the output before sending it.
- **JSON and ZIP** retain source fields, including data left out of the PDF.
  Keep these files private. The editor requests the engine, fonts and app files
  from the host. It does not submit your résumé.
- **Limits** are 128 KiB of formatted UTF-8 JSON, 160 entries per list and 12 pages.
  The editor expects `basics.name` and checks the fields it renders. Use a
  [schema validator](https://github.com/jsonresume/jsonresume.org/tree/master/packages/schema)
  if you need full schema validation. The bundled fonts have limited character coverage.

## How page breaks are checked

The template keeps short entries together. Longer entries can break between
paragraphs or highlights. The [verification report](https://fullbleed-engine.github.io/fullbleed-node/resume/verification.json)
records the PDF page sizes, title and date positions, sample hashes and a
three-page test with 12 fictional roles. The [browser and Node tests](https://github.com/fullbleed-engine/fullbleed-node/tree/main/examples/resume)
also compare the exported project’s PDF with the browser download.

[Generate other documents in the browser](browser-pdf.md) · [Node.js quickstart](../getting-started/node.md)
