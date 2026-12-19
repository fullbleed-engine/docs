---
title: JPG and PNG to PDF | Contact sheets and photo sizing for print
description: Make a PDF contact sheet in your browser without uploading photos. Export a Python or Node.js project, size images for print and embed original JPEGs in Python or Rust.
---

# Turn photos into a PDF

Arrange up to 12 JPEG or PNG files on A4 or US Letter paper. Start with the
six sample paintings or choose your own photos. The editor runs in your
browser. It downloads the engine, fonts and sample files from the same site
and keeps your photos on your device.

[Make a free contact sheet](https://fullbleed-engine.github.io/fullbleed-node/photos/){ .md-button .md-button--primary }

## Make a contact sheet or print one photo per page

1. Select **Choose photos**. Your first selection replaces the sample.
   Each file can be up to 16 MiB and 32 megapixels, with a maximum of
   12,000 pixels on either side.
2. Choose one, two, four or six photos per page. **Fit whole image** keeps
   the edges. **Crop to fill** centers the photo and trims the edges.
3. Move or rotate the photos and edit the captions. For images alone,
   clear the title and set **Labels** to **None**.
4. Review each page and choose **Download PDF**. Save your work before
   closing the tab.

The editor prepares new JPEGs at 150 ppi for print or 96 ppi for smaller
files. It flattens transparent areas onto the page color. Keep the originals
for larger prints, transparency or a different crop.

## Reuse the layout with Python or Node.js

Choose **Export project** and unzip it. Open `START.md` and follow either
set of instructions. The project includes the prepared images, DM Serif
Display, HTML, CSS and two render scripts. Fullbleed supplies Inter.

| Runtime | Run after installation | Output |
| --- | --- | --- |
| Python 3.10+ with Fullbleed 2.5.53 | `python render.py` | `sheet-python.pdf` |
| Node.js 22+ with fullbleed 0.12.1 | `npm run render` | `sheet-node.pdf` |

For a weekly progress report, replace the JPEGs in `assets/` with new
photos of the same names and aspect ratios. Update the captions in
`sheet.html` and rerun the script. The browser and Node.js use engine
2.5.51. Python uses a newer engine, so review the output when switching.

## Size photos for print

For a catalog or inspection report with large photos, start with the originals.
In **Fullbleed 2.5.53**, the default PDF writer can validate an uncropped JPEG
and embed its compressed bytes without reconstructing every pixel. This works
in Python and Rust without enabling a setting. Raster previews and crops
that require pixels still decode the image.

CSS `width: 3in` sets the printed width. The original JPEG still takes up space
in the PDF. If the file is too large, prepare a smaller copy once.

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

Install with `python -m pip install fullbleed==2.5.53`. Run this from the
directory containing `photo-print.jpg`.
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

The image spans include loading and preparing images for the PDF. Compare
them with layout time and total elapsed time. If you prepare a fresh copy
on every request, include that step in your end-to-end measurement.

## Rust image settings

In a Rust binary project, run `cargo add fullbleed@=2.5.53`. Save this as
`src/main.rs` and run `cargo run --release` from the directory containing
`photo-print.jpg`. The default settings keep JPEG validation enabled.

```rust
use fullbleed::FullBleed;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let engine = FullBleed::builder().perf_log("photos.jsonl").build()?;
    let pdf = engine.render_to_buffer(
        r#"<img src="photo-print.jpg" alt="Site visit">"#,
        "@page { size: A4; margin: 18mm } img { width: 3in; height: auto }",
    )?;
    std::fs::write("photos.pdf", pdf)?;
    Ok(())
}
```

Both options below are off by default. Add either call before `.build()?`
and measure the result with your own files.

- `.reuse_png_streams(true)` can copy compressed image data for opaque,
  non-interlaced 8-bit RGB PNGs. Transparent PNGs keep the normal path.
  The resulting PDF bytes and file size can change.
- `.trusted_jpeg_passthrough(true)` skips JPEG entropy validation. Use it
  only if **every JPEG** has already been validated upstream. Leave it off
  for uploads and other untrusted files. The default already preserves
  the original JPEG stream.

## Reproduce the photo comparison

How much time does image preparation take on a page of photos? This test
renders four 2048 × 1536 images on one page or one 10000 × 6000 JPEG.
The numbers below are **median render times over three runs** per setting
on Windows x64 with Rust release builds of the two published crates.

| Image set | 2.5.52 | 2.5.53 | 2.5.53 with option |
| --- | ---: | ---: | ---: |
| Four JPEGs | 4,743 ms | 561 ms | 37 ms |
| One 60 MP JPEG | 23,202 ms | 2,661 ms | 131 ms |
| Four PNGs | 4,503 ms | 4,240 ms | 2,276 ms |

Both default columns keep validation enabled. The last column uses the
trusted input setting for the synthetic JPEGs and stream reuse for the PNGs.
For the 60 MP JPEG, median peak process working set was
678 MiB with 2.5.52 and 45 MiB with the 2.5.53 default.

All three modes produced identical PDF bytes for the JPEGs. The PNG stream
option changed the PDF bytes and preserved the rendered page pixels in
the test reader. The timer covers `render_to_buffer` with logging enabled,
including image reads. It excludes compilation, engine setup and writing
the PDF to disk. Actual results depend on the images, machine and workload.

[Download the reproducible comparison](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.53/fullbleed-2.5.53-photo-comparison.zip){ .md-button }

The ZIP contains the two Rust programs, Cargo lockfiles, a synthetic image
generator, raw measurements and a verifier. Start with `RUN.md`.

For a complete document with embedded styles, see the
[HTML and CSS example](complete-html.md). For explicit image registration,
see [fonts and assets](../engine/assets.md#images-svg-and-asset-bundles).
