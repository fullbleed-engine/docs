---
title: Searchable Hindi text in Python PDFs
description: Make a bilingual Hindi and English PDF using a bundled Devanagari font. Download the event programme, edit its schedule and check the text in a PDF reader.
---

# Print Hindi and English in the same PDF

[Open the programme](../assets/hindi/programme.pdf){ .md-button .md-button--primary }
[Get the Python script](../assets/hindi/programme.py){ .md-button download }

Try searching for **कवि से बातचीत** in the PDF. The third session starts at
15:00 in Hall 03. Its English title is **Meet the poet**.

[![One-page event programme for a fictional Jaipur literature festival with a book at sunrise and three sessions in Hindi and English](../assets/hindi/programme.png){ width="470" }](../assets/hindi/programme.pdf)

## Edit the programme

Save `programme.py` in an empty directory and run these commands there.

```sh
python -m pip install fullbleed==2.5.66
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

## Check the text as well as the page

Open `session.pdf` and find `कवि से बातचीत`. Look at the position of the
vowel marks, then copy the phrase into a plain text editor. A PNG captures
the appearance alone.

In the full programme, PDFium found all three Hindi titles and all three
English titles in the PDF made with 2.5.66. With 2.5.65 the same search
found the three English titles only.

A letter can produce several glyphs. The PDF may use `ActualText` to
preserve the source text for the sequence. Extractors that rely solely on
the font’s `ToUnicode` map can return a different spelling. Check your
reader or indexing tool with the words you use.

[Choose and register a font](../engine/font-registration.md) ·
[Arabic and English PDFs](arabic-pdf.md) · [Chinese text](chinese-pdf.md)
