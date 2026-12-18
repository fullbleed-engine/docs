import test from 'node:test';
import assert from 'node:assert/strict';
import { calculate, invoiceHTML, maxRows, taxFraction } from '../docs/assets/invoice-generator/invoice.js';

const product = (quantity, unit_price) => ({ description: 'Workshop', quantity, unit_price });
const sample = {
  company_name: 'Studio', company_address: '', customer_name: 'Company', customer_address: '',
  invoice_number: '1', invoice_date: '2024-02-29', due_date: '2024-03-01',
  payment_note: '', currency: 'USD', tax_rate: '0.075',
  items: [product('1.005', '1'), product('1', '0.005'), product('0.25', '0.54')],
};

test('round each product to cents, sum the rounded lines, then round tax once', () => {
  const result = calculate(sample);
  assert.deepEqual(result.lines.map(line => line.amount), ['1.01', '0.01', '0.14']);
  assert.equal(result.subtotal, '1.16');
  assert.equal(result.tax, '0.09');
  assert.equal(result.total, '1.25');
  assert.equal(result.percent, '7.5');
  assert.deepEqual(calculate(result.data), result);
  assert.equal(calculate({ ...sample, items: [product('1', '0.1')], tax_rate: '0.05' }).total, '0.11');
  assert.equal(calculate({ ...sample, items: [product('1.2345', '1234.5678')], tax_rate: '0' }).total, '1,524.07');
  assert.equal(taxFraction('0.0001'), '0.000001');
  assert.equal(taxFraction('100.00'), '1');
  assert.throws(() => taxFraction('100.01'));
});

test('untrusted fields are plain text, including multiline addresses and template syntax', () => {
  const payload = '<img src="https://example.org/a"> & <script>';
  const invoice = calculate({ ...sample, customer_name: payload, payment_note: 'Hi\n' + payload,
    items: [{ ...product('1', '9'), description: payload }] });
  const html = invoiceHTML(invoice);
  assert.doesNotMatch(html, /<script|<img/);
  assert.equal(html.match(/&lt;img/g)?.length, 3);
  assert.match(html, /Hi<br>&lt;img/);
  assert.equal(invoice.data.customer_name, payload);
});

test('reject invalid files without silently truncating dates, fields or amounts', () => {
  for (const fields of [
    { invoice_date: '2023-02-29' }, { due_date: '2024-01-31' }, { items: [] }, { currency: 'JPY' },
    { items: Array(maxRows + 1).fill(product('2', '1')) }, { company_address: 'a\nb\nc\nd\ne' },
    { tax_rate: '1.000001' }, { tax_rate: '-1' }, { tax_rate: '0.0000001' }, { customer_name: ' ' },
    { company_name: 'x\u0000y' }, { payment_note: '\u202espam' }, { customer_name: 'x\nz' },
    { items: [product('0', '0')] }, { items: [product('99999', '999999')] },
    { items: [{ ...product('2', '3'), amount: '1.00' }] }, { ['__proto__']: {} },
  ]) assert.throws(() => calculate({ ...sample, ...fields }));
  for (const price of ['1e3', 'NaN', '-1', '1.12345', '4,00', '1\n', '12px', '', ' ', 5, null]) {
    assert.throws(() => calculate({ ...sample, items: [product('1', price)] }));
  }
});
