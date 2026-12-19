// SPDX-License-Identifier: MIT
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { decodeFile, fileLimit, parseBatch } from '../docs/assets/invoice-generator/batch.js';
import { invoiceHTML } from '../docs/assets/invoice-generator/invoice.js';

const header = 'invoice_number,invoice_date,due_date,company_name,customer_name,currency,tax_percent,description,quantity,unit_price';
const row = '001,2026-10-05,2026-11-04,Sender,Client,USD,7.5,Item,2.5,10.01';
const csv = (...rows) => [header, ...rows].join('\n');

test('the downloadable sample gives one file per number with separate taxes and currencies', () => {
  const example = readFileSync(new URL('../docs/assets/invoice-generator/batch/sample.csv', import.meta.url));
  const invoices = parseBatch(decodeFile(example));
  assert.deepEqual(invoices.map(i => [i.filename, i.lines.length, i.data.currency, i.tax, i.total]), [
    ['001-NS-1042.pdf', 3, 'USD', '0.00', '1,870.00'],
    ['002-NS-1043.pdf', 2, 'USD', '51.00', '731.00'],
    ['003-NS-1044.pdf', 1, 'EUR', '0.00', '312.50'],
  ]);
  assert.equal(invoices[1].data.customer_name, 'Juniper Works, Ltd.');
  assert.equal(invoices[1].lines[0].description, 'Photography, half day');
});

test('nonadjacent rows retain first-seen order, leading zeros and cent rounding', () => {
  const [one, two] = parseBatch(csv(row, row.replace('001', '1'), row.replace('7.5,Item', '7.50,Second')));
  assert.equal(one.filename, '001-001.pdf');
  assert.equal(two.filename, '002-1.pdf');
  assert.deepEqual(one.lines.map(line => line.description), ['Item', 'Second']);
  assert.equal(one.subtotal, '50.06');
  assert.equal(one.tax, '3.75');
  assert.equal(one.total, '53.81');
  assert.equal(two.total, '26.91');
});

test('UTF-8, BOM, pasted tabs, multiline quoted fields, escaped quotes and HTML as data', () => {
  const data = '\uFEFF\r\n' + (header + ',customer_address\r\n' +
    row.replace('Client', 'André').replace('Item', '"=Test ""<b>"""') + ',"North\r\nSouth"\r\n').replaceAll(',', '\t');
  const [invoice] = parseBatch(data);
  assert.equal(invoice.data.customer_name, 'André');
  assert.equal(invoice.data.customer_address, 'North\nSouth');
  assert.match(invoiceHTML(invoice), /=Test &quot;&lt;b&gt;&quot;/);
  assert.equal(invoice.data.payment_note, '');
});

test('inconsistent details identify the conflicting field and physical source lines', () => {
  for (const [field, before, after] of [['customer_name', 'Client', 'Other'], ['currency', 'USD', 'EUR'],
    ['tax_percent', '7.5', '0'], ['company_name', 'Sender', 'Firm'], ['due_date', '11-04', '12-01']]) {
    const text = '\n' + header + ',company_address\n' + row + ',"A\nB"\n' + row.replace(before, after) + ',"A\nB"';
    assert.throws(() => parseBatch(text), new RegExp('Line 5 .*' + field + ' differs from line 3'));
  }
});

test('safe distinct file names even with separators, equal slugs or reserved names', () => {
  const ids = ['../foo', '..\\foo', 'CON', '__proto__'];
  assert.deepEqual(parseBatch(csv(...ids.map(id => row.replace('001', id)))).map(i => i.filename),
    ['001--foo.pdf', '002--foo.pdf', '003-CON.pdf', '004-__proto__.pdf']);
});

test('reject malformed sheets, invalid numbers and dates before rendering', () => {
  for (const text of ['', header, header.replace('due_date', 'price'), csv(row + ','),
    header + ',quantity\n' + row + ',1', header + ',other\n' + row + ',1', csv('bad'),
    csv(row + '"'), csv(row.replace('Client', '"unclosed')), csv(row.replace('Client', '"hello"there')),
    ...['0', '-2', '1.00001', '3e5'].map(n => csv(row.replace('2.5', n))),
    csv(row.replace('10-05', '02-30')), csv(row.replace('7.5', '100.1')), csv(row.replace('USD', 'XYZ'))]) {
    assert.throws(() => parseBatch(text), Error, text);
  }
});

test('cap the size in bytes, total invoices and per-invoice items', () => {
  const invoices = Array.from({ length: 50 }, (_, i) => row.replace('001', String(i)));
  const items = Array(24).fill(row);
  assert.equal(parseBatch(csv(...invoices)).length, 50);
  assert.equal(parseBatch(csv(...items))[0].lines.length, 24);
  assert.throws(() => parseBatch(csv(...invoices, row)), /50 invoices/);
  assert.throws(() => parseBatch(csv(...items, row)), /24 items/);
  assert.throws(() => parseBatch('é'.repeat(fileLimit / 2 + 1)), /512 KiB/);
  assert.throws(() => decodeFile(new Uint8Array(fileLimit + 1)), /512 KiB/);
  assert.throws(() => decodeFile(new Uint8Array([0xc3, 0x28])), /UTF-8/);
});
