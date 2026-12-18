// SPDX-License-Identifier: MIT
import { calculate, currencies, invoiceHTML, maxBytes, maxRows, pythonTemplates, taxFraction } from './invoice.js';
import { storeZip } from '../playground/zip-store.js';

const root = document.querySelector('#invoice-app');
const $ = selector => root.querySelector(selector);
const editor = $('#invoice-editor');
const items = $('#items');
const fields = [...editor.querySelectorAll('[name]')];
const rowFields = { description: 'Description', quantity: 'Quantity', unit_price: 'Unit price' };
const blankItem = { description: '', quantity: '1', unit_price: '' };
const sample = {
  invoice_number: 'NS-1042', invoice_date: '2026-11-01', due_date: '2026-11-15',
  company_name: 'Northstar Studio', company_address: '120 Market Street\nPortland, OR 97205',
  customer_name: 'Maple & Finch', customer_address: '14 Alder Avenue\nSalem, OR 97301',
  currency: 'USD', tax_rate: '0',
  payment_note: 'Please include the invoice number with your transfer. Thank you for working with us.',
  items: [
    { description: 'Discovery & brand workshop', quantity: '8', unit_price: '125.00' },
    { description: 'Digital design & implementation', quantity: '6', unit_price: '95.00' },
    { description: 'Review & studio handoff', quantity: '2', unit_price: '150.00' },
  ],
};

let dirty = false;
let revision = 0;
let pending, worker, timeout, invoice, pdf, pages = [], index = 0;
let css;
const projectFiles = new Map();
const projectButtons = [$('#python-project'), $('#node-project')];

function disableProjects(disabled) {
  for (const button of projectButtons) button.disabled = disabled;
}
const encoder = new TextEncoder();
const bytes = text => encoder.encode(text);
const json = () => bytes(JSON.stringify(invoice.data, null, 2) + '\n');

function message(id, text) {
  $(id).textContent = text;
  $(id).hidden = !text;
}

function download(name, type, data) {
  const link = document.createElement('a');
  const url = URL.createObjectURL(new Blob([data], { type }));
  link.href = url;
  link.download = name;
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 60000);
}

async function asset(path) {
  const response = await fetch(new URL(path, import.meta.url), { signal: AbortSignal.timeout(30000) });
  if (!response.ok || response.headers.get('content-type')?.includes('text/html')) {
    throw new Error('Missing project file');
  }
  return new Uint8Array(await response.arrayBuffer());
}

function addRow(item) {
  const row = $('#item-template').content.firstElementChild.cloneNode(true);
  for (const field of row.querySelectorAll('input')) field.value = item[field.name];
  row.querySelector('button').onclick = () => {
    const focus = row.nextElementSibling || row.previousElementSibling;
    if (!focus) return;
    row.remove();
    labelRows();
    update();
    focus.querySelector('input').focus();
  };
  items.append(row);
  return row;
}

function labelRows() {
  $('#add-item').disabled = items.childElementCount >= maxRows;
  [...items.children].forEach((row, i) => {
    const label = 'item ' + (i + 1);
    row.setAttribute('aria-label', 'Line ' + (i + 1));
    for (const input of row.querySelectorAll('input')) {
      input.setAttribute('aria-label', rowFields[input.name] + ', ' + label);
    }
    const remove = row.querySelector('button');
    remove.disabled = items.childElementCount === 1;
    remove.setAttribute('aria-label', 'Remove ' + label);
  });
}

function load(data, percent, modified) {
  for (const field of fields) field.value = field.name === 'percent' ? percent : data[field.name];
  items.replaceChildren();
  data.items.forEach(addRow);
  labelRows();
  update(modified);
}

function read() {
  const input = { items: [...items.children].map(row =>
    Object.fromEntries([...row.querySelectorAll('input')].map(field => [field.name, field.value]))) };
  for (const field of fields) {
    if (field.name === 'percent') input.tax_rate = taxFraction(field.value);
    else input[field.name] = field.value;
  }
  return calculate(input);
}

function showPage(i) {
  index = i;
  $('#page-image').src = pages[i];
  $('#page-image').alt = 'Invoice preview, page ' + (i + 1) + ' of ' + pages.length;
  $('#page-image').hidden = false;
  $('#placeholder').hidden = true;
  $('#page-controls').hidden = pages.length < 2;
  $('#page-count').textContent = (i + 1) + ' / ' + pages.length;
  $('#previous').disabled = i === 0;
  $('#next').disabled = i === pages.length - 1;
}

function stop() {
  clearTimeout(pending);
  clearTimeout(timeout);
  worker?.terminate();
  worker = undefined;
}

function fail(text) {
  stop();
  message('#placeholder', 'Preview unavailable');
  message('#render-message', text);
  $('#retry').hidden = false;
}

async function render(id) {
  try {
    const styles = css ?? await asset('invoice.css');
    if (id !== revision) return;
    css = styles;
    const task = new Worker(new URL('../playground/worker.js', import.meta.url), { type: 'module' });
    worker = task;
    timeout = setTimeout(() => fail('Rendering timed out. Try a shorter invoice.'), 60000);
    task.onerror = () => {
      if (worker === task) fail('Could not start the local PDF engine. Check your connection.');
    };
    task.onmessage = ({ data }) => {
      if (worker !== task) return;
      if (data.type === 'progress') return message('#render-message', data.message);
      if (data.type === 'error') return fail(data.message);
      if (data.type !== 'complete' || !data.pdf?.length || !data.pages?.length
          || data.pages.length !== data.report?.pages) return fail('Incomplete PDF preview.');
      if (data.report.missing_glyphs) {
        return fail('Some characters are missing from the bundled fonts. Edit the text or use a local font in the playground.');
      }
      stop();
      pdf = data.pdf;
      pages = data.pages.map(png => URL.createObjectURL(new Blob([png], { type: 'image/png' })));
      showPage(Math.min(index, pages.length - 1));
      $('#download').disabled = $('#zoom').disabled = false;
      disableProjects(false);
      message('#render-message', 'PDF ready');
    };
    task.postMessage({ html: invoiceHTML(invoice), css: new TextDecoder().decode(css) });
  } catch {
    if (id === revision) fail('Could not load the PDF template or engine. Check your connection.');
  }
}

function update(modified = true) {
  dirty = modified;
  const id = ++revision;
  stop();
  message('#input-message', '');
  message('#import-message', '');
  message('#export-error', '');
  $('#download').disabled = $('#zoom').disabled = $('#save-data').disabled = true;
  disableProjects(true);
  $('#retry').hidden = $('#page-image').hidden = $('#page-controls').hidden = true;
  $('#page-image').removeAttribute('src');
  pages.forEach(url => URL.revokeObjectURL(url));
  pages = [];
  pdf = invoice = undefined;
  try {
    invoice = read();
  } catch (error) {
    message('#input-message', error.message);
    message('#placeholder', 'Complete the invoice to see its preview.');
    message('#render-message', error.message);
  }
  [...items.children].forEach((row, i) => {
    row.querySelector('.inv-money').textContent = invoice?.lines[i].amount ?? '—';
  });
  $('#subtotal').textContent = invoice?.subtotal ?? '—';
  $('#tax').textContent = invoice?.tax ?? '—';
  $('#total').textContent = invoice ? invoice.data.currency + ' ' + invoice.total : '—';
  if (!invoice) return;
  $('#save-data').disabled = false;
  message('#placeholder', 'Updating preview…');
  message('#render-message', 'Calculating layout…');
  pending = setTimeout(() => render(id), 350);
}

const replaceDraft = () => !dirty || window.confirm('Replace the current invoice? Unsaved changes will be lost.');
$('#open-data').onclick = () => $('#data-file').click();
$('#data-file').onchange = async event => {
  const file = event.target.files[0];
  event.target.value = '';
  if (!file) return;
  const id = revision;
  try {
    if (file.size > maxBytes) throw new Error('Choose a JSON file of 64 KiB or less.');
    const text = new TextDecoder('utf-8', { fatal: true }).decode(await file.arrayBuffer());
    const loaded = calculate(JSON.parse(text));
    if (revision === id && replaceDraft()) {
      index = 0;
      load(loaded.data, loaded.percent, true);
    }
  } catch (error) {
    if (revision !== id) return;
    const reason = error instanceof SyntaxError || error instanceof TypeError
      ? 'Choose a valid UTF-8 data.json.' : error.message;
    message('#import-message', 'Invoice unchanged. ' + reason);
  }
};
async function sources(language) {
  if (projectFiles.has(language)) return projectFiles.get(language);
  const paths = ['../playground/project/LICENSE.txt'];
  const files = [];
  if (language === 'python') {
    paths.push('python/render.py', 'python/requirements.txt', 'python/README.txt');
    for (const name of ['Inter-Variable.ttf', 'DMSerifDisplay-Regular.ttf',
      'DMSerifDisplay-Italic.ttf', 'BebasNeue-Regular.ttf', 'Inter-OFL.txt',
      'DMSerifDisplay-OFL.txt', 'BebasNeue-OFL.txt']) {
      paths.push('../playground/fonts/' + name);
    }
    for (const [name, text] of Object.entries(pythonTemplates())) files.push({ name, bytes: bytes(text) });
  } else {
    paths.push('invoice.js', 'project/render.mjs', 'project/package.json',
      'project/package-lock.json', 'project/README.txt');
  }
  const sourceFiles = await Promise.all(paths.map(async path => ({
    name: path.includes('/fonts/') ? 'fonts/' + path.split('/').at(-1) : path.split('/').at(-1),
    bytes: await asset(path),
  })));
  files.push(...sourceFiles);
  projectFiles.set(language, files);
  return files;
}

async function exportProject(language) {
  const id = revision;
  disableProjects(true);
  message('#export-error', '');
  try {
    const assets = await sources(language);
    if (revision !== id) return;
    const folder = language === 'python' ? 'fullbleed-invoice-python' : 'fullbleed-invoice';
    const ignore = language === 'python' ? '.venv/\n__pycache__/\n*.pdf\n' : 'node_modules/\n';
    const files = [...assets, { name: 'invoice.css', bytes: css }, { name: 'data.json', bytes: json() },
      { name: '.gitignore', bytes: bytes(ignore + 'output/\ndata.json\n') }];
    const zip = storeZip(files.map(file => ({ ...file, name: folder + '/' + file.name })));
    download(folder + '.zip', 'application/zip', zip);
  } catch {
    if (revision === id) message('#export-error', 'Could not prepare the project. Check your connection and try again.');
  } finally {
    if (revision === id) disableProjects(false);
  }
}
$('#python-project').onclick = () => exportProject('python');
$('#node-project').onclick = () => exportProject('node');
$('#clear-invoice').onclick = () => {
  if (!replaceDraft()) return;
  const today = new Date();
  const date = new Date(today.getTime() - today.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
  index = 0;
  load({ ...Object.fromEntries(fields.map(f => [f.name, ''])), invoice_date: date, due_date: date,
    currency: 'USD', items: [blankItem] }, '0', false);
  $('[name="invoice_number"]').focus();
};
$('#load-sample').onclick = () => {
  if (replaceDraft()) { index = 0; load(sample, '0', false); }
};
$('#save-data').onclick = () => download('data.json', 'application/json', json());
$('#download').onclick = () => download('invoice.pdf', 'application/pdf', pdf);
$('#previous').onclick = () => showPage(index - 1);
$('#next').onclick = () => showPage(index + 1);
$('#zoom').onclick = () => {
  $('#enlarged img').src = pages[index];
  $('#enlarged').showModal();
};
$('#close-preview').onclick = () => $('#enlarged').close();
$('#retry').onclick = () => update(dirty);
$('#add-item').onclick = () => {
  const row = addRow(blankItem);
  labelRows();
  update();
  row.querySelector('input').focus();
};
editor.addEventListener('input', () => update());
$('[name="currency"]').append(...currencies.map(code => new Option(code, code)));
$('#load-sample').disabled = $('#clear-invoice').disabled = $('#open-data').disabled = false;
load(sample, '0', false);
