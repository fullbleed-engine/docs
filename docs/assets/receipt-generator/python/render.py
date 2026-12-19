# SPDX-License-Identifier: MIT
"""Run python render.py to write output/receipt.pdf and output/receipt.png."""
from datetime import date
from html import escape
import json
from pathlib import Path
import re
from string import Template
from tempfile import TemporaryDirectory

from fullbleed import PdfEngine
from paper import fit_receipt

ROOT = Path(__file__).resolve().parent
CURRENCIES = "USD EUR GBP CAD AUD NZD INR CHF BRL MXN PHP ZAR".split()


def text(value, label, limit, optional=False):
    if (not isinstance(value, str)
            or re.search(r"[\x00-\x1f\x7f-\x9f\ud800-\udfff\u2028-\u202e\u2066-\u2069]", value)
            or len(value.encode("utf-16-le")) > limit * 2):
        raise ValueError(f"Check {label}. Use up to {limit} plain text characters.")
    value = re.sub(r"^[\s\ufeff]+|[\s\ufeff]+$", "", value)
    if not optional and not value:
        raise ValueError(f"Enter {label}.")
    return escape(value).replace("&#x27;", "&#39;")


def number(value, label, digits, places):
    if not isinstance(value, str) or not re.fullmatch(
            rf"[0-9]{{1,{digits}}}(?:\.[0-9]{{1,{places}}})?", value):
        raise ValueError(f"Check {label}. Use digits and an optional decimal point.")
    whole, _, part = value.partition(".")
    return int(whole + part.ljust(places, "0"))


def amount(cents):
    return f"{cents // 100:,}.{cents % 100:02d}"


def template(name):
    return Template((ROOT / name).read_text(encoding="utf-8"))


def receipt_html(data):
    fields = {"shop", "place", "number", "date", "currency", "items", "dots", "mark", "note", "tax_percent"}
    if not isinstance(data, dict) or set(data) != fields:
        raise ValueError("Check the receipt for missing or unknown fields.")
    if type(data["mark"]) is not bool:
        raise ValueError("Set mark to true or false.")
    shop = text(data["shop"], "a shop name", 36)
    place = text(data["place"], "location", 56, optional=True)
    note = text(data["note"], "note", 100, optional=True)
    code = text(data["number"], "a receipt number", 10)
    if not re.fullmatch(r"[a-zA-Z0-9/-]{1,10}", code):
        raise ValueError("Use letters, digits, slash or dash for the receipt number.")
    day = text(data["date"], "the date", 10)
    if not re.fullmatch(r"[1-9][0-9]{3}-[0-9]{2}-[0-9]{2}", day):
        raise ValueError("Enter the date as YYYY-MM-DD.")
    date.fromisoformat(day)
    if data["currency"] not in CURRENCIES:
        raise ValueError("Choose a listed currency.")
    rate = number(data["tax_percent"], "tax percent", 3, 3)
    if rate > 100000:
        raise ValueError("Tax cannot exceed 100%.")
    if not isinstance(data["items"], list) or not 1 <= len(data["items"]) <= 32:
        raise ValueError("Use between 1 and 32 items.")
    subtotal = 0
    rows = []
    item_template = template("item.txt")
    for index, item in enumerate(data["items"], 1):
        if not isinstance(item, dict) or set(item) != {"description", "quantity", "price"}:
            raise ValueError(f"Check item {index} for missing or unknown fields.")
        qty = item["quantity"]
        if not isinstance(qty, str) or not re.fullmatch(r"[1-9][0-9]?", qty):
            raise ValueError(f"Enter 1 to 99 units for item {index}.")
        unit = number(item["price"], f"item {index} price", 4, 2)
        line = int(qty) * unit
        subtotal += line
        rows.append(item_template.substitute(
            description=text(item["description"], f"item {index}", 80),
            quantity=qty, unit=amount(unit), amount=amount(line)))
    # Round tax once on the subtotal, with half a cent rounding up.
    tax = (subtotal * rate + 50000) // 100000
    if subtotal + tax > 99999999:
        raise ValueError("Total exceeds 999,999.99.")
    percent = f"{rate // 1000}.{rate % 1000:03d}".rstrip("0").rstrip(".")
    return template("receipt.txt").substitute(
        mark="mark" if data["mark"] else "no-mark",
        shop=shop, place=place, number=code, date=day, note=note, items="".join(rows),
        currency=data["currency"], subtotal=amount(subtotal), percent=percent,
        tax=amount(tax), total=amount(subtotal + tax))


def render(data):
    """Return (pdf_bytes, png_bytes) for a receipt in the data.json format."""
    html = receipt_html(data)
    fonts = ["Inter-Variable.ttf", "DMSerifDisplay-Regular.ttf",
             "DMSerifDisplay-Italic.ttf", "BebasNeue-Regular.ttf"]
    engine = PdfEngine(font_files=[str(ROOT / "fonts" / name) for name in fonts])
    css = (ROOT / "receipt.css").read_text(encoding="utf-8")
    return fit_receipt(engine, html, css, data["dots"])


def main():
    with (ROOT / "data.json").open("rb") as stream:
        raw = stream.read(65537)
    if len(raw) > 65536:
        raise ValueError("Use a data.json of 64 KiB or less.")
    pdf, png = render(json.loads(raw.decode("utf-8-sig")))
    output = ROOT / "output"
    output.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=output) as folder:
        for name, content in [("receipt.pdf", pdf), ("receipt.png", png)]:
            (Path(folder) / name).write_bytes(content)
        for name in ["receipt.pdf", "receipt.png"]:
            (Path(folder) / name).replace(output / name)
    print("Wrote output/receipt.pdf and output/receipt.png")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError) as error:
        raise SystemExit(f"Could not make the receipt. {error}") from None
