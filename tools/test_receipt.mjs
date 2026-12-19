// SPDX-License-Identifier: MIT
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { receipt } from '../docs/assets/receipt-generator/receipt.js';

const load = name => readFileSync(new URL('../docs/assets/receipt-generator/python/' + name, import.meta.url), 'utf8');
const templates = { item: load('item.txt'), receipt: load('receipt.txt') };
const example = JSON.parse(load('data.json'));
const item = example.items[0];
const render = data => receipt({ ...example, ...data }, templates);

test('round tax once on the subtotal, and round a half cent up', () => {
  assert.equal(render({}).total, '25.20');
  const small = { ...item, quantity: '1', price: '0.05' };
  assert.equal(render({ items: [small], tax_percent: '10' }).total, '0.06');
  const result = render({ items: [small, small], tax_percent: '10.000' });
  assert.equal(result.subtotal, '0.10');
  assert.equal(result.total, '0.11');
  assert.match(result.html, /Tax 10%/);
  assert.equal(render({ items: [{ ...item, quantity: '99', price: '9999.99' }], tax_percent: '0' }).total, '989,999.01');
});

test('saved data is inert, including template placeholders and HTML', () => {
  const result = render({ shop: 'A & B', mark: false, note: '<img src="x"> $items', items: [
    { ...item, description: '$total <b>mint</b>' }] });
  assert.ok(result.html.includes('A &amp; B') && result.html.includes('$total &lt;b&gt;mint&lt;/b&gt;'));
  assert.match(result.html, /&lt;img src=&quot;x&quot;&gt; \$items/);
  assert.match(result.html, /class="no-mark"/);
  assert.doesNotMatch(result.html, /<img/);
});

test('reject ambiguous or unsupported imports before replacing the editor', () => {
  for (const data of [
    { dots: '576' }, { dots: 555 }, { date: '2025-02-29' }, { shop: 'a\nb' }, { place: '\u202e' },
    { number: '#1' }, { mark: 'yes' }, { unknown: 1 }, { currency: 'US$' }, { tax_percent: '100.01' },
    { tax_percent: '0.0001' }, { note: 'a'.repeat(101) }, { items: [] }, { items: Array(33).fill(item) },
    { items: [{ ...item, quantity: '99', price: '9999.99' }] },
  ]) assert.throws(() => render(data));
  for (const change of [
    { description: '' }, { quantity: 1 }, { quantity: '0' }, { price: '-1' }, { price: '0.001' },
    { quantity: '4e2' }, { price: '12,00' }, { price: 'NaN' }, { price: '50000' }, { price: '3\n' },
  ]) assert.throws(() => render({ items: [{ ...item, ...change }] }));
});
