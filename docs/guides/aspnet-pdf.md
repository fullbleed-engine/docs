---
title: ASP.NET Core PDF generation from Razor views, Blazor and HTML
description: Return an MVC Razor view as a PDF or print a Blazor component in a C# Minimal API. Run the .NET 10 project with an invoice and packing slip.
---
# Generate and return PDFs in ASP.NET Core

Use `View("Invoice", order).ToPdf()` to return an MVC view as a PDF, or
`RazorPdf.Component<T>()` to print a Blazor component from a Minimal API.
Both display inline by default. Pass `fileDownloadName: "invoice.pdf"` for a download.
If you already have HTML and CSS strings, [return PDF bytes with Results.File](#quick-start-generate-and-return-a-pdf).
All three paths render in your .NET process without a browser.

[Download the Razor project](https://github.com/fullbleed-engine/fullbleed-dotnet/releases/download/aspnet-v0.1.0/razor-invoice.zip){ .md-button .md-button--primary }
[Invoice PDF](https://github.com/fullbleed-engine/fullbleed-dotnet/releases/download/aspnet-v0.1.0/invoice.pdf){ .md-button }
[Packing slip PDF](https://github.com/fullbleed-engine/fullbleed-dotnet/releases/download/aspnet-v0.1.0/packing-slip.pdf){ .md-button }

## Print the same order two ways

The Tide Kiln sample prints one ceramics order for two people. The customer
receives an invoice with line totals. The packer gets quantities and checkboxes
without prices. Both templates use the same CSS, SVG and fonts.

The ZIP includes the tested, unsigned `FullBleed.AspNetCore 0.1.0` adapter and a
project-local NuGet configuration. It restores the base `FullBleed.DotNet 0.2.11`
package from NuGet.org. [Check the release hashes](https://github.com/fullbleed-engine/fullbleed-dotnet/releases/download/aspnet-v0.1.0/SHA256SUMS).

Extract the ZIP. In the folder containing `RazorInvoice.csproj`, run the following
with the [.NET 10 SDK](https://dotnet.microsoft.com/en-us/download/dotnet/10.0).

```sh
dotnet run -c Release --no-launch-profile -- --urls http://127.0.0.1:5080
```

| Open on localhost | Template | Expected result |
| --- | --- | --- |
| [Invoice](http://127.0.0.1:5080/invoice.pdf) | [Invoice.cshtml](https://github.com/fullbleed-engine/fullbleed-dotnet/blob/aspnet-v0.1.0/samples/RazorInvoice/Views/Orders/Invoice.cshtml) | An attachment for USD 790.00 |
| [Packing slip](http://127.0.0.1:5080/packing-slip.pdf) | [PackingSlip.razor](https://github.com/fullbleed-engine/fullbleed-dotnet/blob/aspnet-v0.1.0/samples/RazorInvoice/PackingSlip.razor) | An inline PDF for 25 pieces |

Try changing the breakfast bowl quantity in `Program.cs` from 8 to 10.
Restart the server and open both URLs again. The invoice should read
**USD 854.00** and the slip should show **27 pieces**.

## Return an MVC Razor view as a PDF

In an existing .NET 10 MVC project with implicit usings, install the
[Fullbleed .NET binding](https://www.nuget.org/packages/FullBleed.DotNet/0.2.11).
Extract the [two adapter source files and license](https://github.com/fullbleed-engine/fullbleed-dotnet/releases/download/aspnet-v0.1.0/razor-adapter-source.zip)
beside your project file. Keep the `FullBleed.AspNetCore` folder intact.
The standalone Tide Kiln project above already includes the compiled adapter.
Use only one copy in a project.

```sh
dotnet add package FullBleed.DotNet --version 0.2.11
```

Import `FullBleed.AspNetCore` in `Program.cs` and your controller.
Register the adapter before `builder.Build()`. Keep your existing MVC registration.

```csharp
builder.Services.AddControllersWithViews();
builder.Services.AddFullBleedPdf();
```

In an action that already loads an authorized `order`, replace
`return View("Invoice", order);` with the following.

```csharp
return View("Invoice", order).ToPdf(
    css: "@page { size: A4; margin: 18mm; } h1 { color: #174f56; }",
    fileDownloadName: "invoice.pdf");
```

MVC still resolves the layout, partials, model and view data. Use a print layout
without navigation, or set `@{ Layout = null; }` in a dedicated `.cshtml` view.
Omit `fileDownloadName` to let the browser display the PDF inline.

## Print a Blazor component from a Minimal API

For a small project from scratch, create an empty web app.

```sh
dotnet new web -n PdfShop --framework net10.0
cd PdfShop
dotnet add package FullBleed.DotNet --version 0.2.11
```

Extract [the adapter source ZIP](https://github.com/fullbleed-engine/fullbleed-dotnet/releases/download/aspnet-v0.1.0/razor-adapter-source.zip)
inside `PdfShop`. You should have `FullBleed.AspNetCore/RazorPdf.cs` and
`FullBleed.AspNetCore/RazorPdfResult.cs`. Save `Receipt.razor` alongside `Program.cs`.

```razor
@using Microsoft.AspNetCore.Components

<h1>Receipt @Number</h1>
<p>Paid in full</p>

@code {
    [Parameter] public string Number { get; set; } = "";
}
```

Replace `Program.cs` with this endpoint.

```csharp
using FullBleed.AspNetCore;
using PdfShop;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddFullBleedPdf();
var app = builder.Build();

app.MapGet("/receipt.pdf", () => RazorPdf.Component<Receipt>(
    new Dictionary<string, object?> { [nameof(Receipt.Number)] = "A100" },
    css: "@page { size: 6in 4in; margin: 18pt; } h1 { color: #174f56; }"));

app.Run();
```

Stop any previous sample, run the same `dotnet run` command as above and
open [receipt.pdf](http://127.0.0.1:5080/receipt.pdf). The six-by-four-inch
page should read **Receipt A100** and **Paid in full**. Rendering waits for
asynchronous component initialization. Interactive events and JavaScript never run.

### Before using customer data

- Authenticate the caller and authorize access to each order. Keep Razor escaping
  enabled. Use templates, CSS and asset paths you control.
- Pass print styles explicitly. The adapter does not load your site's stylesheets.
  [Register fonts and the SVG](https://github.com/fullbleed-engine/fullbleed-dotnet/blob/aspnet-v0.1.0/samples/RazorInvoice/Program.cs)
  and select each font by family in [print.css](https://github.com/fullbleed-engine/fullbleed-dotnet/blob/aspnet-v0.1.0/samples/RazorInvoice/print.css).
  Standard PDF fonts may silently replace unsupported characters.
- The adapter buffers HTML and PDF bytes and allows one render at a time by
  default. Excess requests get HTTP `503` with `Retry-After`. Cancellation can stop
  work between phases. It cannot interrupt a native render in progress.
- Template failures, rendering failures and reported missing glyphs produce a
  generic `500` before output begins. See the [release evidence](https://github.com/fullbleed-engine/fullbleed-dotnet/releases/download/aspnet-v0.1.0/verification.json)
  and [HTTP tests](https://github.com/fullbleed-engine/fullbleed-dotnet/blob/aspnet-v0.1.0/tools/verify_aspnet.py).

## Quick start: generate and return a PDF

With the [.NET 10 LTS SDK](https://dotnet.microsoft.com/en-us/download/dotnet/10.0)
installed, create an empty web application and install the public NuGet package:

```sh
dotnet new web -n PdfApi --framework net10.0
cd PdfApi
dotnet add package FullBleed.DotNet --version 0.2.11
```

Replace `Program.cs` with this complete endpoint:

```csharp
using FullBleed.DotNet;

var app = WebApplication.CreateBuilder(args).Build();
using var renderGate = new SemaphoreSlim(1, 1);

app.MapGet("/invoice.pdf", IResult (HttpContext context) =>
{
    context.Response.Headers.CacheControl = "private, no-store";
    context.Response.Headers.XContentTypeOptions = "nosniff";
    if (!renderGate.Wait(0))
    {
        context.Response.Headers.RetryAfter = "2";
        return Results.Problem(statusCode: 503, title: "PDF renderer is busy.");
    }
    try
    {
        using var engine = new FullBleedEngine(new FullBleedEngineOptions
        {
            DocumentLanguage = "en-US",
            DocumentTitle = "Invoice INV-1042",
        });
        var result = engine.RenderPdfWithDiagnostics(
            "<h1>Invoice INV-1042</h1><p>Consulting: USD 1,200.00</p>",
            "@page { size: A4; margin: 20mm; } h1 { color: #175c52; }");
        if (result.Diagnostics.MissingGlyphs.Count != 0)
        {
            throw new InvalidOperationException("Font coverage failed.");
        }
        return Results.File(result.Pdf, "application/pdf", "invoice-INV-1042.pdf");
    }
    catch (Exception error)
    {
        app.Logger.LogError("PDF generation failed ({ErrorType}).", error.GetType().Name);
        return Results.Problem(statusCode: 500, title: "The PDF could not be generated.");
    }
    finally
    {
        renderGate.Release();
    }
});

app.Run();
```

Start it with:

```sh
dotnet run -c Release --no-launch-profile -- --urls http://127.0.0.1:5080
```

Open `http://127.0.0.1:5080/invoice.pdf` to download `invoice-INV-1042.pdf`.
The endpoint creates a disposable engine for each render, checks reported missing glyphs,
and returns PDF bytes with `Content-Type: application/pdf` and an attachment
filename. One render runs at a time per process; a busy process returns `503`
without accumulating a queue.

This HTML example serves fixed fictional ASCII text and uses standard PDF fonts.
With standard fonts alone, an empty `MissingGlyphs` list does **not** establish
character coverage: unsupported characters can be substituted in the PDF. This
[standard-font limitation is tracked here](https://github.com/fullbleed-engine/fullbleed-official/issues/163).
For customer names or other non-ASCII content, register appropriate font files and
inspect both the diagnostics and the rendered pages. The
[C# font example](../getting-started/dotnet.md#register-fonts-and-inspect-the-result)
shows font registration; the styled starter below includes its own fonts.

For custom typography, file-based templates and a download page, use the
designed starter below. Before connecting customer records, add
[authentication and an account-scoped lookup](#connect-your-applications-records).
The [rendering and deployment notes](#return-pdf-bytes-as-an-attachment) below
also apply to this endpoint.

This snippet uses `FullBleed.DotNet` **0.2.11**, which bundles engine **2.5.51**.
The downloadable designed starter retains its separately verified **0.2.4**
lockfile; its version and evidence are listed below.

## Run the starter

[![Northstar Studio invoice with green display typography, an itemized table, and a highlighted total of $1,870.00.](../assets/aspnet/invoice.png)](../assets/aspnet/invoice.pdf)

[Download the ASP.NET Core starter](../assets/aspnet/project.zip){ .md-button .md-button--primary }
[Open the sample PDF](../assets/aspnet/invoice.pdf){ .md-button }

The starter serves one fictional Northstar Studio invoice. It includes a
download page, editable HTML/CSS, explicit font files and their license notices,
and a package lockfile. It does not contain customer data or implement billing.

Install the .NET 10 SDK. Extract the ZIP, open its `fullbleed-aspnet` directory,
and run:

```sh
dotnet restore --locked-mode
dotnet run -c Release --no-restore -- --urls http://127.0.0.1:5080
```

Open `http://127.0.0.1:5080` and choose **Download sample PDF**. The browser
downloads `invoice-NS-1042.pdf` from `/invoices/NS-1042/pdf` and stays on the page.

The lockfile pins the public `FullBleed.DotNet` **0.2.4** package, which contains
engine **2.5.40**. For a console app or the broader native API, use the
[C# and .NET quickstart](../getting-started/dotnet.md).

## Return PDF bytes as an attachment

[`Program.cs`](https://github.com/fullbleed-engine/docs/blob/main/examples/aspnet/Program.cs)
checks the fixture identifier, attempts a render, and returns the bytes with:

```csharp
return Results.File(pdf, "application/pdf", fileDownloadName: "invoice-NS-1042.pdf");
```

ASP.NET's [file result](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/minimal-apis/responses?view=aspnetcore-10.0)
sets the content type, attachment filename, and content length. A controller
can use its corresponding `File(pdf, "application/pdf", filename)` helper.

To let the browser display the PDF inline, omit the download filename:

```csharp
return Results.File(pdf, "application/pdf");
```

For the quick-start endpoint, use `result.Pdf` in place of `pdf`. The filename
argument requests an attachment; omitting it leaves presentation to the browser.
Keep `application/pdf` for both cases. Return the bytes directly, rather than a
JSON object or a base64 string, when the caller expects a PDF response.

The application's middleware sets `Cache-Control: private, no-store` and
`X-Content-Type-Options: nosniff` on invoice responses, including failures.
The route never returns a partial PDF when rendering fails.

| Situation | Response |
| --- | --- |
| Known invoice renders successfully | `200 application/pdf` with an attachment filename |
| Unknown fixture identifier | `404` |
| Another native render is running in this process | `503` with `Retry-After: 2` |
| A font cannot cover the text, an asset is missing, or rendering fails | Generic `500` problem response |

[`InvoiceRenderer.cs`](https://github.com/fullbleed-engine/docs/blob/main/examples/aspnet/InvoiceRenderer.cs)
loads application-owned templates and registers the bundled fonts. Each render
creates and disposes its own `FullBleedEngine`; no native engine handle is shared
between requests. Missing-glyph diagnostics are checked before returning bytes.

A singleton renderer uses `SemaphoreSlim.Wait(0)` to allow one native render
per server process, with no waiting queue. The permit is released in `finally`
when rendering finishes, before sending the PDF to the client. Apply customer
quotas and shared admission controls separately when scaling across replicas.

Native rendering is synchronous. The request's cancellation token is checked
before and after the call, but it cannot stop a call already in progress.
If your workload requires a hard time or memory limit, run rendering in an
isolated worker process or job service. A request timeout alone does not provide
that isolation.

## Change the invoice design

Edit `Assets/invoice.html` and `Assets/invoice.css`. The template uses a print
page size, CSS grid, a line-item table, color, and three explicit font families.
It makes no font or asset requests to the network.

Generate the actual PDF and a preview of its final bytes:

```sh
dotnet run -c Release -- --preview output
```

Inspect `output/invoice.pdf`, `output/invoice_page1.png`, and `output/preview.json`.
Copy the PNG to `Assets/invoice.png` to refresh the page's preview, then restart
the app. The project copies assets into its build and publish output.

The sample has a deliberate one-page layout. Review the rendered document after
changing content, row counts, fonts, or page dimensions. The [CSS coverage
reference](../css-coverage.md) describes the engine's supported print styling.

## Connect your application's records

Replace the public fixture lookup with your existing authentication and an
account-scoped invoice query **before** connecting real customer data. An invoice
identifier alone is not authorization. Keep the private response headers.

Escape values inserted into HTML, for example with `WebUtility.HtmlEncode`,
and format numbers and dates explicitly. Keep templates, CSS and asset paths
under application control. Avoid accepting arbitrary HTML or filesystem paths
from a request. Numbering, tax calculations and payment state belong to your
application's billing logic.

## Publish the whole application

```sh
dotnet publish -c Release --no-restore -o output/publish
dotnet output/publish/FullbleedWeb.dll --urls http://127.0.0.1:5080
```

Deploy the complete `output/publish` directory, including native libraries,
templates, fonts and notices. The server needs the .NET 10 ASP.NET Core runtime.
The framework-dependent application resolves assets relative to its assembly,
so it can start from a different working directory.

The NuGet package contains `win-x64`, `linux-x64`, `osx-x64`, and `osx-arm64`
native libraries. Linux uses glibc. This starter does not establish support for
Alpine/musl, ARM Linux, trimming, single-file publishing, Native AOT, or a specific
hosting provider.

## Verification you can inspect

### Quick-start endpoint: package 0.2.11

The complete endpoint above was compiled against the public NuGet package and
tested on Windows x64 with .NET 10.0.15. Download its
[source, sample PDF, preview and verification files](https://github.com/fullbleed-engine/fullbleed-dotnet/releases/download/v0.2.11/fullbleed-dotnet-0.2.11-aspnet-quickstart-evidence.zip)
or read the [executed checks](https://github.com/fullbleed-engine/fullbleed-dotnet/releases/download/v0.2.11/fullbleed-dotnet-0.2.11-aspnet-quickstart-verification.json).

The checks cover attachment and inline responses, PDF text and page size,
concurrent requests and recovery, and a registered-font error case. The public
package's signature and native payload were verified. This is a synthetic
Windows integration check, not a capacity benchmark or a platform-wide guarantee.

### Styled invoice starter: package 0.2.4

The starter's documentation CI downloads the package from NuGet into a fresh cache, extracts
the actual starter ZIP, publishes it, and runs the published assembly outside
the source project. The checks cover:

- Real HTTP downloads, attachment headers, private caching and exact PDF bytes.
- The page's PNG preview, PDF text, invoice total and one-page output.
- Unknown identifiers, encoded paths and unsupported methods.
- A concurrent request burst, busy responses, and subsequent recovery.
- Missing-glyph and missing-asset failures without document data or paths in responses.

[Source and download hashes](../assets/aspnet/source.json) identify every file in
the ZIP. [Verification results](../assets/aspnet/verification.json) record the
executed checks. These are synthetic integration checks, not application
authorization, capacity testing, or PDF standards certification.

[Starter source](https://github.com/fullbleed-engine/docs/tree/main/examples/aspnet)
· [Verification script](https://github.com/fullbleed-engine/docs/blob/main/tools/verify_aspnet_starter.py)
· [Fullbleed for .NET](https://github.com/fullbleed-engine/fullbleed-dotnet)
