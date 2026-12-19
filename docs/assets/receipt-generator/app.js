// SPDX-License-Identifier: MIT
import { currencies, maxItems, receipt } from './receipt.js';
import { storeZip } from '../playground/zip-store.js';

const $ = id => document.getElementById('r-' + id);
const field = name => $('fields').querySelector('[name="' + name + '"]');
const widths = [...document.querySelectorAll('#roll [data-dots]')];
const fields = ['shop', 'place', 'date', 'number', 'currency', 'tax_percent', 'note'];
const encoder = new TextEncoder();
const decoder = new TextDecoder('utf-8', { fatal: true });
const downloads = ['save', 'pdf', 'png', 'python'];
let dots, sample, templates, current, delay, revision = 0, worker, active, queued, project;
let imageUrl, importID = 0;

async function asset(name) {
  const response = await fetch(new URL(name, import.meta.url), { signal: AbortSignal.timeout(30000) });
  if (!response.ok || response.headers.get('content-type')?.includes('text/html')) {
    throw new Error('Could not load a receipt file.');
  }
  return new Uint8Array(await response.arrayBuffer());
}

function read() {
  return {
    dots, mark: field('mark').checked,
    ...Object.fromEntries(fields.map(k => [k, field(k).value])),
    items: [...$('items').children].map(row => Object.fromEntries(
      [...row.querySelectorAll('input')].map(input => [input.name, input.value]))),
  };
}

function labels() {
  const rows = $('items').children;
  for (const [i, row] of [...rows].entries()) {
    for (const [name, label] of [['description', 'Description'], ['quantity', 'Quantity'], ['price', 'Unit price']]) {
      row.querySelector('[name="' + name + '"]').setAttribute('aria-label', label + ' for item ' + (i + 1));
    }
    const remove = row.querySelector('button');
    remove.setAttribute('aria-label', 'Remove item ' + (i + 1));
    remove.disabled = rows.length === 1;
  }
  $('add').disabled = rows.length >= maxItems;
}

function add(item) {
  const row = $('row').content.firstElementChild.cloneNode(true);
  for (const input of row.querySelectorAll('input')) input.value = item[input.name];
  row.querySelector('button').onclick = () => {
    const focus = row.nextElementSibling || row.previousElementSibling;
    if (!focus) return;
    row.remove();
    labels();
    focus.querySelector('input').focus();
    update();
  };
  $('items').append(row);
  return row;
}

function width(n) {
  dots = n;
  for (const button of widths) button.setAttribute('aria-pressed', String(Number(button.dataset.dots) === n));
}

function populate(data) {
  for (const key of fields) field(key).value = data[key];
  field('mark').checked = data.mark;
  width(data.dots);
  $('items').replaceChildren();
  for (const item of data.items) add(item);
  labels();
  update(0);
}

function status(message, error = false) {
  $('status').textContent = message;
  $('status').toggleAttribute('data-error', error);
}

function stop() {
  clearTimeout(active?.timeout);
  worker?.terminate();
  active = worker = null;
}

function failed(job, message) {
  stop();
  if (job?.id === revision) {
    $('wait').textContent = 'Preview unavailable';
    $('wait').hidden = false;
    $('paper').hidden = true;
    status(message, true);
    $('retry').hidden = false;
  }
  next();
}

// Keep the loaded engine between edits. Only the newest waiting order is
// rendered. Never enable downloads for an old preview, even during image decode.
function next() {
  if (active || !queued) return;
  const job = active = queued;
  queued = null;
  try {
    worker ??= new Worker(new URL('../playground/worker.js?receipt=1', import.meta.url), { type: 'module' });
    worker.onmessage = async ({ data }) => {
      if (job !== active || data.type === 'progress') return;
      if (job.id !== revision) {
        clearTimeout(job.timeout);
        active = null;
        next();
        return;
      }
      if (data.type !== 'complete') return failed(job, data.message || 'Could not render the receipt.');
      try {
        const { report, pdf, pages } = data;
        if (report.dots !== job.data.dots || report.dpi !== 203 || report.pages !== 1 ||
            report.missing_glyphs !== 0 || pages.length !== 1 || !pdf.length) {
          return failed(job, 'Could not verify the receipt. Refresh the page and try again.');
        }
        // Decode into a fresh image. Firefox can still report the previous
        // src's dimensions when reusing a hidden, already decoded element.
        const img = new Image();
        img.id = 'r-paper';
        img.alt = $('paper').alt;
        imageUrl = URL.createObjectURL(new Blob(pages, { type: 'image/png' }));
        img.src = imageUrl;
        await img.decode();
        if (active !== job) return;
        if (job.id === revision) {
          if (img.naturalWidth !== report.dots ||
              img.naturalHeight !== Math.round(report.height_pt * report.dpi / 72)) throw new Error();
          img.dataset.width = String(dots);
          $('paper').replaceWith(img);
          $('wait').hidden = true;
          current = { ...job, pdf, png: pages[0] };
          for (const key of downloads) $(key).disabled = false;
          const mm = (report.height_pt * 25.4 / 72).toFixed(1);
          status(`${dots} × ${img.naturalHeight} px · 203 dpi · ${mm} mm long`);
        }
        clearTimeout(job.timeout);
        active = null;
        next();
      } catch {
        if (active !== job) return;
        if (job.id === revision) failed(job, 'Check the preview. Reload the page if the problem persists.');
        else { clearTimeout(job.timeout); active = null; next(); }
      }
    };
    worker.onerror = () => {
      if (active === job) failed(job, 'Could not start the receipt renderer. Check your connection.');
    };
    job.timeout = setTimeout(() => failed(job, 'Rendering timed out. Try a shorter list.'), 30000);
    worker.postMessage({ html: job.html, css: templates.css, receiptDots: job.data.dots });
  } catch { failed(job, 'Use a browser that supports WebAssembly and workers.'); }
}

function update(wait = 260) {
  const id = ++revision;
  clearTimeout(delay);
  queued = current = null;
  $('notice').hidden = $('retry').hidden = $('paper').hidden = true;
  $('wait').hidden = false;
  if (imageUrl) URL.revokeObjectURL(imageUrl);
  imageUrl = null;
  for (const key of downloads) $(key).disabled = true;
  const data = read();
  try {
    const { html, total } = receipt(data, templates);
    $('total').textContent = data.currency + ' ' + total;
    $('wait').textContent = 'Preparing your receipt…';
    status('Measuring the paper length…');
    delay = setTimeout(() => {
      queued = { id, data, html };
      next();
    }, wait);
  } catch (error) {
    $('total').textContent = '';
    $('wait').textContent = 'Complete the order to see a preview.';
    status(error.message, true);
  }
}

function save(name, type, bytes) {
  const link = document.createElement('a');
  const url = URL.createObjectURL(new Blob([bytes], { type }));
  link.href = url;
  link.download = name;
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 60000);
}

const asJSON = data => encoder.encode(JSON.stringify(data, null, 2) + '\n');
async function projectFiles() {
  const files = ['python/README.txt', 'python/render.py', 'python/paper.py', 'python/requirements.txt',
    '../playground/project/LICENSE.txt'];
  for (const name of ['Inter-Variable.ttf', 'DMSerifDisplay-Regular.ttf', 'DMSerifDisplay-Italic.ttf',
    'BebasNeue-Regular.ttf', 'Inter-OFL.txt', 'DMSerifDisplay-OFL.txt', 'BebasNeue-OFL.txt']) {
    files.push('../playground/fonts/' + name);
  }
  return Promise.all(files.map(async path => ({
    name: (path.includes('/fonts/') ? 'fonts/' : '') + path.split('/').at(-1),
    bytes: await asset(path),
  })));
}

function fresh(job) {
  if (!job || current !== job) return false;
  if (JSON.stringify(read()) === JSON.stringify(job.data)) return true;
  update();
  return false;
}

async function download(key) {
  const job = current;
  if (!fresh(job)) return;
  if (key === 'pdf') return save('receipt.pdf', 'application/pdf', job.pdf);
  if (key === 'png') return save('receipt.png', 'image/png', job.png);
  if (key === 'save') return save('receipt.json', 'application/json', asJSON(job.data));
  $('python').disabled = true;
  $('python').textContent = 'Packaging…';
  try {
    const sources = await (project ??= projectFiles());
    if (!fresh(job)) return;
    const files = [...sources,
      { name: 'receipt.txt', bytes: encoder.encode(templates.receipt) },
      { name: 'item.txt', bytes: encoder.encode(templates.item) },
      { name: 'receipt.css', bytes: encoder.encode(templates.css) },
      { name: 'data.json', bytes: asJSON(job.data) }];
    const zip = storeZip(files.map(({ name, bytes }) => ({ name: 'fullbleed-receipt/' + name, bytes })));
    save('fullbleed-receipt.zip', 'application/zip', zip);
  } catch {
    project = null;
    if (fresh(job)) status('Could not package the project. Check your connection and try again.', true);
  } finally {
    $('python').disabled = !current;
    $('python').textContent = 'Python ZIP';
  }
}

async function openFile() {
  const [file] = $('file').files;
  if (!file) return;
  $('file').value = '';
  const id = revision;
  const request = ++importID;
  try {
    if (file.size > 65536) throw new Error('Choose a JSON file under 64 KiB.');
    const data = JSON.parse(decoder.decode(await file.arrayBuffer()));
    receipt(data, templates);
    if (id !== revision || request !== importID) return;
    populate(data);
  } catch (error) {
    if (request !== importID || id !== revision) return;
    $('notice').textContent = 'Could not open this receipt. ' +
      (error instanceof SyntaxError || error instanceof TypeError ? 'Check the JSON file.' : error.message);
    $('notice').hidden = false;
  }
}

async function start() {
  try {
    const [initial, layout, item, css] = await Promise.all(['data.json', 'receipt.txt', 'item.txt', 'receipt.css']
      .map(async name => decoder.decode(await asset('python/' + name)).replaceAll('\r\n', '\n')));
    templates = { receipt: layout, item, css };
    sample = JSON.parse(initial);
    receipt(sample, templates);
  } catch {
    $('wait').textContent = 'Could not load the receipt templates. Check your connection and reload.';
    return;
  }
  for (const code of currencies) field('currency').add(new Option(code, code));
  for (const key of ['open', 'sample', 'clear', 'fields']) $(key).disabled = false;
  for (const button of widths) {
    button.disabled = false;
    button.onclick = () => { width(Number(button.dataset.dots)); update(0); };
  }
  for (const key of downloads) $(key).onclick = () => download(key);
  $('fields').addEventListener('input', () => update());
  $('retry').onclick = () => update(0);
  $('open').onclick = () => $('file').click();
  $('file').onchange = openFile;
  $('sample').onclick = () => populate(sample);
  $('clear').onclick = () => {
    const today = new Date();
    populate({ shop: '', place: '', mark: false, note: '', number: '', currency: field('currency').value,
      date: new Date(today.getTime() - today.getTimezoneOffset() * 60000).toISOString().slice(0, 10),
      dots, tax_percent: '0', items: [{ description: '', quantity: '1', price: '' }] });
    field('shop').focus();
  };
  $('add').onclick = () => {
    if ($('items').children.length >= maxItems) return;
    const row = add({ description: '', quantity: '1', price: '' });
    labels();
    row.querySelector('input').focus();
    update(0);
  };
  populate(sample);
}

start();
