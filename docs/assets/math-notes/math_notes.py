# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "fullbleed==2.5.69", "markdown-it-py==4.4.0", "mdurl==0.1.2",
#   "mdit-py-plugins==0.8.0", "latex2mathml==3.81.1",
# ]
# [[tool.uv.index]]
# name = "fullbleed"
# url = "https://docs.fullbleed.dev/simple"
# explicit = true
# [tool.uv.sources]
# fullbleed = { index = "fullbleed" }
# ///
# SPDX-License-Identifier: MIT
"""Print local Markdown notes with inline and display math. Try uv run math_notes.py."""

import argparse
from functools import lru_cache
from importlib.resources import files
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from fullbleed.isolated import RenderError, render_pdf
from latex2mathml.converter import convert
from markdown_it import MarkdownIt
from mdit_py_plugins.dollarmath import dollarmath_plugin
from mdit_py_plugins.dollarmath.index import math_inline_dollar


EXAMPLE = r"""# The seed test

PLANT SCIENCE  /  04   · बीज अंकुरण परीक्षण

> How many seeds sprouted in seven days?

We planted 60 radish seeds in each tray. Every morning we checked for the first
sign of a root. We counted each seed only once.

## Day seven

| Tray | Sprouted | No root yet | Total |
| --- | ---: | ---: | ---: |
| A | 18 | 42 | 60 |
| B | 27 | 33 | 60 |
| C | 33 | 27 | 60 |
| D | 42 | 18 | 60 |
| **All trays** | **120** | **120** | **240** |

## What fraction sprouted?

Divide the number of sprouts $s$ by the number of seeds we planted $n$.

$$
p = \frac{s}{n} = \frac{120}{240} = \frac{1}{2}
$$

**Half the seeds sprouted.** Tray D had the highest rate at 70%.

## One day later

Six more seeds sprouted in tray A. What fraction of that tray has sprouted
now? Write the answer in its simplest form.
"""

PRINT_CSS = """
@page { size: A4; margin: 42pt 46pt 52pt;
  @bottom-right { content: counter(page) "   /   " counter(pages);
                  font: 9pt Inter; color: #145955 } }
body { margin: 0; color: #142f35; font: 11pt/17pt Inter, 'Noto Sans' }
h1 { margin: 0; padding-top: 12pt; border-top: 6pt solid #e25c38;
     color: #074c49; font: bold 38pt/43pt Inter, 'Noto Sans'; letter-spacing: -1pt }
h1 + p { font: 12pt/20pt 'Noto Sans'; color: #146258; margin: 2pt 0 14pt }
h2, h3 { color: #074c49; margin: 20pt 0 8pt; break-after: avoid }
h2 { font: bold 18pt/22pt Inter, 'Noto Sans' }
p { margin: 0 0 8pt }
blockquote { background: #0a504e; color: #fffadf; margin: 14pt 0;
             font: bold 16pt/22pt Inter, 'Noto Sans'; padding: 15pt 18pt }
blockquote p { margin: 0 }
table { width: 100%; border-collapse: collapse; font-size: 10pt }
th, td { text-align: left; padding: 6pt 10pt; border-bottom: 0.6pt solid #accbc2 }
th { background: #c4ead8; color: #114e49 }
tr:nth-child(even) td { background: #eff7f3 }
.math { font-family: 'Noto Sans Math', 'Noto Sans'; color: #97341a }
.math.block { font-size: 20pt; background: #fff0cd; padding: 14pt;
              margin: 12pt 0; break-inside: avoid }
hr { border: 0; border-top: 1pt solid #689e91; margin: 17pt 0 10pt }
pre { white-space: pre-wrap; background: #eff7f3; padding: 10pt }
code { font: 10pt Inter, 'Noto Sans' }
"""

# Keep this example to short formulas. Check conversion before handing off to
# the layout engine so a matrix or an incomplete fraction cannot print flat.
COMMANDS = set("frac sqrt times div cdot pm le ge leq geq neq approx pi alpha beta gamma theta %".split())
CHILDREN = {"mi": 0, "mn": 0, "mo": 0, "mfrac": 2, "msup": 2, "msub": 2, "msubsup": 3}


def _formula(tex, options):
    if not tex or len(tex) > 512 or set(re.findall(r"\\([A-Za-z]+|.)", tex)) - COMMANDS:
        raise ValueError("Use 1–512 characters and supported TeX commands.")
    depth = 0
    for char in tex:
        depth += (char == "{") - (char == "}")
        if not 0 <= depth <= 24:
            raise ValueError("Check the brace order and nesting depth.")
    if depth:
        raise ValueError("Unclosed brace in TeX expression.")
    display = "block" if options["display_mode"] else "inline"
    try:
        root = ET.fromstring(convert(tex, display=display))
    except Exception as exc:
        raise ValueError("Could not convert the TeX expression.") from exc
    # Emit only the presentation elements this example accepts.
    for node in root.iter():
        tag = node.tag.removeprefix("{http://www.w3.org/1998/Math/MathML}")
        if tag in {"math", "mrow", "msqrt"}:
            valid = len(node) > 0
        else:
            valid = tag in CHILDREN and len(node) == CHILDREN[tag]
        if not valid or (node.attrib and tag != "math") or "\\" in (node.text or ""):
            raise ValueError(f"Unsupported or incomplete math element: {tag}")
        node.tag = tag
    root.attrib = {"display": display, "xmlns": "http://www.w3.org/1998/Math/MathML"}
    return ET.tostring(root, encoding="unicode", short_empty_elements=False)


_inline = math_inline_dollar(allow_space=False, allow_digits=False)
_pair = re.compile(r"\$(?:\\[^\n`]|[^$`\\\n])+\$")


def _single_line_math(state, silent):
    # A price must not open a formula ending in code or on the next line.
    if not _pair.match(state.src, state.pos, state.posMax):
        return False
    return _inline(state, silent)


def _no_image(*args):
    raise ValueError("This text-only example does not load Markdown images.")


def markdown_html(source: str) -> str:
    """Render a Markdown fragment with presentation MathML. Raw HTML is escaped."""
    if not source.strip():
        raise ValueError("The Markdown file is empty.")
    parser = MarkdownIt("js-default", {"html": False, "linkify": False})
    parser.use(dollarmath_plugin, renderer=_formula, allow_space=False,
               allow_digits=False, allow_labels=False)
    parser.inline.ruler.at("math_inline", _single_line_math)
    parser.add_render_rule("image", _no_image)
    return parser.render(source)


@lru_cache(maxsize=1)
def _fonts():
    directory = files("fullbleed_assets").joinpath("fonts")
    return {name: directory.joinpath(name).read_bytes() for name in
            ("Inter-Variable.ttf", "NotoSans-Regular.ttf", "NotoSansMath-Regular.ttf")}


def markdown_pdf(source: str, *, css: str = PRINT_CSS, timeout: float = 15) -> bytes:
    """Convert trusted notes to PDF. The timeout covers only the PDF worker."""
    html = f'<!doctype html><html lang="en"><body>{markdown_html(source)}</body></html>'
    return render_pdf(html, css, assets=_fonts(), timeout=timeout)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", nargs="?", type=Path, help="UTF-8 Markdown file (default: built-in seed test)")
    cli.add_argument("-o", "--output", type=Path, help="New PDF path (default: beside your input)")
    args = cli.parse_args()
    path = args.output or (args.input.with_suffix(".pdf") if args.input else Path("seeds.pdf"))
    try:
        source = args.input.read_text("utf-8-sig") if args.input else EXAMPLE
        pdf = markdown_pdf(source)
        with path.open("xb") as out:
            out.write(pdf)
    except FileExistsError:
        cli.error(f"{path} already exists. Choose a new name with -o.")
    except (OSError, ValueError, RenderError) as error:
        cli.error(str(error))
    print(f"Wrote {path} ({len(pdf):,} bytes)")


if __name__ == "__main__":
    main()
