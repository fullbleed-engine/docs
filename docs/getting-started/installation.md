---
title: Install Fullbleed for Python
description: Install Fullbleed for Python on Windows, macOS or Linux. Use PyPI, the 2.5.72 wheel index or Conda. Pin a version with hashes or download offline.
---
# Install Fullbleed for Python

Use standard CPython 3.10–3.15 on Windows, macOS or Linux. Each wheel
includes the Rust engine, fonts, Python API and CLI. There are no required
third-party Python dependencies.

Use [Conda or Micromamba](../conda.md) for a separate environment with its own
Python interpreter, or install into an existing Python project below.

For [copying Hindi text](../guides/hindi-pdf.md#copy-text),
[deeply nested HTML](../guides/performance.md#nested-templates),
[smaller PDFs with searchable bold text](../guides/pdf-size.md),
[portrait and landscape pages](../guides/portrait-and-landscape-pdf.md),
[PDF timeouts](../guides/python-pdf-timeout.md),
[long tables with running headers](../guides/running-headers-and-footnotes.md),
[MathML equations](../guides/mathml-pdf.md) and the
[printable fraction worksheet](../guides/fraction-worksheet.md), use
[2.5.72 from the wheel index](#wheel-index) or [Conda](#conda).

## Install from PyPI { #python-stable }

<span id="installing-from-pypi"></span>

Install [Fullbleed 2.5.66 from PyPI](https://pypi.org/project/fullbleed/2.5.66/)
in a [virtual environment](#use-a-virtual-environment).
Use `python3` if that’s your Python command.

```sh
python -m pip install fullbleed==2.5.66
python -m fullbleed --version
python -m fullbleed doctor --strict --json
```

To install the latest release available on PyPI in a new environment, use
`python -m pip install fullbleed`. To upgrade an existing installation,
run `python -m pip install --upgrade fullbleed`.

Want to try it first? With [uv](https://docs.astral.sh/uv/) installed,
run this in an empty folder and open `fullbleed-demo/output/invoice.pdf`.

```sh
uvx fullbleed@2.5.66 demo
```

[Edit the invoice](../cli/commands.md#demo){ .md-button .md-button--primary }
[Download wheels](https://docs.fullbleed.dev/simple/fullbleed/){ .md-button }

[Print a 300-line invoice](quickstart.md#long-invoice) to see how Fullbleed
repeats the table headings, numbers each page and keeps the total at the end.

### Reproduce a 2.5.57 project { #python-257 }

The [illustrated itinerary](rust.md#island-loop) uses 2.5.57.
For the matching Python version, run
`python -m pip install -r https://docs.fullbleed.dev/install/2.5.57.txt`
in a fresh environment and then run `python print_island.py`.

### Install 2.5.72 from the wheel index { #wheel-index }

The [Fullbleed wheel index](https://docs.fullbleed.dev/simple/fullbleed/)
lists 16 wheels for [2.5.72 on GitHub](https://github.com/fullbleed-engine/fullbleed-official/releases/tag/v2.5.72).
This release compresses glyphs used for synthetic bold text and keeps
short floated labels clear of headings. PyPI still serves 2.5.66.
Pip checks the selected wheel's SHA-256 hash. The `-i` option applies
only to this command.

```sh
python -m pip install -i https://docs.fullbleed.dev/simple fullbleed==2.5.72
python -m fullbleed --version
```

Look for `fullbleed-cli 2.5.72`. To try it without changing an existing
environment, run the invoice demo in an empty directory with uv.

```sh
uvx --default-index https://docs.fullbleed.dev/simple fullbleed@2.5.72 demo
```

[Print a worksheet](../guides/fraction-worksheet.md) · [Pin hashes for CI](#pin-a-release-for-ci)

## Python integrations

Install just the integration you need. Each package includes Fullbleed as a dependency.

=== "Django"

    Return a PDF from a view using a Django template and a print stylesheet.

    ```sh
    python -m pip install django-fullbleed
    ```

    [Build an account statement](../guides/web-frameworks.md#render-django-templates-as-pdf-files)

=== "MkDocs"

    Make a downloadable PDF handbook each time you build your site.

    ```sh
    python -m pip install mkdocs-fullbleed
    ```

    [Build a four-page handbook](../guides/mkdocs-pdf.md#build-the-example)

=== "Jupyter"

    Turn a saved notebook into a report without running its cells.

    [Install the notebook exporter](../guides/matplotlib-pdf.md#export-a-jupyter-notebook-to-pdf)
    and download the sample. In the download folder, run

    ```sh
    fullbleed-notebook harbor.ipynb --no-input
    ```

    [Print a notebook with or without code](../guides/jupyter-notebook-to-pdf.md#export-with-python)

## Install with Conda or Micromamba { #conda }

Give Fullbleed its own environment with Python 3.12. Run both commands
from an empty folder to create the example invoice. Keep `--solver libmamba`
so Conda follows the package links to GitHub Releases.

```sh
conda create --solver libmamba -n fullbleed-demo --override-channels -c https://docs.fullbleed.dev/conda -c conda-forge python=3.12 fullbleed=2.5.72
conda run -n fullbleed-demo fullbleed demo
```

The [Fullbleed channel](../conda.md) has packages for 64-bit Windows,
macOS and Linux. See the [environment file and supported platforms](../conda.md#platforms)
for the available architectures and how to use Micromamba.

## Pin a release for CI

The [2.5.72 requirements file](https://docs.fullbleed.dev/install/2.5.72.txt)
pins the version and lists the allowed SHA-256 hashes for all 16 wheels.
Review it and commit a copy for repeatable builds. Run it in a separate
pip command because it disables other package indexes and source builds.

```sh
python -m pip install -r https://docs.fullbleed.dev/install/2.5.72.txt
```

To install offline, run `python -m pip download -r https://docs.fullbleed.dev/install/2.5.72.txt -d wheels`
on a connected computer with the same operating system, processor and Python
as your destination. Copy the `wheels` folder and install with
`python -m pip install --no-index --find-links wheels fullbleed==2.5.72`.

## Add Fullbleed to a uv project

From your project directory, add the PyPI release and check the version.

```sh
uv add fullbleed==2.5.66
uv run fullbleed --version
```

Commit `pyproject.toml` and `uv.lock` to share the resolved version with your team.

For 2.5.72 from the [wheel index](#wheel-index), add these entries to
`pyproject.toml` before running `uv add`. Merge them with any existing tables.
The [explicit index](https://docs.astral.sh/uv/concepts/indexes/#pinning-a-package-to-an-index)
applies only to Fullbleed. Other dependencies keep their normal sources.

```toml
[tool.uv.sources]
fullbleed = { index = "fullbleed" }

[[tool.uv.index]]
name = "fullbleed"
url = "https://docs.fullbleed.dev/simple"
explicit = true
```

Then run `uv add fullbleed==2.5.72` and `uv run fullbleed --version`.

## Windows wheels for 2.5.56 { #windows-256 }

If your project needs exactly 2.5.56, use the Fullbleed wheel index.
This version predates the Linux RISC-V wheel.

```sh
python -m pip install -i https://docs.fullbleed.dev/simple fullbleed==2.5.56
```

[Download individual wheels](https://docs.fullbleed.dev/simple/fullbleed/)
or use the [2.5.56 requirements file](https://docs.fullbleed.dev/install/2.5.56.txt).
The original [GitHub release](https://github.com/fullbleed-engine/fullbleed-official/releases/tag/v2.5.56)
also includes the source archive.

## Try the installed package

In a folder where you can create a new project, run the following command
with Fullbleed 2.5.55 or later.

```sh
python -m fullbleed demo
```

Open `fullbleed-demo/output/invoice.pdf`. [Try changing the tax and
colors](../cli/commands.md#demo) to generate a second version.

## Use a virtual environment

```bash
python -m venv .venv
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
python -m pip install fullbleed==2.5.66
```

On macOS or Linux:

```bash
source .venv/bin/activate
python -m pip install fullbleed==2.5.66
```

## Published platforms

| Platform | Wheel targets |
| --- | --- |
| Windows | x86-64, x86, ARM64 |
| macOS | Intel, Apple silicon |
| Linux, manylinux2014 | x86-64, x86, ARM64, ARMv7, s390x, ppc64le |
| Linux, glibc 2.39 or later | RISC-V 64-bit (`riscv64`), starting with 2.5.65 |
| Linux, musllinux 1.2 | x86-64, x86, ARM64, ARMv7 |

### Linux on RISC-V { #riscv64 }

Use the [pip command above](#python-stable) on a 64-bit RISC-V system.
Check for `riscv64` with `uname -m` and glibc 2.39 or newer with
`getconf GNU_LIBC_VERSION`. The wheel includes the native extension, so
you can install it without a Rust toolchain.

The [2.5.65 checks](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/52172767822)
installed the wheel offline on CPython 3.10 and 3.13 under QEMU.
[Download the checksum, build reports and sample PDF and PNG files](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.65/fullbleed-2.5.65-riscv64-verification.zip).

For a platform without a matching wheel, follow the
[source build instructions](https://github.com/fullbleed-engine/fullbleed-official#install)
in the engine repository.

<span id="python-315-preview"></span>

## Python 3.15 final

The retained **Fullbleed 2.5.34** qualification checks its public wheel on **CPython 3.15.0 final**
on Windows x64, Linux x64, and Intel and Apple-silicon Macs. Use the ordinary
installation command above.

Each platform's job verifies the PyPI wheel and matching release source, runs
the complete Python suite and isolated API/CLI checks, and compares generated
PDFs and previews byte for byte with the same wheel on Python 3.10. The Linux
job also checks installation in the official `python:3.15-slim` container with
networking disabled.

The [coverage note and retained evidence](https://github.com/fullbleed-engine/fullbleed-official/blob/master/docs/python-compatibility.md)
describe the exact checks and the explicit skip for an unavailable legacy
subinterpreter API. This qualification covers standard-GIL builds; free-threaded
builds and subinterpreters remain outside its scope.

The [earlier rc3 checks](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/37720487567)
remain available as historical evidence.

## Run in Docker

The [Docker invoice starter](../guides/python-docker.md) includes a FastAPI app,
editable HTML/CSS, bundled fonts, and a Dockerfile tested on Debian slim and
Alpine on x64 and ARM64. It installs wheels with `--only-binary=:all:` and runs
as a non-root user with a read-only filesystem. Use it to check your container
integration before adapting the renderer to your application.

## Troubleshooting

| Symptom | Next step |
| --- | --- |
| `fullbleed` command is not found | Use `python -m fullbleed` from the environment where you installed it. |
| pip starts a Rust build | Upgrade pip and check that your Python/platform has a published wheel. Use `--only-binary=:all:` to require one; the [Docker starter](../guides/python-docker.md) demonstrates this in slim and Alpine images. |
| Permission or externally managed environment error | Install inside a virtual environment. |
| Missing characters | Register a font containing those characters; see [fonts and assets](../engine/assets.md). |

[Create your first PDF in Python →](quickstart.md) ·
[Render an invoice from the command line →](../cli/commands.md#render-the-northstar-invoice)
