// SPDX-License-Identifier: MIT
import { mkdir, readFile, readdir, stat, unlink, writeFile } from 'node:fs/promises';
import { renderPdf } from 'fullbleed';
import { calculate, invoiceHTML, maxBytes } from './invoice.js';

const file = name => new URL(name, import.meta.url);
if ((await stat(file('data.json'))).size > maxBytes) throw new Error('Expected at most 64 KiB of invoice data.');
const data = JSON.parse(await readFile(file('data.json'), 'utf8'));
const invoice = calculate(data);
const result = await renderPdf({
  html: invoiceHTML(invoice),
  css: await readFile(file('invoice.css'), 'utf8'),
  defaultStyles: false,
  previewDpi: 96,
});
if (result.missingGlyphs) throw new Error('Some characters are missing from the bundled fonts.');
if (!result.pages || result.pages !== result.previews.length) throw new Error('Incomplete invoice.');

await mkdir(file('output/'), { recursive: true });
await writeFile(file('output/invoice.pdf'), result.pdf);
for (const name of await readdir(file('output/'))) {
  if (/^invoice-[1-9]\d*\.png$/.test(name)) await unlink(file('output/' + name));
}
for (const [index, png] of result.previews.entries()) {
  await writeFile(file('output/invoice-' + (index + 1) + '.png'), png);
}
console.log('Wrote output/invoice.pdf and ' + result.pages + ' preview(s).');
