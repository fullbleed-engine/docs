# SPDX-License-Identifier: MIT
"""Read a UTF-8 spreadsheet export and write one PDF per invoice to a ZIP."""

import csv
from decimal import Decimal
from io import StringIO
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

from render import render_pdf

ROOT = Path(__file__).resolve().parent
REQUIRED = {"invoice_number", "invoice_date", "due_date", "company_name", "customer_name",
            "currency", "tax_percent", "description", "quantity", "unit_price"}
OPTIONAL = {"company_address", "customer_address", "payment_note"}
MAX_BYTES = 512 * 1024


def invoices(text):
    """Yield (filename, data) pairs in order of first appearance."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    delimiter = "\t" if "\t" in text.lstrip("\n").partition("\n")[0] else ","
    reader = csv.reader(StringIO(text, newline=""), delimiter=delimiter, strict=True)
    header = next((values for values in reader if values), [])
    names = [key.strip() for key in header]
    if (not REQUIRED <= set(names) <= REQUIRED | OPTIONAL or len(set(names)) != len(names)):
        raise ValueError("Use the headers from the sample exactly once.")
    grouped = {}
    for values in reader:
        if not values:
            continue
        if len(values) != len(names):
            raise ValueError(f"Check the column count at line {reader.line_num}.")
        row = {name: value.strip() for name, value in zip(names, values)}
        for name in OPTIONAL:
            row.setdefault(name, "")
        item = {key: row.pop(key) for key in ("description", "quantity", "unit_price")}
        rate = row.pop("tax_percent")
        if not re.fullmatch(r"[0-9]{1,7}(?:\.[0-9]{1,4})?", rate) or Decimal(rate) > 100:
            raise ValueError(f"Check tax_percent at line {reader.line_num}.")
        row["tax_rate"] = format((Decimal(rate) / 100).normalize(), "f")
        number = row["invoice_number"]
        if number not in grouped:
            if len(grouped) == 50:
                raise ValueError("Use up to 50 invoices per batch.")
            grouped[number] = (row, [])
        first, items = grouped[number]
        if first != row:
            raise ValueError(f"Conflicting invoice details at line {reader.line_num}.")
        if len(items) == 24:
            raise ValueError(f"More than 24 items on one invoice at line {reader.line_num}.")
        items.append(item)
    if not grouped:
        raise ValueError("Add at least one line item below the header.")
    for index, (number, (details, items)) in enumerate(grouped.items(), start=1):
        label = re.sub(r"[^A-Za-z0-9_-]+", "-", number)
        yield f"{index:03d}-{label}.pdf", dict(details, items=items)


def main():
    with (ROOT / "invoices.csv").open("rb") as source:
        raw = source.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("Choose a CSV file of 512 KiB or less.")
    batch = list(invoices(raw.decode("utf-8-sig")))
    output = ROOT / "output"
    output.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=output) as folder:
        path = Path(folder) / "invoices.zip"
        with ZipFile(path, "x") as archive:
            for name, data in batch:
                archive.writestr(ZipInfo(name), render_pdf(data))
        path.replace(output / path.name)
    print(f"Wrote output/invoices.zip ({len(batch)} invoices).")


if __name__ == "__main__":
    try:
        main()
    except (csv.Error, OSError, ValueError, KeyError) as error:
        raise SystemExit(f"Could not make the batch. {error}") from None
