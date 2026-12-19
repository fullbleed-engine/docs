Fullbleed  /  Thermal receipt starter

Run these commands inside the extracted folder with Python 3.10 or newer
in a virtual environment.

    python -m pip install -r requirements.txt
    python render.py

Open output/receipt.pdf for a searchable copy. output/receipt.png is the
203 dpi raster from that saved PDF. The files are replaced on a successful
run. This example does not send anything to a device.

Make it yours

Edit data.json, then run python render.py again. Use a decimal point and
no currency signs. Each item has an integer quantity from "1" to "99" and
a price from "0" to "9999.99". For 7.125% tax, set tax_percent to "7.125".
Tax is rounded once on the subtotal, half a cent up. Up to 32 items and a
total of 999,999.99 are supported. This example uses two decimal places.
Change the ISO currency code to label the amounts. There is no conversion.

Set mark to false to omit the citrus icon. Edit receipt.txt and item.txt
for the HTML, or adjust receipt.css. The render script treats receipt values
as plain text. Keep all downloaded copies private if they contain order data.

Choose dots based on the print head. At 203 dpi, 384 dots produce about
48.05 mm and 576 dots produce about 72.07 mm of printable width. Roll stock
may be wider than this. Verify your driver settings and test the physical
result at actual size. The image is a PNG. A device may need its own
conversion to monochrome and printer commands.

Use it in an application

    from render import render
    pdf, pixels = render(order)  # order follows data.json

To bring your own receipt design with your own font configuration, copy
paper.py. Call fit_receipt(engine, html, css, dots=576). Keep a single
normal-flow block with padding inside it. The helper reads the placed
rectangles in the layout trace, rounds their bottom edge up to a full PDF
point and checks placement again on the short page. It rejects a split,
overflow, missing characters and a changed bottom edge. The height limit
is 4,096 points. This measures layout boxes, not ink outside those boxes.
Avoid @page, forced breaks, clipped or oversized children, transforms,
absolute and fixed positioning, page backgrounds and height-dependent
styles. Inspect the resulting PDF when changing a template.

The Python package is pinned in requirements.txt. The web preview has its
own engine build, so PDF bytes can differ. The MIT license covers the sample.
Font licenses are in fonts/. Visit https://docs.fullbleed.dev/receipt-generator/
