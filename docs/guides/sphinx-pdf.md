---
title: "Build a single PDF from Sphinx without LaTeX"
description: Export a Sphinx toctree as a PDF with page numbers, links and bookmarks. Try an editable project, keep your HTML site and customize the print CSS.
---

# Build a single PDF from Sphinx without LaTeX

Give readers a handbook they can take offline. The `fullbleed` builder
uses your Sphinx toctree for chapter order. Run it alongside your usual
HTML build. You can keep your existing theme and `conf.py`.

[Open Soundwalk (PDF)](https://github.com/fullbleed-engine/fullbleed-official/releases/download/sphinx-fullbleed-v0.1.0/soundwalk.pdf){ .md-button .md-button--primary }
[Download the example](https://github.com/fullbleed-engine/fullbleed-official/releases/download/sphinx-fullbleed-v0.1.0/soundwalk.zip){ .md-button }

In the PDF, choose **Read the meter** on page 1. Under the table on
page 3, follow `take_name()` to the function definition. Click
**Back to contents** to return.

## Print an existing project

Use your documentation project's [Python environment](../getting-started/installation.md#use-a-virtual-environment).
The optional builder needs Python 3.11 or later, Sphinx 8.2 or 9 and
a [Fullbleed wheel](https://pypi.org/project/fullbleed/#files) for your
platform. Install the builder from its
[versioned GitHub release](https://github.com/fullbleed-engine/fullbleed-official/releases/tag/sphinx-fullbleed-v0.1.0).

```sh
python -m pip install "https://github.com/fullbleed-engine/fullbleed-official/releases/download/sphinx-fullbleed-v0.1.0/sphinx_fullbleed-0.1.0-py3-none-any.whl"
```

If your Sphinx sources are in `docs/`, run

```sh
python -m sphinx -W -b fullbleed docs _build/print
```

Open **`_build/print/handbook.pdf`**. If you use `sphinx-build -M fullbleed docs _build`,
look in `_build/fullbleed/` instead. Both commands use the installed
builder automatically. For Markdown, keep your existing MyST extension enabled.

## Try it with Soundwalk

Extract the [example ZIP](https://github.com/fullbleed-engine/fullbleed-official/releases/download/sphinx-fullbleed-v0.1.0/soundwalk.zip).
From the directory containing the `soundwalk` folder, run

```sh
python -m sphinx -W -b fullbleed soundwalk _build/print
```

1. Change the title in `soundwalk/conf.py` by replacing the `project` value.
2. Swap `field/meter` and `archive` in `soundwalk/index.rst`.
3. Run the same command. **Read the meter** now starts on page 4.
   Follow its function link to check the new destination.

## Document a Python API

The [Fullbleed UI pocket guide](https://github.com/fullbleed-engine/fullbleed-official/releases/download/sphinx-fullbleed-v0.1.0/fullbleed-ui.pdf) shows a
workshop pass on its cover. Its source uses `literalinclude` for the
working example and `autodoc` for signatures from the installed
Python package.

[Download the API project](https://github.com/fullbleed-engine/fullbleed-official/releases/download/sphinx-fullbleed-v0.1.0/fullbleed-ui.zip). From its
`fullbleed-ui` folder, follow `README.md` to install the pinned
versions. Change the names in `pass_example.py`, then run

```sh
python pass_example.py
python -m sphinx -W -b fullbleed . ../printed
```

Compare `pass.pdf` with the cover of `../printed/fullbleed-ui.pdf`.
[See how class names select the styles](python-components.md#class-names-and-styles).

## Choose what prints

The builder follows local entries from `root_doc`, including hidden
toctrees. Each source document appears once. A title and a toctree
alone will not produce a blank chapter. Documents outside the tree
stay out of the PDF.

Use Sphinx's `only` directive to give readers a line to fill in on paper.

```rst
.. only:: fullbleed

   Recording location __________________________

.. only:: html

   Play the recording in the online field log.
```

Use local PNG or JPEG figures with captions. Remote images fall back
to alt text. The builder skips raw HTML and prints equations as source.
Check wide tables and custom directives in the finished document.
References that cannot be matched to a printed destination stay text.

## Match your print style

Set these options in `conf.py` to use US Letter, add a local cover
image and apply a stylesheet after the defaults.

```python
fullbleed_paper = "Letter"
fullbleed_cover_image = "field/levels.png"
fullbleed_css = "print.css"
fullbleed_filename = "field-notes.pdf"
```

The cover path starts at the Sphinx source folder. Put `print.css`
next to `conf.py`. For a green edition, try

```css
.edition, .cover { background: #16372e; }
.edition, .chapter { border-top-color: #f3b658; }
@page { @bottom-left { content: "RIVER WALK"; } }
```

Run the build again and open `_build/print/field-notes.pdf`.
[See the other options and limits](https://github.com/fullbleed-engine/fullbleed-official/tree/sphinx-fullbleed-v0.1.0/packages/sphinx-fullbleed#what-makes-it-onto-the-page)
or [inspect the example sources](https://github.com/fullbleed-engine/fullbleed-official/tree/sphinx-fullbleed-v0.1.0/packages/sphinx-fullbleed/example). Only build documentation
you trust. Sphinx executes the Python in `conf.py` and extensions.

Using another documentation tool? [Print a MkDocs site](mkdocs-pdf.md)
or [convert a Markdown file](markdown-pdf.md).
