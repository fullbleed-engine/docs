---
title: Make PDF certificates in bulk from a spreadsheet
description: Paste a class list or import a CSV. Get one printable PDF, a ZIP of individual certificates or an editable Node.js project for the next class.
---

# Make PDF certificates in bulk

Paste the names from your class list to make a certificate for each person.
Download one PDF in class order for the printer, or a ZIP of individual
PDFs to send separately. The editor renders on your device.

[Open the certificate maker](https://fullbleed-engine.github.io/fullbleed-node/certificates/){ .md-button .md-button--primary }
[See the three-page PDF](https://fullbleed-engine.github.io/fullbleed-node/certificates/sample.pdf){ .md-button }

[![A landscape certificate for Sofia Calderón with a pine forest and mountains beside the course title Wilderness Navigation](https://fullbleed-engine.github.io/fullbleed-node/certificates/sample.png){ width="700" }](https://fullbleed-engine.github.io/fullbleed-node/certificates/sample.pdf)

## Try a class list

For names alone, choose **Name list** and paste one name per line.
To add certificate numbers, choose **Spreadsheet** and paste the rows below,
or use **Import file** with the [sample CSV](https://fullbleed-engine.github.io/fullbleed-node/certificates/example.csv).

```csv
Name,Reference
Sofia Calderón,NR-0041
Theo Okafor,NR-0042
Maya Chen,NR-0043
```

1. Select **Name** in **Name column**. Set **Reference** to the second column to print the certificate numbers. Leave it at **None** to omit them.
2. Change the school, course, date and signer. Choose **Summit** or **Orbit**, a color and either A4 or US Letter. Both paper sizes print in landscape.
3. Use the arrows to check each certificate. Select the preview to enlarge it. For this example, check that Theo has number `NR-0042`.
4. Choose **Download PDF** to print all three pages together, or **Individual PDFs (.zip)** to get three numbered files. Even if two people share a name, they get distinct files.

You can also copy cells from Excel or Google Sheets. Clear **First row contains
column names** if the first row is a person. For file imports, save the sheet
as UTF-8 CSV or TSV. Format numeric references as text before exporting so
the spreadsheet keeps leading zeros.

## Reuse the design with Node.js

Choose **Node.js project** and then **Download project**. The ZIP contains
the design, wording, selected names and optional references. Keep it private.
Extract it, open the folder containing `package.json` and run these commands
with Node.js 22, 24 or 26.

```sh
npm ci --ignore-scripts
npm run render
npm run render -- --separate
```

Open `combined/certificates.pdf` or look in `individual/`. For the next class,
move the old output folders aside. Edit the date and the `recipients` array
in `certificates.json`, then rerun the command for the format you need.

```json
[
  { "name": "Reyes, Ana", "id": "0044" },
  { "name": "Zoë Liang", "id": "0045" }
]
```

The project uses [Fullbleed for Node.js](../getting-started/node.md).
Change the HTML and CSS in `certificate.mjs` or edit the vector drawings in
`illustration.mjs`. If you already have a branded PDF, you can also
[fill in an existing certificate template](pdf-template.md).

## Check the list before printing

- Use 1–100 people per set and files up to 256 KiB. For a larger class, split the list and keep each set in its own folder.
- Check long names and accents. The editor reduces the type size to fit one line. It flags a line that still won't fit or a character missing from the bundled font.
- The signer field prints a name. Leave it blank if you want to sign the paper by hand.
