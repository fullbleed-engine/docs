---
title: Convert a Jupyter notebook to PDF without LaTeX
description: Turn a saved .ipynb into a PDF in your browser with charts, tables and selected cells. Hide code or keep it for review. Repeat the export in Node.js or Python.
---

# Convert a Jupyter notebook to PDF

Print a saved Jupyter or Google Colab notebook with its charts, text and tables.
Choose which cells to share, preview the pages and download the PDF.
The browser reads your local file on your device. It doesn’t execute cells
or need a Python or TeX installation.

[Open the notebook converter](https://fullbleed-engine.github.io/fullbleed-node/notebook/){ .md-button .md-button--primary }
[Download the sample notebook](https://fullbleed-engine.github.io/fullbleed-node/notebook/harbor.ipynb){ .md-button }

Prefer a script? [Export with Python](#export-with-python) or [run the Node.js example](#repeat-the-export-locally).

To rerun the analysis as you print, [build a Quarto report from a CSV](quarto-pdf.md#update-a-chart-from-a-csv).

## Try the same notebook three ways

The sample follows two ferry routes over a week. On Saturday, Seal Island
carried 960 passengers and North Quay carried 720. All the data in this seven-cell
notebook is simulated.

- **Share the findings.** Choose **Report** and leave **Cells** blank for [one page with the chart and summary table](https://fullbleed-engine.github.io/fullbleed-node/notebook/report.pdf).
- **Review the analysis.** Switch to **Review** for [two pages including the Python inputs](https://fullbleed-engine.github.io/fullbleed-node/notebook/review.pdf).
- **Discuss the chart.** Keep **Review** and enter `1,3-4` under **Cells** to share the introduction, chart heading and plotting cell. [Open the public notebook excerpt](https://fullbleed-engine.github.io/fullbleed-node/notebook/#github=fullbleed-engine/fullbleed-official/blob/4f08b7bf6bd48a5c3178bfecacd90f95f28dbcae/packages/fullbleed-notebook/examples/harbor.ipynb&mode=review&paper=A4&range=1%2C3-4), check the path and choose **Load from GitHub**.

Cell numbers count from **1** in document order, including Markdown and raw
cells. They can differ from the execution numbers beside code inputs. Leave
**Cells** empty to include the whole notebook. **Source** hides saved outputs
while keeping the code and notes.

## Print your own .ipynb

1. Save your notebook with the outputs you want to share. From Colab, download the `.ipynb` file.
2. Choose **Open notebook** or drop the file onto the converter. Select **A4** or **US Letter**, then choose a mode and optional cell range.
3. Enlarge the preview and check each page. Read any messages below the download button. **Download PDF** saves the current preview.

**Review sensitive content before sharing.** A report hides code inputs.
Markdown, tracebacks, results and figures can still contain code or private
data. Cell removal tags and Jupyter visibility flags also apply.

## Give a GitHub notebook a print button

For a **public** notebook, choose **Open from GitHub**. Paste the file URL and
select **Load from GitHub**. After the preview appears, use **Copy README badge**
to add a print button to a repository, or **Copy print link** to share the view.

The link carries the public path and print options. A reader confirms the
GitHub request before the notebook loads. Use a commit permalink to keep
the selected cell numbers stable. A reader can always open the full public
notebook or change the range.

## Repeat the export locally

For **Node.js 22 or newer**, expand **Automate with Node.js** and download
the project. It includes your settings, the public sample, a lockfile, the
converter and editable print CSS. Supply your own notebook separately.

[Download the sample Node project](https://fullbleed-engine.github.io/fullbleed-node/notebook/fullbleed-notebook.zip){ .md-button }

Extract the sample project and run these commands in its directory.

```sh
npm ci --ignore-scripts
node render.mjs harbor.ipynb report.pdf
```

The first command installs the dependencies. Later exports work offline.
Use a new output filename each time. Edit `settings.json` to change `mode`,
`range` or `paper`. Clear the range with `"range": ""` when switching to
a shorter file. Change colors, spacing or type sizes in `print.css`.

## Export with Python

[Install the Python exporter](matplotlib-pdf.md#export-a-jupyter-notebook-to-pdf)
and download the [sample notebook](https://fullbleed-engine.github.io/fullbleed-node/notebook/harbor.ipynb).
Open a terminal in its folder and create a report from the saved outputs.

```sh
fullbleed-notebook harbor.ipynb --no-input
```

Open `harbor.pdf` next to the notebook. To include the code, run
`fullbleed-notebook harbor.ipynb -o review.pdf`. The original notebook
stays untouched. For a Jupyter workflow,
[install the nbconvert exporter](matplotlib-pdf.md#export-a-jupyter-notebook-to-pdf).

## Missing an output?

- **Chart missing** — save a PNG or JPEG in the notebook. Linked images print as labels. Interactive widgets need a static alternative.
- **Table missing rows** — only the displayed rows are saved. For a complete dataset, [export directly from pandas](pandas-to-pdf.md#use-your-existing-dataframe-and-include-every-row). Simple rectangular HTML tables can include up to eight columns and 500 rows.
- **Math or HTML appears as source** — the browser keeps Markdown HTML inert and prints formula source. For supported equations, see [MathText in the Python exporter](https://github.com/fullbleed-engine/fullbleed-official/tree/master/packages/fullbleed-notebook).
- **File too large** — choose a narrower range for a long report. For a file over 8 MiB, save a smaller copy first. The browser accepts notebook format 4 with up to 2,000 cells, 50 pictures, 20 million image pixels in total, 400,000 text characters and 40 PDF pages.

[Converter source and tests](https://github.com/fullbleed-engine/fullbleed-node/tree/main/examples/notebook) ·
[Notebook format reference](https://nbformat.readthedocs.io/en/latest/format_description.html)
