Northstar Studio • JSON invoice example

Open a terminal in this extracted folder and run

    python -m http.server 8000 --bind 127.0.0.1

Visit http://127.0.0.1:8000/ in a modern browser. Use Ctrl+C in the
terminal to stop the server. Opening index.html directly from disk
will prevent the browser from loading the worker.

This folder includes the Fullbleed JavaScript client, WebAssembly engine,
worker and fonts. Rendering works without an internet connection. The
Developer guide link opens the public website.

current.json contains the data in the editor when you downloaded this
project. Replace any private data before sharing the folder. The 3-item
and 24-item buttons reload invoice.json and launch.json respectively.

Open JSON loads a saved order and renders it. Save JSON downloads the
last rendered data as invoice.json. Node.js ZIP packages that data,
the invoice template and a server example. Extract it and run
npm ci --ignore-scripts (requires network access), then npm run render.
See the separate README.md for details.

Change the company and dates in invoice.html.txt and the print rules in
invoice.css. invoice.js fills text slots, builds the table and totals the
lines in integer US cents. editor.js connects those inputs to renderPdf.
This fictional invoice assumes whole hours and zero tax.

Example code is MIT licensed. See fullbleed/LICENSE.txt,
fullbleed/THIRD_PARTY_NOTICES.txt and fullbleed/fonts/*-OFL.txt.
