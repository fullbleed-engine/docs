# Fullbleed documentation site

Published at https://docs.fullbleed.dev/ using GitHub Pages.

```bash
python -m pip install -r requirements.txt
rustup target add wasm32-wasip1
python tools/build_playground.py
node tools/verify_playground.mjs
python tools/build_browser_starter.py
python tools/build_react_starter.py
python tools/build_vue_starter.py
python -m mkdocs build --strict
python tools/prepare_css_corpus_site.py site
python tools/test_conda_channel.py
python tools/prepare_conda_channel.py site
python tools/check_site.py site
python -m pip install -r tools/browser-requirements.txt
python -m playwright install chromium
python tools/check_guide_directory.py --site site --out output/guide-directory
python -m http.server 8000 --directory site
```

Changes to `main` build, check internal links and metadata, then deploy through `.github/workflows/docs.yml`. Pull requests run the same build checks without deployment.

## Add a guide

When adding a page under `docs/guides/` or `docs/getting-started/`, link it
once from `docs/guides/index.md`. Choose its section by task and use
`data-for` for the environments the example supports. The directory adds
JavaScript to browser and Node.js examples automatically. Optional
`data-search` terms can include other names for the same tool.

The browser check compares the visible links with the Markdown files
while JavaScript is off, then tests the filters, links and history.
Choose a fresh output directory for each run.

## Add a browser tool

In `docs/tools.md`, link the working editor and a guide that explains the
same task. Keep both links in the HTML so a visitor can reach them with
scripts disabled. Separate the input formats with a middle dot surrounded
by spaces. Use `data-terms` for synonyms and `data-group` for one or more
of the existing filters.

Update the editor list in `tools/check_pdf_tools.py`. The guide directory
command above also checks these links, filters, keyboard focus and history.
Test a download from the live editor with its sample data before adding it.

To update the general and tools link previews, run the command at the top
of `tools/render_share_cards.py` and review the PDF and PNG pairs together.
Component pages keep their own preview.

## Update the Conda channel

The two publishing workflows use `tools/prepare_conda_channel.py` after MkDocs.
Both check the Python release inventory and the final archive digests in
`tools/conda-release.json`. The native libraries stay byte-for-byte identical to
the published wheels. The python link type directs Conda to the environment's
site-packages directory and creates the CLI. Each platform index selects its own
packages from the [GitHub release](https://github.com/fullbleed-engine/docs/releases/tag/conda-packages)
using [CEP 15](https://conda.org/learn/ceps/cep-0015/). The `noarch` index is empty.
Keep the original 2.5.59 and 2.5.60 downloads on Pages for saved package URLs.

1. Select a reviewed stable version from `tools/python-releases`. In the
   Conda release file set the version, release timestamp in seconds since the
   Unix epoch and build number. Start at zero for a new release. Increment
   the build number if repackaging the same version.
2. Run `python tools/prepare_conda_channel.py output --candidate` with a
   fresh `output/conda-candidate` destination. To work offline, pass
   `--wheels DIRECTORY` with the release wheels. Verify the source and package
   hashes in `packages.json` before updating the per-platform digest map.
3. Upload only new `.tar.bz2` files to the `conda-packages` release in
   `fullbleed-engine/docs`. Never overwrite an existing file. Compare the
   SHA-256 of every published download with `conda-candidate/SHA256SUMS`
   before publishing the index. Online builds also check each download against
   the locally built archive byte for byte. The index uses a shared location,
   so all archive names must be unique across platforms.
4. Run the unit tests and build commands above. With Micromamba on PATH and
   pypdf installed in the test runner, run
   `python tools/check_conda_install.py --channel site/conda --out output/conda-test`.
   Use `--upgrade 3.13` to test relinking after changing interpreters.
   The check uses a fresh temporary prefix and requires an unused output path.
5. Update `docs/conda.md` and `docs/getting-started/installation.md`.
   Review the five native installs in the **Conda package installs** workflow
   before merging. After the full site is deployed, run that workflow with
   **Install from the deployed Fullbleed channel** selected.

The top-level release defines `environment.yml` and `packages.json`. To keep a
saved environment installable, include its version, timestamp, build number
and reviewed platform hashes in the flat `previous` list. Supply wheels for
all listed releases when building offline. Even `--candidate` checks previous
packages against their original digests. Check `SHA256SUMS` and platform
indexes for both current and retained builds. Keep the corresponding GitHub
releases and versioned pip locks available.

The [thermal receipt generator](docs/receipt-generator.md) passes its print
width to the playground worker. Its optional adapter reads normal-flow box
positions from the pinned crate before writing one fitted PDF and PNG.
When updating the engine, check the event format in `playground/engine/src/receipt.rs`
against the Python trace in `docs/assets/receipt-generator/python/paper.py`.
The normal playground never sends a receipt width. When changing the starter,
run `python tools/build_receipt_starter.py` and render the extracted project
to update `docs/assets/receipt-generator/sample.pdf`. The checks compare the
archive members with the source files and replay both Python downloads.

After building the site, use the browser requirements and a separate Python
environment with `docs/assets/receipt-generator/python/requirements.txt`.
Run `node --test tools/test_receipt.mjs` and
`python tools/check_receipt_generator.py --site site --out output/receipt-chrome --python PATH_TO_RECEIPT_PYTHON`.
Repeat with `--browser firefox` and `--browser webkit` and fresh output directories.
The Chrome run executes the exact downloaded project on synthetic data.

The CSS evidence browser uses `docs/assets/css-corpus/published.json` to pin an
existing release archive by SHA-256. `prepare_css_corpus_site.py` verifies its
published-wheel identity, complete inventory and original file manifest before
copying PDFs and previews into the built site. Large evidence files stay in
release storage. Pass `--archive /path/to/verified.zip` to use a local copy.
After another MkDocs build, run the preparation step again before serving `site`.
Earlier published manifests live in `docs/assets/css-corpus/history/`. The same
preparation command verifies and materializes them too, preserving their versioned
PDF, image, and index URLs when the current explorer advances. Keep the historical
manifest bytes unchanged; the browser check verifies old PASS, FAIL, and disputed
PDF URLs alongside the current interactive results.
An optional `shareImagesFrom` pin lets a release reuse previews. Use
`shareFilesFrom` to reuse PDFs and any other matching previews. Each pin
must refer to an earlier entry in the build. The builder compares bytes
for the same fixture path and writes a local copy when they differ. Set
`compressReport` to serve a ZIP of the original `report.json`. The browser
check verifies the extracted bytes against the run record.

The package selector uses the generated `versions.json` inventory. Shared case
URLs include `version=...`, and changing versions preserves the selected case
and filters so readers can inspect the same fixture across retained releases.
Its markup loads `explorer-v2.js` and `explorer-v2.css`; keep the original
`explorer.js` and `explorer.css` unchanged so cached earlier pages retain a
compatible script and stylesheet during deployment.
The new script loads after its markup and before the theme script. This lets it
migrate legacy `q` fixture links to `query` before the theme can open its global
search overlay. Keep the mobile shared-link and download checks when changing
this loading order.

With Playwright 1.63.0, its Chrome browser, and pypdf 6.19.0 installed, run
`python tools/check_css_explorer.py --site site --out output/css-explorer-ui`.
It checks filters, shared URLs, original PDF downloads, mobile layouts and an
unavailable-index fallback. Choose a new output directory for each evidence run.

Building all browser demos needs Rust and Node 22.12 or newer. CI uses Rust
1.97.0 and Node 22. Its locked adapter compiles the published engine; it does not
modify or vendor the engine source. See [playground/README.md](playground/README.md)
for limits, privacy behavior, and native/WASI verification.

The browser, React, and Vue builds also create `edit-online.html` beside each
verified project ZIP. These plain HTML forms open the exact source files in
StackBlitz through the [POST API](https://developer.stackblitz.com/platform/api/post-api).
Keep the homepage and respective guides linked to these generated launchers so
package updates reach both the download and the online editor. All use
`tools/online_starter.html`; run `tools/check_online_starter.py` with `browser`,
`react`, or `vue` to verify the submitted files locally without creating
third-party projects.

## Updating a release

Reference pages come from the engine repository's release tag. Keep hand-authored introductions and guides here; import API, CLI, CSS, architecture, print, and performance references with:

```bash
python tools/sync_reference.py --source /path/to/fullbleed-official --ref v2.5.22
```

`docs/reference-source.json` records the exact source commit. Use a built, installed release wheel to rerun examples and review the final PDFs and previews before replacing downloadable artifacts. `docs/assets/examples/verification.json` records the checks performed on published examples.

To verify the introductory examples, start in a clean virtual environment with
CPython 3.10 or newer. Build the local index from the checked-in release
inventories, then install the newest compatible wheel from GitHub.

```sh
python tools/python_wheels.py output/python-index
python -m pip install --no-index --only-binary=:all: --find-links output/python-index/simple/fullbleed/index.html fullbleed
python -I tools/verify_quickstarts.py
```

The verifier checks that the installed version matches the guide and runs
the Python snippets directly from five introductory pages, checks their PDF
text, embedded fonts and page counts, and exercises the documented project
commands. It runs both Python quickstart tabs and requires their PDFs and previews
to match byte for byte. CI retains the outputs and structured report. Older
showcase, playground, and tutorial downloads keep their own verified release pins.

The tagged C# notice lives in `examples/dotnet-accessibility`. When updating it,
restore its lockfile from public NuGet, render both `ua1` and `ua2`, and review
the final PDFs and native preview before replacing `docs/assets/dotnet-accessibility`.
Run `python tools/build_dotnet_accessibility_starter.py` to rebuild the stable
ZIP and source manifest, then `python tools/verify_dotnet_accessibility.py`.
The verifier needs the .NET 10 SDK, Java 21 or later, and `pypdf==6.19.0`; it
downloads a checksum-pinned veraPDF 1.30.2 validator. These are maintainer checks,
not dependencies of the console application. Pass `--refresh-evidence` when
updating the downloadable reports; it writes `verification.json`,
`verapdf-ua1.json` and `verapdf-ua2.json` only after rendering and validation pass.
CI verifies the actual ZIP in isolated published applications on Windows and
Linux and checks that the retained reports still describe those specimens.

The C# component invoice lives in `examples/dotnet-components`. Its two C# files,
fonts and licenses retain the exact source hashes in `upstream.json`; the standalone
project uses a pinned NuGet dependency and .NET 10. Restore the public package lock,
run `python tools/build_dotnet_component_starter.py`, then
`python tools/verify_dotnet_component_starter.py --out output/new-component-check`.
The verifier extracts the actual ZIP into a fresh consumer, executes the unchanged
program, tests five data edits, and compiles all six C# blocks from the public guide.
It requires .NET 10, pypdf 6.19.0, pypdfium2 5.14.0 and Pillow 12.3.0. Use
`--refresh-assets` only when reviewing new downloadable PDF and PNG output, then
rebuild the ZIP manifest. Windows and Linux checks gate deployment. Older HTML/CSS,
web and accessibility starters retain their own verified package pins.

When changing the canonical domain, update `site_url`, `docs/robots.txt`, and this README, configure GitHub Pages, and verify DNS, HTTPS, sitemap URLs, and redirects. Keep the GitHub Pages URL until the custom domain is working.

Fullbleed is MIT licensed. Do not publish unsupported performance comparisons, standards conformance claims, or stale licensing statements. Retain old page URLs through the redirect map when consolidating reference material.

The Matplotlib report lives in `examples/matplotlib-report`. Install its pinned
requirements and the independent PDF readers from the `matplotlib` CI job, then
run `python tools/build_matplotlib_starter.py` and
`python tools/verify_matplotlib_starter.py`. The verifier extracts the actual ZIP,
executes its source and the guide snippet, inspects vector/PDF content, and tests
replay, customization and invalid data. Use `--update-assets` only after reviewing
both report pages; otherwise the verifier compares the output to the published
PDF. New evidence runs need a fresh `--out` directory. CI retains Windows and
Linux results and requires both jobs before deployment.

The Laravel queued-PDF example lives in `examples/laravel-pdf`. Run
`python tools/build_laravel_starter.py` to rebuild its deterministic ZIP. The
verifier, `python tools/verify_laravel_starter.py --browser chromium`, needs PHP,
Composer, the pinned Fullbleed wheel, independent PDF readers and Playwright.
It extracts the ZIP into a new output directory, installs the Composer lockfile,
then exercises real HTTP, database queues, retries, expiry and browser downloads.
Use `--refresh-assets` only when replacing the reviewed specimen and report.
CI tests PHP 8.4 and 8.5 on Linux and verifies that PHP 8.3 is rejected before
configuration is created. SQLite's immediate transaction locking is required
for concurrent submissions; the pinned Laravel version applies it only on PHP
8.4 and later. Evidence uploads exclude
the extracted application's generated `.env`, private database and vendor tree.

The Streamlit sales-report app lives in `examples/streamlit-report`. Install its
pinned requirements plus the readers and Playwright from the `streamlit` CI job.
Run `python tools/build_streamlit_starter.py`, then
`python tools/verify_streamlit_starter.py --browser chromium` after installing
Playwright's Chromium. The verifier tests the actual extracted ZIP, independent
PDF readers and two real browser sessions. Use a fresh `--out` directory for
each run. `--refresh-assets` replaces the specimen, PDFium thumbnails, app
screenshot and verification record after the checks pass; review those images
before committing. Windows and Linux checks gate deployment.

## Publishing Python wheels

The MkDocs hook in `tools/python_wheels.py` builds `/simple/`, the wheel list at
`/simple/fullbleed/` and the per-version pip requirements under `/install/`.
It builds offline from `tools/python-releases/<version>.json`. The binaries
stay on the official GitHub release. Keep older inventories so that a pinned
install continues to work.

Before adding a stable release, verify its tag object, commit and workflow
run against the release repository. Match every file name, byte count and
SHA-256 against the original distribution artifact and the published downloads.
Check the wheel metadata for Python support and runtime dependencies. Include
the source archive in the inventory for comparison. The index offers only
wheels. Review the platform list, ABI, Python requirement and generated install
instructions when support changes.

Run `python tools/test_python_wheels.py` and the strict site build. Update
the installation guide, home page, Python and CLI examples, and the invoice
install step in the full documentation workflow. The introductory examples
also retain an independent PyPI compatibility check. Use the full Pages build
for an inventory change. After deployment, check a clean pip install, the
versioned requirements and the uv example against the live site.

## Search discovery

The site publishes an XML sitemap and crawlable canonical URLs. When the optional
`INDEXNOW_KEY` repository secret is configured, deployment also hosts its ownership
file for [IndexNow](https://www.indexnow.org/documentation). Keep the key out of
source and logs. Pull-request builds do not receive it.

After a substantive content update or migration, notify IndexNow of the changed
`docs.fullbleed.dev` URLs using its documented API. Do not repeatedly resubmit
unchanged pages. An accepted notification means the URLs were received; it does
not establish search indexing or ranking.
