# SPDX-License-Identifier: MIT
"""Make an invoice from data.json, or call render_pdf(data) in your app."""

from datetime import date
from decimal import Context, Decimal, ROUND_HALF_UP, localcontext
from html import escape
import json
from pathlib import Path
import re
from string import Template
from tempfile import TemporaryDirectory

from fullbleed import PdfEngine

ROOT = Path(__file__).resolve().parent
FONTS = ("Inter-Variable.ttf", "DMSerifDisplay-Regular.ttf",
         "DMSerifDisplay-Italic.ttf", "BebasNeue-Regular.ttf")
CURRENCIES = "USD AUD BRL CAD CHF CNY DKK EUR GBP HKD INR MXN NOK NZD PLN SEK SGD ZAR".split()
# Limits in the browser are measured in UTF-16 code units and lines.
FIELDS = {
    "invoice_number": (32, 1), "invoice_date": (10, 1), "due_date": (10, 1),
    "company_name": (64, 1), "customer_name": (64, 1),
    "company_address": (180, 4), "customer_address": (180, 4),
    "payment_note": (320, 6),
}
CENT = Decimal("0.01")


def _keys(value, fields, label):
    if not isinstance(value, dict) or set(value) != set(fields):
        raise ValueError(f"Check {label} for missing or unknown fields.")


def _text(value, field, limit, lines=1):
    if (not isinstance(value, str) or value.count("\n") >= lines
            or re.search(r"[\x00-\x09\x0b-\x1f\x7f-\x9f\ud800-\udfff\u2028-\u202e\u2066-\u2069]", value)
            or len(value.encode("utf-16-le")) > 2 * limit):
        raise ValueError(f"Check {field}. Use up to {limit} plain text characters on {lines} line(s).")
    value = re.sub(r"^[\s\ufeff]+|[\s\ufeff]+$", "", value)
    if lines == 1 and not value:
        raise ValueError(f"Enter {field}.")
    return escape(value).replace("&#x27;", "&#39;").replace("\n", "<br>")


def _number(value, label, maximum, places=4):
    if not isinstance(value, str) or not re.fullmatch(rf"[0-9]{{1,7}}(?:\.[0-9]{{1,{places}}})?", value):
        raise ValueError(f"Use a decimal string for {label} with up to {places} decimal places.")
    number = Decimal(value)
    if number > maximum:
        raise ValueError(f"{label} cannot exceed {maximum}.")
    return number


def _template(name):
    return Template((ROOT / name).read_text(encoding="utf-8"))


def invoice_html(data):
    """Fill the trusted templates. Values from the invoice are always plain text."""
    _keys(data, set(FIELDS) | {"items", "tax_rate", "currency"}, "the invoice")
    fields = {name: _text(data[name], name, *limits) for name, limits in FIELDS.items()}
    for name in ("invoice_date", "due_date"):
        if not re.fullmatch(r"[1-9][0-9]{3}-[0-9]{2}-[0-9]{2}", fields[name]):
            raise ValueError(f"Enter {name} as YYYY-MM-DD.")
        date.fromisoformat(fields[name])
    if fields["invoice_date"] > fields["due_date"]:
        raise ValueError("Due date must be on or after the issue date.")
    if data["currency"] not in CURRENCIES:
        raise ValueError("Choose a supported currency.")
    if not isinstance(data["items"], list) or not 1 <= len(data["items"]) <= 24:
        raise ValueError("Enter between 1 and 24 items.")

    item_template = _template("item.html")
    rows = []
    # Round each line before adding it. Round tax just once on that subtotal.
    with localcontext(Context(prec=32, rounding=ROUND_HALF_UP)):
        subtotal = Decimal(0)
        for index, item in enumerate(data["items"], start=1):
            label = f"item {index}"
            _keys(item, {"description", "quantity", "unit_price"}, label)
            description = _text(item["description"], label + " description", 160)
            quantity = _number(item["quantity"], label + " quantity", 99999)
            price = _number(item["unit_price"], label + " price", 999999)
            if not quantity:
                raise ValueError(f"Enter a positive quantity for {label}.")
            amount = (quantity * price).quantize(CENT)
            subtotal += amount
            # Always show cents, retaining a finer unit price when supplied.
            unit = f"{price:,.2f}" if price == price.quantize(CENT) else f"{price:,.4f}".rstrip("0")
            rows.append(item_template.substitute(
                description=description, quantity=format(quantity.normalize(), "f"),
                price=unit,
                amount=f"{amount:,.2f}",
            ))

        rate = _number(data["tax_rate"], "tax_rate", 1, places=6)
        tax = (subtotal * rate).quantize(CENT)
        total = subtotal + tax
        if total > Decimal("999999999.99"):
            raise ValueError("Invoice total exceeds 999,999,999.99.")
        payment = _template("payment.html").substitute(fields) if fields["payment_note"] else ""
        return _template("invoice.html").substitute(
            fields, currency=data["currency"], items="\n".join(rows), payment=payment,
            percent=format((rate * 100).normalize(), "f"),
            subtotal=f"{subtotal:,.2f}", tax=f"{tax:,.2f}", total=f"{total:,.2f}",
        )


def render_pdf(data):
    """Return the PDF bytes without writing any files."""
    engine = PdfEngine(font_files=[str(ROOT / "fonts" / name) for name in FONTS])
    css = (ROOT / "invoice.css").read_text(encoding="utf-8")
    pdf, missing = engine.render_pdf_with_glyph_report(invoice_html(data), css)
    if missing:
        raise ValueError("Some characters are missing from the invoice fonts.")
    return pdf


def main():
    with (ROOT / "data.json").open("rb") as source:
        raw = source.read(65537)
    if len(raw) > 65536:
        raise ValueError("Use a data.json file of 64 KiB or less.")
    pdf = render_pdf(json.loads(raw.decode("utf-8-sig")))
    output = ROOT / "output"
    output.mkdir(exist_ok=True)
    # Preview the saved PDF before replacing the last successful render.
    with TemporaryDirectory(dir=output) as folder:
        path = Path(folder) / "invoice.pdf"
        path.write_bytes(pdf)
        pages = PdfEngine().render_finalized_pdf_image_pages(str(path), 96)
        if not pages:
            raise ValueError("The invoice has no pages.")
        path.replace(output / "invoice.pdf")
    for index, page in enumerate(pages, start=1):
        (output / f"invoice-{index}.png").write_bytes(page)
    for old in output.glob("invoice-*.png"):
        match = re.fullmatch(r"invoice-([1-9][0-9]*)\.png", old.name)
        if match and int(match[1]) > len(pages):
            old.unlink()
    print(f"Wrote output/invoice.pdf and {len(pages)} preview(s).")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        raise SystemExit(f"Could not make the invoice. {error}") from None
