---
title: Searchable Hindi PDFs in Python with Devanagari text
description: Create a Hindi and English PDF with a bundled font. Download the Python example and check that copied text matches the original words with pypdf and PDFium.
---

# Print Hindi and English in the same PDF

[Open the programme](../assets/hindi/programme.pdf){ .md-button .md-button--primary }
[Get the Python script](../assets/hindi/programme.py){ .md-button download }

Search the PDF for **मुंबई**. You should land on *Stories from Mumbai*
at 12:30 in Hall 02. Copy the first session title into a text editor
and compare it with **विद्यार्थी कवि सम्मेलन**. Look for the र् in विद्यार्थी.

[![One-page event programme for a fictional Jaipur literature festival with a book at sunrise and three sessions in Hindi and English](../assets/hindi/programme.png){ width="470" }](../assets/hindi/programme.pdf)

## Edit the programme

[Download the editable project](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.72/fullbleed-2.5.72-hindi-programme.zip) and unzip it, or save `programme.py` in an empty directory.
Use Python 3.10 or newer
and the [Fullbleed wheel index](../getting-started/installation.md#wheel-index)
to get the same version as the download.

```sh
python -m pip install -i https://docs.fullbleed.dev/simple fullbleed==2.5.72
python programme.py
```

Edit `SESSIONS` to change the times, titles and halls. Running the script
again replaces `programme.pdf` and `programme.png`. The script draws the
book with inline SVG and uses the Noto Sans file included in the wheel.

## Start with one session

The name `Akshar` connects `bundle.add_file` to the CSS `font` declaration.
Use that same family name for headings and body text. Keep the Hindi in
ordinary Unicode reading order. In `कवि` the short vowel mark `ि` follows
`व` in the input, even though it prints to its left.

Save this shorter example as `session.py` in UTF-8 and run `python session.py`.

```python
from importlib.resources import files
from pathlib import Path

from fullbleed import AssetBundle, AssetKind, PdfEngine

bundle = AssetBundle()
font = files("fullbleed_assets").joinpath("fonts/NotoSans-Regular.ttf")
bundle.add_file(str(font), AssetKind.Font, name="Akshar")

engine = PdfEngine(document_lang="hi-IN")
engine.register_bundle(bundle)
html = """
<h1>किताबें और कविता</h1>
<p>15:00 · कवि से बातचीत</p>
<p lang="en">Meet the poet · Hall 03</p>
"""
css = """
@page { size: 300pt 142pt; margin: 18pt }
body { font: 14pt/21pt Akshar; color: #342556 }
h1 { font: 22pt/30pt Akshar; color: #b33822 }
"""
Path("session.pdf").write_bytes(engine.render_pdf(html, css))
```

## Check what a reader copies { #copy-text }

A PDF can look right and still give you the wrong word when you copy it.
For example, the same shape can stand for different text in two words.
Some readers use the source string in `ActualText`. Others consult a font
map called `ToUnicode`. Fullbleed 2.5.72 can assign a separate code to
each spelling while drawing the same TrueType glyph.

Here is what pypdf 7.4.2 extracted from the first two rows of this
programme with the same font and template.

| Time | Fullbleed 2.5.71 | Fullbleed 2.5.72 |
| --- | --- | --- |
| 10:00 | विद्याथी कवि सम्मेलन | विद्यार्थी कवि सम्मेलन |
| 12:30 | मुंबईर् की कहानियाँ | मुंबई की कहानियाँ |

Both versions produced identical 144 dpi previews on Windows.
PDFium recovered all six Hindi and English titles with both versions.
For a quick check, open `session.pdf` and search for `कवि से बातचीत`.
In a system that indexes PDFs, test the extractor that builds your index.

## Test your own phrases { #check-phrases }

The editable project includes the text check. If you only have the programme,
[save the check](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.72/hindi_roundtrip.py) beside `programme.py`.
The two reader packages below are only needed for this check.

```sh
python -m pip install pypdf==7.4.2 pypdfium2==5.16.1
python -X utf8 hindi_roundtrip.py
```

The script prints one word per page and compares the copied text with
the input. It groups 44 pages in each PDF so the words share a font map.
With 2.5.72 both readers recovered all 264 sample words. With 2.5.71
pypdf recovered 245 and PDFium recovered 264.
[View the test results](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.72/verification.json).

To check your own vocabulary, save one short phrase per line in a UTF-8
file named `phrases.txt`. Keep related words in the same batch. For example,
try `किताबें` next to `किताबों`.

```sh
python -X utf8 hindi_roundtrip.py phrases.txt
```

A mismatch prints the expected and extracted text and returns exit code 1.
The results apply to the words, font and readers you test.

[Choose and register a font](../engine/font-registration.md) ·
[Arabic and English PDFs](arabic-pdf.md) · [Chinese text](chinese-pdf.md)
