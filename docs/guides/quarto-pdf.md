---
title: Render a Quarto report as HTML and PDF
description: Use quarto render to turn one .qmd file into HTML and a PDF without LaTeX. Try an editable report or regenerate a chart, table and summary from a CSV with Python.
---

# Render a Quarto report as HTML and PDF

How much cooler is the park than the plaza at midnight? Write up the observations
in a single `.qmd` file and run `quarto render`. Send readers the self-contained
HTML and bring a two-page PDF to the meeting. [Try the Python analysis](#update-a-chart-from-a-csv)
to update the figures from a CSV.

[Report ZIP](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-quarto-v0.1.0/fullbleed-quarto.zip){ .md-button .md-button--primary }
[Sample PDF](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-quarto-v0.1.0/report.pdf){ .md-button }

[![First page of The city after sunset. The park cools faster than the plaza, ending 3.6 °C cooler at midnight.](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-quarto-v0.1.0/report-1.png)](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-quarto-v0.1.0/report.pdf)

## Print your first report

Use [Quarto](https://quarto.org/docs/get-started/) 1.11.10 and activate a
Python 3.11 virtual environment. Extract the report ZIP into an empty folder. This
project runs local code. Review its [settings](https://github.com/fullbleed-engine/fullbleed-official/blob/master/packages/fullbleed-quarto/_quarto.yml) and
[print script](https://github.com/fullbleed-engine/fullbleed-official/blob/master/packages/fullbleed-quarto/_extensions/fullbleed/print_report.py) before running it.

From the folder with `_quarto.yml`, run

```sh
python -m pip install -r requirements.txt
quarto render
```

Open `_output/report.html` and `_output/report.pdf`. Change `author` in
`report.qmd` and render again to check the byline in both files.

Quarto builds the HTML and resolves figure and table references.
The project then runs a Python script that prints the HTML with
Fullbleed 2.5.66 and its bundled fonts. The PDF step runs locally
without LaTeX or a browser. The first example uses a static SVG
and table. Edit them separately or use the next project to
compute both from data.

## Update a chart from a CSV

[Python ZIP](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-quarto-v0.1.0/fullbleed-quarto-python.zip){ .md-button .md-button--primary }
[Analysis PDF](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-quarto-v0.1.0/analysis.pdf){ .md-button }

Extract the Python ZIP in a separate folder. Review [analysis.qmd](https://github.com/fullbleed-engine/fullbleed-official/blob/master/packages/fullbleed-quarto/analysis/analysis.qmd),
then run the same install and render commands. This project installs a
Jupyter kernel and Matplotlib. It reads seven pairs of fictional temperatures.

1. Open `_output/analysis.pdf`. The largest gap is **3.7 °C** and the midnight gap is **3.6 °C**.
2. Change the final row of `readings.csv` from `00:00,26.0,22.4` to `00:00,26.0,20.4`.
3. Run `quarto render` again. Check the last point on the chart and the last row of the table. The new midnight gap of **5.6 °C** is also the largest.

If you have multiple Python installations, run `quarto check jupyter`.
The print script uses `python` from the active terminal. To use that
interpreter for the analysis too, set `$env:QUARTO_PYTHON = (Get-Command python).Source`
in PowerShell or `export QUARTO_PYTHON="$(command -v python)"` in bash or zsh
before rendering.

## Add the format to an existing project

From your Quarto project directory, install the extension and Python package.

```sh
quarto add https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-quarto-v0.1.0/fullbleed-quarto.zip
python -m pip install fullbleed==2.5.66
```

Keep the `.zip` suffix for direct download URLs. If you already have the
report ZIP, you can also copy its `_extensions/fullbleed` folder into
your project and run the Python install command above.

Merge these settings into `_quarto.yml`. Keep any existing post-render scripts.
The format supplies the HTML layout. The last line in the `post-render` list
creates the PDF. Use a dedicated output folder because a new render replaces
the PDF with the same name.

```yaml
project:
  type: default
  output-dir: _output
  post-render:
    - python _extensions/fullbleed/print_report.py
format: fullbleed-html
```

Save this as `brief.qmd` and run `quarto render brief.qmd`.

```markdown
---
title: Friday field notes
series: Orchard survey
---

## West plot

We counted **42** seedlings in the west plot.

::: {.finding}
The west plot had the highest count.
:::

{{< pagebreak >}}

## Next visit

Repeat the count after the first rain.
```

Open `_output/brief.pdf`. The finding has a colored border and the next visit
starts on a new page. If a document sets its own format, set it to
`fullbleed-html` in that document too.

## Change the print style

Edit `_extensions/fullbleed/style.css`. Try replacing the `.finding` rule
and rendering the brief again.

```css
.finding {
  background: #e1f4ee;
  border-color: #146752;
}
```

The `@page` rule sets A4 paper, margins and page numbers. Keep a copy of
your edits before updating the extension. Keep resources embedded and use
local images for offline builds. Export interactive figures to static images.
Clickable references stay in the HTML. Check the build result before sharing
a PDF, as an earlier file may remain if rendering fails.

For other source files, [print a saved notebook](jupyter-notebook-to-pdf.md)
or [convert a Word draft with Pandoc](pandoc-pdf.md).

[Browse the source and tests](https://github.com/fullbleed-engine/fullbleed-official/tree/master/packages/fullbleed-quarto) · [Download the release](https://github.com/fullbleed-engine/fullbleed-official/releases/tag/fullbleed-quarto-v0.1.0)
