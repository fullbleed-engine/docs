// SPDX-License-Identifier: MIT
// All user values go into text nodes. Insert them once, after template parsing.
function text(value, field, limit) {
  if (typeof value !== 'string' || !value.trim() || value.length > limit) {
    throw new Error(`${field} needs 1–${limit} characters.`);
  }
  return value.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');
}

function whole(value, field, min, max) {
  if (!Number.isSafeInteger(value) || value < min || value > max) {
    throw new Error(`${field} must be a whole number from ${min} to ${max}.`);
  }
  return value;
}

const dollars = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' });

export function fillInvoice(data, template) {
  if (!Array.isArray(data?.items) || !data.items.length || data.items.length > 50) {
    throw new Error('Supply an items array with 1–50 lines.');
  }
  const customer = text(data.customer, 'customer', 50);
  const reference = text(data.reference, 'reference', 20);
  let cents = 0;
  const rows = data.items.map((item, i) => {
    const field = `Item ${i + 1}`;
    const hours = whole(item?.hours, field + ' hours', 1, 999);
    const rate = whole(item.rateCents, field + ' rateCents', 0, 999999);
    const title = text(item.title, field + ' title', 80);
    const note = item.note === undefined ? '' :
      `<p class="item-note">${text(item.note, field + ' note', 160)}</p>`;
    const amount = hours * rate;
    cents += amount;
    return `<tr><td><strong>${title}</strong>${note}</td>` +
      `<td class="number">${hours}</td><td class="number">${dollars.format(rate / 100)}</td>` +
      `<td class="number">${dollars.format(amount / 100)}</td></tr>`;
  }).join('');
  if (cents > 99999999) throw new Error('Keep the example total under $1 million.');
  const total = dollars.format(cents / 100);
  const fields = { customer, reference, rows, total };
  const html = template.replace(/{{(customer|reference|rows|total)}}/g, (_, key) => fields[key]);
  return { html, total };
}
