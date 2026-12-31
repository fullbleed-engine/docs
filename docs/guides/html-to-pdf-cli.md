---
title: Print HTML to PDF from the command line
description: Convert local HTML and CSS to PDF from the terminal on Windows, macOS and Linux. Use Homebrew, Scoop, Docker or a direct download. Edit an invoice and preview the PDF.
---

# Print HTML to PDF from the command line

Run `fullbleed-print report.html` to create `report.pdf` in the same folder.
The command uses the print CSS in your document and runs offline with its own
fonts. Try the invoice below or use a local HTML file you trust.

[Download the HTML invoice](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-print-v0.3.1/northstar.html){ .md-button .md-button--primary }
[View the invoice PDF](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-print-v0.3.1/invoice.pdf){ .md-button }

[Open the PNG preview](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-print-v0.3.1/invoice.png) or [print your first copy](#make-your-first-pdf).

If you already use npm, [print a folder of HTML, CSS and images with Node.js](node-html-to-pdf.md).

## Install Fullbleed Print

Using Linux containers? [Pipe HTML through the Docker image](docker-html-to-pdf.md)
or install the native command below.

### macOS and Linux

With [Homebrew](https://brew.sh/), run

```sh
brew install fullbleed-engine/tap/fullbleed-print
```

### Windows

With [Scoop](https://scoop.sh/), add the Fullbleed bucket once and install the command.

```powershell
scoop bucket add fullbleed https://github.com/fullbleed-engine/homebrew-tap
scoop install fullbleed/fullbleed-print
```

Both installers use the [package definitions maintained by Fullbleed](https://github.com/fullbleed-engine/homebrew-tap).
They choose the archive for your processor and check its SHA-256. The prebuilt
executables are unsigned. [See the installation tests](https://github.com/fullbleed-engine/homebrew-tap/actions/workflows/install.yml).

[Make your first PDF](#make-your-first-pdf) or choose another way to install.

### Download for your computer

For a direct download, choose the 0.3.1 archive for your processor.
Compare the archive's SHA-256 with [SHA256SUMS](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-print-v0.3.1/SHA256SUMS)
before extracting it.

| System | Intel / AMD 64-bit | ARM64 |
| --- | --- | --- |
| Linux | [Linux x86_64](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-print-v0.3.1/fullbleed-print-0.3.1-linux-x86_64.tar.gz) | [Linux arm64](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-print-v0.3.1/fullbleed-print-0.3.1-linux-arm64.tar.gz) |
| macOS | [macOS x86_64](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-print-v0.3.1/fullbleed-print-0.3.1-macos-x86_64.tar.gz) | [macOS Apple silicon](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-print-v0.3.1/fullbleed-print-0.3.1-macos-arm64.tar.gz) |
| Windows | [Windows x86_64](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-print-v0.3.1/fullbleed-print-0.3.1-windows-x86_64.zip) | [Windows arm64](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-print-v0.3.1/fullbleed-print-0.3.1-windows-arm64.zip) |

Open a terminal in the extracted folder. In the examples below, replace
`fullbleed-print` with `./fullbleed-print` on macOS and Linux or
`.\fullbleed-print.exe` in Windows PowerShell.

### Build from source

To install Fullbleed Print 0.3.1 with an empty Cargo cache, download the
[offline Rust project](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-print-v0.3.1/fullbleed-print-0.3.1-rust.zip) and its [SHA-256](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-print-v0.3.1/fullbleed-print-0.3.1-rust.zip.sha256).
You need Rust, Cargo and a linker. Extract the ZIP, keep `.cargo` and run
these commands from `fullbleed-print-0.3.1-rust`.

```sh
cargo install --frozen --path .
fullbleed-print --version
```

Expect `fullbleed-print 0.3.1 (Fullbleed 2.5.62)`. To try it before installing,
[print the included invoice](../getting-started/rust.md#offline). HTML uses the
included fonts. [Word and OpenDocument import](pandoc-pdf.md) needs a separate
Pandoc 3.6 or newer. Markdown works with Pandoc 3.3 or newer.

If you prefer the full repository, extract the [source archive for 0.3.1](https://github.com/fullbleed-engine/fullbleed-official/archive/refs/tags/fullbleed-print-v0.3.1.tar.gz)
and run `cargo install --locked --path packages/fullbleed-print` from the top
directory of that checkout. Then use `fullbleed-print` from your PATH.
[Read the source](https://github.com/fullbleed-engine/fullbleed-official/tree/fullbleed-print-v0.3.1/packages/fullbleed-print).

## Make your first PDF

Open a terminal in the folder containing `northstar.html`. You’ll find it in
the [direct download](#download-for-your-computer). If you installed the
command with a package manager, [save the HTML invoice](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-print-v0.3.1/northstar.html)
first. The stylesheet is inside the file.

```sh
fullbleed-print northstar.html
```

Open `northstar.pdf`. To try a revision, change `#f8f5ec` to `#ffffff` in
the HTML file and give the second PDF its own name.

```sh
fullbleed-print northstar.html white.pdf --preview white-pages
```

Compare `white-pages/page-1.png` with the original PDF. Repeating a command
with an existing destination leaves the original file in place. Fullbleed
Print 0.3.1 also shows help when you run `fullbleed-print` by itself.

### Print a six-stop itinerary

Download [ride-card.html](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-print-v0.3.1/ride-card.html). Change a
meeting time in the file, then run the command below to print an A5 card
and save a PNG preview.

```sh
fullbleed-print ride-card.html --max-pages 1 --preview ride-pages --dpi 144
```

Open `ride-pages/page-1.png`. Check that the green regrouping note follows
the sixth stop. [See the original PDF](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-print-v0.3.1/ride-card.pdf)
or [fill the card from JSON with Python](printable-itinerary.md).

### Keep the HTML and CSS separate

To start with two editable files, run this once in a folder that doesn't
already contain `fullbleed-demo`.

```sh
fullbleed-print demo
```

The command creates a new `fullbleed-demo` folder. Open `invoice.pdf` inside it.
The heading uses Bebas Neue, the studio name uses DM Serif Display and the
line items use Inter. All three families ship inside the executable.

Have a draft instead of HTML? [Turn a Word document, OpenDocument file or Markdown draft into a report with Pandoc](pandoc-pdf.md).

## Edit the invoice and check that it fits

Open `fullbleed-demo/invoice.html` in a text editor. Change `Maple &amp; Finch`
to your customer's name. To try a different paper color, open
`fullbleed-demo/invoice.css` and change `#f8f5ec` to `#ffffff`.
From the same terminal, print the revision.

```sh
fullbleed-print fullbleed-demo/invoice.html revision.pdf --css fullbleed-demo/invoice.css --max-pages 1 --preview proof
```

Open `proof/page-1.png`. That preview comes from the saved `revision.pdf`.
If the output exceeds one page, the command stops before writing the PDF.
This template has a fixed height, so check the preview for clipped text too.
Use fresh output names. The command refuses to replace files or reuse a
preview folder.

## Print a local file

For a single `.html` or `.htm` file, the command replaces just the last
extension. A file named `June.v2.html` becomes `June.v2.pdf`. For HTML
with an unfamiliar extension, use `--from html` or give the output path.
To add a separate stylesheet, put `report.html` and `print.css` in the
current folder and run

```sh
fullbleed-print report.html --css print.css --preview pages --dpi 144
```

- Use `@page { size: Letter; margin: 0.7in }` in `print.css` to set the paper and margins.
  Repeat `--css` to add more stylesheets in order.
- Register an extra font with `--font Brand.ttf` and select its family in CSS.
  Repeat the flag for additional faces. Missing glyphs reported by the engine
  stop the export and the error lists their Unicode values.
- Relative image paths start in the HTML file's directory. Command arguments
  are relative to the directory where you run the command.

Moving a **wkhtmltopdf** job? [Translate its flags to print CSS](wkhtmltopdf-to-fullbleed.md#export-the-page-css-and-remove-the-adapter)
and compare the paper size, margins and page numbers with your old PDF.

## Print from a pipe

Stdin needs an explicit output name or a second `-` for stdout.
In a POSIX shell, use `-` for stdin. A template generator can take the place of `printf`.

```sh
printf '%s\n' '<h1>Receipt 1042</h1><p>Paid in full.</p>' | fullbleed-print - receipt.pdf
```

Use `-` as the second argument to send PDF bytes to a pipe. Diagnostics go to
stderr. For Windows PowerShell, choose a PDF file as the destination. Preview
generation requires a PDF file. With stdin, relative images come from the
working directory.

## Before automating

For PHP, [use the Composer package](php-pdf.md) to pass HTML to this executable,
save the PDF or queue a Blade view with Spatie Laravel PDF.

Print **trusted local documents**. Templates can read local images.
HTML input uses static markup and CSS. For a live website that depends
on JavaScript, use a browser.

Check the exit code before sending a document. Zero means success, 1 indicates
a rendering or file error, and 2 indicates invalid arguments. A preview error
can leave the PDF on disk. The page limit runs after layout and does not bound
memory or execution time.

For multiple recipients, see [batch PDFs in Python](compiled-batches.md).
For [Python](../getting-started/quickstart.md) use the `fullbleed` package,
which includes a separate CLI.
