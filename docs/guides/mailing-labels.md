---
title: Print mailing labels from Excel, Google Sheets or CSV
description: Merge an address list into a printable PDF on your device. Print 30 labels on US Letter or 21 on A4, skip used positions and repeat the job with Node.js or Typst.
---

# Print mailing labels from a spreadsheet

Copy a range from Excel or Google Sheets, including the headings. Paste it
into **Address list** or open a UTF-8 CSV or TSV. The free editor builds your
PDF in the browser. Your address list stays on your device.

[Make mailing labels](https://fullbleed-engine.github.io/fullbleed-node/labels/){ .md-button .md-button--primary }
[Download sample CSV](https://fullbleed-engine.github.io/fullbleed-node/labels/example.csv){ .md-button }

Try **Start at #30** on the sample US Letter sheet. Maya Torres moves to the
last label at the bottom right. Go to sheet 2 to see Julian Park at the top
left. This is also how you can use the remaining labels on a partly used sheet
if your printer supports feeding it again.

## Choose what goes on a label

Use these three sample rows, or replace them with your own.

```csv
Name,Street,City,State,ZIP
Maya Torres,48 Marigold Lane,Salem,MA,01970
Julian Park,190 Fern Street,Portland,OR,97205
Alma Reed,72 Meadow Walk,Austin,TX,78701
```

Check **Label layout** before you print. It recognizes common headings. To
insert another field, place the cursor and select the column name. You can also
type the heading inside double braces.

```text
{{Name}}
{{Street}}
{{City}}, {{State}} {{ZIP}}
```

Blank lines drop out. For an apartment number, add a field such as
`{{Unit}}` on its own line after the street. Keep postal codes as text in
your spreadsheet. The editor preserves `01970` when it receives those five
digits. If the spreadsheet has already dropped a zero, restore it before copying.

For return labels, give the editor a header row and just one address. Set
**Copies each** to 30 or 21 to fill a fresh sheet. With several addresses, all
copies of the first print together, followed by all copies of the second.

## Test the sheet on plain paper

Compare your stock with the grid dimensions. The horizontal pitch is the
distance from the left edge of one label to the left edge of the next.
Rows touch vertically.

| Paper | Layout | Label size | Left margin | Top margin | Horizontal pitch |
| --- | --- | --- | --- | --- | --- |
| [US Letter](https://www.onlinelabels.com/templates/blank/ol2047) | 3 × 10 | 2⅝ × 1 in | 3/16 in | ½ in | 2¾ in |
| [A4](https://mr-label.com/articles/1235) | 3 × 7 | 63.5 × 38.1 mm | 7.25 mm | 15.15 mm | 66 mm |

1. Choose **Alignment PDF**. It includes outlines and the addresses on sheet 1.
2. Print it on plain paper at **actual size (100%)** with the matching paper size.
3. Hold it against your stock and check all four corners. If everything is 1 mm
   too far left, open **Adjust print position** and set **Horizontal** to `1`.
   If the gap grows from row to row, check scaling and sheet dimensions.
4. Choose **Download PDF** to get all sheets without outlines.

[Inspect the alignment sheet](https://fullbleed-engine.github.io/fullbleed-node/labels/alignment.pdf)

## Reprint a list from Node.js

Choose **Export project** to keep your settings, merged addresses and source
files. Keep the ZIP private. Extract it and run the following commands with
Node.js 22 or later.

```sh
npm install --ignore-scripts
npm run render
```

Open `mail.pdf`. To print a different list using the same column headings and
layout, save it as `next.csv` and run this command in the same folder.

```sh
node render.mjs next.csv
```

The script replaces `mail.pdf` on success and leaves `data.json` unchanged.
Check the exit status before using the file. Edit `documentFor` in `labels.mjs`
to change the print CSS.

## Compare Fullbleed and Typst on the same sheet

[Download the example project](https://fullbleed-engine.github.io/fullbleed-node/labels/example.zip){ .md-button }
[Fullbleed PDF](https://fullbleed-engine.github.io/fullbleed-node/labels/fullbleed.pdf){ .md-button }
[Typst PDF](https://fullbleed-engine.github.io/fullbleed-node/labels/typst.pdf){ .md-button }

Both sample files use the same 33 fictional addresses, US Letter geometry,
Inter and DM Serif Display. Look for June Young at the end of sheet 1 and
Max Green at the start of sheet 2. Compare the name and street spacing.

The Fullbleed project builds HTML and print CSS in JavaScript. Use this path
to repeat the spreadsheet merge or to keep the PDF button in a web app.
The Typst template reads the already merged lines in `data.json` and uses
[Typst placement](https://typst.app/docs/reference/layout/place/). You can edit
the layout in `mail.typ` and compile it without Node.js. With
[Typst 0.15.1](https://github.com/typst/typst/releases/tag/v0.15.1) installed,
run this in the extracted example.

```sh
typst compile --ignore-system-fonts --font-path fonts mail.typ mail-typst.pdf
```

We checked the page dimensions and extracted text inside each slot, including
empty positions. Each renderer fits its own text. The checks cover the sample
PDFs and a partial A4 sheet. Printer alignment still needs a paper test.

[See the checks](https://fullbleed-engine.github.io/fullbleed-node/labels/verification.json) ·
[Read the source](https://github.com/fullbleed-engine/fullbleed-node/tree/main/examples/labels)

The editor accepts up to 1 MiB, 64 columns and 400 labels including copies.
Use up to five nonempty lines per Letter label or seven on A4. Shorten or split
a line if it would need text below 8 pt. Check the spellings, fields and
addresses yourself before mailing.

For a different print job, [print selected columns as a table](csv-to-pdf.md),
[create one invoice per row](../bulk-invoice-generator.md) or
[set a custom paper size](custom-paper-sizes.md).
