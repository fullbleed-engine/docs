---
title: Install Fullbleed for Python
description: Install Fullbleed on Python 3.10–3.15 for Windows, macOS, or Linux using a prebuilt wheel.
---
# Install Fullbleed for Python

Current stable Fullbleed supports standard-GIL CPython 3.10–3.15. Published wheels cover Windows, macOS, and Linux, including the architectures listed below.

```bash
python -m pip install fullbleed
python -m fullbleed --version
python -m fullbleed doctor --strict --json
```

Use `python3` if that is your Python command. The wheel bundles the engine and fonts; the core package has no required third-party Python runtime dependencies.

## Install 2.5.57 from GitHub { #python-257 }

Use this version for CSS Grid and flexbox on lists, inline-block links
with block children and the print color in `light-dark()`. The complete
[2.5.57 release](https://github.com/fullbleed-engine/fullbleed-official/releases/tag/v2.5.57)
is on GitHub while the [PyPI storage request](https://github.com/pypi/support/issues/13657)
is open. The plain pip command above can select an earlier version.

On Windows, macOS or Linux, run this in a fresh environment. Pip chooses
the wheel for your platform from the release assets.

```sh
python -m pip install --no-index --only-binary=:all: --find-links https://github.com/fullbleed-engine/fullbleed-official/releases/expanded_assets/v2.5.57 fullbleed==2.5.57
python -m fullbleed --version
```

[Check the SHA-256 digests](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.57/DISTRIBUTIONS.sha256.txt)
or try the [illustrated itinerary](rust.md#island-loop). The ZIP includes
a standalone Python script. Run `python print_island.py` in the extracted
folder to create `island.pdf` and `island.png`.

## Windows wheels for 2.5.56 { #windows-256 }

The Linux and macOS wheels are on PyPI. A [storage limit](https://github.com/pypi/support/issues/13657)
interrupted the upload before the Windows wheels and source archive reached PyPI.
The [GitHub release](https://github.com/fullbleed-engine/fullbleed-official/releases/tag/v2.5.56) has the complete set and
[file hashes](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.56/DISTRIBUTIONS.sha256.txt).

On Windows, let pip select the wheel for your Python installation.

```powershell
python -m pip install --only-binary=:all: --find-links https://github.com/fullbleed-engine/fullbleed-official/releases/expanded_assets/v2.5.56 fullbleed==2.5.56
python -m fullbleed demo
```

Or download the wheel directly for [x86-64](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.56/fullbleed-2.5.56-cp310-abi3-win_amd64.whl#sha256=24ebabba92c35e558d1c26ecc5c5ad640e23bf3631105d45251e385a94171e25), [ARM64](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.56/fullbleed-2.5.56-cp310-abi3-win_arm64.whl#sha256=1aa3d2ad33119eb67e4068a6cc82e51078be8a4253498314c09e9e757c56612f) or [32-bit x86](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.56/fullbleed-2.5.56-cp310-abi3-win32.whl#sha256=f6ff0155b43376ef2bb5d4401aa3bf819df45f162af41fab448acbe0ff83076f).
Use `python -m pip install` followed by the downloaded file path.
If you prefer PyPI alone on Windows, `fullbleed==2.5.55` includes the
editable demo. That version can flag a fully visible heading as overflow.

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
python -m pip install fullbleed
```

On macOS or Linux:

```bash
source .venv/bin/activate
python -m pip install fullbleed
```

## Published platforms

| Platform | Wheel targets |
| --- | --- |
| Windows | x86-64, x86, ARM64 |
| macOS | Intel, Apple silicon |
| Linux, manylinux2014 | x86-64, x86, ARM64, ARMv7, s390x, ppc64le |
| Linux, musllinux 1.2 | x86-64, x86, ARM64, ARMv7 |

The stable-ABI wheels cover supported CPython versions. For an unsupported target, a source build requires Rust; [source build instructions](https://github.com/fullbleed-engine/fullbleed-official#install) are in the engine repository.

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
