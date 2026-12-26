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

To keep transparent pixels and the original resolution, [print a folder
of PNGs with Python](png-contact-sheet.md). The Fullbleed 2.5.63 project
numbers each image and adds a page every six files.

## Check a transparent PNG on light and dark backgrounds { #logo-proof }

A white fringe around a logo can disappear on a white page. Place the same
PNG on two colors to catch it before printing labels, certificates or invoices.
The rounded corners of the mark below let each background show through.

[![One mark on cream and dark blue panels. The rounded corners reveal the panel colors.](../assets/logo-proof/preview.png)](../assets/logo-proof/sample.pdf)

[Download the Python example](../assets/logo-proof/project.zip){ .md-button .md-button--primary }
[Open the one-page PDF](../assets/logo-proof/sample.pdf){ .md-button }

[Install Fullbleed](../getting-started/installation.md), extract the ZIP and
run `python logo_proof.py` from that folder. Open `logo-proof.pdf`. Replace
`logo.png` with your own file and run the script again. The script overwrites
that PDF. It reads your image locally and needs no extra Python packages.

To use the pattern in another document, keep the PNG intact. The CSS sets
the two background colors and fits the image inside a two-inch square
without stretching it.

```python
from base64 import b64encode
from pathlib import Path

import fullbleed

png = b64encode(Path("logo.png").read_bytes()).decode("ascii")
logo = f'<img src="data:image/png;base64,{png}" alt="Logo">'
html = f'<div class="light">{logo}</div><div class="dark">{logo}</div>'
css = """
@page { size: 6in 3in; margin: 0; }
html, body { margin: 0; }
div { position: absolute; top: 0; width: 2in; height: 2in; padding: .5in; }
.light { left: 0; background: #f5ecdd; }
.dark { left: 3in; background: #10243b; }
img { display: block; width: 2in; height: 2in; object-fit: contain; }
"""

pdf = fullbleed.PdfEngine().render_pdf(html, css)
Path("logo-proof.pdf").write_bytes(pdf)
```

This example uses the original PNG. The [contact sheet editor](#make-a-contact-sheet-or-print-one-photo-per-page)
prepares JPEG copies and flattens transparent areas onto the page color.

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

In a Rust binary project, run `cargo add fullbleed@=2.5.61`. Save this as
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

- `.reuse_png_streams(true)` can preserve the compressed data in
  [grayscale and palette PNGs](#png-streams) and opaque 8-bit RGB PNGs.
  The resulting PDF bytes and file size can change.
- `.trusted_jpeg_passthrough(true)` skips JPEG entropy validation. Use it
  only if **every JPEG** has already been validated upstream. Leave it off
  for uploads and other untrusted files. The default already preserves
  the original JPEG stream.

## Keep PNG logos and scans compressed in Rust { #png-streams }

A palette PNG stores a small color table and a grid of numbers that point into
it. A transparent logo can also assign opacity to each color. Fullbleed 2.5.61
can keep that grid compressed in the PDF and write a separate mask for the
opacity. A grayscale scan can keep its single channel too.

[Download the Rust comparison](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.61/fullbleed-2.5.61-png-comparison.zip){ .md-button .md-button--primary }

Extract the ZIP and run `cargo run --release` in the folder with `Cargo.toml`.
The first run compiles the project. To compare your own PNGs, run the
following command with your filenames.

```sh
cargo run --release -- --png logo.png scan.png
```

Open the two PDFs for each file in `output/`. The `.0.pdf` file uses the
default settings and `.1.pdf` enables reuse.

To use the setting in your own project, run `cargo add fullbleed@2.5.61` and
build the renderer with this option.

```rust
let engine = fullbleed::FullBleed::builder()
    .reuse_png_streams(true)
    .build()?;
```

The renderer checks the PNG chunks and scanlines before embedding the data.
This works for uncropped, non-interlaced 1-, 2-, 4- and 8-bit palette and
grayscale images, plus 8-bit RGB. Images with their own alpha channel, RGB or
grayscale color keys, 16-bit samples, interlacing or source crops still use
the normal pixel decoder.

### What changed in the sample PDFs

The [2.5 branch test](https://github.com/fullbleed-engine/fullbleed-official/pull/262)
renders one generated 1024 × 768 image per page. These are median times for
15 runs per setting on Ubuntu in WSL, after one warm-up per setting.

| Sample | Default | Reuse |
| --- | ---: | ---: |
| Grayscale, 8-bit | 67.1 ms | 14.7 ms |
| Palette, 256 colors | 61.1 ms | 13.4 ms |
| Palette, 29 colors with transparency | 76.0 ms | 35.1 ms |

For the transparent sample, the PDF shrank from 77,480 to 40,153 bytes.
These images use repeating patterns. The benefit depends on image content
and compression settings, and reuse can produce a larger file. The ZIP
contains the original fixtures, Windows and Linux timings and an optional
check that renders both versions in Fullbleed, MuPDF and PDFium.

### Compare PNG rendering across two builds { #png-comparison }

A screenshot can have an alpha channel even if every pixel is opaque.
Fullbleed still decodes those pixels. To see how much decoding affects
your documents, compare two versions on your own PNGs.

[Download the source comparison and raw results](../assets/png-render-check/project.zip){ .md-button }

Use Python 3.10 or later and a Rust toolchain with Cargo. Extract the ZIP
and follow `RUN.md` to get the two source checkouts. The default command
renders three example images and five generated PNGs. To use your own files,
add `--png` and their paths.

```sh
python compare_png.py before after --png logo.png screenshot.png
```

The program builds both versions and prints the median render time for
each image with stream reuse off and on. It checks that each setting
produces identical PDF bytes across both builds. Inspect the PDFs in
`png-results/before/` and `png-results/after/`. Use `--output another-folder`
for a second run. The output includes HTML copies of your images.

The [2.5 comparison](https://github.com/fullbleed-engine/fullbleed-official/pull/268)
uses the published 2.5.61 source and a later decoder patch. The
[development comparison](https://github.com/fullbleed-engine/fullbleed-official/pull/267)
tests the same change on the development branch.

| Generated 1024 × 768 PNG | 2.5.61 | Patched 2.5 source |
| --- | ---: | ---: |
| Opaque RGBA | 233 ms | 153 ms |
| RGBA with transparency | 407 ms | 273 ms |
| High-detail RGBA | 1,478 ms | 1,130 ms |

Each entry is the median of 16 timed renders on one Windows x64 computer
with Rust 1.97.0, release builds and default settings. Each PDF contains
one image. The timer excludes setup and file writes. The corresponding
PDFs matched byte for byte. Results depend on the images and hardware.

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
