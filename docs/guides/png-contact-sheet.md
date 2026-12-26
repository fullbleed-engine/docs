---
title: Create a PDF contact sheet from a folder of PNGs in Python
description: Print six images per A4 page with file names and pixel dimensions. Download the Python project and edit the HTML and CSS. Keep transparency and original resolution.
---

# Print a PNG contact sheet with Python

Send a client one numbered PDF so they can pick illustrations by number.
This example prints six images per A4 page. It fits each image inside its
frame, keeps transparent areas and adds a caption with the original dimensions.

[Download the project](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.63/fullbleed-2.5.63-contact-sheet.zip){ .md-button .md-button--primary }
[Open the PDF](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.63/fullbleed-2.5.63-contact-sheet.pdf){ .md-button }

[![Six landscape illustrations in two columns with numbered captions. The peaks show the pale paper through a transparent sky.](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.63/fullbleed-2.5.63-contact-sheet.png){ width="480" }](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.63/fullbleed-2.5.63-contact-sheet.pdf)

## Print the sample

Extract the ZIP and open a terminal in the folder containing `render.py`.
In a fresh [Python environment](../getting-started/installation.md#python-stable), run

```sh
python -m pip install -i https://docs.fullbleed.dev/simple fullbleed==2.5.63
python render.py --preview
```

Open `contact-sheet.pdf` to print or `contact-sheet-previews/page-01.png`
to check the layout. The project includes the six sample images. Fullbleed
supplies the Inter typeface. Once installed, it runs offline.

## Use your own images

Replace `my images` with a folder of PNG files. The command replaces
`proofs.pdf` if it already exists.

```sh
python render.py "my images" --output proofs.pdf --preview
```

The script sorts files by name, ignoring case, and reads just that folder.
Prefix names with `01-`, `02-` and so on to control the order. With 13 images,
you get two full pages and a third with image 13. Use a new output name to
keep preview folders separate. Long names are shortened in the caption.

The PDF embeds images at their original resolution. Share it only with people
who can have those pixels. Large batches can use substantial memory. For
smaller files or a mix of JPEG and PNG, try the
[browser photo editor](photos-to-pdf.md).

## Adapt the design

- Change the title and footer in `page.html`. Keep `$rows` where you want
  the grid and `$page` and `$total` in the page counter.
- Change `.frame` in `print.css` to check a logo against another color.
  Try `background: #233d73` and look at the sky in `peaks.png`.
- Set `BOX_WIDTH` and `BOX_HEIGHT` in `render.py` to the frame dimensions
  in points if you resize the frames. The smaller scale factor keeps the
  whole image visible.

```python
scale = min(BOX_WIDTH / w, BOX_HEIGHT / h)
```

For a 1200 × 800 image, the 155 pt frame height limits the scale. The image
prints at 232.5 × 155 pt and the remaining space is split between the sides.
For a closer look at edges, [print a logo on two backgrounds](photos-to-pdf.md#logo-proof).

## Measure a large image

Fullbleed 2.5.63 compresses large image streams one block at a time per worker.
To measure the impact on your machine, run `python measure.py` from the ZIP.
It creates one 4096 × 3072 noise image in a temporary directory and prints the
PDF checksum and process peak memory for one and four threads. Allow about
600 MiB of memory and 150 MiB of temporary space.

Run the same script in separate environments with 2.5.62 and 2.5.63 on
the same machine. Compare checksums as well as memory. The
[Windows measurements and wheel details](https://github.com/fullbleed-engine/fullbleed-official/releases/tag/v2.5.63)
apply to that synthetic input. The six illustrations compress easily and
may show little difference.
