# SPDX-License-Identifier: MIT
"""Exercise the downloadable Markdown script, including the four-worker example."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from hashlib import sha256
from importlib.metadata import version
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

from fullbleed import PdfEngine
from pypdf import PdfReader
import pypdfium2 as pdfium

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "docs/assets/math-notes"
sys.path.insert(0, str(ASSETS))
import math_notes as notes


def check(value, message):
    if not value:
        raise ValueError(message)


def inspect(data):
    reader = PdfReader(BytesIO(data), strict=True)
    pages = []
    with pdfium.PdfDocument(data) as pdf:
        check(len(reader.pages) == len(pdf) > 0, "Page counts disagree")
        for number, page in enumerate(pdf, 1):
            with closing(page), closing(page.get_textpage()) as text:
                lines = " ".join(text.get_text_bounded().split())
                check(lines.endswith(f"{number} / {len(pdf)}"), f"Check footer on page {number}")
                pages.append(lines)
    return pages


def report(plot):
    # A different key on every line makes cross-job mix-ups visible.
    header = f"""# Plot {plot}

बीज अंकुरण परीक्षण

$$
p = \\frac{{120}}{{240}} = \\frac{{1}}{{2}}
$$

| Tray | Sprouted | Planted |
| --- | ---: | ---: |
"""
    rows = [f"| {plot}{i:03} | {i} | {2*i} |" for i in range(1, 121)]
    return notes.markdown_pdf(header + "\n".join(rows))


def check_batch():
    with ThreadPoolExecutor(max_workers=4) as workers:
        batch = list(workers.map(report, "ABCD"))
    stats = []
    for plot, data in zip("ABCD", batch):
        pages = inspect(data)
        check(len(pages) > 1 and all(p.count("Tray Sprouted Planted") == 1 for p in pages), "Header")
        check(f"Plot {plot}" in pages[0] and "बीज अंकुरण परीक्षण" in pages[0], "Title or Hindi")
        check(pages[0].count("p=(120)/(240)=1/2") == 1, "Fraction")
        values = re.findall(r"\b([A-D]\d{3}) (\d+) (\d+)\b", " ".join(pages))
        expected = [(f"{plot}{i:03}", str(i), str(i*2)) for i in range(1, 121)]
        check(values == expected, f"Missing or unexpected rows for plot {plot}")
        stats.append({"plot": plot, "pages": len(pages), "rows": len(values),
                      "bytes": len(data), "sha256": sha256(data).hexdigest()})
    return stats


def parser_checks():
    html = notes.markdown_html(r"""$a_1^2$ and $\sqrt{9}$. Apples cost $3 and pears cost $4.
`$x$` <div>escaped</div>

```text
$\frac{1}{2}$
```
""")
    for value in ("<msubsup>", "<msqrt>", "$3 and pears cost $4", "<code>$x$</code>",
                  "&lt;div&gt;", r"$\frac{1}{2}$"):
        check(value in html, value)
    check(html.count("<math ") == 2, "Unexpected math")
    for source in (" ", "![art](art.png)", r"$\frac{2}$", r"$\bad{x}$", r"$\sqrt[3]{8}$",
                   r"$\frac{1}{2$", r"$}{1{$", "$" + "x"*513 + "$"):
        try:
            notes.markdown_html(source)
        except ValueError:
            continue
        raise ValueError(f"Expected rejection of {source[:32]!r}")


def run(directory):
    def cli(*args):
        return subprocess.run([sys.executable, "-IB", notes.__file__, *args], cwd=directory,
                              capture_output=True, encoding="utf-8", timeout=60)

    generated = cli()
    check(generated.returncode == 0, generated.stderr)
    path = directory / "seeds.pdf"
    data = path.read_bytes()
    check(data == notes.markdown_pdf(notes.EXAMPLE), "Command and function disagree")
    [page] = inspect(data)
    for phrase in ("The seed test", "बीज अंकुरण परीक्षण", "All trays 120 120 240",
                   "p=s/n=(120)/(240)=1/2", "One day later", "simplest form."):
        check(page.count(phrase) == 1, phrase)
    [preview] = PdfEngine().render_finalized_pdf_image_pages(str(path), 120)
    custom = directory / "my lesson.md"
    custom.write_text("# Area\n\n$A = \\pi r^2$\n", encoding="utf-8-sig")
    result = cli(custom, "-o", "area.pdf")
    check(result.returncode == 0, result.stderr)
    check("Area" in inspect((directory / "area.pdf").read_bytes())[0], "Custom PDF")
    result = cli(custom, "-o", path)
    check(result.returncode != 0 and "already exists" in result.stderr and path.read_bytes() == data,
          "Existing output changed")
    return data, bytes(preview)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--update", action="store_true")
    args = cli.parse_args()
    parser_checks()
    with TemporaryDirectory() as tmp:
        pdf, image = run(Path(tmp))
    stats = {
        "versions": {p: version(p) for p in ("fullbleed", "markdown-it-py", "mdurl", "mdit-py-plugins",
                                            "latex2mathml", "pypdf", "pypdfium2")},
        "source_sha256": sha256(Path(notes.__file__).read_bytes()).hexdigest(),
        "pdf_sha256": sha256(pdf).hexdigest(), "png_sha256": sha256(image).hexdigest(),
        "pages": 1, "bytes": len(pdf), "concurrent_reports": check_batch(),
    }
    if args.update:
        (ASSETS / "seeds.pdf").write_bytes(pdf)
        (ASSETS / "seeds.png").write_bytes(image)
        (ASSETS / "verification.json").write_text(json.dumps(stats, indent=2) + "\n",
                                                  encoding="utf-8", newline="\n")
    check((ASSETS / "seeds.pdf").read_bytes() == pdf, "Published PDF changed")
    check((ASSETS / "seeds.png").read_bytes() == image, "Published preview changed")
    check(json.loads((ASSETS / "verification.json").read_bytes()) == stats, "Results changed")
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
