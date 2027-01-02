---
title: Merge PDFs online or in Node.js with a linked table of contents
description: Combine PDF files, extract pages or reverse a page range. Add a clickable table of contents in a free browser tool or download the Node.js project.
---

# Merge PDFs and add a table of contents

[Merge PDFs in your browser](https://fullbleed-engine.github.io/fullbleed-node/merge/){ .md-button .md-button--primary }
[Download the project](https://fullbleed-engine.github.io/fullbleed-node/merge/merge-project.zip){ .md-button }

Open the [Pacific Headlands field guide](https://fullbleed-engine.github.io/fullbleed-node/merge/sample.pdf)
and select **Route map** on the first page. The link takes you past two pages
of trail notes to a landscape map. In the editor, move the map above the
notes. Its page number and link both change from 4 to 2.

## Combine files in your browser

1. Choose or drop PDFs. Your first selection replaces the example. Add more
   files to append them. The editor processes the files in your tab without
   uploading them or asking you to sign in.
2. Use the arrows to move files. Set **Pages** for each file using its
   original page numbers.
3. Edit the document title and section names. The editor suggests names from
   your filenames. Check these before sharing. Choose **Low ink** for a plain
   contents sheet or turn off **Add a linked contents page** to omit it.
4. Follow a link in the preview and select **Contents** to return.
   Choose **Download PDF** to save the file.

| Pages field | What you get from that file |
| --- | --- |
| Leave blank | Every page in its original order |
| `2, 5` | Only pages 2 and 5 |
| `3, 1-2` | Page 3 first, then pages 1 and 2 |
| `4-2` | Pages 4, 3 and 2 |

To **extract pages from one PDF**, choose just that file, enter the range and
turn off the contents page. A page can appear once per range list.
For two separate downloads, change the selection between downloads.

## Run the example in Node.js

Unzip the project and run these commands in its directory with Node.js 22.13 or newer.

```sh
npm ci --ignore-scripts
npm test
npm run sample
```

Open `result.pdf` to try the links. The example leaves an existing file
untouched, so move or rename it before rerunning.

### Build a report from two PDFs

Save the following as `report.mjs` in the same folder. Add `overview.pdf`
and a `survey.pdf` of at least three pages. To try it with the field guide,
save the [map](https://fullbleed-engine.github.io/fullbleed-node/merge/map.pdf)
as `overview.pdf` and copy `result.pdf` to `survey.pdf`.

```js
import { readFile, writeFile } from 'node:fs/promises';
import { renderPdf } from 'fullbleed';
import { mergePdfs } from './merge.mjs';

const parts = [
  { name: 'Overview', bytes: await readFile('overview.pdf') },
  { name: 'Survey', bytes: await readFile('survey.pdf'), range: '3, 1-2' },
];
const { pdf, sections } = await mergePdfs(parts, {
  title: 'Site review', style: 'minimal', renderPdf,
});
await writeFile('review.pdf', pdf, { flag: 'wx' });
console.log(sections.map(s => [s.name, s.start]));
```

Run `node report.mjs`. With the sample inputs, `review.pdf` has five pages.
Overview begins on page 2 and Survey on page 3. The numbers printed by
the script are the same one-based destinations used by the contents links.

`mergePdfs` comes from the [downloadable example](https://github.com/fullbleed-engine/fullbleed-node/tree/main/examples/merge).
It plans the page order first. Fullbleed renders one page of HTML and CSS
from `cover.mjs`. Then pdf-lib copies the selected pages and points each
contents row at the corresponding page. The original page sizes and
orientations can vary.

For a plain merge, call `await mergePdfs(parts)`. This copies the selected
pages with pdf-lib alone. To put HTML onto a page you already have,
see [Add HTML to an existing PDF](pdf-lib-html.md).

## Check before sharing

- The example accepts up to 10 files totaling 24 MiB and 200 input pages.
  These limits apply before page selection.
- Use static, unsigned, unencrypted PDFs without forms, comments, attachments
  or layers. The output omits original links, bookmarks, page labels and
  accessibility tags. Only the new contents links are added.
- Selecting pages can leave other source data in the output. Use a dedicated
  redaction tool to remove sensitive information.
- Open the download in your PDF reader and check the destinations. To check
  visible changes, [compare two PDF files](compare-pdf.md).
