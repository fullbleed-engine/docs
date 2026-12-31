---
title: HTML to PDF in Ruby and Rails with ERB
description: Print an editable ERB event pass, serve a PDF download from a Rails controller and attach the same document in Action Mailer. Includes a Bundler example.
---

# HTML to PDF in Ruby and Rails

Print a night walk reservation, then use the same ERB view for a Rails download
and a confirmation email. The `fullbleed-pdf` gem returns PDF bytes and bundles
a local print engine and fonts. Once installed, it can render offline.

[Download the editable pass](https://github.com/fullbleed-engine/fullbleed-ruby/releases/download/v0.1.0/observatory-pass.zip){ .md-button .md-button--primary }
[Open the PDF](https://github.com/fullbleed-engine/fullbleed-ruby/releases/download/v0.1.0/pass.pdf){ .md-button }

[![One-page observatory pass showing a crescent moon, a guest name and a three-stop schedule](https://raw.githubusercontent.com/fullbleed-engine/fullbleed-ruby/v0.1.0/examples/pass.png){ width="355" }](https://github.com/fullbleed-engine/fullbleed-ruby/releases/download/v0.1.0/pass.pdf)

## Print the pass with Bundler

Use Ruby 3.2 or newer with Bundler. Extract the ZIP and open a terminal in the
directory containing `Gemfile` and `pass.rb`.

```sh
bundle install
bundle exec ruby pass.rb
```

Open `pass.pdf`. Look for **Rowan & Ellis**, **Orion** and **MO-2718**. In `pass.rb`,
change the name to `"Avery & Jo"` and the group to `"Lyra"`. Run
`bundle exec ruby pass.rb lyra.pdf`. Both files should show one A5 page.
The example refuses to replace existing files.

[Seven clean Bundler installs](https://github.com/fullbleed-engine/fullbleed-ruby/actions/runs/52904554978) produced
the same PDF bytes for this pass on Linux, macOS and Windows. The checks cover
Ruby 3.4 on all five platforms, plus Ruby 3.2 and 4.0 on x86-64 Linux.
Each job prints the pass's SHA-256. Compare it with
[the release checksums](https://github.com/fullbleed-engine/fullbleed-ruby/releases/download/v0.1.0/SHA256SUMS).

To change the design, edit the print CSS and inline SVG in
[the ERB view](https://github.com/fullbleed-engine/fullbleed-ruby/blob/v0.1.0/examples/views/orders/pass.html.erb).
The illustration, date strip and guest details are all part of the template.

## Add the gem to an existing app

Keep your default source and add the second line to your Gemfile. The source
on that line points Bundler at Fullbleed's own [package index](https://fullbleed-engine.github.io/fullbleed-ruby/).

```ruby
source "https://rubygems.org"
gem "fullbleed-pdf", "0.1.0", source: "https://fullbleed-engine.github.io/fullbleed-ruby/"
```

Run `bundle install`. The release includes gems for Linux on x86-64 and ARM64,
macOS on Apple silicon and Intel, and Windows on x64 with UCRT. For a deployment
target that differs from your development computer, add the target to your lockfile.
For example, run `bundle lock --add-platform x86_64-linux` for x86-64 Linux.

For a standalone Ruby script, you can also install just this gem from
the project source. The options apply only to this command.

```sh
gem install fullbleed-pdf -v 0.1.0 --clear-sources --source https://fullbleed-engine.github.io/fullbleed-ruby/
```

Save the following as `print.rb`. Run `bundle exec ruby print.rb` in the Bundler
project, or `ruby print.rb` after a standalone install. It writes `walk.pdf` in
the current directory and replaces a file with that name.

```ruby
require "fullbleed-pdf"

html = "<style>h1 { color: #356a69 }</style><h1>Winter sky walk</h1>"
pdf = Fullbleed::PDF.render(html, max_pages: 1)
File.binwrite("walk.pdf", pdf)
```

## Serve a Rails download

Copy `views/orders/pass.html.erb` to `app/views/orders/pass.html.erb`.
The example below assumes an authenticated user with an `orders` association.
Adapt the lookup, event schedule and field names to your app. Keep the lookup
scoped to the current user's orders.

```ruby
# config/routes.rb, inside Rails.application.routes.draw
get "orders/:id/pass", to: "orders#pass"
```

```ruby
# app/controllers/orders_controller.rb
class OrdersController < ApplicationController
  def pass
    order = current_user.orders.find(params[:id])
    html = render_to_string(
      template: "orders/pass", formats: [:html], layout: false,
      locals: {
        holder: order.name, guests: order.party_size, reference: order.reference,
        group: "Orion", date: "Saturday, January 23, 2027", time: "7:30 PM"
      }
    )
    send_data Fullbleed::PDF.render(html, max_pages: 1),
              filename: "pass.pdf", type: "application/pdf", disposition: "attachment"
  end
end
```

`formats: [:html]` selects the ERB view even when the client requests a PDF.
`layout: false` keeps site navigation out of the document.

## Attach the same view in Action Mailer

Inside a mailer method, build `html` with the same `render_to_string` call.
Set the attachment before calling `mail`. If the controller already generated
the PDF in this process, you can reuse its binary string as `content`.

```ruby
attachments["pass.pdf"] = {
  mime_type: "application/pdf",
  content: Fullbleed::PDF.render(html, max_pages: 1)
}
```

The [complete Rails test](https://github.com/fullbleed-engine/fullbleed-ruby/blob/v0.1.0/test/rails_test.rb) requests the
controller action, encodes a mail message and compares the decoded attachment
with the download. It runs without sending email.

## Fonts, files and errors

- Use trusted HTML and CSS. Escape user values with ERB's `h` helper.
  Templates can read local images. `base_dir` resolves paths and does not limit access.
- Pass paths to `stylesheets: ["print.css"]` or `fonts: ["brand.ttf"]`. For Rails,
  set `base_dir: Rails.root.join("app", "print")` to resolve those files there.
- Each call starts a local process and buffers the PDF in memory. Limit concurrency
  for batches. The page cap is checked after layout. Use `timeout: 10` for a
  ten-second render deadline. Handle `Fullbleed::PDF::RenderTimeout` separately
  if you need a different retry policy from `Fullbleed::PDF::Error`.
- The [release](https://github.com/fullbleed-engine/fullbleed-ruby/releases/tag/v0.1.0) includes Fullbleed Print 0.3.1 with
  engine 2.5.62. The binaries are unsigned. For manual installation, compare
  the gem with the release's `SHA256SUMS`.

For an independent in-process Rust extension, see the
[community Ruby binding](community-projects.md#ruby-bindings).
