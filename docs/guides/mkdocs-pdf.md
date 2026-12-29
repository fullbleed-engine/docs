---
title: "Export a MkDocs site as one PDF with Python"
description: Build a single PDF from your MkDocs pages. Add a download link, select chapters and print a linked table of contents without installing a browser or TeX.
---

# Export a MkDocs site as one PDF

Give readers an offline copy of your documentation. The optional
`mkdocs-fullbleed` plugin creates a PDF alongside your HTML when you run
`mkdocs build`. The book includes page numbers, clickable contents and
bookmarks for chapters and sections.

[Download the MkDocs project](https://github.com/fullbleed-engine/fullbleed-official/releases/download/mkdocs-fullbleed-v0.1.0/print-room.zip){ .md-button .md-button--primary }
[Open the sample PDF](https://github.com/fullbleed-engine/fullbleed-official/releases/download/mkdocs-fullbleed-v0.1.0/handbook.pdf){ .md-button }

Try **Review** on the contents page. It jumps to the checklist on page 4.
Use **Back to contents** at the top to return to page 1.

Using Sphinx? [Print a toctree as one PDF](sphinx-pdf.md) with the `fullbleed` builder.

## Build the example

Use a fresh [Python virtual environment](../getting-started/installation.md#use-a-virtual-environment)
with Python 3.10 or later. Installing [mkdocs-fullbleed from PyPI](https://pypi.org/project/mkdocs-fullbleed/)
also installs MkDocs and Fullbleed.

```sh
python -m pip install mkdocs-fullbleed
```

Extract the sample ZIP. In the `print-room` folder, run the following command.

```sh
python -m mkdocs build --strict
```

Open `site/index.html` and follow **Download the PDF handbook**. You can
also open `site/handbook.pdf` directly. Change the navy color in `press.css`
and build again. The PDF changes while the web theme stays the same.

## Add a PDF download to your site

Install `mkdocs-fullbleed` in your documentation build environment. In
`mkdocs.yml`, keep your existing plugins and put `fullbleed` after any
plugins that edit the articles.

```yaml
plugins:
  - search
  - fullbleed:
      download_label: Download the handbook
```

Run a clean `python -m mkdocs build` and publish the site directory as
usual. The plugin adds a link on each included article. Leave out
`download_label` if you want to place the link yourself. Check the built
site for the PDF. The plugin skips the live preview in `mkdocs serve`.

## Pick chapters and page size

The default book includes the published pages in your navigation. For a
shorter edition, list the Markdown source paths in reading order. In the
sample, replace the `plugins` section with this one.

```yaml
plugins:
  - search
  - fullbleed:
      title: Pickup tickets
      subtitle: Counter staff edition
      output_path: downloads/tickets.pdf
      download_label: Get the ticket guide
      pages:
        - guide/ticket.md
        - guide/checks.md
      paper: Letter
      toc_depth: 2
      extra_css: press.css
```

Open `site/downloads/tickets.pdf`. The setup chapter is gone. Each
second-level heading now has its own entry on the contents page.
Use `toc_depth: 1` to list only chapters. The PDF bookmarks retain both levels.

## Print your own designs

`extra_css` points to a file beside `mkdocs.yml`. The plugin applies these
rules after its built-in print styles. Try this in `press.css`.

```css
.edition, .cover, th { background: #4a2040; }
.edition { border-top-color: #ffb882; color: #ffe8be; }
.chapter { border-top-color: #4a2040; }
```

Use local PNG or JPEG files for diagrams. Remote images become their alt
text. Export interactive charts to a file before building. To leave out a
section in the PDF, mark its HTML element with `data-fullbleed-skip`.
The website still contains that section.

The plugin reads rendered article content before the website theme adds
menus and search. It expands common Material tabs for print. Set `site_url`
to keep relative links to published pages outside the book. Check your
finished PDF for long code lines, wide tables and links. Links on images or
inside complex cells can be inactive.

[All options and limitations](https://github.com/fullbleed-engine/fullbleed-official/tree/mkdocs-fullbleed-v0.1.0/packages/mkdocs-fullbleed)

## Read the Python handbook offline

[PDFs with Python](https://github.com/fullbleed-engine/fullbleed-official/releases/download/mkdocs-fullbleed-v0.1.0/python-guide.pdf) combines five of our own guides
in 16 pages. It starts with [a first invoice](../getting-started/quickstart.md)
and covers fonts, a 300-line print run, automatic rebuilds and PDF checks in CI.
We built this edition with Fullbleed 2.5.60. To use that exact engine, run
these commands in a fresh environment. The first uses the
[Fullbleed wheel index](../getting-started/installation.md#wheel-index)
for the engine. The second installs the plugin from PyPI.

```sh
python -m pip install -i https://docs.fullbleed.dev/simple fullbleed==2.5.60
python -m pip install mkdocs-fullbleed==0.1.0
```

[Check the files and page destinations](https://github.com/fullbleed-engine/fullbleed-official/releases/download/mkdocs-fullbleed-v0.1.0/verification.json) ·
[Print a single Markdown file](markdown-pdf.md)
