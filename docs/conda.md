---
title: Install Fullbleed with Conda or Micromamba
description: Create a Python environment for HTML to PDF, render an editable invoice, and use the same environment in a notebook. Includes an environment.yml download.
---

# Install Fullbleed with Conda

Make your first PDF in a fresh environment. The commands below install
Python 3.12 and Fullbleed 2.5.71, check the engine and create a sample invoice
you can edit. Start in an empty folder.

=== "Conda"

    ```sh
    conda create --solver libmamba -n fullbleed-demo --override-channels -c https://docs.fullbleed.dev/conda -c conda-forge python=3.12 fullbleed=2.5.71
    conda run -n fullbleed-demo fullbleed doctor --strict
    conda run -n fullbleed-demo fullbleed demo
    ```

=== "Micromamba"

    ```sh
    micromamba create -n fullbleed-demo --override-channels -c https://docs.fullbleed.dev/conda -c conda-forge python=3.12 fullbleed=2.5.71
    micromamba run -n fullbleed-demo fullbleed doctor --strict
    micromamba run -n fullbleed-demo fullbleed demo
    ```

Keep `--solver libmamba` in the Conda commands that create an environment.
It follows the download location in the Fullbleed channel index. If Conda
reports a 404 for a `.tar.bz2` file at `docs.fullbleed.dev`, retry with that
flag. Micromamba needs no extra flag.

Open **`fullbleed-demo/output/invoice.pdf`**. Find the invoice number
`FB-1042`. Change `invoice_number` in `fullbleed-demo/data.json` to `FB-8739`.
From the same folder, render again with your environment manager.

=== "Conda"

    ```sh
    conda run -n fullbleed-demo python fullbleed-demo/report.py
    ```

=== "Micromamba"

    ```sh
    micromamba run -n fullbleed-demo python fullbleed-demo/report.py
    ```

The updated PDF should contain the new number. Change the layout in
`fullbleed-demo/templates/invoice.css` or
[write your own invoice with HTML or Python components](getting-started/quickstart.md).

## Use the Python API

In a shell initialized for Conda, run `conda activate fullbleed-demo`.
Save this as `label.py` and run `python label.py` to make a 4 × 2 inch label.

```python
from pathlib import Path
from fullbleed import PdfEngine

html = "<h1>Studio pickup</h1><p>Order FB-8739</p>"
css = """
@page { size: 4in 2in; margin: 16pt; }
body { margin: 0; font: 14pt Helvetica; color: #17443c; }
h1 { font-size: 22pt; border-top: 4pt solid #da5934; padding-top: 10pt; }
"""
Path("label.pdf").write_bytes(PdfEngine().render_pdf(html, css))
```

For Jupyter, choose a kernel using this environment and run the Python block
in a cell. If the import fails, check `sys.executable` in the notebook.
Use the environment's interpreter for that kernel.
[Export a notebook with plots](guides/matplotlib-pdf.md#export-a-jupyter-notebook-to-pdf).

## Share the environment { #platforms }

[Download environment.yml](https://docs.fullbleed.dev/conda/environment.yml){ .md-button .md-button--primary }
[Package checksums](https://docs.fullbleed.dev/conda/SHA256SUMS){ .md-button }

Save the file with your project. On a new machine use `conda env create --solver libmamba -f environment.yml`
in place of the first command. The file pins the Python minor version and
Fullbleed version. Conda resolves the platform libraries when creating the environment.

| System | Supported platforms |
| --- | --- |
| Windows | `win-64` for Intel or AMD |
| macOS | `osx-arm64` for Apple silicon and `osx-64` for Intel |
| Linux with glibc 2.17 or newer | `linux-64` and `linux-aarch64` |

Use standard CPython 3.10–3.15 with the GIL. For other architectures or
Alpine Linux, check the [wheel list](https://docs.fullbleed.dev/simple/fullbleed/).

The **Fullbleed channel** at `https://docs.fullbleed.dev/conda` serves
Fullbleed itself. Use a recent Conda or Micromamba with support for
[separate package downloads](https://conda.org/learn/ceps/cep-0015/).
The package files come from [GitHub Releases](https://github.com/fullbleed-engine/docs/releases/tag/conda-packages).
Conda-forge supplies Python and the platform runtime.
These commands leave your configured channels unchanged. Keep a single
installation of Fullbleed in each environment.

Each package contains the native extension, fonts, CLI and Python files
from the [original release](https://github.com/fullbleed-engine/fullbleed-official/releases/tag/v2.5.71).
To recreate an older environment, keep the exact version in your saved
`environment.yml`, for example `fullbleed=2.5.62`. The channel retains
2.5.59 through 2.5.71.
[Check package hashes for all retained releases](https://docs.fullbleed.dev/conda/SHA256SUMS)
or [inspect the current release’s source wheels](https://docs.fullbleed.dev/conda/packages.json).
