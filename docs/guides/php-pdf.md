---
title: HTML to PDF in PHP and Laravel
description: Print a repair ticket from PHP and CSS, edit its balance, then queue two Blade views in one PDF with the Fullbleed driver for Spatie Laravel PDF.
---

# HTML to PDF in PHP and Laravel

A bike shop needs one ticket for pickup and a stack of work orders for the mechanic.
Print the first ticket from PHP, then use the same template in a Laravel queue.
Fullbleed Print runs locally. Once installed, it can render offline.

[Download the editable project](https://github.com/fullbleed-engine/fullbleed-php/releases/download/v0.1.0/service-ticket.zip){ .md-button .md-button--primary }
[Open the ticket PDF](https://github.com/fullbleed-engine/fullbleed-php/releases/download/v0.1.0/service-ticket.pdf){ .md-button }

[![Switchback Bicycle Works ticket 0428 with an illustrated bicycle, four repairs, a $50 deposit and a $120 balance.](https://raw.githubusercontent.com/fullbleed-engine/fullbleed-php/v0.1.0/examples/service-ticket.png){ width="420" }](https://github.com/fullbleed-engine/fullbleed-php/releases/download/v0.1.0/service-ticket.pdf)

## Print and edit the ticket

Use **PHP 8.2+** and **Composer 2**. Extract the project, open the directory
containing `composer.json` and run these commands.

```sh
composer install
php vendor/bin/fullbleed-install
php examples/render.php
```

Open `service-ticket.pdf`. The repairs total **$170**. Change `deposit_cents`
from `5000` to `2500` in `examples/job.php`. Run `php examples/render.php revised.pdf`
and check that the balance is now **$145**.

Edit the print CSS in [`examples/views/ticket.php`](https://github.com/fullbleed-engine/fullbleed-php/blob/v0.1.0/examples/views/ticket.php)
to change the color, type or spacing. The template escapes text and calculates
amounts in integer cents. Choose a new filename on each run. The PHP renderer
refuses to overwrite an existing file.

## Add Fullbleed to a Composer project

In an existing project, register the public GitHub repository and install the
tagged version. The ZIP above already includes the repository and a lockfile.

```sh
composer config repositories.fullbleed vcs https://github.com/fullbleed-engine/fullbleed-php
composer require "fullbleed-engine/fullbleed:0.1.0"
php vendor/bin/fullbleed-install
```

For a four-by-six-inch pickup note, save this as `pickup.php` and run `php pickup.php`.

```php
<?php

require 'vendor/autoload.php';

use Fullbleed\Renderer;

$renderer = new Renderer(timeout: 30, maxPages: 12);
$html = '<h1>Job 0428</h1><p>Collect your bicycle after 3 pm.</p>';
$css = '@page { size: 4in 6in; margin: 10mm; } h1 { color: #164c42; }';

$renderer->save($html, 'pickup.pdf', $css);
```

For an attachment or response body, use `$renderer->render($html, $css)` to
get the PDF bytes. See [the PHP API](https://github.com/fullbleed-engine/fullbleed-php/tree/v0.1.0#render-a-string)
for font files, stylesheets and relative image paths.

## Queue a Blade view

In Laravel 12 or 13, install the Composer package above and run
`composer require "spatie/laravel-pdf:^2.14"`. Laravel discovers the
[custom driver](https://spatie.be/docs/laravel-pdf/v2/drivers/custom-drivers).
Select `->driver('fullbleed')` on each request that should use it.
Your existing default stays in place.

Copy `examples/job.php` to the same path in your application. Copy
`ticket.php` and `batch.blade.php` from `examples/views/` to `resources/views/`.
The [batch view](https://github.com/fullbleed-engine/fullbleed-php/blob/v0.1.0/examples/views/batch.blade.php)
uses `@include` for each ticket and `@pageBreak` between them.

Run this once from a command or job with a private `local` storage disk and
an asynchronous queue connection.

```php
use Spatie\LaravelPdf\Facades\Pdf;

$job = require base_path('examples/job.php');
$next = array_replace($job, [
    'number' => '0429',
    'customer' => 'Nora Rivera',
    'deposit_cents' => 2500,
]);

Pdf::view('batch', ['jobs' => [$job, $next]])
    ->driver('fullbleed')
    ->disk('local')
    ->saveQueued('reports/repairs.pdf', queue: 'reports');
```

Run `php artisan queue:work --queue=reports --once` to process one job. Open
`reports/repairs.pdf` on the disk and compare it with [the two-page batch](https://github.com/fullbleed-engine/fullbleed-php/releases/download/v0.1.0/batch.pdf).
For repeated dispatches, use a unique storage path for each batch.
For an immediate download, replace `->disk(...)` and `->saveQueued(...)`
with `->download('repairs.pdf')` and return the response from a controller.

Need a complete service with retries, private downloads and expiry cleanup?
The [Laravel invoice starter](laravel-pdf.md) includes its own API and runs
the Python CLI on its workers.

## Deploy to workers

- Run the installer after each clean Composer install. It checks the archive
  and executable against [pinned SHA-256 hashes](https://github.com/fullbleed-engine/fullbleed-php/blob/v0.1.0/resources/print-0.3.0.json).
  PHP needs subprocess access, HTTPS streams and either ZIP on Windows or Phar
  and zlib on Linux and macOS. For an existing installation, set `FULLBLEED_BINARY`
  in Laravel to the path of [Fullbleed Print](html-to-pdf-cli.md).
- Spatie renders Blade before dispatch. The queue contains HTML, so keep it
  private. Install fonts and local assets on every worker and restart workers
  after configuration changes.
- Only render trusted templates and assets. Escape user data and control file
  paths. Set worker memory and time limits. The page count is checked after layout.
- Use print CSS for layout. The driver supports paper sizes, margins and simple
  page numbers. It rejects browser waits, markup-heavy headers, page selection,
  scaling, outlines, tagged output and encryption.

[Release checks and PDF hashes](https://github.com/fullbleed-engine/fullbleed-php/releases/download/v0.1.0/verification.json)
cover PHP 8.2 and 8.4 on Linux x64 and PHP 8.5 on Windows x64 with Spatie Laravel PDF 2.14.0.
The [package source and test suite](https://github.com/fullbleed-engine/fullbleed-php/tree/v0.1.0)
are available under the MIT license.
