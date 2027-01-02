---
title: Check PDF changes in GitHub Actions or Python
description: Run a PDF visual diff in GitHub Actions, review inserted pages and save annotated reports. Check exact PDF bytes or test an invoice in Python.
---

# Catch PDF changes in pull requests

Keep an approved PDF alongside your template. Choose a visual comparison
to find changed pages, a [digest check](#check-the-pdf-bytes) for exact
bytes or the [Python project](#check-the-inputs-and-pdf-with-python)
to check fonts, templates and data as well.

## Compare visible changes

A due date changes on a one-page invoice. To see where, compare the new
PDF with the one you approved. This works with PDFs from other generators
too. The check runs on the GitHub runner.

### Try the Northstar invoice

1. Extract the [invoice starter](https://github.com/fullbleed-engine/pdf-action/releases/download/v1.0.0/examples.zip) at the root of a fresh repository. Keep `invoice.pdf` as your approved copy.
2. Save the workflow below in `.github/workflows/review.yml`. Commit the files and run **Review invoice** from **Actions** on the default branch. The first comparison should pass.
3. In a pull request, change `31 October 2026` to `30 October 2026` in `invoice.html`. The review should fail and list one changed page. Download **invoice-review** from the run to find the date in `comparison.pdf`.

```yaml
name: Review invoice
on: [workflow_dispatch, pull_request]
permissions:
  contents: read
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1
        with:
          persist-credentials: false
      - uses: fullbleed-engine/pdf-action@fb9f255d3832976bbeef1b5c62e3cc4f364f4659
        with:
          source: invoice.html
          css: invoice.css
          output: current.pdf
          artifact: ''
      - uses: fullbleed-engine/fullbleed-node/examples/compare@d05a65022341fd0377ff387cbe1485c2d4998977
        id: review
        with:
          original: invoice.pdf
          revision: current.pdf
      - uses: actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9
        if: ${{ !cancelled() && steps.review.outputs.different == 'true' }}
        with:
          name: invoice-review
          path: ${{ steps.review.outputs.report-directory }}
          retention-days: 7
```

The [working example](https://github.com/fullbleed-engine/pdf-action/blob/main/.github/workflows/visual-invoice.yml)
runs both versions side by side. It verifies the sample invoice against
the release checksum and expects a change in the second run.

### Connect an existing project

Replace the render step with your own build command. Set `original` and
`revision` to regular PDF files inside the workspace, with forward slashes.
Keep approved copies under review. If you change the baseline along with
the template, the check will compare against that new baseline.

The comparison uses Node.js 24 and a locked dependency install. It writes
a table in the job summary. The final step above shares a PDF and JSON
with people who can download artifacts. Remove that step for private
documents. Use a runner with only the permissions you need.

| Input under `with` | Behavior |
| --- | --- |
| `pairing: content` | Match similar pages in order. Choose `number` for fixed positions. |
| `tolerance: '16'` | Ignore RGB differences up to 16 per channel. Choose `'0'` for strict pixels. |
| `fail-on-change: 'false'` | Report differences without failing. File and comparison errors still fail. |

The `changed` output counts edited or resized pairs. The `added` and
`removed` outputs count whole pages. `different` is true for any of the three.
Check the [inserted page example](compare-pdf.md#find-an-inserted-page)
or [run the same check locally](compare-pdf.md#compare-pdfs-from-a-terminal).

Compare trusted, unlocked PDFs up to 20 MiB and 25 pages each. A match
at 108 dpi covers visible pixels and page sizes. Test reading order,
links, text extraction and print requirements separately.

## Check the PDF bytes

If you already have a Markdown or HTML file in GitHub, you can check just
the PDF bytes. [Set up the workflow](markdown-pdf.md#print-on-github-actions)
and open its PDF before copying the SHA-256 from the job summary.

For a working example, extract [the field guide project](https://github.com/fullbleed-engine/pdf-action/releases/download/v1.0.0/examples.zip)
into a new repository. Keep `README.md` unchanged and replace the Fullbleed step
in `.github/workflows/print.yml` with this one.

```yaml
      - uses: fullbleed-engine/pdf-action@fb9f255d3832976bbeef1b5c62e3cc4f364f4659 # v1.0.0
        with:
          preview: true
          expected-sha256: '6cfb71c698774b413697cadcee2cb7b7a0b431c2958ce8ff4a8a95c99928c02a'
```

1. Run **Print README**. This digest belongs to the [field guide](https://github.com/fullbleed-engine/pdf-action/releases/download/v1.0.0/guide.pdf).
   It matched on [Linux, macOS and Windows](https://github.com/fullbleed-engine/pdf-action/actions/runs/50550683190).
2. Change `Beacon Hill` in `README.md`, then run the workflow again.
   A mismatch fails the step after uploading the new PDF and page preview.
3. Download **document** under **Artifacts** and inspect the changes.
   If they are intentional, update the expected digest in the workflow.

A digest can change when metadata changes. It cannot tell you which pages
look different. When changing engines or templates, inspect the pages
before approving new bytes.

## Check the inputs and PDF with Python

Use the Python starter below when you also want to detect changed inputs
that happen to produce identical PDF bytes.

This starter uses the Northstar invoice from the [playground](../playground.md),
with local fonts and **Fullbleed 2.5.3**. The business and invoice data are fictional.
It includes the HTML/CSS, both baseline files, a Python runner, and a GitHub
Actions workflow.

[Download the complete project](../assets/pdf-regression/project.zip){ .md-button .md-button--primary }
[View the baseline PDF](../assets/pdf-regression/invoice.pdf){ .md-button }

Changing renderers? [Check which lines moved between pages](weasyprint-to-fullbleed.md)
before you approve a new baseline. The separate offline viewer accepts any two
trusted PDFs with extractable text.

## Run the check locally

Extract the ZIP. In a Python 3.10 or newer virtual environment, run these commands
from the extracted `fullbleed-pdf-regression` directory:

```bash
python -m pip install -r requirements.txt
python check.py
```

The unchanged example passes. The runner compares the input fingerprint and PDF
SHA-256 with `baseline.json`; `baseline.pdf` is the document you review visually.
It also rejects missing glyphs and an engine version different from the pin.

| File | Purpose |
| --- | --- |
| `baseline.pdf` and `baseline.json` | Committed, reviewed document and reproducibility record |
| `output/invoice.pdf` | Current render, including a render that fails the comparison |
| `output/preview/invoice_page1.png` | Current page preview |
| `output/render.json` | Structured result and failure codes |
| `output/candidate.json` | Current reproducibility record, separate from the baseline |

## Make a change and review it

Append this rule to `style.css`, then run `python check.py` again:

```css
h1 { color: #bc3022; }
```

The command exits with status **1** and reports `REPRO_INPUT_DRIFT` and
`REPRO_HASH_MISMATCH`. Both baseline files stay unchanged. These previews come
from the actual baseline and changed PDFs:

<div class="grid cards gallery" markdown>

- **Reviewed baseline**

    [![Northstar invoice with a dark green heading, restrained green accents, and a large amount due.](../assets/pdf-regression/invoice-1.png)](../assets/pdf-regression/invoice.pdf)

- **Changed heading**

    [![The same Northstar invoice with its heading changed to red.](../assets/pdf-regression/changed-invoice-1.png)](../assets/pdf-regression/changed-invoice.pdf)

</div>

Inspect both PDFs and every current page preview. If the change is intentional,
record it and run the check once more:

```bash
python check.py record
python check.py
```

`record` renders again and updates both baseline files only after that render
passes. Commit the template changes, `baseline.json`, and `baseline.pdf`
together. The CI workflow only checks; accepting a new baseline is a separate
review decision.

## Run it in GitHub Actions

Copy the entire extracted project, **including its hidden `.github` directory,
`.gitignore`, and `.gitattributes`**, into a new repository's root. Push it to
GitHub. The included workflow runs on pull requests and pushes to `main` or
`master`, installs the pinned wheel, then runs `python check.py`.

It uploads a **`pdf-review`** artifact even when the comparison fails. Download
that artifact from the workflow run to inspect the baseline, current PDF, PNG
previews, and JSON results. Artifacts are retained for seven days.

For an existing application, adjust the workflow's working directory and
dependency installation to your document project. Add its status check to your
branch rules if a failed comparison should prevent merging. Keep `record` out
of the CI check so a changed document cannot approve its own output.

## Keep the fixture predictable

Use fixed test data, local fonts, explicit assets, and a pinned engine version.
The included `.gitattributes` preserves the source line endings used by this
baseline. Relative asset paths let the project move between checkout locations.
Review engine upgrades and intentional data changes alongside template edits.

The comparison checks exact input fingerprints and PDF bytes. Even a comment
or whitespace edit can fail the input check without changing the visible PDF.
It does not assess whether the layout is good, compare images perceptually, or
validate accessibility or PDF standards. The baseline needs human review.

The starter's verifier exercises an unchanged relocated project, a visible CSS
change, an intentional baseline update, a subsequent pass, a malformed baseline,
and recovery. The retained Linux and Windows runs produce matching PDF and PNG
bytes for those six cases. Run it without changing your source baseline:

```bash
python verify.py --out output/verification
```

[Browse the pinned source](https://github.com/fullbleed-engine/fullbleed-official/tree/aaaaae153f4ef7f29bb410713561eb17ebdb937f/examples/pdf_regression) ·
[Read the verification record](../assets/pdf-regression/verification.json) ·
[Check the download hashes](../assets/pdf-regression/manifest.json)

Use [watch mode](render-watch.md) for quick feedback while editing, then run this
one-shot check for review. The [CLI reference](../cli/commands.md) describes the
underlying render and reproducibility options.

For batch jobs, you can also [check each record's selected-font coverage and page
range](compiled-batches.md) before delivery. That report API requires Fullbleed
2.5.46 or later; the downloadable regression starter retains its tested 2.5.3 pin.
