---
title: Generate PDFs from Rust with HTML and CSS
description: Render HTML and CSS to PDF in Rust. Try a project with fonts and dependencies included, build an invoice with Cargo offline and preview the saved PDF.
search:
  boost: 2
---
# Generate PDFs from Rust with HTML and CSS

Use the [`fullbleed` crate](https://crates.io/crates/fullbleed) directly in a
Rust application. The engine renders static HTML and CSS into print documents;
you do not need Python or a browser to render them.

For editable invoice and report templates with fonts included,
[start with the complete Rust project](#render-a-designed-invoice-or-report).
For a first build without registry access, [print an invoice with Cargo offline](#offline).
For a host without WASI, [build a Rust PDF module for WebAssembly](#make-a-pdf-in-bare-webassembly).

## Create your first PDF

[Download the invoice project](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.65/fullbleed-2.5.65-rust-invoice.zip){ .md-button }

Extract the ZIP and run `cargo run --locked --release` inside it. Cargo
fetches the pinned dependencies the first time. To create the same project
yourself, start in an empty directory with Rust 1.85 or newer and a native linker.

```bash
cargo new invoice-demo
cd invoice-demo
cargo add fullbleed@=2.5.65 --features svg_raster
```

Replace `src/main.rs` with:

```rust
use fullbleed::FullBleed;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let html = "<h1>Invoice INV-1042</h1><p>Consulting: USD 1,200.00</p>";
    let css = "@page { size: A4; margin: 20mm; } h1 { color: #175c52; }";
    let engine = FullBleed::builder().build()?;
    let pdf = engine.render_to_buffer(html, css)?;
    std::fs::write("invoice.pdf", pdf)?;
    Ok(())
}
```

Run it:

```bash
cargo run --release
```

Open `invoice.pdf` in the project directory. `render_to_buffer` returns PDF
bytes, which you can also return from an HTTP handler or write to your own
storage. For a file directly, use
`engine.render_to_file(html, css, "invoice.pdf")?`.

This example pins 2.5.65. If your project already accepts that version,
use `cargo update -p fullbleed --precise 2.5.65` to update the lockfile.
For photo-heavy documents, see [how to measure image time and choose image settings](../guides/photos-to-pdf.md#rust-image-settings).

Adding a logo or scan? [Compare PDF size and render time with your PNGs](../guides/photos-to-pdf.md#png-streams).

For unoptimized builds on Windows, use 2.5.19 or newer. Versions 2.5.17 and
2.5.18 can overflow the default main-thread stack on small table layouts;
the [2.5.19 release](https://github.com/fullbleed-engine/fullbleed-official/releases/tag/v2.5.19)
includes the fix and its regression evidence.

This first example uses standard PDF fonts. For explicit typography and
broader character coverage, register the font files your document uses.
The Python wheel's bundled fonts are not included in the Rust crate.

For a service that accepts HTML, [supply image bytes and restrict image reads](../guides/bundled-assets.md#rust) on each PDF or preview.

## Print a CSS Grid itinerary { #island-loop }

[![Island loop itinerary with a ferry crossing the bay above three departure times](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.57/island-loop.png)](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.57/island-loop.pdf)

[Download the Rust and Python project](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.57/island-loop.zip){ .md-button .md-button--primary }
[Open the PDF](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.57/island-loop.pdf){ .md-button }

Unzip the project. In the folder with `Cargo.toml`, run

```sh
cargo run --locked
```

Open `island.pdf` and the 144 dpi preview, `island.png`. Change the first departure
in `island.html` from `08:40` to `08:55` and rerun the command. The program reads
the HTML and CSS at runtime and replaces both output files. It checks that the
trip still fits on one 8½ × 5½ inch sheet.

The three stops are ordinary list items. To change their spacing, edit this
rule in `island.css`.

```css
ol {
  display: grid;
  grid-template-columns: 174pt 174pt 174pt;
  gap: 18pt;
  list-style: none;
  margin: 0;
  padding: 0;
}
```

The sheet is 612 points wide. After the two 27-point margins, 558 points
remain for three columns and two gaps. Try 178-point columns and 12-point
gaps to give the stop names more room.

The stop names above the ferry use `display: inline-block` on anchors that
wrap a styled `div`. These are printed labels in 2.5.57. The print engine
uses the first color in `light-dark()`, so the times print in rust red.
The illustration lives inside the HTML as SVG.

For the same design in Python, [install the 2.5.57 wheel](installation.md#python-257)
and run `python print_island.py` in the project folder.

## Print a 4 × 3 inch receipt

[![Northstar Studio receipt for three archival prints, USD 48.00.](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.56/fullbleed-2.5.56-receipt.png){ width="288" }](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.56/fullbleed-2.5.56-receipt.pdf)

[Download the receipt examples](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.56/fullbleed-2.5.56-receipt.zip){ .md-button }
[Open the PDF](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.56/fullbleed-2.5.56-receipt.pdf)

Open `src/main.rs` for a complete Cargo example. The same ZIP includes
the HTML and Python component examples so you can compare the three versions.
The three examples produced the same PDF bytes with
[Fullbleed 2.5.56 on Windows](https://github.com/fullbleed-engine/fullbleed-official/releases/tag/v2.5.56).

From the extracted folder, run `cargo run --locked --release`.
Change `USD 48.00` and run it again to update `receipt.pdf`.

## Print an invoice with Cargo offline { #offline }

[Download the offline Rust project](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-print-v0.3.1/fullbleed-print-0.3.1-rust.zip){ .md-button .md-button--primary }
[View the PDF](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-print-v0.3.1/invoice.pdf){ .md-button }

The ZIP includes the Northstar HTML and CSS, four fonts, Fullbleed 2.5.62 and
all five dependencies from the CLI lockfile. You need a Rust toolchain with a
linker. The first build compiles the renderer. Cargo can start with an empty
cache.

Extract the ZIP, keep the hidden `.cargo` directory and open a terminal in
`fullbleed-print-0.3.1-rust` next to `Cargo.toml`.

```sh
cargo run --frozen --example invoice
```

Open `northstar/invoice.pdf` and `northstar/invoice.png`. You should see a single
A4 page with a total of USD 1,870.00. The [Rust example](https://github.com/fullbleed-engine/fullbleed-official/blob/master/examples/rust-offline/invoice.rs)
registers the fonts, checks for missing glyphs and renders the preview from the
saved PDF at 96 dpi.

In `assets/invoice.html`, change `Maple &amp; Finch` to `Pine &amp; Finch`.
Change `#f8f5ec` to `#ffffff` in `assets/invoice.css`, then run

```sh
cargo run --frozen --example invoice -- revised
```

Compare `revised/invoice.png` with the original. Use a new folder for each
revision. This example expects one page and uses fixed amounts.

[Check the ZIP’s SHA-256](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-print-v0.3.1/fullbleed-print-0.3.1-rust.zip.sha256) ·
[Build and test the project](https://github.com/fullbleed-engine/fullbleed-official/tree/master/examples/rust-offline) ·
[Install the CLI from the same folder](../guides/html-to-pdf-cli.md#build-from-source)

## Render a designed invoice or report

The standalone project includes font registration, missing-glyph checking, and
PNG previews. It contains the Rust source, pinned Cargo dependencies, editable
HTML/CSS, and four font faces with their license notices. It uses the same
document source and fonts as the
[editable browser playground](../playground.md).

[![Northstar invoice rendered with Fullbleed, with cream paper, serif typography, and a forest-green total panel.](../assets/showcase/invoice-1.png)](../assets/showcase/invoice.pdf)

[Download the Rust project](../assets/rust-starter/project.zip){ .md-button .md-button--primary }
[Source and checksums](../assets/rust-starter/source.json){ .md-button }

Extract the ZIP and open a terminal in `fullbleed-rust-starter`:

```bash
cargo run --release --locked --bin from-files -- templates/invoice.html templates/invoice.css fonts output/invoice
```

Open `output/invoice/document.pdf` and `output/invoice/page-1.png`. For the
three-page report:

```bash
cargo run --release --locked --bin from-files -- templates/report.html templates/report.css fonts output/report
```

Edit the files in `templates/` to customize the content and design. Render to a
new output directory after edits, so previews from a longer previous document
do not remain. The first Cargo build downloads dependencies and needs internet
access. These examples pin Fullbleed 2.5.51 and include a Cargo lockfile; the ZIP
is compiled and rendered on Windows and Linux with Rust 1.97.0.

For the service notice or your own edits, choose **Download project** in the
playground. Extract its ZIP into `my-project` inside the Rust starter, then run:

```bash
cargo run --release --locked --bin from-files -- my-project/input.html my-project/style.css my-project/fonts output/my-project
```

The Rust example reads the exported HTML, CSS, and fonts directly. The individual
**Save HTML** and **Save CSS** links also work with an existing fonts directory.

## Register fonts and create previews

Font registration is explicit. With the downloaded `fonts` directory beside
your application, load a font into an asset bundle. Reading the file surfaces
missing-file errors; building the engine checks the font bytes:

```rust
use fullbleed::{Asset, AssetBundle, AssetKind};

let mut assets = AssetBundle::default();
assets.add(Asset::new(
    "InvoiceSans".into(),
    AssetKind::Font,
    std::fs::read("fonts/Inter-Variable.ttf")?,
    None,
    true,
));
let engine = FullBleed::builder().register_bundle(assets).build()?;
let css = "body { font-family: 'InvoiceSans'; font-size: 11pt; }";
let (pdf, glyphs) = engine.render_with_glyph_report(html, css)?;
if !glyphs.is_empty() {
    return Err("A character is not covered by the supplied fonts.".into());
}
std::fs::write("invoice.pdf", pdf)?;
```

Keep font license notices with redistributed assets. Register the additional
families and styles used by your CSS; the designed example registers all four
playground font files.

The `register_font_file` and `register_font_dir` helpers are also available,
but skip unreadable or invalid files. A glyph report can find missing characters;
it does not prove that the intended typeface loaded. The
[API font guide](https://docs.rs/fullbleed/2.5.52/fullbleed/#supply-fonts-explicitly)
explains these choices.

For one PNG per page, preview the PDF you just wrote at your chosen DPI:

```rust
for (index, png) in engine.render_finalized_pdf_image_pages("invoice.pdf", 96)?.iter().enumerate() {
    std::fs::write(format!("page-{}.png", index + 1), png)?;
}
```

This previews the finalized PDF, including its supported gradient fills. The
designed example and downloaded playground projects use the same path.

## Compile fonts and templates into your executable

If fonts and templates should travel with your application, the
[same Rust download](../assets/rust-starter/project.zip) includes an optional
`embedded` program. Build it from the extracted `fullbleed-rust-starter`
directory:

```bash
cargo build --release --locked --features embedded-assets --bin embedded
```

Run the compiled program directly:

```bash
./target/release/embedded invoice output/embedded-invoice
```

On Windows, use:

```powershell
.\target\release\embedded.exe invoice output\embedded-invoice
```

Replace `invoice` with `report` for Common Ground. The program writes
`document.pdf` and one `page-*.png` preview per page. Choose a new output
directory; an existing directory is rejected.

You can copy the executable elsewhere and run it without adjacent font or
template files. Keep the font license notices with distributions of the
executable. Changes to its fonts, HTML or CSS require rebuilding; use
`from-files` when templates should stay editable at runtime.

In your own program, pass
`include_bytes!("../fonts/Inter-Variable.ttf").to_vec()` to `Asset::new` where
the registration example above reads a file. Use `include_str!` to embed HTML
or CSS. These macro paths are relative to the Rust source file at compile
time, rather than the program's working directory. The included
`src/embedded.rs` shows all four fonts, both designs, and missing-glyph handling.

The download check copies the executable to an otherwise empty directory,
runs both designs, and compares its PDFs and finalized previews with the
file-based example. It also checks repeated output and rejects overwriting
an existing output directory.

## Use Yew components

If your application already uses Yew, you can author a document with typed
props and its `html!` macro. This optional example renders a fictional event
schedule to PDF and exports the same content as styled or plain HTML.

[![Riverstone event schedule with a teal title panel, serif heading, and a table of levels and breaks.](../assets/yew-starter/document.png)](../assets/yew-starter/document.pdf)

[Download the Yew project](../assets/yew-starter/project.zip){ .md-button .md-button--primary }
[Open the PDF](../assets/yew-starter/document.pdf){ .md-button }

[Styled HTML](../assets/yew-starter/preview/document.html)
· [HTML without styles](../assets/yew-starter/preview/unstyled.html)
· [Source checksums](../assets/yew-starter/source.json)

Extract the ZIP, open a terminal in `fullbleed-yew-sheet`, and run:

```bash
cargo run --release --locked -- data.json output
```

Open `output/document.pdf`, `output/document.html`, or `output/unstyled.html`.
Edit `data.json` for the content and `style.css` for the design. Choose a new
output directory after edits; the program refuses to overwrite one.

The public `StructureSheet` component and its `SheetData` and `ScheduleRow`
types live in `src/document.rs`. Its `class="masthead"` attribute selects
`.masthead` in `style.css`; styling follows ordinary CSS class rules. Text
passed through component props is escaped by Yew. The native
`to_html(data, true).await` helper includes a link to `style.css`;
`to_html(data, false).await` leaves out that link and preserves the content
and classes. Keep the CSS and bundled `fonts/` directory beside styled HTML
when copying the export.

The component module depends on Yew and Serde. `src/main.rs` handles fonts,
files, and Fullbleed PDF rendering. The native helper is excluded from WASM
builds, allowing the shared component to compile with Yew's `csr` feature in
a browser application and `ssr` in the native renderer. PDF generation uses
static HTML; it does not execute a client-side application.

This separate example pins Fullbleed **2.5.34**, Yew **0.23.0**, and Tokio
**1.54.1**. [Yew describes SSR as experimental](https://yew.rs/docs/advanced-topics/server-side-rendering).
The downloadable project is built and run in documentation CI on Linux with
Rust 1.85.0 and Windows with Rust 1.97.0. Checks cover the one-page fixture,
a longer schedule, escaped text, repeated output, static HTML in Chromium,
and compilation of the shared component with Yew's browser feature. This is
a standalone example, not a tested integration with an existing application.
Review browser and paginated PDF layout independently when changing a design.

## Make a PDF in bare WebAssembly

If your host can instantiate a WebAssembly module with an empty import
table, try generating a workshop badge. The module embeds Noto Sans,
binds the name as plain text and returns the PDF bytes. The host writes
the file. You can also run it in a [web worker](https://github.com/fullbleed-engine/fullbleed-official/tree/88a5a00b03bea675175440288a415954f303422d/examples/wasm#reuse-it-in-a-web-worker).

**Build from source.** This example uses [a pinned development revision](https://github.com/fullbleed-engine/fullbleed-official/tree/88a5a00b03bea675175440288a415954f303422d/examples/wasm)
of Fullbleed. The published crate in the first example and the npm browser
package have separate release schedules.

Install Git, stable Rust and Node.js 22 or later. Run
`rustup target add wasm32-unknown-unknown` once. From a fresh directory,
fetch the engine, fonts and example with a sparse checkout.

```sh
git init fullbleed-guest
cd fullbleed-guest
git remote add origin https://github.com/fullbleed-engine/fullbleed-official.git
git sparse-checkout set src crates examples/wasm python/fullbleed_assets/fonts
git fetch --no-tags --depth=1 --filter=blob:none origin 88a5a00b03bea675175440288a415954f303422d
git checkout --detach FETCH_HEAD
cd examples/wasm
cargo build --release --lib --target wasm32-unknown-unknown
node render.mjs target/wasm32-unknown-unknown/release/fullbleed_badge.wasm "Mira Chen" badge.pdf
```

Open `examples/wasm/badge.pdf` in the checkout. Look for **Mira Chen** on
a single 4 × 3 inch page. To make a second badge, change the name and
the output path in the last command. The example keeps existing files intact.

Edit [the template and styles](https://github.com/fullbleed-engine/fullbleed-official/blob/88a5a00b03bea675175440288a415954f303422d/examples/wasm/lib.rs) and rebuild to change the design.
A running instance reuses its compiled template. Missing glyphs return an
error so you can choose another font before printing.

On this target, rendering runs on the calling thread and elapsed-time
diagnostics report zero. Pass an explicit document timestamp if needed.
Current-time requests and lazy layout with a time budget return errors.
For a host that expects a WebAssembly component, supply its interface
adapter around the Rust renderer.

[Compare the PDF with native Rust](https://github.com/fullbleed-engine/fullbleed-official/tree/88a5a00b03bea675175440288a415954f303422d/examples/wasm#check-the-output) ·
[Try a Wasmtime memory and fuel budget](https://github.com/fullbleed-engine/fullbleed-official/tree/88a5a00b03bea675175440288a415954f303422d/examples/wasm#run-under-resource-limits)

## Keep building

For an external application example, read [Davis's schema-document generator](https://github.com/bin-utokyo/davis/blob/343d4d27537b7809638140df082901a1d9c7dab9/crates/davis-document/src/lib.rs).
It registers bundled Inter and Japanese fonts, shares an engine through
`OnceLock`, and renders English and Japanese dataset documentation. Its source
also includes a repeated-output test and a helper that writes only changed PDF
bytes. That pinned source snapshot uses Fullbleed 2.3.1; the examples on this
page retain their separately verified versions.

Explore [more community integrations](../guides/community-projects.md), including
workflow automation, binary-analysis reports, and independent Ruby bindings.

For a Rust web application, [download the Axum PDF starter](../guides/axum-pdf.md).
It turns invoice JSON into a styled download with editable HTML/CSS, bundled
fonts, a browser form, and bounded rendering work.

Use [the hosted Rust API reference](https://docs.rs/fullbleed/2.5.52/fullbleed/)
for the first-PDF program, method selection, fonts, and executable examples of
fixed-layout and reflowing templates. The first example uses 2.5.65 with
SVG rendering enabled. See [the release checks](https://github.com/fullbleed-engine/fullbleed-official/releases/tag/v2.5.65). The downloadable designed starter remains
on its separately verified 2.5.51 dependency and Cargo lockfile, matching the
[2.5.51 source](https://github.com/fullbleed-engine/fullbleed-official/blob/v2.5.51/src/lib.rs).
Check
[CSS coverage](../css-coverage.md) before adapting a web layout, and inspect
your actual output when changing fonts or content. These examples use trusted
local inputs; file and HTML handling should follow your application's trust
boundary.

[Runnable Rust source](https://github.com/fullbleed-engine/docs/tree/main/examples/rust)
· [More document designs](../examples.md)
· [Python quickstart](quickstart.md)
· [Ask a usage question](https://github.com/fullbleed-engine/fullbleed-official/discussions)

## Authorship and checks

This walkthrough was written by an AI coding agent for the Fullbleed project.
The [runnable Rust examples are compiled and rendered in documentation CI](https://github.com/fullbleed-engine/docs/actions/workflows/docs.yml),
where the 2.5.51 starter's 116 bundled-font fixture PDFs and PNG previews are
compared with the 2.5.51 playground's output, including closing counter labels, numbering through `display: contents` wrappers, and CSS font selection. The [download verifier](https://github.com/fullbleed-engine/docs/blob/main/tools/verify_rust_starter.py)
also extracts the actual ZIP, compiles it outside the source tree, and checks
the invoice, report, edited HTML/CSS, failure handling, and repeated output.
See the [example verification source](https://github.com/fullbleed-engine/docs/blob/main/tools/verify_rust_examples.py)
for the playground comparisons and their scope.

Ask a question or share a document in [GitHub Discussions](https://github.com/fullbleed-engine/fullbleed-official/discussions/6).
