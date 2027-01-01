---
title: Set a timeout for HTML to PDF in Python and FastAPI
description: Stop a slow Python PDF worker, limit concurrent requests and return a PDF from FastAPI. Try two illustrated print jobs with a downloadable project.
---

# Set a timeout for HTML to PDF in Python

When a print job takes too long, you may need to stop the work itself.
This Python example starts a fresh process per PDF. A timer in the parent
stops the worker when its time runs out. The next job can use that slot.

[Download the Python starter](../assets/isolated-worker/project.zip){ .md-button .md-button--primary }
[Read the worker source](https://github.com/fullbleed-engine/fullbleed-official/blob/07d5475268cd3bc699a9a2198c2e510c2690b42a/python/fullbleed/isolated.py){ .md-button }

## Use the built-in Python worker

With [Fullbleed 2.5.69](../getting-started/installation.md#wheel-index),
the worker comes with the engine. In a Python 3.10+ virtual environment, run

```sh
python -m pip install -i https://docs.fullbleed.dev/simple fullbleed==2.5.69
```

```python
from pathlib import Path
from fullbleed.isolated import render_pdf

pdf = render_pdf("<h1>Proof sheet</h1>", "h1 { color: navy }", timeout=5)
Path("proof.pdf").write_bytes(pdf)
```

For concurrent calls, import `Renderer` and `RenderError` from
`fullbleed.isolated`. Try the [three-page report](portrait-and-landscape-pdf.md#rotate-only-the-appendix)
for a complete example.

## Print two job sheets with PyPI 2.5.66

Unzip the starter. Open a terminal in the folder containing `press.py`
and `fullbleed_worker.py`. In a Python 3.10+ virtual environment, run

```sh
python -m pip install fullbleed==2.5.66
python press.py proof
```

Both jobs use an image named `proof.svg`. Each gets its own artwork in
memory. Open the two PDFs and check where the sun sits.

<div markdown="1" style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem">

[![Last Light, red sun on the right over navy hills, 130 sheets](../assets/isolated-worker/press-341.png)](../assets/isolated-worker/press-341.pdf)
[Last Light PDF](../assets/isolated-worker/press-341.pdf)

[![High Summer, gold sun on the left over purple hills, 85 sheets](../assets/isolated-worker/press-342.png)](../assets/isolated-worker/press-342.pdf)
[High Summer PDF](../assets/isolated-worker/press-342.pdf)

</div>

Change the edition size in `JOBS` in `press.py`. Run `python press.py revised`
to keep the originals. The pull list adds ten setup sheets to each edition.

## Give a job five seconds

Copy `fullbleed_worker.py` next to your application. The ZIP supplies
this module. Installing Fullbleed 2.5.66 alone gives you the engine.
Run this snippet from the project folder.

```python
from pathlib import Path
from fullbleed_worker import render_pdf

pdf = render_pdf(
    "<h1>Job 341</h1><p>Pull 130 sheets.</p>",
    "h1 { color: #b13821 }",
    timeout=5,
)
Path("pull-list.pdf").write_bytes(pdf)
```

The clock starts after the process launches. Input preparation, process
creation and cleanup take extra time. Allow for them in your HTTP timeout.
For many short, trusted jobs that can share an engine, [Python threads](python-concurrency.md)
avoid starting an interpreter for every PDF.

## Serve the sheets with FastAPI

The optional `app.py` looks up a fictional job by number. It accepts no
HTML or paths from the caller. Start it in the same environment.

```sh
python -m pip install fastapi==0.162.5 uvicorn==0.54.0
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Visit `http://127.0.0.1:8000/proof/341.pdf` or `/proof/342.pdf`.
Use Ctrl+C to stop the local server.

Keep one `Renderer` per application process. Here two requests can
print at once. A third gets a 503 with a two-second retry hint. Four
server processes with this setting could run eight print jobs at once.

```python
from importlib.resources import files

from fastapi import FastAPI, HTTPException, Response

from fullbleed_worker import Renderer, RenderError
from press import JOBS, document, proof

app = FastAPI()
jobs = {job.number: job for job in JOBS}
renderer = Renderer(max_workers=2)
font = files("fullbleed_assets").joinpath("fonts/Inter-Variable.ttf").read_bytes()


@app.get("/proof/{number}.pdf", response_class=Response)
def print_sheet(number: int):
    if number not in jobs:
        raise HTTPException(404, "Unknown edition")
    job = jobs[number]
    html, css = document(job)
    assets = {"Inter-Variable.ttf": font, "proof.svg": proof(job)}
    try:
        pdf = renderer.render_pdf(html, css, assets=assets, timeout=15)
    except RenderError as exc:
        if exc.code == "BUSY":
            raise HTTPException(503, "Try again", headers={"Retry-After": "2"}) from None
        if exc.code == "TIMEOUT":
            raise HTTPException(504, "Print job timed out") from None
        raise HTTPException(500, "Could not print this job") from None
    return Response(pdf, media_type="application/pdf", headers={
        "Content-Disposition": f'inline; filename="press-{number}.pdf"',
        "Cache-Control": "private, no-store",
    })
```

Before serving real orders, authenticate callers and check their access
to each record. Escape text when filling a template. Keep the list of
allowed [image and font bytes](bundled-assets.md) specific to the job.

## Handle timeouts and oversized jobs

If a small template times out, check whether a component adds many layers
of block wrappers. Fullbleed 2.5.71 fixes repeated layout work for that
case. [Try the two-page example](performance.md#nested-templates) before
raising the timeout.

The helper `render_pdf` shares four slots per Python process and defaults
to ten seconds. To change the limits, create a renderer once and call
`renderer.render_pdf` for each request.

```python
from fullbleed_worker import Renderer

renderer = Renderer(
    max_workers=2,
    max_input_bytes=2_000_000,
    max_output_bytes=4_000_000,
)
```

| `RenderError.code` | What happened | Next step |
| --- | --- | --- |
| `BUSY` | Every slot is occupied. No work was queued. | Retry later or put the job in your own queue. |
| `TIMEOUT` | The worker ran out of time. | Simplify the job or adjust the budget. |
| `INPUT_TOO_LARGE` | The input exceeded the limit, normally 8 MiB. | Count UTF-8 HTML, CSS, filenames and asset bytes together. |
| `OUTPUT_TOO_LARGE` | The PDF exceeded the limit, normally 16 MiB. | Reduce artwork size or split the document. |
| `ASSET_FILESYSTEM_BLOCKED` | An image would require a local file read. | Supply named bytes or a data URI. |
| `WORKER_UNAVAILABLE` | The worker could not start or load a compatible engine. | Check `python -I -c "import fullbleed"` in the same environment. |
| `WORKER_FAILED` | The worker exited without a complete response. | Check the host and its resource limits. |
| `RENDER_FAILED` | The engine rejected the job. | Inspect the template and supplied assets. |

**Memory and trust.** The worker checks output size after rendering.
A small PDF can still require a lot of memory to produce. Process
separation does not sandbox arbitrary HTML or sanitize links. Enforce
request size limits in your app and use OS memory, CPU and permission
limits when handling untrusted content.

For more ways to return PDFs from a web app, see [FastAPI, Flask and Django](web-frameworks.md).
