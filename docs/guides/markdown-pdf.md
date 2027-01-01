---
title: Markdown to PDF from GitHub, VS Code, npx or Python
description: Print Markdown with TeX equations in Node.js and the browser. Download an editable worksheet, print a README or convert Markdown with VS Code and Python.
---

# Markdown to PDF

Open a local Markdown file, paste your notes or choose a public GitHub file.
Pick a design, check each page and download the PDF. The editor runs in your
browser and keeps your edits on your device.

[Open the Markdown editor](https://fullbleed-engine.github.io/fullbleed-node/){ .md-button .md-button--primary }
[Print from GitHub](#print-a-github-readme-as-a-pdf){ .md-button }
[Print equations](#print-markdown-with-tex-equations){ .md-button }
[Print diagrams](#print-mermaid-diagrams-from-markdown){ .md-button }
[Use VS Code](#convert-markdown-to-pdf-in-vs-code){ .md-button }
[Use npx](#print-a-readme-from-the-terminal){ .md-button }
[Use Python](#convert-a-markdown-file-with-custom-css){ .md-button }
[Export a MkDocs site](mkdocs-pdf.md){ .md-button }

For a multi-page documentation site, [build one PDF with a linked table of contents](mkdocs-pdf.md).
Keep the whole navigation or choose a shorter reading list.

Have a `.docx` file? [Convert Word to PDF in your browser](docx-to-pdf.md).

Working with Word and Markdown together? [Print both with Pandoc and a shared stylesheet](pandoc-pdf.md).

Already writing in a repository? [Attach a PDF to each GitHub Actions run](#print-on-github-actions).

## Print a Markdown file in your browser

1. Select **Open .md** and choose a UTF-8 file, or replace the sample text.
2. Pick **A4** or **US Letter**. Try **Field notes**, **Studio**, or **Black ink**.
3. Use **Print CSS** for your own rules. For example, paste
   `h2 { color: #1743c2; }`. **Save CSS** downloads the complete stylesheet.
4. Select **PDF preview** on a phone. Use the page arrows and **Zoom in** to
   check long tables and code. Choose **Download PDF** once the preview is ready.

Use **Body font** to select a local TTF or OTF file. The design still controls
the headings. Use **Image** to attach a PNG or JPEG. If the document already
contains `![Lake](lake.png)`, select `lake.png` to fill that spot. Use bare
filenames. Missing and remote pictures print as labels. Markdown links print
their text, and raw HTML appears literally.

The editor supports up to 20 pages, 200 KiB of Markdown and 32 KiB of custom
CSS. You can attach up to 12 pictures and 20 MiB of assets including the font.
Save your work before leaving the tab.

## Print Markdown with TeX equations

For Python, [print a Markdown file with equations](markdown-math.md).
One script handles inline math, display fractions and tables. For Node.js
or the browser, try the pendulum worksheet below.

[Edit the pendulum handout](https://fullbleed-engine.github.io/fullbleed-node/#math){ .md-button .md-button--primary }
[Open the PDF](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.23.0/physics.pdf){ .md-button }
[Get the Node.js project](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.23.0/math-starter.zip){ .md-button }

In the first equation, change `L` to `2L` under the square root. The preview
updates the fraction while the table stays on the same page.

For a Python version that recalculates the table when you edit the length,
[print a worksheet using MathML](mathml-pdf.md).

For your own notes, open the file and turn on **TeX math** below the editor.
Use single dollar signs for math within a sentence and double dollar signs for
an equation on its own line. You can also use a fenced block marked `math`. The editor understands common LaTeX math
commands for fractions, square roots, sums and matrices.

```markdown
A pendulum of length $L$ has period $T$.

$$
T = 2\pi \sqrt{\frac{L}{g}}
$$
```

Choose **Download PDF** for the finished page. Choose **Export project**
to keep your browser edits and rebuild them in [Node.js](#generate-the-next-pdf-in-nodejs).

[Print this worksheet in VS Code](vscode-pdf.md#print-markdown-with-tex-equations) to edit formulas beside a live preview.

### Print TeX from the terminal

With Node.js 22 or newer, save [the worksheet source](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.23.0/physics.md)
as `physics.md`. Run this command in the same folder.

```sh
npx fullbleed@0.23.0 markdown physics.md --math
```

Open `physics.pdf`. You should see the period equation above a three-row
table and a second formula below it. The CLI keeps existing files by
default. To try another theme, add `--theme ink -o ink.pdf` or
`--theme studio -o studio.pdf` to the command. Leave out `--math` to
print the TeX source as ordinary Markdown.

### Use TeX in a JavaScript app

In your project folder, run `npm install --save-exact fullbleed@0.23.0`.
Save this as `physics.mjs` beside `physics.md` and run `node physics.mjs`.
The script writes `worksheet.pdf` and leaves any existing copy untouched.

```js
import { readFile, writeFile } from 'node:fs/promises';
import { prepareMarkdownWithMath } from 'fullbleed/markdown';
import { renderPdf } from 'fullbleed';

const source = await readFile('physics.md', 'utf8');
const { document } = await prepareMarkdownWithMath(source);
const { pdf } = await renderPdf(document);
await writeFile('worksheet.pdf', pdf, { flag: 'wx' });
```

The helper accepts the same paper, theme, font, image and CSS options as
[`prepareMarkdown`](#convert-markdown-in-javascript). It loads the bundled
MathJax converter on demand. You can pass `document` to the
[browser renderer](browser-pdf.md) too.

The [editable project](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.23.0/math-starter.zip) includes the original
Markdown and a reference PDF and PNG. Extract it in a new folder, then run
`npm install --ignore-scripts` and `npm run render` there. Compare
`worksheet.pdf` and `worksheet.png` with the originals. Rename both outputs
before running again.

### Equation limits

The [converter](https://github.com/fullbleed-engine/fullbleed-node/tree/v0.23.0/examples/markdown/math)
supports common TeX and AMS expressions. Keep each file within 80 equations
and each expression within 1,024 characters. If a formula fails, check
the reported equation number, braces and commands. Split wide expressions
into shorter blocks. Use backticks for code and `\$` for a literal dollar sign.

Equations print as vector outlines. Keep the Markdown for copying formulas
and explain important results in words for readers who use assistive technology.

## Print Mermaid diagrams from Markdown

[Try the dispatch guide](https://fullbleed-engine.github.io/fullbleed-node/#mermaid){ .md-button .md-button--primary }

Change `Pack` to `Ship` in the first diagram. The label on the **Yes** branch
changes in the PDF preview. The diagram below it shows the store booking a
pickup and the carrier returning a tracking number.

For your own file, open the Markdown, turn on **Mermaid diagrams** below the
editor and put the diagram in a code block marked `mermaid`.

````markdown
```mermaid
flowchart LR
    A[New order] --> B{In stock?}
    B -->|Yes| C[Pack]
    B -->|No| D[Hold]
```
````

Choose **Download PDF** or **Export project**. The project includes the
diagram converter and a lockfile. With Node.js 22 or newer, run
`npm ci --ignore-scripts` in the extracted folder, then `npm run render`.
Edit the diagram in `document.md` and run the second command again to
regenerate `document.pdf`.

The [converter](https://github.com/fullbleed-engine/fullbleed-node/tree/main/examples/markdown#print-mermaid-diagrams)
handles a subset of flowcharts, sequence, state, class and entity relationship
diagrams. Use up to six per file, each within 80 lines and 8,192 characters.
Leave out custom styles and actions. Check the labels and connectors against
the source and include a text description for readers who cannot see the diagram.
Turn off **Mermaid diagrams** to print the code. The standard Markdown CLI
also prints the code.

## Print a GitHub README as a PDF

Give readers a printable copy of your setup instructions or release notes.
Try the sample, then choose **Open file** to load the Markdown from GitHub.

[Try the field notes](https://fullbleed-engine.github.io/fullbleed-node/#github=fullbleed-engine/fullbleed-node/blob/main/pdf/examples/notes.md&theme=studio&paper=Letter){ .md-button .md-button--primary }
[View the Markdown](https://github.com/fullbleed-engine/fullbleed-node/blob/main/pdf/examples/notes.md)

1. In the editor, choose **From GitHub**. Enter `owner/repo` for a top-level
   `README.md` on the default branch. For another name or folder, paste the
   GitHub file URL. The filename is case-sensitive.
2. Select **Open file**. The editor requests that public `.md` or `.markdown`
   file from `raw.githubusercontent.com`. For private files, use **Open .md**
   with a local copy.
3. Choose a paper size and design. For a long README, use **Print** to pick
   one heading and its subsections. Check the preview and choose **Download PDF**.

### Add a print badge to your README

Turn on **Mermaid diagrams** or **TeX math** to save those settings in the link. Select **Copy README badge** and paste the Markdown
into your project. For a
plain link, use **Copy print link**. Readers see the file name and choose
whether to load it. No build step or GitHub account is required to read it.

The link records the source, paper, design and optional section. A branch
follows updates, so renaming a heading can break a section link. To print a
specific revision, start with a GitHub file URL that includes the commit hash.

Your local edits, custom CSS and attachments stay out of the link. To share
those changes, send the PDF or [export the project](#generate-the-next-pdf-in-nodejs).
Section exports contain only the selected text. Reference definitions outside
the section are omitted. The picker lists up to 500 headings.

## Convert Markdown to PDF in VS Code

Keep the printed pages beside your draft. The preview follows unsaved edits.
For equations, open **Fullbleed: Try the TeX PDF Sample** or check **TeX math**
in a Markdown preview. [Print the worksheet and set your defaults](vscode-pdf.md#print-markdown-with-tex-equations).

Compare the [one-page field guide](https://github.com/fullbleed-engine/fullbleed-node/releases/download/vscode-v0.3.0/field.pdf)
with its [Markdown source](https://github.com/fullbleed-engine/fullbleed-node/releases/download/vscode-v0.3.0/field-guide.md).
To print the same file in a terminal, use the [npx command below](#print-a-readme-from-the-terminal)
with `field-guide.md` in place of `README.md`.

[Download the 0.3.0 VSIX](https://github.com/fullbleed-engine/fullbleed-node/releases/download/vscode-v0.3.0/fullbleed-markdown-pdf.vsix){ .md-button .md-button--primary }
[Release notes](https://github.com/fullbleed-engine/fullbleed-node/releases/tag/vscode-v0.3.0)

1. In desktop VS Code 1.101 or newer, open **Extensions**. Use the **…**
   menu to choose **Install from VSIX…** and select the downloaded file.
2. Open a Markdown editor and run **Fullbleed: Preview Markdown as PDF**
   from the Command Palette. Starting from scratch? Run **Fullbleed: Try
   the Markdown PDF Sample** to open an editable copy of the field guide.
3. Choose **Field**, **Studio** or **Ink** and check the page breaks on
   **A4** or **Letter**. Select **Save PDF…** to choose the destination.
   To skip the preview, run **Fullbleed: Export Markdown to PDF…** from the editor.

For `![Sales](charts/sales.png)` in a saved file, use **+ Images** to select
`charts/sales.png`. The extension only reads pictures you select. Unmatched
images print as text after a warning. **+ Body font** accepts a TTF or OTF
file. Close the preview to clear its selections.

Set `fullbleed.printCss` to `h2 { color: #23568a }` in VS Code settings to
change the heading color. Restricted Mode ignores that setting. The VSIX
includes the engine and fonts and runs on the extension host, which can be
remote for remote workspaces. A local workspace needs no PDF service or
separate Node installation.

The extension supports up to 50 pages, 200 KiB of Markdown, 32 KiB of
custom CSS and 20 MiB of selected files including up to 12 images.
[See the panel controls](https://github.com/fullbleed-engine/fullbleed-node/releases/download/vscode-v0.3.0/preview-dark.png) or
[read the extension guide](https://github.com/fullbleed-engine/fullbleed-node/tree/main/extensions/vscode).

The same extension can [preview HTML with a live CSS editor](playground-walkthrough.md#edit-the-ticket-in-vs-code).
Open the HTML in its own editor to use that workflow. Raw HTML in a
Markdown file still prints as text.

## Print a README from the terminal

For a README with equations, [use the `--math` flag in 0.23.0](#print-tex-from-the-terminal).

With Node.js 22 or newer, open a terminal beside your UTF-8 `README.md`.
The first command makes `README.pdf`. The second makes a monochrome
US Letter copy called `handout.pdf`.

```sh
npx fullbleed@0.12.1 markdown README.md
npx fullbleed@0.12.1 markdown README.md --paper Letter --theme ink -o handout.pdf
```

For a sample, save [A field guide to dusk](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.12.1/dusk.md) as `README.md`.
Compare the three designs on A4, the default paper size.

| Theme | Design | Example |
| --- | --- | --- |
| `field` (default) | Serif title and green rules | [Field notes PDF](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.12.1/dusk-field.pdf) |
| `studio` | Condensed headings and blue accents | [Studio PDF](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.12.1/dusk-studio.pdf) |
| `ink` | Monochrome type and rules | [Black ink PDF](https://github.com/fullbleed-engine/fullbleed-node/releases/download/v0.12.1/dusk-ink.pdf) |

Add `--css print.css` to apply your styles after the theme or `--font Body.ttf`
to change the body text. Use `-o` for a new filename or `--force` to replace
an existing PDF. Rendering runs locally after npm downloads the package.

### Include pictures

For `![Orders by region](charts/orders.png)`, map the image name to a
file on your computer. Run this from the directory containing `report.md`
and the `exports` folder.

```sh
npx fullbleed@0.12.1 markdown report.md --asset charts/orders.png=exports/chart.png --strict-images
```

Use one `--asset` per PNG or JPEG. A document reference alone cannot open
a file or download a picture. Missing images print as labels with a warning.
Use `--strict-images` to stop before writing the PDF if any are missing.
Links print their text and HTML appears literally.
See [pipes, limits and print styles](https://github.com/fullbleed-engine/fullbleed-node/blob/v0.12.1/docs/cli.md#convert-markdown).

### Convert Markdown in JavaScript

For TeX equations, use [the async helper in 0.23.0](#use-tex-in-a-javascript-app).

For an existing Node.js app, run `npm install --save-exact fullbleed@0.12.1`.
Save the following as `print.mjs` and run `node print.mjs` beside `README.md`.
It writes `studio.pdf` and keeps an existing file intact.

```javascript
import { readFile, writeFile } from 'node:fs/promises';
import { renderPdf } from 'fullbleed';
import { prepareMarkdown } from 'fullbleed/markdown';

const source = await readFile('README.md', 'utf8');
const { document, skippedImages } = prepareMarkdown(source, { theme: 'studio' });
if (skippedImages) throw new Error(`Missing images: ${skippedImages}`);

const { pdf } = await renderPdf(document);
await writeFile('studio.pdf', pdf, { flag: 'wx' });
```

Pass `css` as a string in the options alongside `theme`. For pictures,
pass `images` as a map from Markdown filenames to PNG or JPEG bytes.
The same `prepareMarkdown` helper also works with the
[browser renderer](browser-pdf.md).

## Generate the next PDF in Node.js

Choose **Export project** in the [editor](https://fullbleed-engine.github.io/fullbleed-node/). Extract the ZIP,
open a terminal in the extracted folder, and run these commands with Node.js 22
or later.

```sh
npm install --ignore-scripts
npm run render
```

Open `document.pdf`. Edit `document.md` or `print.css`, then rerun
`npm run render`. The ZIP includes the selected font and referenced images.
Check their licenses before sharing the project.

The [editor and exported script](https://github.com/fullbleed-engine/fullbleed-node/tree/main/examples/markdown)
use the same Markdown converter with `markdown-it` 15.1.0 and Fullbleed Node
0.12.1 (engine 2.5.51). For an existing application, see the
[Node.js guide](../getting-started/node.md).

For a report that starts in an automation, [import the self-hosted n8n workflow](n8n-pdf.md#map-your-data)
and map the Markdown text to `{{ $json.output }}`. The next node can read the PDF from `data`.

## Print on GitHub Actions

Give reviewers a PDF of your README with every pull request. The
[Fullbleed PDF Action](https://github.com/fullbleed-engine/pdf-action/tree/v1.0.0) also prints HTML reports.
It installs its own packages in a temporary folder on the runner.

[Download print.yml](https://github.com/fullbleed-engine/pdf-action/releases/download/v1.0.0/print.yml){ .md-button .md-button--primary }
[Try the example project](https://github.com/fullbleed-engine/pdf-action/releases/download/v1.0.0/examples.zip){ .md-button }

Save the workflow as `.github/workflows/print.yml` and commit it to the default branch.
To try the example project, extract the ZIP into a new repository. It includes
the workflow and a field guide named `README.md`. Include the hidden `.github` folder.

```yaml
name: Print README
on: [workflow_dispatch, pull_request]
permissions:
  contents: read
jobs:
  print:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - uses: fullbleed-engine/pdf-action@fb9f255d3832976bbeef1b5c62e3cc4f364f4659 # v1.0.0
```

Open **Actions → Print README → Run workflow**. Select the run and download
**document** under **Artifacts**. The ZIP contains `document.pdf`. Anyone
with access to the artifact can read it. Set `artifact: ''` to skip the upload.

### Add a preview or print HTML

[![Field guide with a trail table, highlighted note and numbered checklist.](https://github.com/fullbleed-engine/pdf-action/releases/download/v1.0.0/guide.png){ width="228" }](https://github.com/fullbleed-engine/pdf-action/releases/download/v1.0.0/guide.pdf)
[![Northstar Studio invoice for three design services.](https://github.com/fullbleed-engine/pdf-action/releases/download/v1.0.0/invoice.png){ width="228" }](https://github.com/fullbleed-engine/pdf-action/releases/download/v1.0.0/invoice.pdf)

Open either PDF above. To include a PNG of every page, add `preview: true`
under `with`. For Markdown, `strict-images: true` fails the step when a
picture would print as a label.

The example ZIP also includes `invoice.html` and `invoice.css`. To print
the invoice, replace the Fullbleed step with this one.

```yaml
      - uses: fullbleed-engine/pdf-action@fb9f255d3832976bbeef1b5c62e3cc4f364f4659 # v1.0.0
        with:
          source: invoice.html
          css: invoice.css
          artifact: northstar
          output: build/northstar.pdf
          preview: true
          max-pages: 1
```

Open **northstar** to find `northstar.pdf` and `northstar-pages/page-0001.png`.
A second page fails this step. Markdown prints raw HTML as text, so choose
an HTML source directly for templates. See [inputs and outputs](https://github.com/fullbleed-engine/pdf-action/tree/v1.0.0#configure-the-step)
for image and font paths, or [check a reviewed PDF](pdf-regression-ci.md#check-the-pdf-bytes).

## Convert a Markdown file with custom CSS

For a Python workflow, use `markdown-it-py` to convert the Markdown and
Fullbleed to lay out the resulting HTML and CSS.

Start in a Python 3.10 or newer virtual environment:

```sh
python -m pip install "fullbleed==2.5.52" "markdown-it-py==4.2.0"
```

Save your content as `notes.md`:

```markdown
# Release notes

Keep **content** in Markdown and the page design in CSS.

## Ready to share

- Review the wording.
- Check the printed page.

| Deliverable | Status |
| --- | --- |
| Project brief | Ready |
| Release checklist | Reviewed |
```

Save the print design as `print.css`. Page size and margins belong to `@page`;
ordinary CSS selectors style the HTML produced by the Markdown parser.

```css
@page { size: A4; margin: 20mm; }
html, body { font-family: Inter; font-size: 11pt; color: #18372e; }
h1 { color: #18372e; font-size: 30pt; margin: 0 0 12pt; }
h2 { color: #18372e; font-size: 16pt; margin: 20pt 0 8pt; }
p, li { line-height: 1.5; }
p { margin: 8pt 0; }
table { width: 100%; border-collapse: collapse; margin: 16pt 0; }
th, td { padding: 8pt; border: 1px solid #c7cdc4; text-align: left; }
strong, th { color: #18372e; }
th { background: #e9efe9; }
```

Save this as `render_notes.py` beside those files:

```python
from importlib.resources import files
from pathlib import Path

import fullbleed
from markdown_it import MarkdownIt

source = Path("notes.md").read_text(encoding="utf-8")
css = Path("print.css").read_text(encoding="utf-8")
body = MarkdownIt("js-default").render(source)
html = f'<!doctype html><html lang="en"><body>{body}</body></html>'
font = files("fullbleed_assets").joinpath("fonts/Inter-Variable.ttf")
engine = fullbleed.PdfEngine(font_files=[str(font)])
Path("notes.pdf").write_bytes(engine.render_pdf(html, css))
```

Run it from that directory and open `notes.pdf`:

```sh
python render_notes.py
```

Edit `notes.md` or `print.css`, then rerun the same command. For US Letter paper,
change the first rule to `@page { size: Letter; margin: 0.75in; }`.
The Inter font comes from the installed Fullbleed wheel and is embedded in the
PDF; no system-font installation is needed.

The parser's `js-default` preset enables pipe tables and strikethrough and escapes
raw HTML. Markdown is an optional authoring layer; it is not a required dependency
of `fullbleed`. For local images, a dedicated monospace code font, and PNG previews,
use the complete project below.

## Download the designed starter

[Download the PDF](../assets/markdown-starter/document.pdf){ .md-button .md-button--primary }
[Get the runnable project](../assets/markdown-starter/project.zip){ .md-button }

[![An engineering brief with large green typography, a three-stage publishing diagram, a warm quotation panel, and a styled table.](../assets/markdown-starter/page-1.png)](../assets/markdown-starter/document.pdf)

The two-page brief is fictional. Its previews come from the actual PDF, rendered
with **Fullbleed 2.5.41**, `markdown-it-py` 4.2.0, and explicit Inter and IBM Plex
Mono fonts. [Preview page 2](../assets/markdown-starter/page-2.png).

## Run the project

Extract the [ZIP](../assets/markdown-starter/project.zip), open its
`fullbleed-markdown-starter` directory, and use Python 3.10 or newer in a virtual
environment:

```sh
python -m pip install -r requirements.txt
python render.py brief.md --out output --title "Release notes that travel"
```

Open `output/document.pdf`. The command also saves the HTML, stylesheet, glyph
report, and `render.json`. The JSON records input and asset hashes and the
current PNG preview paths. Preview directories include the PDF hash, so pages
from an older, longer document do not get mixed into the current preview set.

The Markdown parser is an optional dependency of this example. Installing
`fullbleed` alone does not install it. Rendering uses local fonts and images;
the example needs no browser, hosted PDF service, or system-font installation.

## Use your content and design

Point the script at another UTF-8 Markdown file:

```sh
python render.py /path/to/notes.md --out output/notes --title "Project notes"
```

Relative input and output paths are relative to the current working directory.
The default font and stylesheet are found beside `render.py`.

Edit `print.css`, or copy it and pass a replacement with `--css`:

```sh
python render.py brief.md --css my-print.css --out output/custom
```

For example, these rules change page size, heading color, and table headers:

```css
@page { size: Letter; margin: 0.75in; }
h1 { color: #243c69; font-size: 34pt; }
th { background: #243c69; color: #ffffff; }
```

The script uses static [print CSS](../css-coverage.md). It does not execute
JavaScript or code fences. Code is printed in the included monospace font,
without syntax highlighting. Use `--no-preview` when you only need the PDF.

### Wrap long code lines

The starter preserves indentation and line breaks while allowing long URLs or
tokens to wrap. Its stylesheet applies these rules to fenced code:

```css
pre {
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}
```

Use `white-space: pre` when each authored line must stay on one line; ensure the
text fits your chosen page width. For prose that should retain line breaks but
collapse extra spaces, use `white-space: pre-line`. Additional wrapping can
increase the page count.

The download pins 2.5.41, which fixes these authored policies for preformatted
blocks. Its verification includes a code token spanning several pages and checks
visible glyph positions and the complete text in the saved PDF.
[See the engine release and evidence](https://github.com/fullbleed-engine/fullbleed-official/releases/tag/v2.5.41).

## Local images and fonts

Keep referenced images beneath the Markdown file's own directory:

```markdown
![Publishing workflow](images/publishing.svg)
```

PNG, JPEG, and SVG files are registered with the engine explicitly. The script
rejects remote image URLs, absolute paths, missing files, and references that
resolve outside that directory. URL-encoded spaces in filenames are supported.
The saved HTML contains engine asset aliases; review the PDF or PNGs directly.

Body text uses Inter from the installed wheel. Code uses the bundled, unmodified
IBM Plex Mono font; its OFL license and pinned source hashes are included in the
ZIP. Supply another local TTF with `--font` and select its actual family in CSS:

```sh
python render.py brief.md --font fonts/MyFont.ttf --css my-print.css --out output/custom
```

The script stops before writing a new PDF if it finds missing glyphs. Check
`glyph-report.json`; a PDF from an earlier successful run may still exist in the
output directory. An empty glyph report does not prove that every CSS font name
selected the intended face. Inspect the previews when changing fonts, and see
[font registration](../engine/font-registration.md) or the
[Chinese-font example](chinese-pdf.md) for broader character coverage.

## Supported Markdown

The selected `js-default` parser preset supports paragraphs, headings, ordered
and unordered lists, emphasis, inline and fenced code, block quotes, links,
pipe tables, and strikethrough. Raw HTML is escaped. For equations, use the separate
[Python math script](markdown-math.md). The illustrated starter omits task lists,
footnotes, front matter, math rendering and Mermaid execution, and is not a
claim of complete GitHub Markdown compatibility. The
[parser documentation](https://markdown-it-py.readthedocs.io/en/latest/using.html)
describes its options.

The local example limits each Markdown or CSS file to 4,000,000 bytes and
referenced images to 16 MiB combined. Hosting arbitrary uploads would also need
application-specific process isolation, resource limits, and access controls.

## Verify before sharing

Review every page after content or stylesheet changes, especially long code
lines, wide tables, and page breaks. The downloadable project is exercised from
an isolated directory on Windows and Linux. Its checks cover the actual ZIP,
independent PDF text and previews, repeated output, edited content and CSS,
local image handling, and input failures. Retained results are in
[verification.json](../assets/markdown-starter/verification.json); source and
download hashes are in [source.json](../assets/markdown-starter/source.json).

This starter produces ordinary PDFs. For a document with accessibility or
archival requirements, follow the separate
[accessibility workflow](../accessibility/overview.md) or
[print-output guide](print-output.md) and validate that final artifact.
