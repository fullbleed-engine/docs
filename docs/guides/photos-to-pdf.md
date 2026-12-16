---
title: Size JPEG and PNG photos for PDF generation
description: Choose pixel dimensions for print, reuse prepared photos, and measure time spent loading images separately from layout in Fullbleed.
---

# Size photos for print

If a page with a few large JPEG or PNG photos renders slowly, check the source
dimensions first. In Fullbleed 2.5.52, setting `width: 3in` determines where the
image fits on paper. The engine still decodes the source pixels. For an uncropped
JPEG, it embeds the original compressed bytes in the PDF.

Use the largest printed size and your print provider's target resolution to
choose a working copy. Multiply inches by pixels per inch (ppi), rounding up.
For dimensions in points, divide by 72 to get inches.

| Printed size | At 150 ppi | At 300 ppi |
| --- | --- | --- |
| 3 × 2.25 inches | 450 × 338 px | 900 × 675 px |
| 6 × 4 inches | 900 × 600 px | 1800 × 1200 px |

For a photo cropped to fill its frame, size the **visible crop** for the target
resolution. Keep the original if readers need the extra detail for zooming,
later edits or a larger print. Resizing discards detail, and saving a new JPEG
also recompresses it.

## Prepare a reusable copy

For an ordinary RGB photo, save a copy once and reuse it across renders. This
optional preparation step uses Pillow (`python -m pip install Pillow`). Start
with a local 4:3 landscape photo named `photo.jpg`.

```python
from PIL import Image, ImageOps

with Image.open("photo.jpg") as original:
    photo = ImageOps.exif_transpose(original)
    photo.thumbnail((900, 675), Image.Resampling.LANCZOS)
    photo.convert("RGB").save("photo-print.jpg", quality=90)
```

`thumbnail` preserves the aspect ratio and never enlarges a smaller source.
For a transparent PNG, open the PNG and use `photo.save("photo-print.png")`
instead of converting to RGB. Keep color-managed print originals in your
existing color workflow. Refresh the copy when the source or print size changes.

## Measure image time

Run this from the directory containing `photo-print.jpg` with Fullbleed 2.5.52.
To compare against the original, change the filename in the HTML and use a
separate log file.

```python
import json
from pathlib import Path
import fullbleed

log = Path("photos.jsonl")
engine = fullbleed.PdfEngine(perf_out=str(log))
pdf = engine.render_pdf(
    '<img src="photo-print.jpg" alt="Site visit">',
    "@page { size: A4; margin: 18mm } img { width: 3in; height: auto }",
)
Path("photos.pdf").write_bytes(pdf)

for line in log.read_text(encoding="utf-8").splitlines():
    event = json.loads(line)
    if event["type"] == "perf.span" and event["name"] in {
        "image.decode", "image.decode.crop", "layout"
    }:
        print(event["name"], event["ms"], "ms")
```

In Rust, enable the same log with
`FullBleed::builder().perf_log("photos.jsonl").build()?` before rendering.
The image spans include loading and preparing images for the PDF. Compare
them with layout time and total elapsed time. If you prepare a fresh copy
on every request, include that step in your end-to-end measurement.

For a complete document with embedded styles, see the
[HTML and CSS example](complete-html.md). For explicit image registration,
see [fonts and assets](../engine/assets.md#images-svg-and-asset-bundles).
