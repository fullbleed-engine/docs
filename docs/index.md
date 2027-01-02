---
title: HTML to PDF library for Python, JavaScript and Rust
description: Generate PDFs locally from HTML and CSS. Edit a sample invoice in your browser or run the code in Python, JavaScript, Java, Go, Rust, C#, PHP or Ruby.
hide:
  - toc
---

<div class="hero" markdown>
<div markdown>
<p class="eyebrow">Fullbleed · Open source · MIT</p>

# HTML to PDF

<p class="lead">Style invoices, reports and tickets with CSS. Generate PDFs locally in Python, JavaScript, Rust and more.</p>

[Edit this invoice](playground.md#invoice){ .md-button .md-button--primary }
[Pick a language](#choose-your-language){ .md-button }
[Free PDF tools](tools.md){ .md-button }

**Node.js 22+** · Run in an empty folder.

```sh
npx fullbleed@0.24.0 demo
```

Open `fullbleed-demo/invoice.pdf`.
[Edit the design](getting-started/node.md#try-the-invoice)
</div>
<figure markdown>
[![Northstar Studio invoice for Maple and Finch with a green panel showing $1,870.00 due.](assets/showcase/invoice-1.png){ width="992" height="1403" }](playground.md#invoice)
<figcaption><a href="assets/showcase/invoice.pdf">Open the PDF</a> · <a href="assets/showcase/source.zip" download="fullbleed-styled-invoice.zip">Download source</a> · <a href="examples/">More designs</a></figcaption>
</figure>
</div>

<span id="a-small-first-step"></span>

## Choose your language

=== "Python"

    With CPython 3.10–3.15, run these commands in a new [virtual environment](getting-started/installation.md#use-a-virtual-environment).
    The PyPI wheel includes the engine, CLI and fonts.

    ```sh
    python -m pip install fullbleed==2.5.66
    python -m fullbleed demo
    ```

    Open `fullbleed-demo/output/invoice.pdf`. This Python project uses an
    illustrated Letter template. [Edit the data and recalculate tax](cli/commands.md#make-it-yours).

    ??? example "Render an HTML string in Python"
        Save this as `hello.py` and run `python hello.py` to write `invoice.pdf` with the bundled Inter font.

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

    [Python quickstart](getting-started/quickstart.md) ·
    [2.5.72 wheels](getting-started/installation.md#wheel-index) ·
    [Conda](conda.md) ·
    [Hindi PDFs](guides/hindi-pdf.md) ·
    [Wide tables](guides/portrait-and-landscape-pdf.md) ·
    [All Python guides](guides/index.md?stack=python)

=== "Node.js"

    In a Node.js 22+ project, run this beside your `package.json`. It installs the engine and fonts.

    ```bash
    npm install --save-exact fullbleed@0.24.0
    ```

    ??? example "Generate a PDF and a PNG preview"
        Save as `invoice.mjs` and run `node invoice.mjs`. Open `invoice.pdf` or `invoice.png`.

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

    [Try your own invoice data](assets/json-invoice/index.html) and choose **Node.js ZIP** to keep the working project.

    [Node.js quickstart](getting-started/node.md) · [Next.js downloads](guides/nextjs-pdf.md) · [All Node.js guides](guides/index.md?stack=node)

=== "Browser"

    [Add a PDF download button](guides/browser-pdf.md#add-a-pdf-download-button-to-an-html-page)
    to a plain HTML page with one script. Try the [editable receipt](https://fullbleed-engine.github.io/fullbleed-node/button/) or
    [download the offline ZIP](https://fullbleed-engine.github.io/fullbleed-node/button/fullbleed-button.zip).

    **Using a framework?** Open a starter and choose **Open in StackBlitz**.

    [JavaScript](assets/browser-starter/edit-online.html){ .md-button }
    [React](assets/react-starter/edit-online.html){ .md-button }
    [Vue](assets/vue-starter/edit-online.html){ .md-button }

    [Browser SDK](guides/browser-pdf.md) · [Vite and webpack](guides/javascript-pdf-download.md) · [All browser guides](guides/index.md?stack=browser)

=== "CLI"

    With [uv](https://docs.astral.sh/uv/) installed, create a Python invoice project in a fresh folder.

    ```sh
    uvx fullbleed@2.5.66 demo
    ```

    Open `fullbleed-demo/output/invoice.pdf`. [Edit the invoice](cli/commands.md#make-it-yours)
    or [check it for overflow and missing glyphs](cli/commands.md#check-the-invoice).

    Already have HTML? [Install Fullbleed Print](guides/html-to-pdf-cli.md#install-fullbleed-print)
    and run `fullbleed-print report.html` to save `report.pdf` alongside it.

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

    [Download the invoice and report project](assets/rust-starter/project.zip)
    and [run it with Cargo](getting-started/rust.md#render-a-designed-invoice-or-report).
    The ZIP includes the templates, fonts and lockfile.

    ??? example "Start a Rust project from scratch"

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

        Open `invoice.pdf`.

    [Rust quickstart](getting-started/rust.md) · [API](https://docs.rs/fullbleed/latest/fullbleed/) · [Axum starter](guides/axum-pdf.md)

=== "C# / .NET"

    Start a new application with the .NET 10 SDK. The NuGet package includes native rendering libraries.

    ```bash
    dotnet new console -n InvoiceDemo --framework net10.0
    cd InvoiceDemo
    dotnet add package FullBleed.DotNet --version 0.2.11
    ```

    ??? example "Render and inspect an invoice in C#"
        Replace the contents of `Program.cs` with this code and run `dotnet run`.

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

        Open `invoice.pdf` and check the page count in your terminal.

    [C# quickstart and platform support](getting-started/dotnet.md) · [Components and styles](guides/csharp-components.md) · [ASP.NET Core](guides/aspnet-pdf.md)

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

**Prefer components?** [Compare HTML and component source](guides/showcase-authoring.md)
for the same designs. Start with [Python](guides/python-components.md),
[JavaScript and JSX](guides/javascript-components.md) or [C#](guides/csharp-components.md).
The [next Python component API](guides/component-status.md) is an opt-in alpha.

## Pick a document to build

<div class="grid cards" markdown>

- **Invoice a client**

    [Enter line items and tax](invoice-generator.md) to create one PDF or
    [import a CSV](bulk-invoice-generator.md) for a ZIP of invoices.

- **Print a report**

    [Edit the Common Ground report](playground.md#report) or
    [turn a pandas DataFrame into a PDF](guides/pandas-to-pdf.md).

- **Publish a README**

    [Open the Markdown editor](https://fullbleed-engine.github.io/fullbleed-node/)
    to print text, equations and diagrams. [Run it from the terminal](guides/markdown-pdf.md#print-a-readme-from-the-terminal).

- **Design a ticket**

    [Change seat 08 on the workshop ticket](playground.md#ticket)
    and [take the project into Python or Node.js](guides/playground-walkthrough.md#edit-a-workshop-ticket).

</div>

[Find a guide by language, framework or task](guides/index.md){ .md-button .md-button--primary }
[Browse the gallery](examples.md){ .md-button }

## Built for a document pipeline

- **Develop** with [live previews after each save](guides/render-watch.md)
  and [compare PDF revisions](guides/compare-pdf.md).
- **Integrate** with [FastAPI, Flask or Django](guides/web-frameworks.md)
  or [queue a PDF in Laravel](guides/laravel-pdf.md).
- **Check the output** with [PDF regression tests](guides/pdf-regression-ci.md),
  [accessibility checks](accessibility/overview.md) and [print profiles](guides/print-output.md).

## Open source, with inspectable evidence

Fullbleed’s Rust engine lays out static HTML and CSS. It does not run page scripts.
Check [CSS support](css-coverage.md) for your templates or
[browse the 1,662 comparison cases](guides/css-explorer.md), including
failures and disputed references. See [how file size changes](guides/pdf-size.md), [performance measurements](guides/performance.md)
and [how other projects use Fullbleed](guides/community-projects.md).

[MIT license](https://github.com/fullbleed-engine/fullbleed-official/blob/master/LICENSE) ·
[2.5.72 release](https://github.com/fullbleed-engine/fullbleed-official/releases/tag/v2.5.72) ·
[Report an issue](https://github.com/fullbleed-engine/fullbleed-official/issues/new/choose) ·
[Support Fullbleed](support.md)
