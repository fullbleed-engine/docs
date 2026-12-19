// SPDX-License-Identifier: MIT
// The browser editor and the downloaded Node project share this parser.
import { calculate, maxRows, taxFraction } from './invoice.js';

export const fileLimit = 512 * 1024;
export const invoiceLimit = 50;
const required = ['invoice_number', 'invoice_date', 'due_date', 'company_name', 'customer_name',
  'currency', 'tax_percent', 'description', 'quantity', 'unit_price'];
const optional = ['company_address', 'customer_address', 'payment_note'];
const headers = [...required, ...optional];

export function decodeFile(bytes) {
  if (bytes.byteLength > fileLimit) throw new Error('Choose a CSV file of 512 KiB or less.');
  try {
    return new TextDecoder('utf-8', { fatal: true }).decode(bytes);
  } catch {
    throw new Error('Save the spreadsheet as a UTF-8 CSV file and try again.');
  }
}

// Quoted commas, escaped quotes and quoted line breaks are all valid. A
// record keeps its original starting line even after a multi-line address.
function* records(text) {
  const input = text.replace(/^\uFEFF/, '').replace(/\r\n?/g, '\n');
  const delimiter = input.replace(/^\n+/, '').split('\n', 1)[0].includes('\t') ? '\t' : ',';
  let line = 1;
  let offset = 0;
  while (offset < input.length) {
    const start = line;
    const fields = [];
    for (;;) {
      if (fields.length >= headers.length) throw new Error(`Line ${start} has too many columns.`);
      let value = '';
      if (input[offset] === '"') {
        offset++;
        for (;;) {
          if (offset === input.length) throw new Error(`Unclosed quote on line ${start}.`);
          const ch = input[offset++];
          if (ch === '"') {
            if (input[offset] !== '"') break;
            offset++;
          }
          if (ch === '\n') line++;
          value += ch;
        }
        if (offset < input.length && input[offset] !== delimiter && input[offset] !== '\n') {
          throw new Error(`Unexpected text after a closing quote on line ${line}.`);
        }
      } else {
        const from = offset;
        while (offset < input.length && input[offset] !== delimiter && input[offset] !== '\n') {
          if (input[offset] === '"') throw new Error(`Unexpected quote on line ${line}.`);
          offset++;
        }
        value = input.slice(from, offset);
      }
      fields.push(value);
      if (offset === input.length) break;
      if (input[offset++] === '\n') { line++; break; }
    }
    if (fields.length !== 1 || fields[0] !== '') yield { line: start, fields };
  }
}

export function parseBatch(text) {
  if (text.length > fileLimit || new TextEncoder().encode(text).length > fileLimit) {
    throw new Error('Use up to 512 KiB of CSV data.');
  }
  const rows = records(text);
  const first = rows.next().value;
  if (!first) throw new Error('Add a header and at least one line item.');
  const names = first.fields.map(name => name.trim());
  const missing = required.filter(name => !names.includes(name));
  if (missing.length) throw new Error('Missing columns — ' + missing.join(', ') + '. Check the CSV template.');
  if (new Set(names).size !== names.length || names.some(name => !headers.includes(name))) {
    throw new Error('Use each column once and only the headers in the CSV template.');
  }

  const groups = new Map();
  for (const { line, fields } of rows) {
    if (fields.length !== names.length) throw new Error(`Line ${line} needs ${names.length} columns. Quote fields that contain commas.`);
    const row = Object.fromEntries(names.map((key, i) => [key, fields[i].trim()]));
    const { description, quantity, unit_price, tax_percent, ...details } = row;
    for (const key of optional) details[key] ??= '';
    const item = { description, quantity, unit_price };
    let invoice;
    try {
      details.tax_rate = taxFraction(tax_percent);
      // Validate every line against the single-invoice rules before grouping.
      invoice = calculate({ ...details, items: [item] }).data;
    } catch (error) {
      throw new Error(`Line ${line} — ${error.message}`);
    }
    const { items, ...common } = invoice;
    const group = groups.get(invoice.invoice_number);
    if (group) {
      for (const [key, value] of Object.entries(common)) {
        if (value !== group.data[key]) {
          const field = key === 'tax_rate' ? 'tax_percent' : key;
          throw new Error(`Line ${line} — ${field} differs from line ${group.line}. Use one set of details per invoice number.`);
        }
      }
      if (group.data.items.length === maxRows) throw new Error(`Line ${line} exceeds ${maxRows} items for one invoice.`);
      group.data.items.push(items[0]);
    } else {
      if (groups.size === invoiceLimit) throw new Error(`Use up to ${invoiceLimit} invoices per batch.`);
      groups.set(invoice.invoice_number, { data: invoice, line });
    }
  }
  if (!groups.size) throw new Error('Add at least one line item below the header.');
  return [...groups.values()].map(({ data, line }, index) => {
    const id = data.invoice_number.replace(/[^A-Za-z0-9_-]+/g, '-');
    const filename = String(index + 1).padStart(3, '0') + '-' + id + '.pdf';
    try {
      return { ...calculate(data), filename };
    } catch (error) {
      throw new Error(`Invoice starting on line ${line} — ${error.message}`);
    }
  });
}
