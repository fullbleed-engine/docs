---
title: Print MathML and KaTeX equations in Python PDFs
description: Generate a one-page worksheet with a pendulum diagram, fractions, square roots and a table of predictions. Use MathML directly or export it from KaTeX.
---

# Print equations in a Python PDF

A 25 cm pendulum takes about one second to swing out and back. A 1 m
pendulum takes two. This worksheet uses MathML to show why and Python
to calculate the times. Change one length to print a new experiment.

[Open the worksheet](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.67/pendulum.pdf){ .md-button .md-button--primary }
[Get the Python project](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.67/fullbleed-2.5.67-pendulum.zip){ .md-button }
[Print TeX with Node.js](markdown-pdf.md#print-tex-from-the-terminal){ .md-button }

[![Pendulum worksheet with a swing diagram, two equations and predicted times for 25 cm and 100 cm](https://raw.githubusercontent.com/fullbleed-engine/fullbleed-official/v2.5.67/examples/mathml/pendulum.png){ width="480" }](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.67/pendulum.pdf)

Writing TeX in Markdown? [Print a science lesson with Python](markdown-math.md)
without writing the MathML yourself.

## Run the experiment

Use Python 3.10 or newer. Extract the project and run these commands in
the folder containing `pendulum.py`. Install 2.5.67 from the
[wheel index](../getting-started/installation.md#wheel-index). If you
already have [2.5.67 through Conda](../conda.md), skip the pip step.

```sh
python -m pip install -i https://docs.fullbleed.dev/simple fullbleed==2.5.67
python pendulum.py
```

Look for **10.03 s** and **20.06 s** in `pendulum.pdf`. Those are the
predictions for ten swings. Set `SHORT_CM = 40` in the script and run
it again. The rows now compare 40 cm with 160 cm. The script replaces
both `pendulum.pdf` and `pendulum.png` in the working directory.

## Start with a fraction

[Print a fraction worksheet and answer key](fraction-worksheet.md)
or use this smaller example to put a fraction in your own document.

Put `math` directly in a sentence. The first child of `mfrac` is the
numerator. The second is the denominator. Use `mrow` to group a sum,
and `display="block"` to center an equation on its own line.

```python
from pathlib import Path

from fullbleed import PdfEngine

html = """
<p>Pour <math><mfrac><mn>3</mn><mn>4</mn></mfrac></math> cup of water.</p>
<math display="block">
  <mi>y</mi><mo>=</mo>
  <mfrac>
    <mrow><mi>a</mi><mo>+</mo><mi>b</mi></mrow>
    <mn>2</mn>
  </mfrac>
</math>
"""
css = "body { font-size: 16pt; color: #262451 }"
Path("fraction.pdf").write_bytes(PdfEngine().render_pdf(html, css))
```

For symbols beyond the basic alphabet, register the bundled Noto Sans Math
font as in [pendulum.py](https://github.com/fullbleed-engine/fullbleed-official/blob/v2.5.67/examples/mathml/pendulum.py).
Choose the size and color on the enclosing HTML element. Leave enough
width for each equation, since the engine keeps the expression together.

## Bring equations from KaTeX

If your application already converts TeX with KaTeX, select
[the MathML output option](https://katex.org/docs/options.html).
In a Node project with KaTeX installed, this snippet writes the period
equation used in the worksheet.

```js
import katex from "katex";
import { writeFileSync } from "node:fs";

const equation = katex.renderToString(String.raw`T = 2\pi \sqrt{\frac{L}{g}}`, {
  output: "mathml",
  displayMode: true,
});
writeFileSync("equation.html", equation, "utf8");
```

Read `equation.html` as UTF-8 and pass the result to `render_pdf` as
HTML. Raw TeX needs conversion first. For a supported expression in
KaTeX’s default paired output, Fullbleed reads the presentation branch
once and skips the duplicate HTML and the TeX annotation.

## Check what readers see

Fullbleed paints letters and numbers as text. It draws fraction bars and
radicals with vector paths. For a fraction the PDF also carries a linear
reading such as `3/4` in `ActualText`. PDFium reads that replacement.
Other extractors, including pypdf 6.19, can return the digits separately.
Set `alttext` on `math` if the equation needs a specific reading and test
the saved page in your target reader.

The supported subset includes stacked fractions, square roots, scripts
and simple limits. Check imported material carefully. Matrices, stretchy
fences, accents and style changes inside an expression can print
differently. An unsupported structure falls back to ordinary HTML layout.
