// SPDX-License-Identifier: MIT
// Keep the saved JSON compatible with python/render.py. Prices are in cents,
// rates in thousandths of a percent. All products fit in safe integers.
export const currencies = 'USD EUR GBP CAD AUD NZD INR CHF BRL MXN PHP ZAR'.split(' ');
export const maxItems = 32;
const keys = ['dots', 'mark', 'shop', 'place', 'number', 'date', 'currency', 'tax_percent', 'note', 'items'];

function check(value, expected, label) {
  if (!value || typeof value !== 'object' || Array.isArray(value) ||
      Object.keys(value).length !== expected.length || !expected.every(k => Object.hasOwn(value, k))) {
    throw new Error(`Check ${label} for missing or unknown fields.`);
  }
}

function text(value, label, max, optional = false) {
  if (typeof value !== 'string' || value.length > max || /[\p{Cc}\p{Cs}\u2028-\u202e\u2066-\u2069]/u.test(value)) {
    throw new Error(`Use up to ${max} plain text characters for ${label}.`);
  }
  if (!optional && !value.trim()) throw new Error('Enter ' + label + '.');
  return value.trim().replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;').replaceAll("'", '&#39;');
}

function fixed(value, label, digits, places) {
  if (typeof value !== 'string' || !/^[0-9]+(?:\.[0-9]+)?$/.test(value)) {
    throw new Error(`Enter ${label} with a decimal point and no currency sign.`);
  }
  const [whole, part = ''] = value.split('.');
  if (whole.length > digits || part.length > places) {
    throw new Error(`Use up to ${digits} digits and ${places} decimal places for ${label}.`);
  }
  return Number(whole + part.padEnd(places, '0'));
}

const money = cents => Math.floor(cents / 100).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',')
  + '.' + String(cents % 100).padStart(2, '0');

function fill(template, values) {
  return template.replace(/\$([a-z_]+)/g, (_, key) => {
    if (!Object.hasOwn(values, key)) throw new Error('Unknown template field.');
    return values[key];
  });
}

export function receipt(data, templates) {
  check(data, keys, 'the receipt');
  if (![384, 576].includes(data.dots) || typeof data.mark !== 'boolean') throw new Error('Check the printer settings.');
  const shop = text(data.shop, 'a shop name', 36);
  const place = text(data.place, 'location', 56, true);
  const note = text(data.note, 'footer', 100, true);
  const number = text(data.number, 'a receipt number', 10);
  if (!/^[a-zA-Z0-9/-]{1,10}$/.test(number)) throw new Error('Use letters, digits, slash or dash for the number.');
  const date = text(data.date, 'a date', 10);
  if (!/^[1-9]\d{3}-\d{2}-\d{2}$/.test(date) || !Number.isFinite(Date.parse(date)) ||
      new Date(date).toISOString().slice(0, 10) !== date) throw new Error('Enter a valid receipt date.');
  if (!currencies.includes(data.currency)) throw new Error('Choose a listed currency.');
  const rate = fixed(data.tax_percent, 'tax', 3, 3);
  if (rate > 100000) throw new Error('Tax cannot exceed 100%.');
  if (!Array.isArray(data.items) || !data.items.length || data.items.length > maxItems) {
    throw new Error(`Enter 1 to ${maxItems} items.`);
  }
  let subtotal = 0;
  const items = data.items.map((item, i) => {
    const label = `item ${i + 1}`;
    check(item, ['description', 'quantity', 'price'], label);
    const description = text(item.description, label + ' description', 80);
    const { quantity } = item;
    if (typeof quantity !== 'string' || !/^[1-9][0-9]?$/.test(quantity)) {
      throw new Error(`Enter 1 to 99 units for ${label}.`);
    }
    const price = fixed(item.price, label + ' price', 4, 2);
    const amount = Number(quantity) * price;
    subtotal += amount;
    return fill(templates.item, { description, quantity, unit: money(price), amount: money(amount) });
  }).join('');
  const tax = Math.floor((subtotal * rate + 50000) / 100000);
  if (subtotal + tax > 99999999) throw new Error('Total exceeds 999,999.99.');
  const total = money(subtotal + tax);
  const html = fill(templates.receipt, { shop, place, number, date, note, items, mark: data.mark ? 'mark' : 'no-mark',
    currency: data.currency, subtotal: money(subtotal), percent: String(rate / 1000), tax: money(tax), total });
  return { total, html, tax: money(tax), subtotal: money(subtotal) };
}
