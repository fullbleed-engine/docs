// SPDX-License-Identifier: MIT
import { readFile } from 'node:fs/promises';
import { renderPdf } from 'fullbleed';
import { fillInvoice } from './invoice.js';

const source = name => readFile(new URL(name, import.meta.url), 'utf8');
const template = await source('invoice.html');
const css = (await source('invoice.css')).replaceAll('{{ink}}', '#17382e');

// A server can pass an order object directly and return pdf without writing files.
export async function makeInvoice(data, { previewDpi } = {}) {
  const { html, total } = fillInvoice(data, template);
  const result = await renderPdf({ html, css, previewDpi, maxPages: 12, timeoutMs: 30_000 });
  return { ...result, total };
}
