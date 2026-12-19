Fullbleed • CSV invoices

Use Python OR Node.js. The two commands below use the same CSV and
print stylesheet. Each replaces output/invoices.zip only after the
whole batch succeeds. Check the exit status before using the ZIP.
An earlier successful ZIP may still be present after a failed run.

Python 3.10–3.15
  python -m pip install -r requirements.txt
  python batch.py

Node.js 22 or newer
  npm ci --ignore-scripts
  npm start

Start in this directory. Replace invoices.csv with the next export.
The code runs locally. The install step needs access to the package
registry. The browser and these projects use different engine builds.
Open the PDFs and review their content and layout before sharing them.

One row per item. Repeat invoice details for each row, including the
number, dates, company, customer, currency and tax. Rows are grouped by
invoice_number in order of first appearance. Use a unique number per
invoice. The files have a numeric prefix in this same order.

Save UTF-8, comma-separated values, or tab-separated values with the same
headers. Quote commas and line breaks, and double embedded quotes. Use
YYYY-MM-DD dates and a period for decimals. Enter 7.5 for a 7.5% tax.
Line totals round to cents before addition. Tax rounds once on the
subtotal. Half cents round up. Currency codes label amounts.

Required columns
  invoice_number, invoice_date, due_date, company_name, customer_name,
  currency, tax_percent, description, quantity, unit_price
Optional columns
  company_address, customer_address, payment_note

Use up to 50 invoices, 24 items per invoice and 512 KiB of input.
Keep identifiers as text when editing a spreadsheet. Treat imported
spreadsheets as untrusted, including any formulas in the original file.
The runners read plain values and never evaluate formulas.

Edit invoice.css for colors and spacing in both runtimes. Python reads
invoice.html, item.html and payment.html and calls render_pdf from
render.py. Node builds its HTML in invoice.js. Keep the included fonts
and their licenses with the Python code.

Keep this project private. It contains your source data. Share only the
intended recipient’s PDF. The .gitignore excludes invoices.csv and output/
from new commits. Code and templates use the MIT license.
https://docs.fullbleed.dev/bulk-invoice-generator/
