// SPDX-License-Identifier: MIT
// The editor and both project downloads share this layout. All money math is
// integer based. Match the Python invoice scaffold's Decimal ROUND_HALF_UP.
export const maxRows = 24;
export const maxBytes = 64 * 1024;
export const currencies = ['USD', 'AUD', 'BRL', 'CAD', 'CHF', 'CNY', 'DKK', 'EUR', 'GBP',
  'HKD', 'INR', 'MXN', 'NOK', 'NZD', 'PLN', 'SEK', 'SGD', 'ZAR'];

const fields = {
  invoice_number: ['Invoice number', 32],
  invoice_date: ['Issue date', 10],
  due_date: ['Due date', 10],
  company_name: ['Your name or business', 64],
  customer_name: ['Customer name', 64],
  company_address: ['Your address', 180, 4],
  customer_address: ['Customer address', 180, 4],
  payment_note: ['Payment note', 320, 6],
};
const keys = [...Object.keys(fields), 'items', 'currency', 'tax_rate'];

function checkKeys(value, names, label) {
  if (!value || typeof value !== 'object' || Array.isArray(value)
      || Object.keys(value).some(key => !names.includes(key))
      || names.some(key => !Object.hasOwn(value, key))) {
    throw new Error(label + ' has missing or unknown fields. Use a saved data.json as a guide.');
  }
}

function text(value, label, limit, lines = 1) {
  if (typeof value !== 'string' || value.length > limit || value.split('\n').length > lines
      || /[\p{Cc}\p{Cs}\u2028-\u202e\u2066-\u2069]/u.test(value.replaceAll('\n', ''))) {
    throw new Error(`${label} allows up to ${limit} characters on ${lines} line(s) of plain text.`);
  }
  if (lines === 1 && !value.trim()) throw new Error('Enter ' + label.toLowerCase() + '.');
  return value.trim();
}

function decimal(value, label, places, max) {
  if (typeof value !== 'string' || !/^\d{1,7}(?:\.\d+)?$/.test(value)
      || (value.split('.')[1]?.length ?? 0) > places || value.includes('\n')) {
    throw new Error(`Use decimal text for ${label}, e.g. "2.50" (up to ${places} decimal places).`);
  }
  const [whole, fraction = ''] = value.split('.');
  const units = BigInt(whole + fraction.padEnd(places, '0'));
  if (units > BigInt(max) * 10n ** BigInt(places)) {
    throw new Error(`Enter ${label} between 0 and ${max}.`);
  }
  return units;
}
function fixed(units, places, min = 0) {
  const digits = units.toString().padStart(places + 1, '0');
  const fraction = digits.slice(-places).replace(/0+$/, '').padEnd(min, '0');
  return digits.slice(0, -places) + (fraction ? '.' + fraction : '');
}
function amount(units, places = 2) {
  const [whole, fraction] = fixed(units, places, 2).split('.');
  return whole.replace(/\B(?=(\d{3})+(?!\d))/g, ',') + '.' + fraction;
}
const halfUp = (product, divisor) => (product + divisor / 2n) / divisor;

export function taxFraction(percent) {
  return fixed(decimal(percent, 'tax (%)', 4, 100), 6);
}

export function calculate(input) {
  checkKeys(input, keys, 'Invoice');
  const data = {};
  for (const [key, args] of Object.entries(fields)) data[key] = text(input[key], ...args);
  for (const key of ['invoice_date', 'due_date']) {
    const date = data[key];
    if (!/^[1-9]\d{3}-\d{2}-\d{2}$/.test(date) || !Number.isFinite(Date.parse(date))
        || new Date(date).toISOString().slice(0, 10) !== date) {
      throw new Error('Enter a valid ' + fields[key][0].toLowerCase() + ' (YYYY-MM-DD).');
    }
  }
  if (data.due_date < data.invoice_date) throw new Error('Due date must be on or after the issue date.');
  if (!currencies.includes(input.currency)) throw new Error('Select one of the listed currencies.');
  data.currency = input.currency;
  const rate = decimal(input.tax_rate, 'tax fraction', 6, 1);
  data.tax_rate = fixed(rate, 6);
  if (!Array.isArray(input.items) || !input.items.length || input.items.length > maxRows) {
    throw new Error(`Enter between 1 and ${maxRows} items.`);
  }
  let subtotal = 0n;
  const lines = [];
  data.items = input.items.map((item, index) => {
    const label = 'Item ' + (index + 1);
    checkKeys(item, ['description', 'quantity', 'unit_price'], label);
    const description = text(item.description, label + ' description', 160);
    const quantity = decimal(item.quantity, label + ' quantity', 4, 99999);
    const price = decimal(item.unit_price, label + ' price', 4, 999999);
    if (!quantity) throw new Error(label + ' needs a quantity greater than zero.');
    const cents = halfUp(quantity * price, 1000000n);
    subtotal += cents;
    lines.push({ description, quantity: fixed(quantity, 4), price: amount(price, 4), amount: amount(cents) });
    return { description, quantity: fixed(quantity, 4), unit_price: fixed(price, 4, 2) };
  });
  const tax = halfUp(subtotal * rate, 1000000n);
  if (subtotal + tax > 99999999999n) throw new Error('Invoice total exceeds 999,999,999.99.');
  return { data, lines, percent: fixed(rate, 4), subtotal: amount(subtotal),
    tax: amount(tax), total: amount(subtotal + tax) };
}

const escape = value => value.replaceAll('&', '&amp;').replaceAll('<', '&lt;')
  .replaceAll('>', '&gt;').replaceAll('"', '&quot;').replaceAll("'", '&#39;').replaceAll('\n', '<br>');

function itemHTML(line) {
  return `<tr><td>${escape(line.description)}</td>
      <td>${line.quantity}</td><td>${line.price}</td><td>${line.amount}</td></tr>`;
}

function paymentHTML(payment_note) {
  return `<p class="note-title">Payment</p>
    <p class="note">${escape(payment_note)}</p>`;
}

function pageHTML({ data, percent, subtotal, tax, total }, items, payment) {
  const party = (label, name, address) => `<div><p class="label">${label}</p>
    <h2>${escape(name)}</h2><p class="address">${escape(address)}</p></div>`;
  return `<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Invoice</title></head>
<body>
  <header><h1>Invoice</h1><div class="meta">
    <p class="reference">${escape(data.invoice_number)}</p>
    <p>Issued &nbsp; ${data.invoice_date}</p>
    <p>Due &nbsp; ${data.due_date}</p>
  </div></header>
  <section class="parties">${party('From', data.company_name, data.company_address)}
    ${party('Bill to', data.customer_name, data.customer_address)}</section>
  <table>
    <thead><tr><th>Description</th><th>Qty</th><th>Unit price</th><th>Amount (${data.currency})</th></tr></thead>
    <tbody>${items}</tbody>
  </table>
  <section class="closing"><div>${payment}</div>
    <div><div class="sum"><span>Subtotal</span><span>${subtotal}</span></div>
    <div class="sum"><span>Tax (${percent}%)</span><span>${tax}</span></div>
    <div class="total"><p class="label">Amount due / ${data.currency}</p>
    <p class="value">${total}</p></div></div>
  </section>
</body></html>`;
}

export function invoiceHTML(invoice) {
  const rows = invoice.lines.map(itemHTML).join('\n');
  const note = invoice.data.payment_note;
  return pageHTML(invoice, rows, note ? paymentHTML(note) : '');
}

// Use the same markup to make editable string.Template files. Only fixed
// field names go into these files. The customer's input stays in data.json.
export function pythonTemplates() {
  const slots = names => Object.fromEntries(names.map(key => [key, '$' + key]));
  const data = slots(keys);
  return {
    'invoice.html': pageHTML({ data, ...slots(['percent', 'subtotal', 'tax', 'total']) }, '$items', '$payment'),
    'item.html': itemHTML(slots(['description', 'quantity', 'price', 'amount'])),
    'payment.html': paymentHTML('$payment_note'),
  };
}
