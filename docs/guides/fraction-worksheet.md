---
title: Printable fraction worksheets and answer keys with Python
description: Print a free worksheet for adding fractions with unlike denominators. Generate 12 sets in A4 or US Letter with Python, MathML and Fullbleed.
---

# Make a fraction worksheet with Python

How much of a garden bed is planted if half holds peas and a quarter holds
carrots? In the first row, draw circles in two of the four cells and a cross
in a third. **Three quarters** of the bed are planted. The other five rows use
the same idea with different denominators.

[Print the worksheet](../assets/fraction-garden/garden-01.pdf){ .md-button .md-button--primary }
[Open the answer key](../assets/fraction-garden/garden-01-key.pdf){ .md-button }
[Download worksheet.py](../assets/fraction-garden/worksheet.py){ .md-button download="worksheet.py" }

[![Student page with six blank garden plots](../assets/fraction-garden/garden-01.png){ width="330" }](../assets/fraction-garden/garden-01.pdf)
[![Answer key with circles and crosses showing each sum](../assets/fraction-garden/garden-01-key.png){ width="330" }](../assets/fraction-garden/garden-01-key.pdf)

## Generate another set

Save `worksheet.py` in a new folder. You need Python 3.10 or newer and
Fullbleed 2.5.67 for [MathML fractions](mathml-pdf.md). Choose one setup.

=== "pip"

    In a [virtual environment](../getting-started/installation.md#use-a-virtual-environment),
    install from the [Fullbleed wheel index](../getting-started/installation.md#wheel-index).

    ```sh
    python -m pip install -i https://docs.fullbleed.dev/simple fullbleed==2.5.67
    python worksheet.py --set 7 --paper Letter
    ```

=== "Conda"

    Activate the [Fullbleed Conda environment](../conda.md) with 2.5.67.

    ```sh
    conda activate fullbleed-demo
    python worksheet.py --set 7 --paper Letter
    ```

The two PDFs go into your working directory. Hand out `garden-07.pdf`
and keep `garden-07-key.pdf` for review. The key shows the original sum,
the same fractions in equal parts and the simplified answer. Circles and
crosses distinguish the two groups even on a black-and-white printer.

- Choose a number from `1` through `12`. A set number always selects the
  same six problems. Some individual problems recur across sets.
- Use `--paper A4` for A4 paper, the default.
- Add `--preview` for a PNG of each page. Reusing a set number replaces
  that set's PDFs, so use a separate folder to keep both paper sizes.

## How the answers and diagrams stay in sync

The script stores the number of cells, circles and crosses for each row.
The first bed in set 1 has four cells, two circles and one cross.
Python's `Fraction` reduces the terms and the answer exactly.

```python
from fractions import Fraction

cells, circles, crosses = 4, 2, 1
peas = Fraction(circles, cells)
carrots = Fraction(crosses, cells)
print(peas, carrots, peas + carrots)  # 1/2 1/4 3/4
```

`equation()` writes the numbers as MathML. The answer key also uses the
original counts to show why the fractions can be added. Both denominators
are now four.

```html
<math>
  <mfrac><mn>2</mn><mn>4</mn></mfrac>
  <mo>+</mo>
  <mfrac><mn>1</mn><mn>4</mn></mfrac>
  <mo>=</mo>
  <mfrac><mn>3</mn><mn>4</mn></mfrac>
</math>
```

`diagram()` uses the same three counts to draw rectangles and marks in
inline SVG. To make the page your own, change the title in `page()` or
edit the print styles in `CSS`. Run `python worksheet.py --preview`
and check the name line, writing space and answer key before printing.

[Print a pendulum experiment](mathml-pdf.md) · [Print TeX from Markdown](markdown-pdf.md#print-markdown-with-tex-equations)
