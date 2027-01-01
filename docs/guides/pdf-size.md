---
title: Smaller PDFs with searchable text
description: Compare PDF size, text and rendered pages before and after glyph compression in Fullbleed 2.5.70. Download the invoice, bank statement and menu with the checks.
---

# Smaller PDFs with searchable text

How much space does bold text take in a PDF? When a font lacks a bold face,
Fullbleed can draw a heavier version of each letter. In 2.5.70, it
compresses those drawing commands while keeping the text searchable.

We printed each document with 2.5.69 and then 2.5.70, using identical
inputs on Windows with Python 3.11. The sizes below include the whole
PDF. Follow a document link to see its source.

| Document | PDF bytes | Savings |
| --- | ---: | ---: |
| [Acme invoice](https://github.com/fullbleed-engine/fullbleed-official/tree/v2.5.70/examples/acme_invoice) | 97,746 → 74,056 | 24.2% |
| [Bank statement](https://github.com/fullbleed-engine/fullbleed-official/tree/v2.5.70/examples/bank_statement) | 38,635 → 33,363 | 13.6% |
| [Coastal menu](https://github.com/fullbleed-engine/fullbleed-official/tree/v2.5.70/examples/coastal_menu) | 48,495 → 38,639 | 20.3% |

[Download all six PDFs and the checks](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.70/fullbleed-2.5.70-size-comparison.zip){ .md-button .md-button--primary }

[Read the verification results](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.70/verification.json) ·
[Install 2.5.70](../getting-started/installation.md#wheel-index)

## Check what changed

Extract the ZIP and open the two invoices. Search for the same line in
each one, then zoom in on a bold heading. To compare every page, use a
fresh Python 3.11 environment and run the following inside the unzipped folder.

```sh
python -m pip install --only-binary=:all: pypdf==6.19.0 pypdfium2==5.14.0 Pillow==12.3.0
python verify.py
```

The script checks the file hashes, decompresses every PDF stream and
compares extracted text in two readers. It also compares the pixels from
each pair of pages rendered with PDFium at 144 dpi. The decoded streams,
text and page images matched in all three pairs. The PDF hashes changed.

## Try a three-page PDF

[Download the HTML](../assets/route-sheet/north-loop.html){ download="north-loop.html" } ·
[Open the finished PDF](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.70/north-loop.pdf)

These delivery slips went from **102,874 to 77,802 bytes** with the same
HTML, CSS and bundled Inter font. The three page previews matched at 144 dpi.

[![Hill Market delivery slip with a bold stop name, six trays of cherry tomatoes and an italic note](../assets/route-sheet/hill-market.png)](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.70/north-loop.pdf)

In the folder where you saved `north-loop.html`, run these commands.

```sh
python -m pip install -i https://docs.fullbleed.dev/simple fullbleed==2.5.70
fullbleed render --html north-loop.html --asset "@inter" --out north-loop.pdf
```

Change `09:30` to `10:15` and run the second command again. Only Hill
Market on page two should change.

## What affects file size?

When you upgrade, render the original input again. There is no new option to enable.
A document that [synthesizes bold](../engine/font-registration.md#check-for-synthetic-bold)
can include a drawing program for each distinct bold glyph. Compression
saves space in those programs. Documents that use a separate bold face,
repeat only a few characters or consist mostly of images can see little
change.

Check page breaks as well as file size. In 2.5.70, `<em>` and other
emphasis elements request italics automatically. An `<address>` also
starts a block. The [delivery slips](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.70/fullbleed-2.5.70-delivery-slips.zip) use the new
defaults and a floated time beside each stop name.

## Earlier work on embedded fonts

The following measurements come from a separate comparison of 2.5.6 and
2.5.7. The templates and font settings have changed since then.

Fullbleed 2.5.7 trimmed unused metadata from embedded TrueType fonts.

[Node.js package
0.1.4](https://github.com/fullbleed-engine/fullbleed-node/releases/tag/v0.1.4) used this engine too, with separately
verified examples using its bundled fonts. [FullBleed.DotNet 0.1.3](https://github.com/fullbleed-engine/fullbleed-dotnet/releases/tag/v0.1.3)
also pinned engine 2.5.7. Its release checks cover styled invoices, Unicode text,
and compiled fixed and reflow records through the native C# API.
For current releases, use the [Node](../getting-started/node.md) and
[.NET](../getting-started/dotnet.md) guides. Newer releases also correct
[font-family selection](../engine/font-registration.md). The measurements below retain their original versions.

The invoice below went from **52,553 to 12,032 bytes** in the retained
before/after check. Text, page count, and independently rendered pixels matched.

[![Reference invoice after font compaction](../assets/font-subsets/invoice.png)](../assets/font-subsets/after/invoice.pdf)

[Open the 2.5.6 invoice](../assets/font-subsets/before/invoice.pdf) ·
[Open the 2.5.7 invoice](../assets/font-subsets/after/invoice.pdf)

### What changed

A PDF embeds a font program so its text can be drawn consistently. Earlier
Fullbleed subsets removed unused outlines but kept large character maps,
PostScript glyph-name tables, and metrics for unused glyphs.

This release compacts those tables within the original glyph-ID namespace.
Retained outlines, instructions, composite components, advances, and font
notices stay intact. The horizontal-header extrema are recalculated for the
subset. Fullbleed compacts character-map formats 4 and 12. Other formats keep their
original data, and a rewrite that would increase size uses the source map.

There is no new rendering option or runtime dependency. PDF bytes and hashes
change, so review saved document baselines when upgrading.

### Before and after

These are whole-PDF file sizes for fixed synthetic inputs on one Windows host.
They are separate from the historical [October 5 three-renderer comparison](renderer-comparison-20261005.md).

| Document | Fullbleed 2.5.6 | Fullbleed 2.5.7 |
| --- | ---: | ---: |
| Shared invoice | 52,553 bytes | 12,032 bytes |
| Shared 100-row ledger | 57,559 bytes | 16,890 bytes |
| Shared three-page report | 57,957 bytes | 17,469 bytes |
| Acme invoice golden | 133,691 bytes | 93,250 bytes |
| Bank statement golden | 59,765 bytes | 19,365 bytes |
| Coastal menu golden | 3,736 bytes | 3,736 bytes |

Savings depend on the document's fonts and other content. The menu uses
Standard 14 fonts and has no embedded TrueType subset to compact. These sizes
do not establish rendering speed, service throughput, or a general size ranking
against other PDF engines.

### Check the evidence

The verification covers the three shared documents plus variable, static,
mathematical, symbol, non-BMP, and unshaped text fixtures. It compares installed
2.5.6 and 2.5.7 packages with identical HTML/CSS, fonts, and a fixed document
timestamp. Two independent PDF readers check extracted text. PDFium and
Fullbleed previews are compared with the baseline, and FontTools checks the
embedded glyph programs and metrics. The three existing golden documents are
checked separately.

- [Download the before/after PDFs, previews, and raw verification](../assets/font-subsets/evidence.zip).
- [Read the verification summary](../assets/font-subsets/verification.json) and [download checksums](../assets/font-subsets/manifest.json).
- [Run the installed-package font check](https://github.com/fullbleed-engine/fullbleed-official/blob/v2.5.7/tools/smoke_font_subsets.py) or follow the [release runbook](https://github.com/fullbleed-engine/fullbleed-official/blob/v2.5.7/docs/release/2.5.7-runbook.md).

The checks retain their source, versions, and outputs. They establish behavior
for these fixtures; standards conformance and printer compatibility need their
own applicable validation.
