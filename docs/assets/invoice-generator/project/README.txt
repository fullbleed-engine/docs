Fullbleed invoice / Node.js 22 or newer

In this folder, run

    npm ci --ignore-scripts
    npm start

The first command installs Fullbleed and its dependency from npm using
package-lock.json. The second renders locally. Review output/invoice.pdf
and the output/invoice-*.png page previews before sending your invoice.
Only use the files after a successful run. Existing output can remain on
disk if rendering fails.

Change data.json and rerun npm start. Use decimal strings with a period.
Tax is a fraction ("0.075" means 7.5%). The renderer rounds each line
to cents, sums the lines, then rounds tax on that subtotal to cents.
Both steps round half up. Currency changes the label only.

Edit invoice.css for print styling and invoice.js for layout, validation
and calculations. The data file also works with Fullbleed's Python invoice
starter, which uses a different layout.

Keep the downloaded ZIP, data.json and output private. The included
.gitignore excludes local data and output from new Git projects.
https://docs.fullbleed.dev/invoice-generator/
