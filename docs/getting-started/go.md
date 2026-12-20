---
title: Generate PDFs from HTML and CSS in Go
description: Print an editable invoice with go run, then create PDF bytes and PNG previews in your Go application. Includes a batch example and bundled fonts.
search:
  boost: 2
---
# Generate PDFs in Go

Run one command to get a PDF, its preview and the template that made it.
Fullbleed for Go embeds a Rust print engine and fonts in your binary.
Rendering works offline with CGO disabled. You need **Go 1.25 or newer**
and an internet connection for the first module download.

[Open the invoice PDF](https://github.com/fullbleed-engine/fullbleed-go/releases/download/v0.1.0/invoice.pdf){ .md-button .md-button--primary }
[See the Go source](https://github.com/fullbleed-engine/fullbleed-go/tree/v0.1.0/examples/invoice){ .md-button }

## Edit the Northstar invoice

In a writable directory, run the sample.

```sh
go run github.com/fullbleed-engine/fullbleed-go/examples/invoice@v0.1.0
```

Open `fullbleed-demo/invoice.pdf` and `invoice.png`. To change the paper
color, open `fullbleed-demo/invoice.css` and change `#f8f5ec` to `#ffffff`.
The customer name comes from `{{.Customer}}` in `invoice.html`. Print your
edits with a new customer.

```sh
go run github.com/fullbleed-engine/fullbleed-go/examples/invoice@v0.1.0 -from fullbleed-demo -out revised -customer "Fern Press"
```

Compare `revised/invoice.pdf` with the original. Both folders keep their own
HTML and CSS. Choose a fresh `-out` folder for each revision.

## Get PDF bytes and a PNG preview

In a new directory, start a module. In an existing application, skip the first line.

```sh
go mod init example.com/receipt
go get github.com/fullbleed-engine/fullbleed-go@v0.1.0
```

Save this as `main.go`. The two output files are overwritten on each run.

```go
package main

import (
    "context"
    "log"
    "os"
    "time"

    "github.com/fullbleed-engine/fullbleed-go"
)

func main() {
    ctx, cancel := context.WithTimeout(context.Background(), 2*time.Minute)
    defer cancel()

    result, err := fullbleed.Render(ctx, fullbleed.Document{
        HTML: "<h1>Fern Press</h1><p>Receipt 1042 · Paid in full</p>",
        CSS:  "@page { size: A5; margin: 18mm } h1 { color: #125c4a }",
        PreviewDPI: 96,
    })
    if err != nil {
        log.Fatal(err)
    }
    if err := os.WriteFile("receipt.pdf", result.PDF, 0600); err != nil {
        log.Fatal(err)
    }
    if err := os.WriteFile("first-page.png", result.Previews[0], 0600); err != nil {
        log.Fatal(err)
    }
}
```

Run `go run .` and open `receipt.pdf` and `first-page.png`. For PDF only, omit
`PreviewDPI` and the second `os.WriteFile` block. The PDF is already in
`result.PDF`, so an HTTP handler can write those bytes directly after setting
`Content-Type` to `application/pdf`.

## Print a batch of letters

For a single template with many records, replace the render call in `main.go`
with the following. Keep the error handling and both file writes. The output
PDF now contains two letters, and the PNG shows the first letter.

```go
result, err := fullbleed.RenderBatch(ctx, fullbleed.Document{
    HTML: "<h1>Dear {{name}}</h1><p>Order {{order}} has shipped.</p>",
    PreviewDPI: 96,
}, []map[string]string{
    {"name": "Sam", "order": "1201"},
    {"name": "Jo", "order": "1202"},
}, fullbleed.Reflow)
```

These slots insert plain text. Each record needs exactly the same fields.
`Reflow` lays out each letter independently. `result.Records[i].PageOffset`
counts from zero and `PageCount` gives the length of that letter.

## Use it in a service

- Use trusted, static HTML and print CSS. For Go templates, pass user data
  through `html/template`. Supply images as bytes in `Document.Assets`.
- The first call compiles the engine. Call `fullbleed.Warmup(ctx)` at startup
  to do that work before serving traffic. Limit concurrent jobs and give each a deadline.
- This guide uses [Go v0.1.0](https://github.com/fullbleed-engine/fullbleed-go/releases/tag/v0.1.0)
  with Fullbleed engine 2.5.51. See the [Go API](https://pkg.go.dev/github.com/fullbleed-engine/fullbleed-go)
  and [operating limits](https://github.com/fullbleed-engine/fullbleed-go/tree/v0.1.0#operating-limits).
