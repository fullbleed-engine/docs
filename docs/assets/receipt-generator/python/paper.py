# SPDX-License-Identifier: MIT
"""Measure normal-flow receipt HTML, then render one fitted PDF and PNG."""
from pathlib import Path
from struct import unpack
from tempfile import TemporaryDirectory

DPI = 203
LIMIT_PT = 4096


def fit_receipt(engine, html, css, dots=576):
    """Return PDF and PNG bytes for a trusted template. See README for limits."""
    if type(dots) is not int or dots not in (384, 576):
        raise ValueError("Choose a 384 or 576 dot print head.")
    width = round(dots * 72 / DPI, 3)

    def sheet(height):
        return css + f"\n@page {{ margin: 0; size: {width:.3f}pt {height}pt; }}"

    def bottom(height):
        trace = engine.export_render_time_pagination_trace(html, sheet(height))
        size = trace["page_size"]
        if round(size["width"], 3) != width or size["height"] != height:
            raise ValueError("Leave the page size to the generator.")
        if trace["summary"]["page_count"] != 1:
            raise ValueError("The receipt needs more than one sheet.")
        end = 0
        for event in trace["events"]:
            if event["event_type"] != "layout" or event["result"] != "placed":
                raise ValueError("Receipt content split or overflowed.")
            rect = event["placed_rect"]
            end = max(end, round(rect["y"] * 1000) + round(rect["h"] * 1000))
        if not 0 < end <= height * 1000:
            raise ValueError("No usable receipt height.")
        return end

    # The probe lays out boxes in points. It does not allocate a long blank PNG.
    measured = bottom(LIMIT_PT)
    height = (measured + 999) // 1000
    if bottom(height) != measured:
        raise ValueError("Receipt layout changed with the page height.")
    pdf, missing = engine.render_pdf_with_glyph_report(html, sheet(height))
    if missing:
        raise ValueError("A character is missing from the receipt fonts.")
    with TemporaryDirectory() as directory:
        path = Path(directory) / "receipt.pdf"
        path.write_bytes(pdf)
        pages = engine.render_finalized_pdf_image_pages(str(path), DPI)
    if len(pages) != 1 or unpack(">II", pages[0][16:24]) != (dots, (height * DPI + 36) // 72):
        raise ValueError("Unexpected receipt image dimensions.")
    return bytes(pdf), bytes(pages[0])
