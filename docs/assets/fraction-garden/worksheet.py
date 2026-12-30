# SPDX-License-Identifier: MIT
"""Generate a student worksheet and a separate, illustrated key with Fullbleed 2.5.67."""

import argparse
from fractions import Fraction
from importlib.resources import files
from math import lcm
from pathlib import Path
from tempfile import TemporaryDirectory

from fullbleed import AssetBundle, AssetKind, PdfEngine, inspect_pdf


def beds(sheet):
    """Return two amounts per bed. A cell is one part of the common denominator."""
    if not 1 <= sheet <= 12:
        raise ValueError("Choose a set from 1 through 12.")
    groups = ((4, 2, 1), (6, 2, 1), (8, 3, 2), (9, 3, 2), (10, 3, 5), (12, 3, 4))
    for parts, first, second in groups:
        choices = []
        for i in range(1, parts):
            for j in range(1, parts - i):
                a, b = Fraction(i, parts), Fraction(j, parts)
                if a.denominator != b.denominator and lcm(a.denominator, b.denominator) == parts:
                    choices.append((i, j))
        start = choices.index((first, second))
        left, right = choices[(start + sheet - 1) % len(choices)]
        yield parts, left, right


def fraction(numerator, denominator):
    return f"<mfrac><mn>{numerator}</mn><mn>{denominator}</mn></mfrac>"


def number(value):
    return fraction(value.numerator, value.denominator)


def equation(parts, left, right, key):
    a, b = Fraction(left, parts), Fraction(right, parts)
    expression = f"{number(a)}<mo>+</mo>{number(b)}<mo>=</mo>"
    if key:
        expression += (f"{fraction(left, parts)}<mo>+</mo>{fraction(right, parts)}"
                       f"<mo>=</mo>{number(a + b)}")
    return f"<math>{expression}</math>"


def diagram(parts, left, right, key):
    # Draw the two groups with different marks so a monochrome copy works too.
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="240" height="38" '
           'viewBox="0 0 240 38">']
    width = 238 / parts
    for i in range(parts):
        x = 1 + i * width
        cx = x + width / 2
        fill, mark = "#ffffff", ""
        if key and i < left:
            fill = "#cff2d2"
            mark = f'<circle cx="{cx}" cy="19" r="5" fill="#125746"/>'
        elif key and i < left + right:
            fill = "#ffdfa1"
            mark = (f'<path d="M{cx-5} 14l10 10m0-10l-10 10" '
                    'stroke="#853b1c" stroke-width="2.6"/>')
        svg.append(f'<rect x="{x}" y="1" width="{width}" height="36" '
                   f'fill="{fill}" stroke="#224e43" stroke-width="1.3"/>{mark}')
    return "".join(svg) + "</svg>"


GARDEN = """
<svg width="154" height="92" viewBox="0 0 154 92" xmlns="http://www.w3.org/2000/svg">
  <circle cx="86" cy="38" r="36" fill="#ffcc57"/>
  <path d="M0 89Q15 47 68 72Q104 52 154 89Z" fill="#0c5648"/>
  <path d="M42 78V28M113 76V34M79 81V52" stroke="#104c41" stroke-width="4"/>
  <path d="M42 66Q10 65 10 39Q40 38 42 66M42 54Q43 33 65 34Q61 55 42 54
           M113 68Q115 39 147 46Q141 69 113 68M113 55Q92 56 91 39Q112 38 113 55
           M79 74Q79 57 61 58Q62 74 79 74" fill="#26846a"/>
  <path d="M21 9L33 18L42 4L51 18L63 9Q64 38 42 38Q20 38 21 9Z" fill="#ed6a46"/>
  <path d="M95 16L105 22L113 11L121 22L131 16Q133 42 113 42Q94 42 95 16Z" fill="#ac3e30"/>
  <circle cx="79" cy="49" r="10" fill="#fff9e6"/>
  <circle cx="79" cy="49" r="4" fill="#ab3b24"/>
</svg>"""


def page(sheet, key):
    title = "Answer key" if key else "Fraction garden"
    intro = ("The middle pair shows both fractions in equal parts. "
             "Count the circles and crosses to check each total." if key else
             "Use one circle per cell for the first fraction and one cross per cell for the second. "
             "What fraction is planted? Write each sum in simplest form.")
    rows = []
    for n, (parts, left, right) in enumerate(beds(sheet), start=1):
        space = "" if key else '<span class="line"></span>'
        rows.append(f"""
        <div class="bed row">
          <span class="tag">{n:02}</span>
          <div class="problem">{equation(parts, left, right, key)}{space}</div>
          {diagram(parts, left, right, key)}
        </div>""")
    remaining = Fraction(parts - left - right, parts)
    extra = (f"<math><mn>1</mn><mo>−</mo>{number(1 - remaining)}<mo>=</mo>"
             f"{number(remaining)}</math>" if key else '<span class="line"></span>')
    top = "Fraction garden" if key else "Name __________________________"
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>{title}</title></head>
<body>
  <div class="row rule"><span>{top}</span><span>Garden club &nbsp; / &nbsp; Set {sheet:02}</span></div>
  <div class="row hero">
    <div><p class="label">Adding unlike fractions</p><h1>{title}</h1></div>
    {GARDEN}
  </div>
  <p class="intro">{intro}</p>
  <div class="row legend label"><span>Bed</span><span class="problem">Sum</span><span>Garden plot</span></div>
  {''.join(rows)}
  <div class="row bonus"><span>How much of bed 06 is still empty?</span>{extra}</div>
</body></html>"""


PAPER = {"A4": "size: A4; margin: 43pt 45pt", "Letter": "size: Letter; margin: 29pt 53pt"}

CSS = """
* { margin: 0; padding: 0 }
body { font: 12pt/17pt Study, 'Noto Sans Math'; color: #123f37 }
.row { display: flex; justify-content: space-between; align-items: center }
.rule { font-size: 11pt; border-top: 3pt solid #125746; padding-top: 9pt }
.hero { margin-top: 23pt; border-bottom: 1pt solid #125746 }
.label { font-size: 9pt; letter-spacing: 1pt; text-transform: uppercase; color: #8e3823 }
h1 { font: 35pt/46pt Study; letter-spacing: -1pt }
.intro { margin: 15pt 0 21pt }
.legend { border-bottom: 2pt solid #125746; padding-bottom: 4pt }
.legend span:last-child { width: 180pt }
.bed { height: 70pt; border-bottom: 0.8pt solid #9cbbb1 }
.tag { width: 25pt; color: #8e3823; font-size: 11pt }
.problem { width: 249pt }
math { font: 19pt 'Noto Sans Math', Study; color: #123f37 }
.line { display: inline-block; width: 70pt; margin-left: 10pt; border-bottom: 1pt solid #125746 }
.bonus { margin-top: 22pt; background: #fff2d3; padding: 0 16pt; height: 56pt }
"""


def render(sheet, directory, preview=False, paper="A4"):
    css = "@page { " + PAPER[paper] + " }\n" + CSS
    bundle = AssetBundle()
    fonts = files("fullbleed_assets").joinpath("fonts")
    for family, filename in (("Study", "NotoSans-Regular.ttf"),
                             ("Noto Sans Math", "NotoSansMath-Regular.ttf")):
        bundle.add_file(str(fonts.joinpath(filename)), AssetKind.Font, name=family)

    with TemporaryDirectory(dir=directory) as staging:
        for key in (False, True):
            engine = PdfEngine(document_lang="en", document_timestamp="2026-01-01T00:00:00Z")
            engine.register_bundle(bundle)
            pdf = Path(staging) / f"garden-{sheet:02}{'-key' if key else ''}.pdf"
            pdf.write_bytes(engine.render_pdf(page(sheet, key), css))
            report = inspect_pdf(str(pdf))
            if not report["ok"] or report["page_count"] != 1:
                raise RuntimeError(f"Check pagination for {pdf.name}")
            if preview:
                [png] = engine.render_finalized_pdf_image_pages(str(pdf), 110)
                pdf.with_suffix(".png").write_bytes(png)
        for path in Path(staging).iterdir():
            path.replace(directory / path.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--set", type=int, choices=range(1, 13), default=1, dest="sheet")
    parser.add_argument("--paper", choices=PAPER, default="A4")
    parser.add_argument("--preview", action="store_true", help="Also write PNG images")
    args = parser.parse_args()
    render(args.sheet, Path.cwd(), args.preview, args.paper)
