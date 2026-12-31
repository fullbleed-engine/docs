---
title: PDF generation for Python, Java, Go, Rust, JavaScript, PHP, Ruby and C#
description: Generate PDFs from HTML and CSS in Python, Java, Go, Rust, JavaScript, PHP, Ruby and C#. Try editable invoices and reports with bundled fonts and local rendering.
hide:
  - toc
---

<div class="hero" markdown>
<div markdown>
<p class="eyebrow">HTML/CSS to PDF · MIT licensed</p>

# Your data. Your design. Your PDF.

<p class="lead">Generate invoices, reports, and print documents from HTML/CSS. Keep your templates, fonts, and data in your application, with a deterministic Rust engine handling layout and PDF output.</p>

[Choose your language](#choose-your-language){ .md-button .md-button--primary }
[Try the PDF playground](playground.md){ .md-button }

Python, Java, Kotlin, Go, Rust, Node.js, C#, PHP, Ruby and browser JavaScript.
[Find a guide by language or framework →](guides/index.md)

[Edit a workshop ticket](playground.md#ticket) and take the design into Python or Node.js.
</div>
<figure markdown>
[![Northstar Studio invoice with editorial typography, vermilion rules, and a forest-green total panel.](assets/showcase/invoice-1.png)](assets/showcase/invoice.pdf)
<figcaption><a href="invoice-generator/">Make your own invoice</a> · <a href="assets/showcase/invoice.pdf">Sample PDF</a> · <a href="getting-started/node/#try-the-invoice">Make it with npx</a> · <a href="guides/showcase-authoring/">Compare HTML and components</a> · <a href="examples/">Gallery</a></figcaption>
</figure>
</div>

<p class="facts">HTML/CSS templates &nbsp; / &nbsp; Explicit fonts and assets &nbsp; / &nbsp; Repeatable output &nbsp; / &nbsp; Free for commercial use under MIT</p>

[Make a thermal receipt](receipt-generator.md) with a 384- or 576-dot preview and download the Python project.

[Design a packing slip or order summary](https://fullbleed-engine.github.io/fullbleed-commerce/) in your browser.
[Import the template into WooCommerce](guides/woocommerce.md#bring-the-design-into-woocommerce)
or [explore automated delivery](guides/woocommerce.md#evaluate-an-automated-workflow).

<span id="a-small-first-step"></span>

## Choose your language

Prefer the terminal? [Install Fullbleed Print](guides/html-to-pdf-cli.md#install-fullbleed-print)
with Homebrew, Scoop or a direct download. Run `fullbleed-print report.html`
to save `report.pdf` beside it.
[Convert Word to PDF in the browser or Node.js](guides/docx-to-pdf.md) with an editable itinerary and three print styles.

With Pandoc you can [print Word and Markdown files with the same CSS](guides/pandoc-pdf.md).

=== "Browser"

    **Adding a download to a plain HTML page?**
    [Try the editable receipt](https://fullbleed-engine.github.io/fullbleed-node/button/)
    or [add a PDF button with one script](guides/browser-pdf.md#add-a-pdf-download-button-to-an-html-page).

    Using html2pdf.js? [Search two PDF exports of the same HTML](guides/html2pdf-js.md)
    and try the offline starter with your own page.

    Render an invoice or report in a Web Worker with `fullbleed/browser`. Edit its
    HTML/CSS, generate a preview, and download the PDF. The app loads the engine
    and fonts from its static host and renders the document in your browser.

    [Open the live editor](assets/browser-demo/index.html){ .md-button .md-button--primary }
    [Edit source online](assets/browser-starter/edit-online.html){ .md-button }
    [Download the project](assets/browser-starter/project.zip){ .md-button }

    Choose **Edit source online**, then **Open in StackBlitz**, to edit the complete
    JavaScript project in your browser. It includes the same files as the ZIP.

    Extract the ZIP and open a terminal in `fullbleed-browser-starter`. Use Node.js
    22.12 or newer for the development tools:

    ```sh
    npm ci
    npm run dev
    ```

    Open the localhost URL printed by Vite. The starter includes a designed invoice
    and report, editable templates, previews, cancellation, and PDF downloads.
    Build it with `npm run build` and serve the result as a static site.

    Already have JSON? [Turn line items into an invoice](guides/javascript-invoice.md)
    and download a working offline project with your data.

    Using React? [Print a component with JSX and CSS](guides/react-pdf.md#print-an-existing-react-component),
    [use Tailwind CSS](guides/tailwind-pdf.md) or [edit the workshop ticket](https://fullbleed-engine.github.io/fullbleed-node/react/).
    Edit [Quill](guides/quill-pdf.md) or [Tiptap](guides/tiptap-pdf.md) drafts in the browser, or print saved JSON in Node.js.
    Export [AG Grid Community](guides/ag-grid-pdf.md) or [TanStack Table](guides/tanstack-table-pdf.md) rows,
    [print a Recharts graph](guides/recharts-pdf.md) or [edit the TypeScript invoice in StackBlitz](assets/react-starter/edit-online.html).

    Using Vue? [Edit the complete Vue project online](assets/vue-starter/edit-online.html)
    with reactive form fields, automatic previews, and a reusable composable.

    [Add HTML to an existing PDF with pdf-lib](guides/pdf-lib-html.md) ·
    [Browser SDK and hosting guide →](guides/browser-pdf.md)
    [React and TypeScript starter →](guides/react-pdf.md)
    [Vue and TypeScript starter →](guides/vue-pdf.md) ·
    [All browser guides](guides/index.md?stack=browser)

=== "Python"

    Install [Fullbleed 2.5.66](getting-started/installation.md#python-stable)
    from PyPI on standard CPython 3.10–3.15. Each wheel includes the engine,
    CLI and fonts for Windows, macOS or Linux.

    ```sh
    python -m pip install fullbleed==2.5.66
    python -m fullbleed demo
    ```

    Open `fullbleed-demo/output/invoice.pdf` to see the sample.
    Edit `fullbleed-demo/data.json` to change the invoice.
    [Create a Conda environment](conda.md),
    [try it with uv in one command](cli/commands.md#demo) or
    [restyle the invoice in VS Code, Codex or Claude Code](guides/ai-agents.md#editor-setup).

    **Printing longer reports?** [Give each section a running header](guides/running-headers-and-footnotes.md)
    and turn the last page sideways. The same [2.5.68 wheels](getting-started/installation.md#wheel-index)
    can [make a fraction worksheet and answer key](guides/fraction-worksheet.md)
    or [print MathML from KaTeX](guides/mathml-pdf.md).

    Save the following as `hello.py` to call the API directly.

    ```python
    from importlib.resources import files
    from pathlib import Path
    import fullbleed

    font = files("fullbleed_assets").joinpath("fonts/Inter-Variable.ttf")
    engine = fullbleed.PdfEngine(font_files=[str(font)])
    html = "<h1>Invoice INV-1042</h1><p>Consulting: USD 1,200.00</p>"
    css = """
    @page { size: A4; margin: 20mm; }
    body { font-family: Inter; color: #203a36; }
    h1 { color: #175c52; }
    """
    pdf = engine.render_pdf(html, css)
    Path("invoice.pdf").write_bytes(pdf)
    ```

    Run:

    ```bash
    python hello.py
    ```

    Open `invoice.pdf`. This example embeds the bundled Inter font.

    [Python quickstart →](getting-started/quickstart.md) · [FastAPI, Flask, and Django](guides/web-frameworks.md)

    [Render a Django template as a PDF](guides/web-frameworks.md#render-django-templates-as-pdf-files)
    for a download or an email attachment.

    Building a data app? [Export filtered Streamlit data to a designed PDF](guides/streamlit-pdf.md),
    with a complete app, editable print template and interactive PDF viewer.
    [All Python guides](guides/index.md?stack=python)

=== "Node.js"

    With Node.js 22 or newer, generate the Northstar invoice and its editable project in one command.

    ```sh
    npx fullbleed@0.24.0 demo
    ```

    Open `fullbleed-demo/invoice.pdf`. [Edit the HTML and CSS](getting-started/node.md#try-the-invoice)
    or [try an invoice with your own JSON](assets/json-invoice/index.html).
    Choose **Node.js ZIP** in the editor to keep your data and the code that renders it.

    To add PDF output to an application, install the package in that project.
    It includes the WebAssembly engine, fonts and TypeScript declarations.

    ```bash
    npm install --save-exact fullbleed@0.24.0
    ```

    Save as `invoice.mjs`:

    ```javascript
    import { writeFile } from 'node:fs/promises';
    import { renderPdf } from 'fullbleed';

    const result = await renderPdf({
      html: '<h1>Invoice NS-1042</h1><p>Consulting: USD 1,200.00</p>',
      css: '@page { size: A4; margin: 20mm } h1 { color: #175c52 }',
      previewDpi: 96,
    });

    await writeFile('invoice.pdf', result.pdf);
    await writeFile('invoice.png', result.previews[0]);
    console.log(`${result.pages} page; engine ${result.engineVersion}`);
    ```

    Run:

    ```bash
    node invoice.mjs
    ```

    Open `invoice.pdf` or its `invoice.png` preview. This API covers ordinary PDF rendering and previews.

    [Node.js quickstart →](getting-started/node.md) · [Next.js PDF downloads](guides/nextjs-pdf.md) · [All Node.js guides](guides/index.md?stack=node)

=== "Java"

    **Generate an invoice with one Java file.** Save
    [Invoice.java](https://github.com/fullbleed-engine/fullbleed-java/releases/download/v0.1.0/Invoice.java)
    and [the JAR](https://github.com/fullbleed-engine/fullbleed-java/releases/download/v0.1.0/fullbleed-0.1.0.jar)
    together. Run with a supported JDK 17 or newer.

    ```sh
    java --enable-native-access=ALL-UNNAMED -cp fullbleed-0.1.0.jar Invoice.java
    ```

    [Open the invoice](https://fullbleed-engine.github.io/fullbleed-java/invoice.pdf) ·
    [Java, Kotlin, Maven and Gradle](guides/java-pdf.md) ·
    [Spring Boot download](guides/java-pdf.md#download-a-pdf-from-spring-boot)

=== "Go"

    With Go 1.25 or newer, print the Northstar invoice and save its editable template.

    ```sh
    go run github.com/fullbleed-engine/fullbleed-go/examples/invoice@v0.1.0
    ```

    Open `fullbleed-demo/invoice.pdf`. The same folder contains a PNG preview,
    a Go HTML template and a stylesheet. Your binary includes the engine and fonts.
    Rendering works offline with CGO disabled.

    [Go quickstart →](getting-started/go.md) · [Go API](https://pkg.go.dev/github.com/fullbleed-engine/fullbleed-go)

=== "Rust"

    Use a native Rust toolchain and the published crate.

    [Download the styled Rust project](assets/rust-starter/project.zip){ .md-button .md-button--primary }

    The ZIP includes editable invoice/report templates, fonts, and a Cargo
    lockfile. [Run the project](getting-started/rust.md#render-a-designed-invoice-or-report),
    or start with the smaller example below.

    ```bash
    cargo new invoice-demo
    cd invoice-demo
    cargo add fullbleed@=2.5.66 --features svg_raster
    ```

    Replace `src/main.rs` with:

    ```rust
    use fullbleed::FullBleed;

    fn main() -> Result<(), Box<dyn std::error::Error>> {
        let html = "<h1>Invoice INV-1042</h1><p>Consulting: USD 1,200.00</p>";
        let css = "@page { size: A4; margin: 20mm; } h1 { color: #175c52; }";
        let engine = FullBleed::builder().build()?;
        let pdf = engine.render_to_buffer(html, css)?;
        std::fs::write("invoice.pdf", pdf)?;
        Ok(())
    }
    ```

    Run:

    ```bash
    cargo run --release
    ```

    Open `invoice.pdf`. For a complete layout, [print an illustrated ferry schedule](getting-started/rust.md#island-loop)
    with an ordered list, CSS Grid and an inline SVG. The same template works in Python.

    [Rust quickstart →](getting-started/rust.md) · [Latest hosted Rust API reference](https://docs.rs/fullbleed/latest/fullbleed/)

    Building an HTTP endpoint? [Download the Axum invoice starter](guides/axum-pdf.md)
    with JSON input, editable templates, and a browser download form.

=== "C# / .NET"

    Start a new application with the .NET 10 SDK. The NuGet package includes native rendering libraries.

    ```bash
    dotnet new console -n InvoiceDemo --framework net10.0
    cd InvoiceDemo
    dotnet add package FullBleed.DotNet --version 0.2.11
    ```

    Replace `Program.cs` with:

    ```csharp
    using FullBleed.DotNet;

    const string html = """
        <h1 class="invoice-title">Invoice INV-1042</h1>
        <p>Consulting: USD 1,200.00</p>
        """;
    const string css = """
        @page { size: A4; margin: 20mm; }
        .invoice-title { color: #175c52; }
        """;
    using var engine = new FullBleedEngine(new FullBleedEngineOptions
    {
        DocumentLanguage = "en-US",
        DocumentTitle = "Invoice INV-1042",
    });
    engine.RenderPdfToFile(html, css, "invoice.pdf");
    var inspection = FullBleedEngine.InspectPdf("invoice.pdf");
    Console.WriteLine($"Created invoice.pdf: {inspection.PageCount} page(s).");
    ```

    Run:

    ```bash
    dotnet run
    ```

    Open `invoice.pdf`. This first example uses standard PDF fonts. Existing .NET 8 and 9 applications can use the same package; see the guide for platform support and explicit fonts.

    [C# and .NET quickstart →](getting-started/dotnet.md) · [Components and styles](guides/csharp-components.md) · [LINQ and variable data](https://github.com/fullbleed-engine/fullbleed-dotnet/tree/v0.2.11/samples/FullBleed.DotNet.LinqVdp)

=== "PHP"

    **Print a bicycle repair ticket with PHP 8.2+ and Composer 2.**

    Run these commands in a Composer project. In an empty directory, run
    `composer init --name=example/tickets --no-interaction` first.

    ```sh
    composer config repositories.fullbleed vcs https://github.com/fullbleed-engine/fullbleed-php
    composer require "fullbleed-engine/fullbleed:0.1.0"
    php vendor/bin/fullbleed-install
    php vendor/fullbleed-engine/fullbleed/examples/render.php
    ```

    Open `service-ticket.pdf`. To edit the deposit or the print CSS, download the
    [editable project](https://github.com/fullbleed-engine/fullbleed-php/releases/download/v0.1.0/service-ticket.zip).
    Use trusted templates and local assets.

    [PHP and Laravel guide →](guides/php-pdf.md) · [View the ticket](https://github.com/fullbleed-engine/fullbleed-php/releases/download/v0.1.0/service-ticket.pdf) · [Queue a Blade view](guides/php-pdf.md#queue-a-blade-view)

=== "Ruby"

    **Print an ERB event pass with Ruby 3.2+ and Bundler.** Extract the
    [editable project](https://github.com/fullbleed-engine/fullbleed-ruby/releases/download/v0.1.0/observatory-pass.zip) and open a terminal
    in the folder containing `pass.rb`.

    ```sh
    bundle install
    bundle exec ruby pass.rb
    ```

    Open `pass.pdf`. Change the names in `pass.rb` or edit the illustration in
    `views/orders/pass.html.erb`. Run `bundle exec ruby pass.rb edited.pdf`
    to keep the original.

    [Ruby and Rails guide →](guides/ruby-rails-pdf.md) · [View the pass](https://github.com/fullbleed-engine/fullbleed-ruby/releases/download/v0.1.0/pass.pdf) · [Action Mailer](guides/ruby-rails-pdf.md#attach-the-same-view-in-action-mailer)

<span id="compose-pdfs-with-python-components"></span>

!!! tip "Prefer to author with components?"
    Build reusable document functions with [Python components](guides/python-components.md),
    [JavaScript and JSX](guides/javascript-components.md), or
    [C# components](guides/csharp-components.md). Pass data and children, attach styles,
    and render through the same print engine.

    [Try the live component invoice](assets/react-demo/index.html) or
    [compare HTML/CSS and component versions of the showcase](guides/showcase-authoring.md).
    The existing Python API is stable; its newer authoring API is an opt-in alpha.
    [See the release status and remaining stabilization work](guides/component-status.md).

## Pick a document to build

<div class="grid cards" markdown>

- **Invoices from your data**

    [Turn a CSV into a ZIP of PDFs](bulk-invoice-generator.md) or use JSON for individual invoices.

    [Invoice guide →](guides/invoices.md) · [Arabic and English example](guides/arabic-pdf.md)

- **Reports that flow across pages**

    Use headings, tables, page margins, headers, and footers for a document that grows with its content.

    [DataFrame to PDF →](guides/pandas-to-pdf.md) · [Matplotlib chart reports](guides/matplotlib-pdf.md) · [See the illustrated report →](examples.md#business-report)

- **Markdown to PDF**

    Print a whole README or a single section. Print [TeX equations](guides/markdown-pdf.md#print-markdown-with-tex-equations) in VS Code, Node.js or the browser. Add Mermaid diagrams in the browser.

    [Open the editor →](https://fullbleed-engine.github.io/fullbleed-node/) · [Print from GitHub](guides/markdown-pdf.md#print-a-github-readme-as-a-pdf) · [Use VS Code](guides/vscode-pdf.md) · [Print with npx](guides/markdown-pdf.md#print-a-readme-from-the-terminal) · [Python guide](guides/markdown-pdf.md#convert-a-markdown-file-with-custom-css) · [Export a MkDocs site](guides/mkdocs-pdf.md)

- **Tailwind CSS to PDF**

    Paste HTML or edit a printable event pass or packing slip. Save the source and repeat the print with Node.js.

    [Try your HTML →](https://fullbleed-engine.github.io/fullbleed-node/tailwind/) · [Use Tailwind with React or Node.js](guides/tailwind-pdf.md)

- **CSV to PDF**

    Paste spreadsheet cells and choose which columns to print. Download the PDF and a project that can run next month’s report.

    [Open the editor →](https://fullbleed-engine.github.io/fullbleed-node/csv/) · [Mailing labels](guides/mailing-labels.md) · [CLI and JavaScript](guides/csv-to-pdf.md) · [Python](guides/pandas-to-pdf.md#print-a-csv-or-pasted-spreadsheet)

- **Bulk certificates**

    Turn a class list into one PDF for the printer or a ZIP with one certificate per person. Save the design as a Node.js project for the next class.

    [Make certificates →](https://fullbleed-engine.github.io/fullbleed-node/certificates/) · [Use a spreadsheet](guides/bulk-certificates.md)

- **JSON Resume to PDF**

    Edit a résumé, check page breaks and download a PDF, HTML or a runnable Node.js project. Your data stays on your device.

    [Open the editor →](https://fullbleed-engine.github.io/fullbleed-node/resume/) · [Print from resume.json](guides/json-resume-pdf.md)

- **Photos to PDF**

    Arrange JPGs and PNGs on a contact sheet. Keep your photos on your device and download the PDF or a Python and Node.js project.

    [Make a contact sheet →](https://fullbleed-engine.github.io/fullbleed-node/photos/) · [Photo sizing for print](guides/photos-to-pdf.md#size-photos-for-print)

- **One template, many records**

    Bind stable fields or let changing content reflow through a compiled template.

    [Variable-data guide →](guides/bank-statements.md)

- **Tagged and print-oriented output**

    Author semantic content, inspect the output, and retain evidence for the profile checks you run.

    [Accessibility →](accessibility/overview.md) · [Print output →](guides/print-output.md)

</div>

## Built for a document pipeline

Keep document structure in HTML and design in CSS, then generate PDF bytes in your application. The language guides explain each integration’s fonts, previews, API coverage, and deployment requirements.

Explore [community projects](guides/community-projects.md) for Python task
receipts, dataset documentation, workflow actions, and Ruby bindings. Each
listing links to the project's rendering code and dependency declaration.

[Render HTML with PHP or queue a Blade view](guides/php-pdf.md) in an existing application.
For a complete invoice service with retries, private downloads and expiry cleanup,
try the [Laravel starter](guides/laravel-pdf.md).

For command-line document workflows, the Python wheel includes the engine, CLI, and fonts with no required third-party Python runtime packages. Use it to render, preview, inspect, and verify your output.

[Render the Northstar invoice from your terminal](cli/commands.md#render-the-northstar-invoice)
with a complete HTML/CSS project, font files and copyable commands. The example
writes both a PDF and a PNG preview, then shows how to inspect the result as JSON.

While editing HTML and CSS, [watch mode](guides/render-watch.md) rebuilds your
PDF and PNG previews after saves. It is available in Fullbleed 2.5.0 and newer.
[Compare two PDFs in your browser](guides/compare-pdf.md) to spot changes between
revisions or test new print CSS against an approved PDF.
Use the [PDF regression starter](guides/pdf-regression-ci.md) to compare a new
render with a reviewed baseline in GitHub Actions and retain previews on failure.

Fullbleed uses static HTML/CSS as its layout language. Read the [CSS coverage](css-coverage.md) for your templates, and the [tool selection guide](guides/comparison.md) when you also need live browser rendering or general PDF editing.

## Open source, with inspectable evidence

Fullbleed is [MIT licensed](https://github.com/fullbleed-engine/fullbleed-official/blob/master/LICENSE). The [2.5.68 release](https://github.com/fullbleed-engine/fullbleed-official/releases/tag/v2.5.68) keeps [headings and footnotes](guides/running-headers-and-footnotes.md) with long tables. You can also [print Hindi text](guides/hindi-pdf.md). [Render a ticket with images supplied as bytes](guides/bundled-assets.md). [Print a contact sheet from a folder](guides/png-contact-sheet.md) or [edit a ride itinerary](guides/printable-itinerary.md). Rust users can [keep PNG logos and scans compressed](guides/photos-to-pdf.md#png-streams). [Print 300 jobs on one invoice](getting-started/quickstart.md#long-invoice) or [print a 4 × 6 inch pickup ticket](getting-started/quickstart.md#pickup-ticket). [Print a work order](guides/python-components.md#print-a-work-order) with Python components or edit the HTML and CSS in the same download. See the [smaller-PDF before/after check](guides/pdf-size.md) and the [performance report](guides/performance.md) for measured workloads and their limits.

[Browse the CSS comparison](guides/css-explorer.md) to inspect printed pages and
download PDFs from all 1,662 fixtures, including failures and disputed references.

[Read the Python API](engine/pdf-engine.md) · [Set up a coding agent](guides/ai-agents.md) · [Report an issue](https://github.com/fullbleed-engine/fullbleed-official/issues/new/choose) · [Questions and examples](https://github.com/fullbleed-engine/fullbleed-official/discussions/6) · [Support Fullbleed](support.md)
