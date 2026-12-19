---
title: "Fullbleed CLI: render HTML/CSS to PDF and inspect output"
description: "Generate a styled invoice from the command line with a runnable HTML/CSS project, explicit fonts, PNG previews, and JSON inspection. Includes the Fullbleed command reference."
---
# Generate and inspect PDFs from the command line

The Python wheel includes the `fullbleed` command, print engine and bundled
fonts. Use the CLI to render local HTML/CSS, emit page previews and inspect the
resulting PDF from a script or terminal.

## Generate a PDF in one command { #demo }

With [uv](https://docs.astral.sh/uv/) installed, run the Python CLI in an
empty folder. The first run downloads the Fullbleed package. The
`--find-links` option lets uv use the [Windows wheels on GitHub](../getting-started/installation.md#windows-256).

```sh
uvx --find-links https://github.com/fullbleed-engine/fullbleed-official/releases/expanded_assets/v2.5.56 fullbleed@2.5.56 demo
```

Already installed **Fullbleed 2.5.56** with pip? Use `python -m fullbleed demo`
instead. Both commands create a new `fullbleed-demo` folder. Open
`fullbleed-demo/output/invoice.pdf`. Select the preview for the sample PDF.

[![Northstar Studio invoice with a mountain illustration, three design services and a total of USD 1,284.50.](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.56/fullbleed-2.5.56-demo.png){ width="360" }](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.56/fullbleed-2.5.56-demo.pdf)

### Make it yours

1. Edit `fullbleed-demo/data.json`. For a quick check, change `tax_rate`
   from `"0"` to `"0.075"`. Or choose **Save JSON** in the
   [invoice editor](../invoice-generator.md) and replace `data.json` with
   that file. The local template uses Letter paper and its own design.
2. Edit `templates/invoice.css` inside the project. Try changing the total's
   background from `#143e36` to `#34266b`. The illustration is inline SVG in
   `templates/invoice.html`.
3. From the directory where you created the project, rerun its Python script.

```sh
uv run --find-links https://github.com/fullbleed-engine/fullbleed-official/releases/expanded_assets/v2.5.56 --with fullbleed==2.5.56 fullbleed-demo/report.py
```

With pip, use `python fullbleed-demo/report.py`. With the original three
items and 7.5% tax, the subtotal is USD 1,284.50, tax is USD 96.34 and
the total is **USD 1,380.84**. Open `output/preview/invoice_page1.png`
inside the project to see the result rendered from the saved PDF.

The script replaces generated files in `output/`. Keep your edits in the
templates and `data.json`. Running `demo` again refuses an existing destination.
Use `fullbleed demo second` for a separate copy. To start with just the
sources, use `fullbleed new invoice my-invoice`.

For automation, `fullbleed demo my-project --json` returns paths to the
PDF, page previews and project files. Inspect the result format with
`fullbleed --schema demo`.

### Check the invoice

Run this from the directory that contains `fullbleed-demo`. It checks for
content outside the page and missing glyphs with the bundled Inter font.

```sh
uvx --find-links https://github.com/fullbleed-engine/fullbleed-official/releases/expanded_assets/v2.5.56 fullbleed@2.5.56 --json verify --html fullbleed-demo/output/invoice.html --css fullbleed-demo/templates/invoice.css --asset "@inter" --fail-on overflow --fail-on missing-glyphs
```

With pip, start with `python -m fullbleed --json verify` and use the same options after `verify`. The
unchanged invoice should return `"ok": true`. The HTML also links to a
stylesheet for browser previews. You may see a warning on stderr that
Fullbleed ignores that link. The command supplies the CSS with `--css`.

Read the JSON from stdout. If either check fails, the command returns a
nonzero exit code. Inspect the preview to see what moved.

In 2.5.55 the bold title could trigger a false overflow warning. Version
2.5.56 [checks the visible glyphs](https://github.com/fullbleed-engine/fullbleed-official/pull/206),
so the original 54 pt title can stay bold.

## Render the Northstar invoice

[Download the runnable CLI project](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.52/fullbleed-2.5.52-cli-demo.zip){ .md-button .md-button--primary }
[See the command and output](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.52/fullbleed-2.5.52-cli-preview.png){ .md-button }

Extract the ZIP and open a terminal in the directory containing `invoice.html`.
In an activated [Python virtual environment](../getting-started/installation.md#use-a-virtual-environment),
install the release used by this example:

```sh
python -m pip install --only-binary=:all: fullbleed==2.5.52
```

Run this command to create the invoice and its page preview:

```sh
fullbleed render --html invoice.html --css invoice.css --asset fonts/Inter-Variable.ttf --asset fonts/DMSerifDisplay-Regular.ttf --asset fonts/DMSerifDisplay-Italic.ttf --asset fonts/BebasNeue-Regular.ttf --out invoice.pdf --emit-image preview --image-dpi 100 --fail-on overflow --fail-on missing-glyphs
```

Open `invoice.pdf` or `preview/invoice_page1.png`. The project includes the
Northstar design, fictional invoice data, font files and their licenses. Edit
the content in `invoice.html` or the design in `invoice.css`, then rerun the
command. To rebuild after saves, append `--watch`; stop it with **Ctrl-C**.

Inspect the PDF's page count, version and other metadata as JSON:

```sh
fullbleed inspect pdf invoice.pdf --json
```

The unchanged sample produces one A4 page. Its retained Windows x64 run checked
the invoice text, amounts, embedded fonts and page bounds with independent PDF
readers; repeated renders produced the same PDF bytes. The ZIP includes those
checks and file hashes. Review your own final pages after editing the template.

If your shell cannot find `fullbleed`, replace it with `python -m fullbleed`
using the Python environment where you installed the package. Use `python3`
where that is your Python command. The renderer uses your local inputs and does
not execute JavaScript or load a live web page.

For an invoice whose amounts are calculated from application data, continue to
the [Python invoice starter](../guides/invoices.md). For automatic rebuilds and
preview-refresh behavior, see the [watch-mode walkthrough](../guides/render-watch.md).

## Command reference

The reference below was imported from [v2.5.48](https://github.com/fullbleed-engine/fullbleed-official/blob/0997487693615434e8f3d45422ab5a89e67f4d71/docs/cli.md). The standalone Northstar ZIP uses **2.5.52**. The [demo command](#demo) uses **2.5.56**. Check the installed runtime for your exact version.

Executable entrypoint:

- `fullbleed`

Python module entrypoints:

- `python -m fullbleed_cli`
- `python -m fullbleed` (delegates to CLI)

## Global flags

- `--json`: emit JSON result payloads
- `--json-only`: strict machine mode (`--json`, no prompts)
- `--schema`: print schema envelope for the requested command
- `--config`
- `--log-level`
- `--no-color`
- `--no-prompts`

## Command groups

Core render pipeline:

- `render`
- `verify`
- `plan`
- `run`
- `finalize` (template composition workflow)
- `inspect` (PDF metadata + compatibility inspection)

Diagnostics and introspection:

- `doctor`
- `capabilities`
- `agent-contract` / `agent-manifest`
- `agent manifest|skill-path|export-skill|install-skill`
- `agent-acceptance prepare|verify|run`
- `mcp`
- `compliance`
- `debug-perf`
- `debug-jit`

Asset/cache:

- `assets list|info|install|verify|lock`
- `cache dir|prune`

Project generation:

- [`demo`](#demo) (create and render an invoice)
- `init`
- `new`

## Agent runtime truth

`fullbleed agent-contract --format json` emits `fullbleed.agent_contract.v1`, the canonical semantic and technical contract generated by the installed runtime. `fullbleed agent-manifest --json` and `fullbleed agent manifest --json` are aliases. The contract includes:

- product identity and installed version;
- recommendation boundary and workflows;
- runtime capabilities and supported PDF profiles;
- parser-derived commands/options and result schemas;
- supported inputs/outputs, examples, and limitations;
- the first-party Agent Skill and MCP surface;
- cold-agent acceptance scenarios.

Other generated views use the same payload:

```bash
fullbleed agent-contract --format markdown
fullbleed agent-contract --format llms
```

The built wheel, not committed prose, is authoritative. Release CI regenerates and checks `fullbleed-agent-contract.json`, `cli_schema.md`, and `llms.txt` from the installed wheel.

The bundled, vendor-neutral Agent Skill can be inspected or safely copied into an absent or empty target:

```bash
fullbleed agent skill-path --json
fullbleed agent export-skill .agents/skills/fullbleed --json
```

`fullbleed agent-acceptance prepare|verify|run` creates isolated invoice, report, accessible-document, PDF-template, and compiled-VDP tasks for testing unfamiliar agents. See `agent_acceptance/README.md` for the isolation and judging contract.

`fullbleed mcp --root .` starts the dependency-free first-party stdio adapter. `fullbleed-mcp` is the separately distributed discovery wrapper; both entrypoints use the same runtime implementation and workspace path policy.

## Core workflow commands

## `render`

Render HTML/CSS to PDF and optionally emit diagnostics/artifacts.

High-value options:

- input: `--html` / `--html-str`, `--css`, `--css-str`
- output: `--out`
- assets: `--asset`, `--asset-kind`, `--asset-name`, `--asset-trusted`
- template compose (auto-finalize): `--template-binding`, `--templates`, `--template-dx`, `--template-dy`
- page/pdf: `--page-size`, `--page-width`, `--page-height`, `--margin`, `--pdf-version`, `--pdf-profile`
- diagnostics: `--emit-jit`, `--emit-perf`, `--emit-glyph-report`, `--emit-page-data`, `--emit-compose-plan`
- image artifacts: `--emit-image`, `--image-dpi`
- policy: `--profile`, `--fail-on`, `--allow-fallbacks`, budget flags
- reproducibility: `--deterministic-hash`, `--repro-record`, `--repro-check`
- development (2.5.0+): `--watch`, repeatable `--watch-path`, `--watch-interval`, `--watch-debounce`; see [automatic rebuilds](https://github.com/fullbleed-engine/fullbleed-official/blob/0997487693615434e8f3d45422ab5a89e67f4d71/docs/render-watch.md)

Template auto-compose notes:
- When `--templates` is set on `render`, CLI renders overlay, resolves template bindings, and finalizes via Rust compose in one command.
- Requires `--template-binding` and file output (`--out` cannot be `-`).
- When `--emit-image` is used with template auto-compose, image artifacts are emitted from the finalized composed PDF (not overlay-only preview) via native Rust rasterization in the engine.
- `--deterministic-hash` writes PDF SHA-256 by default; when `--emit-image` is set, it writes an artifact-set digest (`fullbleed.artifact_digest.v1`) computed from PDF SHA-256 plus ordered page-image SHA-256 values.

### Use the bundled Inter font

Render an existing HTML/CSS template without locating or downloading a font:

```bash
python -m fullbleed render --html invoice.html --css invoice.css --asset "@inter" --out invoice.pdf
```

Use `font-family: Inter` in the stylesheet. `--asset "@inter"` registers the
font already inside the installed package; it does not consult a system font
directory or fetch a remote asset. Quote `@` references in PowerShell.

`python -m fullbleed assets list --json` lists built-in `render_refs` and
`install_refs`. To copy Inter and its OFL license into a project, use
`python -m fullbleed assets install inter --vendor vendor`. The `info`, `verify`,
and `lock --add inter` commands use the same bundled font bytes. Explicit
built-in versions must match an included version, such as `"@inter@4.0"`;
an unavailable version fails instead of relabeling the bundled file.
Installing a bundled asset also rejects an existing destination file with
different contents. Choose another vendor directory to retain a customized
font or stylesheet; matching files can be installed again.

### Reproducibility checks

Use `--repro-record baseline.json` to retain the input fingerprint and PDF digest
from a reviewed render. Use `--repro-check baseline.json` on subsequent renders.
Changed inputs or PDF bytes return a nonzero exit status with structured failure
codes. The PDF and requested previews remain available for inspection.

Use **2.5.3 or newer** for this gate: earlier versions could report a pass for an
empty object or a record without hashes. Records must use
`fullbleed.repro_record.v1` and contain valid `input_fingerprint_sha256` and
`output_pdf_sha256` values. Inspect the installed definition with
`fullbleed --schema repro-record`.

Malformed records return `REPRO_RECORD_INVALID`. A recorded asset lock detects
changes to its contents or presence with `REPRO_LOCK_MISMATCH`. To save a candidate
record while checking, combine `--repro-check baseline.json` with
`--repro-record candidate.json`; the paths must refer to different files.
`REPRO_RECORD_CONFLICT` prevents a check from replacing its own baseline.

Keep the engine version, input data, options, metadata, and font/image bytes
pinned. Use project-relative asset paths from a consistent working directory when
sharing a baseline between machines. An input fingerprint may change even when
the PDF looks the same. Inspect the PDF and every preview before intentionally
recording a new baseline; CI should check the committed record, not refresh it.
Matching bytes do not establish visual correctness, accessibility, or conformance.

### PDF profiles

PDF profile targets include `none`, `pdfa1a`, `pdfa1b`, `pdfa2a`, `pdfa2b`,
`pdfa2u`, `pdfa3a`, `pdfa3b`, `pdfa3u`, `pdfa4`, `pdfa4e`, `pdfa4f`,
`pdfx4`, `pdfua1`, `pdfua2`, `pdfvt1`, `wtpdf1r`, `wtpdf1a`, and `tagged`. Aliases `a`, `ua`, `vt`, `wt1r`, `wt1a`, `pdf/a`, `pdf/ua`, and
`pdf/vt` normalize to the canonical profile names in manifests and capability
output. PDF/A and PDF/X/VT profiles require `--output-intent-icc`; PDF/A,
PDF/X/VT, PDF/UA, and WTPDF text output requires embedded fonts and fails with
an actionable font-asset hint. `pdfa4`,
`pdfa4e`, `pdfa4f`, `pdfua2`, `wtpdf1r`, and `wtpdf1a` emit PDF 2.0
automatically.

Profile conformance gate:

`pdfx4` and `pdfvt1` force PDF 1.6 and require `--document-title` and an explicit
`--timestamp current`, `--timestamp YYYY-MM-DDTHH:MM:SSZ`, or
`--timestamp-source SOURCE_DATE_EPOCH`. `--pdf-vt-job` accepts a JSON description
or path. See [PDF/VT composition](../guides/print-output.md) for grouping and DPM rules. `render`
and `verify` parse the resulting print artifact and expose the internal writer
contract result separately from independent conformance validation.

```bash
python tools/validate_pdf_profiles.py \
  --out output/conformance_validation \
  --download-verapdf \
  --install-pdf-oxide \
  --strict-external
```

The harness generates deterministic specimens for `pdfa1a`, `pdfa1b`,
`pdfa2a`, `pdfa2b`, `pdfa2u`, `pdfa3a`, `pdfa3b`, `pdfa3u`, `pdfa4`,
`pdfa4e`, `pdfa4f`, `pdfua1`, `pdfua2`, `wtpdf1r`, `wtpdf1a`, `pdfx4`, and `pdfvt1`;
runs FullBleed inspect and JIT profile checks; replays each render for
byte-for-byte SHA-256 determinism; runs veraPDF for PDF/A and PDF/UA; and runs
`pdf_oxide` PDF/X-4 validation for `pdfx4` and the PDF/X-4 base of `pdfvt1`.
WTPDF profiles are validated with veraPDF `wt1r`/`wt1a` and checked for PDF
Declaration evidence. PDF/A-4f is additionally checked for its associated `EmbeddedFiles` name tree.
PDF/VT is additionally checked for PDF/VT identification, matching modification
dates, and a parsed DPart graph: catalog `DPartRoot`, root `DPartRootNode`,
`NodeNameList [/Job /Record /Document]`, leaf `DPart` page range, and page `/DPart` references.
The gate also renders a supplemental multipage PDF/VT specimen to prove the
`/Start` and `/End` range. The inspect report exposes those PDF/VT graph checks
as individual boolean fields as well as the aggregate `pdfvt_dpart_graph_valid`
gate.
A dedicated PDF/VT
preflight tool is still required for third-party PDF/VT certification; wire one
into the same gate with `--pdfvt-cmd "tool --input {pdf}" --pdfvt-version-cmd "tool --version" --require-dedicated-pdfvt`.

Default Fullbleed Python wheels are built with `--features python,svg_raster`.
Use the same feature set for local source builds when testing
`--svg-raster-fallback`.

## `verify`

Same pipeline as render but tuned for validation/preflight usage. Can emit PDF optionally with `--emit-pdf`.

## `plan`

Generates normalized compile manifest (`fullbleed.compiler_input.v1`) and warnings (for example remote refs without allow flag).

Use `--emit-manifest <path>` to persist manifest JSON.

Template composition planning:
- with `--templates` + `--template-binding`, `plan` resolves template bindings and compose plan rows.
- use `--emit-compose-plan <path>` to write `fullbleed.compose_plan.v1`.

## `run`

Runs a Python entrypoint and renders with that returned engine:

```bash
fullbleed run report:engine --html input.html --css styles.css --out out.pdf
```

Entrypoint can be `module:name` or `path/to/file.py:name`.

## `finalize`

Template composition command group:

- `fullbleed finalize stamp --template <template.pdf> --overlay <overlay.pdf> --out <final.pdf>`
- `fullbleed finalize compose --templates <dir> --plan <plan.json> --overlay <overlay.pdf> --out <final.pdf>`
- Stamp placement controls: `--dx <pt> --dy <pt>` for explicit overlay translation when needed.

Current state:
- `stamp` is implemented through the Rust core finalize path with strict checks and JSON result envelope
- `compose` is implemented as a Rust-backed baseline with strict plan/catalog validation

## `inspect`

Inspection command group:

- `fullbleed inspect pdf <path> [--json]`
- `fullbleed inspect pdf-batch <path...> [--list paths.txt] [--json]`
- `fullbleed inspect templates --templates <dir|json> [--json]`

Use this to read canonical PDF metadata from the Rust inspector without rendering:

- `pdf_version`
- `page_count`
- `encrypted`
- `file_size_bytes`
- composition compatibility (`supported`, `issues`)

Schema target:

- `fullbleed.inspect_pdf.v1`
- `fullbleed.inspect_pdf_batch.v1`
- `fullbleed.inspect_templates.v1`

## `new`

Template/project bootstrap command group:

- Local templates:
  - `fullbleed new local accessible <path>`
  - `fullbleed new local invoice <path>`
  - `fullbleed new local reference <path>`
  - `fullbleed new local statement <path>`
  - Compatibility aliases are still supported:
    - `fullbleed new accessible <path>`
    - `fullbleed new invoice <path>`
    - `fullbleed new reference <path>`
    - `fullbleed new statement <path>`
- Remote registry:
  - `fullbleed new list [--registry <manifest-url>]`
  - `fullbleed new search <query> [--tag <tag>] [--registry <manifest-url>]`
  - `fullbleed new remote <template_id> [path] [--version latest|<x.y.z>] [--registry <manifest-url>]`

Practical notes:

- `new local invoice` and `new local statement` include editable `data.json`, HTML/CSS templates, and a runnable `report.py`. Run `python <path>/report.py` to calculate amounts and write a PDF with embedded Inter, PNG previews, and a run report. Their READMEs describe placeholder syntax and decimal rounding.
- `new local accessible` seeds a verbose accessibility-first project that renders through `fullbleed.accessibility.AccessibilityEngine` and emits engine verifier, PMR, PDF/UA seed checks, and non-visual trace artifacts by default.
- `new local reference` seeds the canonical static PDF reference scaffold, including component layers, local SVG/raster assets, page data, PDF/PNG previews, and validation reports.
- Default registry URL can be overridden with `--registry` or `FULLBLEED_TEMPLATE_REGISTRY`.
- `new remote --dry-run` resolves template/release metadata without downloading archives.
- Remote install verifies archive SHA256 before extraction and blocks path traversal in zip contents.

## `init`

`fullbleed init <path> --json` creates the standard project scaffold and reports `artifacts` plus structured `next_actions`. New projects include `AGENTS.md` so later coding-agent sessions retain the existing Fullbleed pipeline, inspect runtime capabilities before assuming support, render previews after layout changes, and validate before delivery.

## Machine-mode schemas

`--schema` returns:

- envelope schema: `fullbleed.schema.v1`
- inferred target schema for the command/subcommand
- schema definition when available

Examples:

```bash
fullbleed --schema render
fullbleed --schema assets list
fullbleed --schema inspect templates
```

## Fail-on policy

Supported checks:

- `overflow`
- `missing-glyphs`
- `font-subst`
- `budget`

Budget limits:

- `--budget-max-pages`
- `--budget-max-bytes`
- `--budget-max-ms`

Set `--allow-fallbacks` to permit fallback-related signals without failing.

## Assets and cache commands

Use:

- `fullbleed assets install @bootstrap`
- `fullbleed assets install inter`
- `fullbleed assets lock`
- `fullbleed cache dir`
- `fullbleed cache prune --dry-run`

Note:
- `@noto-sans` remains available for broader glyph coverage, but it has a larger font payload and should be installed intentionally.

Project-aware installs default to `./vendor/`; use `--global` for cache install behavior.

## Compliance command

`fullbleed compliance` emits a policy report (`fullbleed.compliance.v1`) including:

- licensing file checks
- third-party notice checks
- audit artifact staleness checks
- MIT package-license metadata consistency

Use `--strict` for non-zero exit on flags.

## Recommended CI usage

1. Use `--json-only` outputs
2. Enable `--fail-on` checks for your quality gates
3. Emit deterministic and repro artifacts
4. Parse command schema ids and output contracts in CI tooling
