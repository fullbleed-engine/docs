// SPDX-License-Identifier: MIT
import { mkdir, mkdtemp, readFile, rename, rm, rmdir, stat, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { renderPdf } from 'fullbleed';
import { decodeFile, fileLimit, parseBatch } from './batch.js';
import { invoiceHTML } from './invoice.js';
import { storeZip } from './zip-store.js';

const root = fileURLToPath(new URL('.', import.meta.url));
const csv = join(root, 'invoices.csv');
if ((await stat(csv)).size > fileLimit) throw new Error('Choose a CSV file of 512 KiB or less.');
const invoices = parseBatch(decodeFile(await readFile(csv)));
const css = await readFile(join(root, 'invoice.css'), 'utf8');
const files = [];
for (const invoice of invoices) {
  const result = await renderPdf({ html: invoiceHTML(invoice), css, defaultStyles: false });
  if (result.missingGlyphs || !result.pages) throw new Error('Review the fonts for ' + invoice.filename);
  files.push({ name: invoice.filename, bytes: result.pdf });
}

const output = join(root, 'output');
await mkdir(output, { recursive: true });
const temporary = await mkdtemp(join(output, '.batch-'));
const target = join(temporary, 'invoices.zip');
try {
  await writeFile(target, storeZip(files));
  await rename(target, join(output, 'invoices.zip'));
} finally {
  await rm(target, { force: true });
  await rmdir(temporary);
}
console.log('Wrote output/invoices.zip (' + files.length + ' invoices).');
