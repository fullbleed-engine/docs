# Fonts and assets

Keep document assets explicit and local so each render uses the same inputs. The project scaffold vendors Inter, Bootstrap CSS, and Bootstrap SVG icons, together with their license notices and an asset lockfile.

```bash
python -m fullbleed init my-report
python -m fullbleed assets list --json
```

## Register a font

```python
from importlib.resources import files
import fullbleed

font = files("fullbleed_assets").joinpath("fonts/Inter-Variable.ttf")
engine = fullbleed.PdfEngine(font_files=[str(font)])
pdf = engine.render_pdf(
    "<h1>Quarterly statement</h1>",
    "body { font-family: Inter; }",
)
```

Register your own font files or directories through the [Python API](pdf-engine.md#pdfengine). Check that the selected font contains the characters you use. The engine does not require a system-font installation.

Regular and italic faces can share a family name. For exact face mappings and
upgrade guidance, see [Font face selection](font-registration.md).

## Use a bundled font from the CLI

With Fullbleed **2.5.47 or newer**, create a PDF using the Inter font already in
the package:

```bash
python -m fullbleed render --html-str "<h1>Quarterly statement</h1>" --css-str "body { font-family: Inter; }" --asset "@inter" --out statement.pdf
```

`--asset "@inter"` registers the font; `font-family: Inter` selects it in your
stylesheet. This command needs no font download or system-font installation.
Quote `@` references in PowerShell.

Use `python -m fullbleed assets list --json` to discover bundled `render_refs`.
To copy Inter and its complete OFL license into a project, run
`python -m fullbleed assets install inter --vendor vendor`. See the
[CLI reference](../cli/commands.md#use-the-bundled-inter-font) for existing
HTML/CSS templates, versioned references and asset lockfiles.

## Standard 14 native previews

Starting with engine 2.5.11, Fullbleed bundles fixed, OFL-licensed outline
substitutes for the unembedded PDF Standard 14 fonts: Helvetica, Times, Courier,
Symbol, and ZapfDingbats. Native previews can render these fonts without a system
font installation. Explicitly registered and embedded fonts retain precedence.

Check the installed Python runtime before relying on this behavior:

```python
import fullbleed

features = fullbleed.build_features()
print(features.get(
    "bundled_standard_font_previews",
    False,
))
```

The substitutes affect native preview pixels; they preserve the input PDF's font
resources, text, and advances. Review saved preview baselines when upgrading.
For a specific branded appearance in both the PDF and its preview, register your
chosen font files explicitly as shown above. Font-resolution traces report
`bundled_substitute` when the native renderer selects a bundled face.

The [2.5.11 verification evidence](https://github.com/fullbleed-engine/fullbleed-official/releases/tag/v2.5.11)
includes 68 cases with identical preview pixels and PDF bytes on Windows, Linux,
and Linux with system fonts hidden. The [font manifest and coverage limits](https://github.com/fullbleed-engine/fullbleed-official/blob/v2.5.11/src/preview_fonts/README.md)
describe the substitute designs and the unsupported, unencoded Symbol `/apple`
glyph. [Node package 0.3.2](../getting-started/node.md) ships engine 2.5.11 and
includes these substitutes in both its Node and browser entries. Bindings have
separate engine version pins; check the version shipped with your binding.

## Images, SVG, and asset bundles

The [AssetBundle API](pdf-engine.md#assetbundle) provides explicit CSS, font, SVG, and raster asset registration. Use the [canonical reference project](https://github.com/fullbleed-engine/fullbleed-official/tree/v2.4.0/examples/canonical_reference) for complete examples of inline SVG, data URIs, vendored files, and image previews.

For Bootstrap icons, use the bundled SVG assets as demonstrated by the scaffold. An arbitrary web icon font or JavaScript icon loader is not automatically available to the document renderer.

## Size photos for print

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

### Prepare a reusable copy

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

### Measure image time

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

## Inspect what was rendered

Check glyph reports and structured diagnostics, then inspect the finalized PDF preview. The [CLI reference](../cli/commands.md) covers asset installation and render diagnostics.
