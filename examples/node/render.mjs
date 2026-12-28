// SPDX-License-Identifier: MIT
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { join, resolve } from 'node:path';
import { makeInvoice } from './make-invoice.mjs';

const output = resolve(process.argv[2] ?? 'output/invoice');
const input = process.argv[3] ?? new URL('./invoice.json', import.meta.url);
const data = JSON.parse(await readFile(input, 'utf8'));
const result = await makeInvoice(data, { previewDpi: 96 });
const pdf = join(output, 'invoice.pdf');
await mkdir(output, { recursive: true });
await writeFile(pdf, result.pdf);
for (const [i, preview] of result.previews.entries()) {
  await writeFile(join(output, `page-${i + 1}.png`), preview);
}
console.log(JSON.stringify({
  pdf, total: result.total, pages: result.pages, missingGlyphs: result.missingGlyphs,
  engine: result.engineVersion,
}));
