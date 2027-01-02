---
title: PDF guides by language, framework and task
description: Find a Fullbleed quickstart or working PDF example for Python, JavaScript, Java, Kotlin, Go, Rust, PHP, Ruby, C# and the command line. Browse by framework or document type.
hide:
  - toc
search:
  boost: 0.5
---

<link rel="stylesheet" href="../stylesheets/guides.css">

# Find a PDF guide { .guide-title }

Choose a language or search by task. To make a PDF now, [open a free browser tool](../tools.md) or [browse finished designs](../examples.md).

<form id="guide-filters" role="search" aria-label="PDF guides" hidden>
  <label for="guide-query">Search the guides</label>
  <div class="guide-query">
    <svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2"><circle cx="10" cy="10" r="7"/><path d="M15 15l6 6"/></svg>
    <input type="search" id="guide-query" autocomplete="off" maxlength="100" placeholder="Try React, Django or CSV" aria-controls="guide-directory">
  </div>
  <div class="guide-stacks" role="group" aria-label="Filter by language or environment">
    <button type="button" data-stack="all">All</button>
    <button type="button" data-stack="python">Python</button>
    <button type="button" data-stack="javascript">JavaScript</button>
    <button type="button" data-stack="node">Node.js</button>
    <button type="button" data-stack="browser">Browser</button>
    <button type="button" data-stack="java">Java / Kotlin</button>
    <button type="button" data-stack="go">Go</button>
    <button type="button" data-stack="rust">Rust</button>
    <button type="button" data-stack="dotnet">C# / .NET</button>
    <button type="button" data-stack="php">PHP</button>
    <button type="button" data-stack="ruby">Ruby</button>
    <button type="button" data-stack="cli">CLI</button>
  </div>
  <div class="guide-summary">
    <span role="status" aria-atomic="true"></span>
    <button type="button" data-reset>Clear filters</button>
  </div>
</form>

<div id="no-guides" hidden>
  <strong>No matching guides</strong>
  <p>Try a shorter search or choose All to see other languages.</p>
</div>

<div id="guide-directory" markdown>

## Get started

- [**Python quickstart** <span>Make your first PDF with HTML and CSS or Python functions.</span>](../getting-started/quickstart.md){ data-for="python" data-search="pip" }
- [**Node.js quickstart** <span>Run an invoice from the terminal, then edit it in JavaScript.</span>](../getting-started/node.md){ data-for="node cli" data-search="npx" }
- [**Filled HTML forms** <span>Save live answers, checked boxes and selected labels as searchable PDF text.</span>](html-form-to-pdf.md){ data-for="browser node javascript" data-search="html form to pdf javascript export values input textarea checkbox radio select dropdown print offline react angular vite webpack" }
- [**Download an element as a PDF** <span>Print a receipt, preview an estimate or export a Chart.js dashboard.</span>](javascript-pdf-download.md){ data-for="browser node" data-search="javascript download html button npm vite webpack estimate receipt quote canvas charts dashboard weekly report searchable table" }
- [**Browser JavaScript** <span>Add a download button to an HTML page with one script.</span>](browser-pdf.md){ data-for="browser" data-search="vanilla web worker receipt wasm" }
- [**Command line** <span>Print local HTML and CSS with Fullbleed Print.</span>](html-to-pdf-cli.md){ data-for="cli" data-search="homebrew scoop standalone" }
- [**HTML to PDF in Docker** <span>Print an itinerary or pipe your HTML through a local container.</span>](docker-html-to-pdf.md){ data-for="cli" data-search="stdin stdout linux arm64 container" }
- [**Java, Kotlin and Spring Boot** <span>Print an invoice, use Maven or Gradle and return a PDF receipt.</span>](java-pdf.md){ data-for="java" data-search="jvm jdk print html css png springboot webmvc download jar controller" }
- [**Go quickstart** <span>Run a sample invoice and create PDF bytes and PNG previews.</span>](../getting-started/go.md){ data-for="go" data-search="go run" }
- [**Rust quickstart** <span>Print an invoice with Cargo offline or add the library to an app.</span>](../getting-started/rust.md){ data-for="rust" data-search="crate offline cargo invoice" }
- [**C# and .NET quickstart** <span>Install the NuGet package and run an example with HTML or components.</span>](../getting-started/dotnet.md){ data-for="dotnet" data-search="asp" }
- [**Ruby and Rails** <span>Print an ERB pass, download it in Rails or attach it in Action Mailer.</span>](ruby-rails-pdf.md){ data-for="ruby" data-search="rubygems gemfile bundler html css controller email send_data" }
- [**PHP quickstart** <span>Print a repair ticket, then try a Laravel Blade view.</span>](php-pdf.md){ data-for="php" data-search="composer" }
- [**Install Python wheels** <span>Choose pip, uv or Conda for Windows, macOS or Linux.</span>](../getting-started/installation.md){ data-for="python cli" data-search="anaconda conda forge" }
- [**Fonts and previews** <span>Add a font to a Python document and preview the result.</span>](../getting-started/first-pdf.md){ data-for="python" data-search="png" }
- [**Playground walkthrough** <span>Edit an invoice or share an event ticket by link.</span>](playground-walkthrough.md){ data-for="browser" data-search="demo video aquarium html css" }

## Business documents

- [**Invoices from data** <span>Turn JSON or CSV records into invoices with Python.</span>](invoices.md){ data-for="python" data-search="billing" }
- [**Existing PDF templates** <span>Place a name and details over a certificate with a CSS overlay.</span>](pdf-template.md){ data-for="python dotnet" data-search="fill form json" }
- [**Statements and notices** <span>Reuse a template with fixed fields or let records reflow.</span>](bank-statements.md){ data-for="python" data-search="variable data" }
- [**Numbered reports** <span>Number chapters, rows, footnotes and pages with print CSS.</span>](numbered-reports.md){ data-for="python" data-search="page numbers" }
- [**Bulk certificates** <span>Print a class list as one document or a ZIP of individual certificates.</span>](bulk-certificates.md){ data-for="browser node" data-search="csv spreadsheet" }
- [**Mailing labels** <span>Merge a spreadsheet into address labels on Letter or A4 sheets.</span>](mailing-labels.md){ data-for="browser node" data-search="csv mail merge" }
- [**JSON Resume** <span>Edit a résumé locally and review page breaks before printing.</span>](json-resume-pdf.md){ data-for="browser node" data-search="resume cv" }
- [**Photo contact sheets** <span>Arrange JPG and PNG files and size them for print.</span>](photos-to-pdf.md){ data-for="browser python node" data-search="images jpeg" }
- [**Render with images in memory** <span>Print a tram ticket with an SVG, CSS and a font supplied as bytes.</span>](bundled-assets.md){ data-for="python rust" data-search="png logo assetbundle svg bytes disk file access server image temporary files ticket" }
- [**Python PDF timeouts** <span>Stop slow jobs, limit concurrent renders and serve a PDF with FastAPI.</span>](python-pdf-timeout.md){ data-for="python" data-search="worker process time limit timeout cancel kill worker request overload 503 504 isolated fastapi concurrency" }
- [**Parallel PDF generation** <span>Print four pick lists from one CSV with a shared Python engine.</span>](python-concurrency.md){ data-for="python" data-search="threads workers batch threadpoolexecutor concurrent orders warehouse csv" }
- [**PNG contact sheet** <span>Turn a folder of artwork into numbered A4 proofs with pixel dimensions.</span>](png-contact-sheet.md){ data-for="python" data-search="png files image gallery thumbnails photos dimensions contact sheet print" }
- [**Printable itinerary** <span>Print a schedule from JSON with a footer that follows the last stop.</span>](printable-itinerary.md){ data-for="python" data-search="css flexbox flex column route schedule ride card json" }
- [**Custom paper sizes** <span>Set the dimensions of a shelf card or sign using print CSS.</span>](custom-paper-sizes.md){ data-for="python" data-search="page size" }

## Data and notebooks

- [**pandas DataFrames** <span>Export every row and repeat headers across pages.</span>](pandas-to-pdf.md){ data-for="python" data-search="csv table dataframe" }
- [**Excel, CSV and TSV tables** <span>Pick a sheet, print selected columns and reuse the layout in Node.js.</span>](csv-to-pdf.md){ data-for="browser node cli" data-search="spreadsheet xlsx workbook" }
- [**Quarto reports** <span>Render HTML and PDF together or update a chart from data.</span>](quarto-pdf.md){ data-for="python cli" data-search="qmd quarto render post-render matplotlib" }
- [**Jupyter notebook export** <span>Choose cells from a saved notebook and keep charts and tables.</span>](jupyter-notebook-to-pdf.md){ data-for="browser node python" data-search="ipynb colab nbconvert" }
- [**Invoice notebook** <span>Try Python in Google Colab with editable data and a PDF preview.</span>](../getting-started/notebook.md){ data-for="python" data-search="jupyter ipynb" }
- [**Matplotlib figures** <span>Combine SVG plots, metrics and selectable tables in a report.</span>](matplotlib-pdf.md){ data-for="python" data-search="jupyter chart notebook nbconvert" }
- [**pandas with components** <span>Build a multipage table with reusable Python styles.</span>](pandas-components.md){ data-for="python" data-search="dataframe" }
- [**Streamlit downloads** <span>Add a PDF download to a data app.</span>](streamlit-pdf.md){ data-for="python" data-search="dataframe" }

## Markdown and Word

- [**Word to PDF** <span>Open a DOCX, choose a print style and reuse the converter.</span>](docx-to-pdf.md){ data-for="browser node" data-search="docx word office javascript converter local nodejs microsoft" }
- [**Markdown files** <span>Print a README, TeX equations or Mermaid diagrams.</span>](markdown-pdf.md){ data-for="node browser python cli" data-search="md mermaid vscode github latex mathjax math formulas fractions" }
- [**Markdown math in Python** <span>Print equations, a Hindi heading and a table in a science worksheet.</span>](markdown-math.md){ data-for="python cli" data-search="md latex tex mathml fractions square roots seeds uv" }
- [**VS Code PDF preview** <span>Save Markdown with TeX equations or HTML with print CSS.</span>](vscode-pdf.md){ data-for="cli" data-search="vscode vsix visual studio code editor extension math latex offline preview" }
- [**Word and Markdown with Pandoc** <span>Style DOCX, ODT and Markdown files with CSS.</span>](pandoc-pdf.md){ data-for="cli" data-search="office libreoffice docx" }
- [**Sphinx to PDF** <span>Turn a toctree into a handbook with links and page numbers.</span>](sphinx-pdf.md){ data-for="python cli" data-search="documentation rst restructuredtext myst latex autodoc sphinx-build" }
- [**MkDocs sites** <span>Publish selected chapters as one downloadable PDF.</span>](mkdocs-pdf.md){ data-for="python cli" data-search="documentation" }

## JavaScript and UI frameworks

- [**JSON to PDF invoices** <span>Edit line items and download the PDF or the complete offline project.</span>](javascript-invoice.md){ data-for="javascript browser" data-search="invoice orders money json react vue template" }
- [**Angular templates** <span>Print a workshop pass from a template reference with a standalone button directive.</span>](angular-pdf.md){ data-for="node browser javascript" data-search="typescript angular cli pdf download fullbleedDownload ticket" }
- [**SvelteKit PDF downloads** <span>Use one Svelte component for a browser preview and a Node endpoint.</span>](sveltekit-pdf.md){ data-for="node browser javascript" data-search="svelte 5 sveltekit vite typescript server ssr download pdf preview program" }
- [**React components** <span>Turn JSX and CSS into a ticket with a live preview.</span>](react-pdf.md){ data-for="node browser" data-search="typescript" }
- [**Quill to PDF** <span>Print from a live editor or save a Delta and render it in Node.js.</span>](quill-pdf.md){ data-for="browser node" data-search="quilljs javascript typescript delta json rich text editor" }
- [**Tiptap to PDF** <span>Open saved JSON, edit a draft and print it in React or Node.js.</span>](tiptap-pdf.md){ data-for="browser node" data-search="react editor prosemirror document rich text" }
- [**React form previews** <span>Debounce updates, cancel stale work and keep downloads in sync.</span>](react-pdf-preview-lifecycle.md){ data-for="browser" data-search="typescript" }
- [**Vue 3 editor** <span>Build an editable template with a reusable TypeScript composable.</span>](vue-pdf.md){ data-for="browser" data-search="vite" }
- [**Next.js downloads** <span>Return PDFs from an App Router route handler.</span>](nextjs-pdf.md){ data-for="node" data-search="nextjs react" }
- [**Tailwind CSS** <span>Print styled HTML or a React component with utility classes.</span>](tailwind-pdf.md){ data-for="browser node" data-search="tailwindcss" }
- [**TanStack Table** <span>Export sorted, filtered or selected rows from a React table.</span>](tanstack-table-pdf.md){ data-for="browser node" data-search="react" }
- [**AG Grid Community** <span>Print selected rows across pages and choose which fields reach the PDF.</span>](ag-grid-pdf.md){ data-for="browser" data-search="aggrid javascript typescript column export filter pagination valueFormatter" }
- [**MUI Data Grid** <span>Add a print button to a React grid and keep its sort order.</span>](mui-data-grid-pdf.md){ data-for="browser" data-search="material ui react typescript" }
- [**Recharts** <span>Print a React chart with vector marks and searchable labels.</span>](recharts-pdf.md){ data-for="browser node" data-search="react svg" }
- [**HTML with pdf-lib** <span>Overlay text on a page or append a report to an existing PDF.</span>](pdf-lib-html.md){ data-for="browser node" data-search="pdflib merge" }
- [**Server-side HTML** <span>Move a static template to Node with local fonts and flowing tables.</span>](node-html-to-pdf.md){ data-for="node" data-search="puppeteer" }

## Apps and services

- [**FastAPI, Flask and Django** <span>Serve a PDF response from a Python web app.</span>](web-frameworks.md){ data-for="python" data-search="http" }
- [**ASP.NET Core** <span>Return PDFs from MVC views, Blazor components or HTML.</span>](aspnet-pdf.md){ data-for="dotnet" data-search="aspnet razor cshtml blazor minimal api" }
- [**Axum** <span>Post invoice JSON to a Rust endpoint and return a styled PDF.</span>](axum-pdf.md){ data-for="rust" data-search="http" }
- [**Laravel queues** <span>Render Blade invoices with retries and private downloads.</span>](laravel-pdf.md){ data-for="php" data-search="composer" }
- [**Cloudflare Workers** <span>Generate an invoice in a Worker with WebAssembly.</span>](cloudflare-pdf.md){ data-for="javascript" data-search="edge javascript wasm" }
- [**AWS Lambda** <span>Package a Python invoice function in a container.</span>](aws-lambda-pdf.md){ data-for="python" data-search="serverless docker" }
- [**Docker and FastAPI** <span>Run a PDF service in Debian slim or Alpine.</span>](python-docker.md){ data-for="python" data-search="container" }
- [**WooCommerce** <span>Import a template and test order document delivery in WordPress.</span>](woocommerce.md){ data-for="php" data-search="commerce" }
- [**n8n workflows** <span>Attach PDFs from HTML, Markdown or invoice data.</span>](n8n-pdf.md){ data-for="python node javascript" data-search="automation binary json webhook self hosted custom node" }
- [**Coding agents and MCP** <span>Install the PDF plugin or restyle an invoice through MCP.</span>](ai-agents.md){ data-for="python node cli" data-search="claude codex plugin markdown GitHub CLI skills" }
- [**Community projects** <span>Explore external tools, bindings and their rendering code.</span>](community-projects.md){ data-for="python rust" data-search="ruby django" }

## Reusable components

- [**Python functions** <span>Use props, children and conditionals to compose a document.</span>](python-components.md){ data-for="python" data-search="styles classname" }
- [**JavaScript and JSX** <span>Compose typed functions with props, children and styles.</span>](javascript-components.md){ data-for="browser node" data-search="react classname typescript" }
- [**C# methods** <span>Compose invoices from named components and typed records.</span>](csharp-components.md){ data-for="dotnet" data-search="styles classname" }
- [**HTML and component examples** <span>Compare two ways to build Northstar and Common Ground.</span>](showcase-authoring.md){ data-for="python" data-search="invoice report" }
- [**Python release status** <span>Choose between stable components and the opt-in preview.</span>](component-status.md){ data-for="python" data-search="alpha" }
- [**Python authoring preview** <span>Export PDF and HTML from styled components in the 2.6 alpha.</span>](component-preview-12.md){ data-for="python" data-search="class_name classname" }
- [**Component kits (alpha)** <span>Combine two independent design systems in one document.</span>](component-kits.md){ data-for="python" data-search="theme" }
- [**Bootstrap helpers** <span>Try static cards, forms and tables in the Python preview.</span>](bootstrap-components-preview.md){ data-for="python" data-search="alpha" }
- [**Order notebook (alpha)** <span>Edit an order summary and export PDF and HTML in Colab.</span>](../getting-started/component-notebook.md){ data-for="python" data-search="alpha jupyter" }
- [**Styling notebook (alpha)** <span>Try themes, class names and named parts in Colab.</span>](../getting-started/component-styling.md){ data-for="python" data-search="alpha jupyter class_name classname" }
- [**Header and footer notebook (alpha)** <span>Build repeating page bands and show final page numbers.</span>](../getting-started/page-band-notebook.md){ data-for="python" data-search="alpha jupyter colab" }

## Layout and print

- [**Complete HTML documents** <span>Use embedded styles and print settings from an HTML file.</span>](complete-html.md){ data-for="python" data-search="css" }
- [**Chinese and English text** <span>Use local fonts for a bilingual invoice.</span>](chinese-pdf.md){ data-for="python" data-search="cjk simplified" }
- [**Portrait and landscape in one PDF** <span>Print a portrait summary, a footnote and 36 sites on two wide sheets.</span>](portrait-and-landscape-pdf.md){ data-for="python" data-search="rotate table landscape portrait orientation mixed page sizes CSS named pages ledger appendix" }
- [**Running headers and footnotes** <span>Print 120 readings, label continuation pages and turn the summary sideways.</span>](running-headers-and-footnotes.md){ data-for="python" data-search="reports table breaks landscape running headers footnotes css string-set paged media" }
- [**Printable fraction worksheets** <span>Generate 12 sets with illustrated answer keys for A4 or US Letter.</span>](fraction-worksheet.md){ data-for="python cli" data-search="fractions school mathml equations teachers education classroom worksheets" }
- [**MathML and KaTeX** <span>Typeset fractions and square roots in a Python worksheet.</span>](mathml-pdf.md){ data-for="python" data-search="mathml katex equations algebra physics scientific worksheet fractions square roots" }
- [**Hindi and English text** <span>Edit a bilingual programme and check copied words in pypdf and PDFium.</span>](hindi-pdf.md){ data-for="python" data-search="devanagari noto sans hindi unicode" }
- [**Arabic and English text** <span>Set right-to-left layout and fonts for an invoice.</span>](arabic-pdf.md){ data-for="python" data-search="rtl" }
- [**Clickable links** <span>Add web, email and table of contents links in the Python alpha.</span>](pdf-links.md){ data-for="python" data-search="url" }
- [**Accessible document example** <span>Inspect the component source and checks for a community guide.</span>](accessible-showcase.md){ data-for="python" data-search="accessibility pdf ua tagged" }
- [**Tagged PDFs in C#** <span>Try the .NET starter and review its PDF/UA checks.</span>](csharp-tagged-pdf.md){ data-for="dotnet" data-search="accessibility" }
- [**PDF/VT and print output** <span>Set up variable records and inspect print identity.</span>](print-output.md){ data-for="python" data-search="vdp" }

## Automation and testing

- [**Python batch rendering** <span>Combine records and check output from a compiled template.</span>](compiled-batches.md){ data-for="python" data-search="variable data" }
- [**Node.js batch rendering** <span>Generate multi-record notices and let long text reflow.</span>](node-pdf-batches.md){ data-for="node" data-search="variable data" }
- [**Node.js render queue** <span>Set a concurrency limit and isolate individual jobs.</span>](node-render-queue.md){ data-for="node" data-search="process worker" }
- [**Watch mode** <span>Rebuild PDFs and previews when HTML, CSS or assets change.</span>](render-watch.md){ data-for="python cli" data-search="hot reload" }
- [**Merge PDFs** <span>Extract pages, reorder files and add a linked table of contents.</span>](merge-pdf.md){ data-for="browser node" data-search="combine join online split page range pdf-lib index" }
- [**Compare two PDFs** <span>Find edits and inserted pages, then save a visual report.</span>](compare-pdf.md){ data-for="browser node cli" data-search="pdf diff comparison online revision changed pages inserted removed visual regression migration css wipe side by side" }
- [**PDF regression tests** <span>Check an invoice and see the changed pages in GitHub Actions.</span>](pdf-regression-ci.md){ data-for="python cli node" data-search="ci pdf diff comparison snapshot regression visual testing pull request" }

## Migration and evaluation

- [**Migrate from WeasyPrint** <span>Check a template locally and investigate page break differences.</span>](weasyprint-to-fullbleed.md){ data-for="python" data-search="migration" }
- [**Migrate from wkhtmltopdf** <span>Move a Python pdfkit workflow and compare output.</span>](wkhtmltopdf-to-fullbleed.md){ data-for="python cli" data-search="migration" }
- [**Compare with html2pdf.js** <span>Test whether text is searchable in two exports of the same page.</span>](html2pdf-js.md){ data-for="browser" data-search="migration" }
- [**Choose a Python renderer** <span>Compare Fullbleed, Playwright and WeasyPrint by use case.</span>](comparison.md){ data-for="python" data-search="browser" }
- [**Compare three renderers** <span>Run the same HTML and inspect the PDFs and timing data.</span>](renderer-comparison.md){ data-for="python" data-search="benchmark" }
- [**CSS explorer** <span>Look up a property and inspect its generated and reference PDFs.</span>](css-explorer.md){ data-for="browser" data-search="browser support" }
- [**CSS comparison results** <span>Verify fixture scores, failures and disputed references.</span>](css-corpus.md){ data-for="python" data-search="parity" }
- [**PDF file size** <span>Compare six PDFs and check the text and pixels.</span>](pdf-size.md){ data-for="python" data-search="compression" }
- [**Performance measurements** <span>Time nested HTML and compare the two-page results.</span>](performance.md){ data-for="python rust" data-search="benchmark speed slow nested templates" }

## Earlier versions

- [**Component design preview** <span>Read the earlier design for portable styles and themes.</span>](component-design-preview.md){ data-for="python" data-search="archive" }
- [**Python alpha 11** <span>Export PDF and HTML from one component tree.</span>](component-preview-11.md){ data-for="python" data-search="archive" }
- [**Python alpha 10** <span>Build a styled report with tables.</span>](component-preview-10.md){ data-for="python" data-search="archive" }
- [**Python alpha 9** <span>Repeat a design on every page.</span>](component-preview-9.md){ data-for="python" data-search="archive" }
- [**Python alpha 8** <span>Explore the early component showcase.</span>](component-preview-8.md){ data-for="python" data-search="archive" }
- [**October 2026 comparison** <span>Reproduce the earlier three-renderer exercise.</span>](renderer-comparison-20261005.md){ data-for="python" data-search="archive benchmark" }

</div>

<script defer src="../javascripts/guides.js"></script>
