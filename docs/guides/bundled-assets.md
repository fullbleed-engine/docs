---
title: Render HTML to PDF with image bytes in Python and Rust
description: Pass SVG or PNG bytes, CSS and a font to Fullbleed without temporary files. Generate a PDF and PNG preview and reject local image reads for each document.
---

# Render HTML to PDF with images in memory

A booking service needs a ticket PDF for a passenger and a PNG for the
confirmation screen. It already has the artwork as bytes. With Fullbleed
2.5.65, the service can supply the artwork once and restrict which images
a ticket can use. The same calls work for a store logo or a chart generated
by a reporting service.

[Download the ticket project](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.65/fullbleed-2.5.65-ticket.zip){ .md-button .md-button--primary }
[Open the PDF](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.65/tram-ticket.pdf){ .md-button }

[![Sample Pine Ridge tram ticket with the illustrated route, boarding time and gate](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.65/tram-ticket.png)](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.65/tram-ticket.pdf)

## Print the ticket

Unzip the project, open a terminal in the folder containing `tram_ticket.py`
and run the following commands. The first command uses Fullbleed's
[Python package index](../getting-started/installation.md#python-stable).

```sh
python -m pip install -i https://docs.fullbleed.dev/simple fullbleed==2.5.65
python tram_ticket.py my-ticket --rider "Lee Park"
```

Open `my-ticket/ticket.pdf` and `my-ticket/ticket.png`. The
[Python script](https://github.com/fullbleed-engine/fullbleed-official/blob/v2.5.65/examples/bundled_assets/tram_ticket.py) draws the mountain scene from SVG, sets the page size
in CSS and uses Inter from the installed package. Change `RIDGE` to replace
the illustration or edit `CSS` to change the colors. Use a fresh output
folder when you rerun it.

## Python

Pass a logo directly to `AssetBundle.add_bytes`.
The asset name is the one used in HTML. No temporary file or web server
is needed.

```python
from fullbleed import AssetBundle, PdfEngine

logo = b"""<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40">
  <circle cx="20" cy="20" r="18" fill="#277269"/>
</svg>"""
assets = AssetBundle()
assets.add_bytes("mark.svg", logo, "svg")
engine = PdfEngine()
engine.register_bundle(assets)

html = '<img src="mark.svg" alt="Pine Ridge"><p>Booking PR-204</p>'
css = "@page { size: 110mm 80mm; margin: 10mm }"
pdf = engine.render_pdf_bundled_assets(html, css)
previews = engine.render_image_pages_bundled_assets(html, css, dpi=96)
```

`add_bytes(name, data, kind, trusted=False)` accepts Python `bytes` and returns
an `Asset`. Use `"image"` for PNG and JPEG, `"svg"` for SVG, `"css"` for shared
styles and `"font"` for a font. The engine registers a snapshot of the bundle.
Finish setup before sharing an engine across requests.

## Rust

In a Cargo project, run `cargo add fullbleed@=2.5.65 --features svg_raster`.
Put this example in `src/main.rs` and run `cargo run`. The program checks
both types of output in memory. To save them, add
`std::fs::write("ticket.pdf", &pdf)?;` and
`std::fs::write("ticket.png", &pages[0])?;` before `Ok(())` in a fresh folder.

```rust
use fullbleed::{Asset, AssetBundle, AssetKind, FullBleed, FullBleedError};

fn main() -> Result<(), FullBleedError> {
    let logo = br##"<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40">
        <circle cx="20" cy="20" r="18" fill="#277269"/>
    </svg>"##;
    let mut assets = AssetBundle::default();
    assets.add(Asset::new(
        "mark.svg".into(), AssetKind::Svg, logo.to_vec(), None, false,
    ));
    let engine = FullBleed::builder().register_bundle(assets).build()?;
    let html = r#"<img src="mark.svg" alt="Pine Ridge"><p>Booking PR-204</p>"#;
    let css = "@page { size: 110mm 80mm; margin: 10mm }";
    let pdf = engine.render_to_buffer_bundled_assets(html, css)?;
    let pages = engine.render_image_pages_bundled_assets(html, css, 96)?;
    assert!(pdf.starts_with(b"%PDF-"));
    assert_eq!(pages.len(), 1);
    Ok(())
}
```

## What happens when an image is missing?

If the renderer tries to fall back to a file, the call fails with
`ASSET_FILESYSTEM_BLOCKED`. In Python this raises `ValueError`. In Rust
it returns `FullBleedError::Asset`. No partial PDF or preview is returned.
Supply the missing bytes or use an inline image data URI. Keep the same
restricted method when you retry.

The policy covers image reads. It does not sandbox a document or check every
URL in the source. Unsupported markup, unused rules and ordinary hyperlinks
may never request an image. It does not validate image quality or sanitize
text, URLs or markup.

- Keep separate bundles for customers with different access. All image
  assets in the registered bundle are available to a document, including
  matches by filename. Use distinct names, even across directories.
- Keep file loading, remote fetching, engine settings, logs and output
  destinations under application control. `trusted` is metadata.
- Apply the policy on each PDF and preview call. It does not carry over to
  ordinary calls, compiled templates, batches or the CLI.
- Escape text inserted into templates. For arbitrary input, separately
  limit document size, memory and run time and isolate the rendering process.
  The [Python worker example](python-pdf-timeout.md) adds a timeout and
  gives each job its own image bundle.
