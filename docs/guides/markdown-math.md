---
title: Markdown to PDF with LaTeX equations in Python
description: Print Markdown with inline math, stacked fractions, square roots and tables. Download one Python script, run it with uv or pip, and reuse it in your application.
---

# Print Markdown with equations in Python

Write a fraction once in Markdown. Print it with a numerator, a bar and a
denominator, alongside a table and a Hindi heading. The Python file includes a
one-page science lesson you can edit.

[Download the Python file](../assets/math-notes/math_notes.py){ .md-button .md-button--primary download="math_notes.py" }
[Open the worksheet](../assets/math-notes/seeds.pdf){ .md-button }
[Use pip](#install-with-pip){ .md-button }

In the folder containing `math_notes.py`, run

```sh
uv run math_notes.py
```

Open `seeds.pdf`. The first run installs the pinned packages. Rendering uses
the local CPU and the fonts in Fullbleed. You can work offline once the
dependencies are installed.

[![The seed test worksheet with a Hindi subtitle, sprout counts for four trays and the fraction 120 over 240 reduced to one half](../assets/math-notes/seeds.png){ width="480" }](../assets/math-notes/seeds.pdf)

## Print your own notes

Save this as `notes.md` in UTF-8. Use a single dollar sign on each side of
an inline expression. Put a display equation between lines containing `$$`.

```markdown
# The halfway point

We checked $n=240$ seeds.

$$
p=\frac{120}{240}=\frac{1}{2}
$$
```

```sh
uv run math_notes.py notes.md
```

Open `notes.pdf`. Change the numerator to 180 and the last fraction to
`\frac{3}{4}`. Run `uv run math_notes.py notes.md -o revised.pdf` to compare
the two pages. The command refuses to replace an existing file.

## Install with pip

Use Python 3.10 or newer in a virtual environment. The first command gets
Fullbleed 2.5.69 from the [Fullbleed wheel index](../getting-started/installation.md#wheel-index).
The second gets the Markdown and math packages from PyPI.

```sh
python -m pip install -i https://docs.fullbleed.dev/simple fullbleed==2.5.69
python -m pip install markdown-it-py==4.4.0 mdurl==0.1.2 mdit-py-plugins==0.8.0 latex2mathml==3.81.1
python math_notes.py
```

For your own file, use `python math_notes.py notes.md`. These extra packages
belong to the example. The engine itself has no required Python dependencies.

## Return PDF bytes from Python

Put `math_notes.py` beside your application. Use a raw string for TeX so
Python leaves backslashes intact.

```python
from pathlib import Path
from math_notes import markdown_pdf

source = r"""# Side length

A square has area $A=81$. Its side length is $\sqrt{81}=9$.
"""
pdf = markdown_pdf(source)
Path("square.pdf").write_bytes(pdf)
```

Change `PRINT_CSS` in the file or pass a replacement stylesheet with `css=`.
To see the generated HTML fragment, call `markdown_html(source)`.
`markdown-it-py` parses the notes, `latex2mathml` converts individual formulas
to [MathML](mathml-pdf.md), and Fullbleed lays out the page. The script
supplies Inter, Noto Sans and Noto Sans Math from the installed wheel.

## What to check before printing

- Try `$x_1$`, `$r^2$`, `$\sqrt{9}$` and `$\frac{3}{4}$`. The script
  accepts a small set of math commands. Matrices, custom macros and complete
  LaTeX documents are outside its scope.
- Keep inline math on one line. Escape literal dollar signs as `\$` or use
  Markdown code spans. Review long expressions for overflow. The script
  typesets your equation without checking its arithmetic.
- The script escapes raw HTML and rejects Markdown images. For a document
  with local images, try the [illustrated Markdown starter](markdown-pdf.md#download-the-designed-starter).
- Use trusted Markdown and CSS. The [PDF worker](python-pdf-timeout.md)
  runs in a fresh process with a 15-second default timeout. Markdown and
  TeX conversion happen first in the calling process. The timeout skips
  those steps and provides no operating-system sandbox.

## Check a batch

The [verification script](https://github.com/fullbleed-engine/docs/blob/main/tools/verify_math_notes.py)
runs four reports at once. Each report has its own tray IDs and 120 data
rows. It checks every value, the repeated table headers, page numbers,
Hindi text and the fraction in the saved PDFs. The
[recorded results](../assets/math-notes/verification.json) include the package
versions, file sizes and hashes. To reproduce them from a docs checkout,
install the packages above and run

```sh
python -m pip install pypdf==6.19.0 pypdfium2==5.14.0
python -IB tools/verify_math_notes.py
```
