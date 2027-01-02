# SPDX-License-Identifier: MIT
"""Render the two link previews. Run with the pinned engine from the docs root.

uv run --no-project --default-index https://docs.fullbleed.dev/simple --with fullbleed==2.5.72 tools/render_share_cards.py
Review the PDFs in output/share before copying the PNGs into docs/assets/brand.
"""
from html import escape
from importlib.resources import files
import json
from pathlib import Path
import struct

from fullbleed import AssetBundle, AssetKind, PdfEngine

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "docs" / "assets"
OUT = ROOT / "output" / "share"

CSS = """
@page { size: 1280pt 640pt; margin: 0 }
* { margin: 0; padding: 0 }
body { color: #fff9e9; font-family: Inter; }
.canvas { position: relative; width: 1280pt; height: 640pt; background: #123e36; }
.brand, .logo, h1, .detail, footer, img, .shadow { position: absolute }
.shadow { background: #0e2d27; width: 456pt; height: 190pt; left: 721pt; top: 400pt; }
.logo { left: 61pt; top: 51pt }
.brand { left: 127pt; top: 49pt; font-size: 40pt; font-weight: 700; letter-spacing: -1.6pt; }
h1 { left: 64pt; top: 164pt; font-size: 75pt; font-weight: 700; letter-spacing: -3pt; line-height: 81pt }
h1 span { color: #f9b46c }
.detail { left: 67pt; top: 368pt; font-size: 29pt; line-height: 42pt; color: #f0f5e9; }
footer { left: 67pt; top: 529pt; width: 536pt; border-top: 1pt solid #789d8b; padding-top: 19pt;
         font-size: 23pt; color: #c2e9d6; }
.invoice { width: 252pt; height: 356pt; left: 665pt; top: 57pt; }
.feature { width: 270pt; height: 382pt; left: 942pt; top: 57pt; }
.ticket { width: 456pt; height: 190pt; left: 710pt; top: 389pt; }
"""


def render(name, title, accent, first, second, path, feature):
    bundle = AssetBundle()
    font = files("fullbleed_assets").joinpath("fonts/Inter-Variable.ttf")
    bundle.add_file(str(font), AssetKind.Font, name="Inter")
    for key, asset in [("invoice", "showcase/invoice-1.png"), ("feature", feature),
                       ("ticket", "playground/ticket.png")]:
        bundle.add_file(str(ASSETS / asset), AssetKind.Image, name=f"{key}.png")
    engine = PdfEngine(document_lang="en", document_timestamp="2027-01-01T00:00:00Z")
    engine.register_bundle(bundle)
    mark = (ASSETS / "brand/fullbleed-print-mark.svg").read_text(encoding="utf-8")
    mark = mark.replace("<svg ", '<svg width="68" height="68" ', 1)
    html = f"""
    <div class="canvas">
      <div class="logo">{mark}</div>
      <div class="brand">Fullbleed</div>
      <h1>{escape(title)}<br><span>{escape(accent)}</span></h1>
      <p class="detail">{escape(first)}<br>{escape(second)}</p>
      <footer>docs.fullbleed.dev{path}</footer>
      <img class="invoice" src="invoice.png" alt="">
      <img class="feature" src="feature.png" alt="">
      <div class="shadow"></div>
      <img class="ticket" src="ticket.png" alt="">
    </div>"""
    pdf, missing = engine.render_pdf_with_glyph_report(html, CSS)
    if missing:
        raise ValueError(f"Missing glyphs in {name}: {missing}")
    source = OUT / f"{name}.pdf"
    source.write_bytes(pdf)
    [preview] = engine.render_finalized_pdf_image_pages(str(source), 72)
    if struct.unpack(">II", preview[16:24]) != (1280, 640):
        raise ValueError(f"Unexpected image dimensions in {name}")
    (OUT / f"{name}.png").write_bytes(preview)
    print(json.dumps(dict(name=name, pages=1, missing=missing, png_bytes=len(preview))))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    render("share-tools", "Free PDF tools", "in your browser.", "Convert files, compare two PDFs",
           "or print invoices and labels.", "/tools/", "hindi/programme.png")
    render("share-docs", "HTML & CSS", "to PDF.", "Make invoices, reports and tickets",
           "with an open source print engine.", "/", "showcase/report-1.png")
