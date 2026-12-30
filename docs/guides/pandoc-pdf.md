---
title: Convert DOCX, ODT and Markdown to PDF with Pandoc
description: Turn a Word document or Markdown draft into a PDF with custom CSS and PNG previews. Download an editable report and run Pandoc and Fullbleed Print locally.
---

# Convert DOCX, ODT and Markdown to PDF with Pandoc

An editor sends a Word draft. Your team writes in Markdown. You want both
reports to use the same typefaces, page numbers and table styles.
Fullbleed Print reads the content through Pandoc and applies a print stylesheet.
Everything runs on your computer.

[Download the editable report](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-print-v0.3.1/field-notes.zip){ .md-button .md-button--primary }
[View the finished PDF](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-print-v0.3.1/activity.pdf){ .md-button }

The ZIP includes the same fictional bicycle count in DOCX, ODT and Markdown,
the chart and its HTML source, a second stylesheet, and three rendered PDFs.
Open the `rendered` folder to compare how the titles, images and tables flow.

For a Word draft, you can also [convert DOCX to PDF in the browser or Node.js](docx-to-pdf.md).

Working with a `.qmd` file? [Render HTML and PDF together with Quarto](quarto-pdf.md).

## Print the Word draft

1. [Install Fullbleed Print](html-to-pdf-cli.md#install-fullbleed-print) with Homebrew,
   Scoop or a [direct download](html-to-pdf-cli.md#download-for-your-computer).
2. [Install Pandoc](https://pandoc.org/installing.html) and check `pandoc --version`.
   Use 3.6 or newer for the full example. The official binaries include the
   data files the readers need.
3. Extract the example files and open a terminal in the folder with `activity.docx`.
   If you downloaded the executable directly, place it in the same folder.
   In that case, use `./fullbleed-print` on macOS and Linux or `.\fullbleed-print.exe`
   in Windows PowerShell in place of `fullbleed-print` below.

```sh
fullbleed-print activity.docx --preview pages
```

Open `activity.pdf` and `pages/page-1.png`. The proof comes from the saved PDF.
Fullbleed Print 0.3.1 uses the name of the input when you omit the output.
Here the Word document, Markdown file and OpenDocument file share the name
`activity`, so give the other PDFs distinct names to keep all three.
You can edit the Word file and print it again to a new filename. Keep an eye
on headings, tables, pictures and page breaks. The document gets a new layout.
For an exact copy of the Word layout, use Word's own PDF export.

## Use a second stylesheet

The default layout uses Inter for text and DM Serif Display for headings.
[Read the print CSS](https://github.com/fullbleed-engine/fullbleed-official/blob/fullbleed-print-v0.3.1/packages/fullbleed-print/assets/manuscript.css).
Each `--css` file adds rules after those defaults. The included `handout.css`
switches to US Letter paper, sans-serif headings and a darker table header.

```sh
fullbleed-print activity.odt handout.pdf --css handout.css
fullbleed-print activity.docx review.pdf --css handout.css
```

The files can have different title treatments because the readers can return
different structures for the title and byline. A heading style in the original
document gives the reader more information than a manually enlarged paragraph.

## Check the page count in a script

```sh
fullbleed-print activity.md notes.pdf --max-pages 1 --preview proof --dpi 144
```

Keep `counts.png` beside `activity.md`. For your own Markdown, use paths
relative to the Markdown file. Remote image URLs and missing local images
stop the export. The Markdown reader accepts Pandoc Markdown, including
tables, footnotes and YAML titles. Raw HTML is disabled. To print an HTML
template directly, use the [HTML command](html-to-pdf-cli.md#print-a-local-file).

A page count above the limit stops the export before the PDF is written.
The limit runs after layout. Check the exit code before sending a report.
Use fresh file and directory names for every run.

## Choose the input format

| Input | Reader | Images |
| --- | --- | --- |
| `.html` | Built in | Local paths or data URLs |
| `.md`, `.markdown` | Pandoc 3.3+ | Local paths or inline data |
| `.docx`, `.odt` | Pandoc 3.6+ | Embed images in the document |

For stdin, pass `--from markdown`, `--from docx` or `--from odt`.
For example, in a POSIX shell you can pipe an editor's output to the command.

```sh
printf '%s\n' '# Weekly notes' '' 'The crossing reopened on Friday.' | fullbleed-print --from markdown - weekly.pdf
```

Use trusted files. Fullbleed Print asks Pandoc to read with `--sandbox` and
stops on reader warnings. Office import requires the [Pandoc 3.6 change to resource embedding](https://pandoc.org/releases.html#pandoc-3.6).
Fullbleed can read local files. The page limit and Pandoc options do not
isolate the entire process. For older `.doc` files, save a DOCX copy first.
