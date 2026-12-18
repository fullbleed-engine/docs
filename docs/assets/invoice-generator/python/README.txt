Fullbleed invoice for Python

Open a terminal in the folder that contains this file. In a fresh Python
environment, run these commands.

    python -m pip install -r requirements.txt
    python render.py

Open output/invoice.pdf and check each output/invoice-N.png preview before
sending the document. The project includes its fonts. No Node.js or browser
is needed. The browser editor and Python use different engine builds, so
PDF bytes and text placement can differ.

Change data.json for another invoice. Save amounts as decimal strings,
including quantities and prices with up to four decimal places. Use a
fraction for tax_rate ("0.075" for 7.5%). Each line rounds to cents before
addition. Tax rounds once on the subtotal. Half cents round up.

To customize the design, edit invoice.css or the HTML templates. invoice.html
is the page, item.html is a row, and payment.html appears when there is a
payment note. Keep the $placeholders. Write $$ for a literal dollar sign
in a template. Values supplied in the JSON are escaped automatically.

To render from a Python application, keep the templates, stylesheet and
fonts beside render.py and import render_pdf. For example, run this in
the same directory.

    import json
    from pathlib import Path
    from render import render_pdf

    data = json.loads(Path("data.json").read_text(encoding="utf-8"))
    data["invoice_number"] = "INV-1043"
    Path("next.pdf").write_bytes(render_pdf(data))

Keep the ZIP, data.json and generated documents private. The included
.gitignore excludes data.json and the output folder. To return to the
editor, use Open JSON at https://docs.fullbleed.dev/invoice-generator/
Only data travels back to the browser. Keep your custom templates locally.

Code and templates are MIT licensed. See fonts/ for the font licenses.
