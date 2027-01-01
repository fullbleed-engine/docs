"""Test the editable fixed-header example with the installed Fullbleed CLI."""
from contextlib import closing
from hashlib import sha256
from importlib.metadata import version
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from PIL import Image
from pypdf import PdfReader
import pypdfium2 as pdfium


ASSETS = Path(__file__).resolve().parents[1] / "docs/assets/route-sheet"
STOPS = (
    ("Orchard Hall", "08:15", ("Sweet basil 4", "Flat-leaf parsley 2", "Chives 1"), "7 trays"),
    ("Hill Market", "09:30", ("Cherry tomatoes 6", "Yellow peppers 4", "Marigolds 2"), "12 trays"),
    ("West Mill", "11:00", ("Red oak lettuce 3", "Dwarf kale 1", "Rainbow chard 2"), "6 trays"),
)


def render(folder, source):
    (folder / "north-loop.html").write_text(source, encoding="utf-8")
    output = subprocess.check_output(
        [
            sys.executable, "-IB", "-m", "fullbleed", "--json-only", "render",
            "--html", "north-loop.html", "--asset", "@inter", "--out", "north-loop.pdf",
            "--fail-on", "overflow", "--fail-on", "missing-glyphs",
            "--emit-image", "pages", "--image-dpi", "144",
        ],
        cwd=folder,
    )
    result = json.loads(output)
    assert result["ok"] and not result["outputs"]["fallbacks"]["detected"], result
    images = [(folder / name).read_bytes() for name in result["outputs"]["image_paths"]]
    return (folder / "north-loop.pdf").read_bytes(), images


def check_ink(image):
    # At 144 dpi the band spans y=28..79. Text extraction alone can pass if
    # the header sits outside the paper or a badge obscures the stop name.
    assert image.size == (864, 576)
    green = (23, 77, 61)
    assert image.getpixel((785, 27)) != green
    assert image.getpixel((785, 28)) == image.getpixel((785, 79)) == green
    assert image.getpixel((785, 80)) != green
    assert image.getpixel((700, 109)) == (239, 193, 108)
    for name, rect, ink in [
        ("header", (60, 34, 284, 75), (255, 255, 255)),
        ("stop", (44, 104, 480, 158), (24, 62, 50)),
        ("time", (700, 110, 810, 150), (72, 40, 0)),
    ]:
        colors = dict((color, n) for n, color in image.crop(rect).getcolors(65536))
        assert colors.get(ink, 0) > 50, name


def check(pdf, previews, second_time):
    reader = PdfReader(BytesIO(pdf))
    with pdfium.PdfDocument(pdf) as document:
        assert len(document) == len(previews) == len(reader.pages) == len(STOPS)
        for index, (name, time, items, total) in enumerate(STOPS):
            if index == 1:
                time = second_time
            expected = (
                "ROW NINE GROWERS / DELIVERY RUN 07", name, time, *items,
                total, f"Stop {index + 1} of 3",
            )
            saved = reader.pages[index]
            assert any(op == b"Tm" and float(args[2]) for args, op in saved.get_contents().operations)
            with closing(document[index]) as page, closing(page.get_textpage()) as text:
                for decoded in (text.get_text_bounded(), saved.extract_text()):
                    words = " ".join(decoded.split())
                    for snippet in expected:
                        assert words.count(snippet) == 1, (index, snippet, words)
                    assert not any(other != name and other in words for other, *_ in STOPS)
                with closing(page.render(scale=2)) as bitmap:
                    check_ink(bitmap.to_pil().convert("RGB"))
            with Image.open(BytesIO(previews[index])) as native:
                check_ink(native.convert("RGB"))


def main():
    source = (ASSETS / "north-loop.html").read_text(encoding="utf-8")
    assert source.count("09:30") == 1
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        pdf, previews = render(root, source)
        check(pdf, previews, "09:30")
        assert pdf == (ASSETS / "north-loop.pdf").read_bytes()
        assert previews[1] == (ASSETS / "hill-market.png").read_bytes()
        edited = root / "edited"
        edited.mkdir()
        later, images = render(edited, source.replace("09:30", "10:15"))
        check(later, images, "10:15")
        assert [a != b for a, b in zip(previews, images)] == [False, True, False]
        print(json.dumps({
            "fullbleed": version("fullbleed"), "pages": len(previews),
            "pdf": sha256(pdf).hexdigest(), "edited": sha256(later).hexdigest(),
        }))


if __name__ == "__main__":
    main()
