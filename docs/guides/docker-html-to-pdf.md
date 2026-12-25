---
title: Convert HTML to PDF with Docker
description: Pipe HTML and CSS into a local Docker container and read a PDF from stdout. Try a one-page A5 itinerary or an invoice on Linux x86_64 and ARM64.
---

# Convert HTML to PDF with Docker

<div class="showcase-entry" markdown>
<div markdown>

Send trusted HTML and CSS to Fullbleed Print on stdin and collect a PDF on
stdout. The image includes the print engine, fonts and two examples.

Try the A5 ride card with six stops. You can change the meeting times,
names and colors in a single HTML file.

[Open the PDF](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-print-v0.3.1/ride-card.pdf){ .md-button .md-button--primary }
[Get the HTML](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-print-v0.3.1/ride-card.html){ .md-button }

</div>
<figure markdown>

[![The printed Cedar Loop card showing the meeting times, all six stops and a regrouping note.](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-print-v0.3.1/ride-card.png)](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-print-v0.3.1/ride-card.pdf)

</figure>
</div>

## Load the image once

Use Docker with Linux containers and a POSIX shell. The commands use
binary redirection. Choose the archive for the **Docker server**, which
you can check with `docker version --format '{{.Server.Arch}}'`.

| Server | Image archive |
| --- | --- |
| `amd64` | [Linux x86_64](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-print-v0.3.1/fullbleed-print-0.3.1-docker-x86_64.tar.gz) |
| `arm64` | [Linux ARM64](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-print-v0.3.1/fullbleed-print-0.3.1-docker-arm64.tar.gz) |

Compare the file's SHA-256 with [SHA256SUMS](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-print-v0.3.1/SHA256SUMS) before loading
it. The release files are unsigned. Use `sha256sum` on Linux or
`shasum -a 256` on macOS. For the ARM64 archive, replace `x86_64` with
`arm64` in this command.

```sh
docker image load -i fullbleed-print-0.3.1-docker-x86_64.tar.gz
```

[Docker loads the archive](https://docs.docker.com/reference/cli/docker/image/load/)
with the local tag `fullbleed-print:0.3.1`. The commands below run as a non-root user with
networking disabled, a read-only filesystem and no shared folder. Use fresh
output names because the shell can replace a file even if the export fails.

## Try the included itinerary

```sh
docker run --rm --pull=never --network=none --read-only \
  fullbleed-print:0.3.1 /examples/ride-card.html - > ride.pdf
```

Open `ride.pdf` and check the final return to Harbor steps at 10:10.
To try the [Northstar invoice](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-print-v0.3.1/invoice.pdf), replace the input with
`/examples/northstar.html` and change the destination to `invoice.pdf`.

## Print your own HTML

[Save the itinerary](https://github.com/fullbleed-engine/fullbleed-official/releases/download/fullbleed-print-v0.3.1/ride-card.html) as `ride-card.html`. Change
`Cedar Loop` to `Cedar Trail` in the heading and edit a meeting time.
Leave the stylesheet in the file. The image already has the Inter font.

```sh
docker run --rm --pull=never --network=none --read-only -i \
  fullbleed-print:0.3.1 < ride-card.html > revised.pdf
```

The `-i` option keeps stdin open. Leave `-t` off for binary output.
The defaults are `- -`, meaning HTML in and PDF out. Keep diagnostics
on stderr and check the exit status before sending the result.

To reject a document longer than one page, pass the input and output
arguments explicitly.

```sh
docker run --rm --pull=never --network=none --read-only -i \
  fullbleed-print:0.3.1 - - --max-pages 1 < ride-card.html > single.pdf
```

Fullbleed checks the page count after layout. A document can fit on one
page and still clip text inside a fixed-height box. Check the last row
and the footer in the result.

## Which inputs work?

Use static HTML with inline CSS and embedded images. A relative image
on the host is outside this container. Keep the HTML and CSS together
under 16 MiB. The image includes no browser or Pandoc.

- [Use the native command](html-to-pdf-cli.md) for separate stylesheets, local image paths or PNG previews.
- [Use Pandoc with the native command](pandoc-pdf.md) for Markdown, DOCX or ODT.
- [Run a Python PDF endpoint in Docker](python-docker.md) for an HTTP interface.
- [Generate the itinerary from JSON](printable-itinerary.md) to change the list of stops in Python.
