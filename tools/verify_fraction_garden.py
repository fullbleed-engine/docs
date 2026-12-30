"""Check the downloadable worksheet, its answer key and all other supported sets."""

from fractions import Fraction
from math import lcm
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

import fullbleed


ASSETS = Path(__file__).resolve().parents[1] / "docs/assets/fraction-garden"
SCRIPT = ASSETS / "worksheet.py"
MARKERS = ("{http://www.w3.org/2000/svg}circle", "{http://www.w3.org/2000/svg}path")


def content(pdf):
    report = fullbleed.inspect_pdf(str(pdf))
    assert report["ok"] and report["page_count"] == 1, pdf
    assert report["profile"]["embedded_font_count"] >= 2, pdf
    data = fullbleed.extract_pdf_page_texts(str(pdf))
    assert data["ok"], pdf
    text = "".join(data["pages"][0]["text"].split())
    return text.split("GARDENPLOT", 1)[1]


def digits(value):
    # The built-in extractor returns numerator and denominator as separate runs.
    return f"{value.numerator}{value.denominator}"


def answers(problems, worksheet):
    student = key = ""
    for i, (parts, left, right) in enumerate(problems, 1):
        a, b = Fraction(left, parts), Fraction(right, parts)
        assert 0 < a < a + b < 1 and a.denominator != b.denominator
        assert lcm(a.denominator, b.denominator) == parts
        prompt = f"{i:02}{digits(a)}+{digits(b)}="
        student += prompt
        key += prompt + f"{left}{parts}+{right}{parts}={digits(a + b)}"
        for marked in (True, False):
            svg = ElementTree.fromstring(worksheet["diagram"](parts, left, right, marked))
            assert len(svg.findall("{*}rect")) == parts
            marks = [item.tag for item in svg if item.tag in MARKERS]
            expected = [MARKERS[0]] * left + [MARKERS[1]] * right if marked else []
            assert marks == expected
    bonus = "Howmuchofbed06isstillempty?"
    return student + bonus, key + bonus + f"1−{digits(a + b)}={digits(1 - a - b)}"


def main():
    worksheet = runpy.run_path(str(SCRIPT))
    with TemporaryDirectory(prefix="fraction worksheet ") as work:
        folder = Path(work)
        subprocess.run([sys.executable, "-I", str(SCRIPT), "--preview"], cwd=folder, check=True)
        for file in ("garden-01.pdf", "garden-01-key.pdf", "garden-01.png", "garden-01-key.png"):
            assert (folder / file).read_bytes() == (ASSETS / file).read_bytes(), file

        sets = set()
        for sheet in range(1, 13):
            problems = tuple(worksheet["beds"](sheet))
            assert len(problems) == 6 and problems not in sets
            sets.add(problems)
            expected = answers(problems, worksheet)
            for paper in ("A4", "Letter"):
                worksheet["render"](sheet, folder, paper=paper)
                names = [folder / f"garden-{sheet:02}{suffix}.pdf" for suffix in ("", "-key")]
                assert tuple(map(content, names)) == expected, (sheet, paper)
        print("Checked 12 sets, 2 formats, 48 PDFs and both published previews.")


if __name__ == "__main__":
    main()
