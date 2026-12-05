---
title: Markdown to PDF in Python with custom CSS and embedded fonts
description: Print a Markdown file to PDF with a short Python example and editable CSS. Set paper size, embed fonts, style tables, or download the complete project with local images and previews.
---

# Markdown to PDF

Keep release notes, project briefs, and internal guides in Markdown. Add a print
stylesheet to give the PDF its own typography, page margins, tables, and code
treatment. These examples use `markdown-it-py` to parse the content and Fullbleed
to lay out the resulting HTML and CSS.

## Convert a Markdown file with custom CSS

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
pipe tables, and strikethrough. Raw HTML is escaped. It does not add task lists,
footnotes, front matter, math rendering, or Mermaid execution, and is not a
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
