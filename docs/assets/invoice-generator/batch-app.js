// SPDX-License-Identifier: MIT
import { invoiceHTML } from './invoice.js';
import { decodeFile, fileLimit, parseBatch } from './batch.js';
import { asset, bytes, download, sources } from './projects.js';
import { storeZip } from '../playground/zip-store.js';

const root = document.querySelector('#batch-app');
const $ = id => root.querySelector('#' + id);
const status = text => { $('batch-status').textContent = text; };
const message = (id, text) => {
  $(id).hidden = !text;
  $(id).textContent = text;
};
let active;
let previewURL;

function stopJob() {
  clearTimeout(active?.timer);
  active?.worker?.terminate();
  $('stop').hidden = $('progress').hidden = true;
}

function clearPreview() {
  if (previewURL) URL.revokeObjectURL(previewURL);
  previewURL = undefined;
  $('page-image').hidden = $('pagination').hidden = true;
  $('page-image').removeAttribute('src');
  $('page-image').alt = '';
  $('preview-title').textContent = 'PDF preview';
  $('single-pdf').disabled = true;
  $('empty-page').hidden = false;
}

function reset() {
  stopJob();
  active = undefined;
  clearPreview();
  $('invoice-list').replaceChildren();
  $('all-pdfs').disabled = $('batch-source').disabled = true;
  $('retry').hidden = true;
  message('batch-error', '');
  message('export-error', '');
  $('batch-title').textContent = 'Invoices';
  status('Open a CSV, paste rows or load the sample.');
}

function show(index, page = 0) {
  const invoice = active.invoices[index];
  active.selected = index;
  active.page = page;
  clearPreview();
  previewURL = URL.createObjectURL(new Blob([invoice.pages[page]], { type: 'image/png' }));
  const title = 'Invoice ' + invoice.data.invoice_number;
  const counter = 'Page ' + (page + 1) + ' of ' + invoice.pages.length;
  $('page-image').src = previewURL;
  $('page-image').alt = title + ' • ' + counter;
  $('preview-title').textContent = title;
  $('page-image').hidden = false;
  $('empty-page').hidden = true;
  $('pagination').hidden = invoice.pages.length < 2;
  $('page-count').textContent = counter;
  $('previous').disabled = page === 0;
  $('next').disabled = page === invoice.pages.length - 1;
  $('single-pdf').disabled = !active.complete;
  for (const row of active.invoices) row.button.setAttribute('aria-pressed', String(row === invoice));
}

function addRow(invoice, index) {
  const row = document.createElement('button');
  row.type = 'button';
  row.disabled = true;
  row.setAttribute('aria-pressed', 'false');
  const { invoice_number, customer_name, currency } = invoice.data;
  for (const text of [invoice_number, customer_name, currency + ' ' + invoice.total]) {
    const field = document.createElement('span');
    field.textContent = text;
    row.append(field);
  }
  row.onclick = () => {
    show(index);
    if (matchMedia('(max-width: 46rem)').matches) {
      $('preview-title').focus({ preventScroll: true });
      $('preview-title').scrollIntoView({ block: 'start' });
    }
  };
  $('invoice-list').append(row);
  invoice.button = row;
}

function fail(job, reason, retry = false) {
  if (job !== active || job.complete) return;
  $('all-pdfs').disabled = $('batch-source').disabled = true;
  stopJob();
  clearPreview();
  $('invoice-list').replaceChildren();
  active = retry ? { text: job.text, sample: job.sample } : undefined;
  $('retry').hidden = !retry;
  message('batch-error', reason);
  status('No files to download.');
}

function render(job, index) {
  const invoice = job.invoices[index];
  if (!invoice) {
    stopJob();
    job.complete = true;
    $('all-pdfs').disabled = $('batch-source').disabled = $('single-pdf').disabled = false;
    const count = job.invoices.length;
    status(count + (count === 1 ? ' PDF ready' : ' PDFs ready') + ' · ' +
      job.items + (job.items === 1 ? ' line item' : ' line items'));
    return;
  }
  status('Rendering ' + (index + 1) + ' of ' + job.invoices.length + '…');
  const issue = reason => fail(job, 'Invoice ' + (index + 1) + ' — ' + reason, true);
  job.timer = setTimeout(() => issue('Rendering timed out. Try fewer items.'), 60000);
  job.worker.onmessage = ({ data }) => {
    if (job !== active || job.complete || data.type === 'progress') return;
    clearTimeout(job.timer);
    if (data.type === 'error') return issue(data.message);
    if (data.type !== 'complete' || !data.pdf?.length || !data.pages?.length ||
        data.pages.length !== data.report?.pages) return issue('Incomplete PDF preview.');
    if (data.report.missing_glyphs) return issue('Some characters are missing from the bundled fonts.');
    job.size += data.pdf.length + data.pages.reduce((size, page) => size + page.length, 0);
    if (job.size > 48 * 1024 * 1024) return issue('Use a smaller batch for these previews.');
    invoice.pdf = data.pdf;
    invoice.pages = data.pages;
    invoice.button.disabled = false;
    if (index === 0) show(0);
    $('progress').value = index + 1;
    render(job, index + 1);
  };
  job.worker.postMessage({ html: invoiceHTML(invoice), css: job.css });
}

async function begin(input, sample = false, pasted = false) {
  reset();
  const job = active = { sample, size: 0 };
  status('Reading rows…');
  $('stop').hidden = false;
  try {
    if ((typeof input === 'string' ? input.length : input.size) > fileLimit) {
      throw new Error('Choose a CSV file of 512 KiB or less.');
    }
    const raw = typeof input === 'string' ? bytes(input) : await input.arrayBuffer();
    if (active !== job) return;
    job.text = decodeFile(raw);
    job.invoices = parseBatch(job.text);
  } catch (error) {
    return fail(job, error.message);
  }
  if (pasted) { closePaste(); $('paste-rows').focus(); }
  $('batch-title').textContent = sample ? 'Sample invoices' : 'Your invoices';
  job.items = job.invoices.reduce((n, row) => n + row.data.items.length, 0);
  job.invoices.forEach(addRow);
  $('progress').max = job.invoices.length;
  $('progress').value = 0;
  $('progress').hidden = false;
  try {
    job.styles = await asset('invoice.css');
    if (active !== job) return;
    job.css = new TextDecoder().decode(job.styles);
    job.worker = new Worker(new URL('../playground/worker.js', import.meta.url), { type: 'module' });
    job.worker.onerror = () => fail(job, 'Could not load the PDF engine. Check your connection.', true);
    render(job, 0);
  } catch {
    fail(job, 'Could not load the template or engine. Check your connection.', true);
  }
}

async function sample() {
  closePaste();
  reset();
  const pending = active = {};
  status('Loading sample…');
  try {
    const data = await asset('batch/sample.csv');
    if (active === pending) begin(decodeFile(data), true);
  } catch {
    fail(pending, 'Could not load the sample. Check your connection.');
  }
}

function closePaste() {
  $('paste-area').hidden = true;
  $('paste-rows').setAttribute('aria-expanded', 'false');
  $('csv-text').value = '';
}
$('paste-rows').onclick = () => {
  if (!$('paste-area').hidden) return closePaste();
  $('paste-area').hidden = false;
  $('paste-rows').setAttribute('aria-expanded', 'true');
  $('csv-text').focus();
};
$('dismiss-paste').onclick = () => { closePaste(); $('paste-rows').focus(); };
$('apply-rows').onclick = () => {
  begin($('csv-text').value, false, true);
};
$('open-csv').onclick = () => $('csv-file').click();
$('csv-file').onchange = event => {
  const [file] = event.target.files;
  event.target.value = '';
  if (file) { closePaste(); begin(file); }
};
$('example').onclick = sample;
$('clear').onclick = () => { closePaste(); reset(); };
$('stop').onclick = () => { reset(); status('Stopped. No files to download.'); };
$('retry').onclick = () => begin(active.text, active.sample);
$('previous').onclick = () => show(active.selected, active.page - 1);
$('next').onclick = () => show(active.selected, active.page + 1);
$('single-pdf').onclick = () => {
  const invoice = active.invoices[active.selected];
  download(invoice.filename, 'application/pdf', invoice.pdf);
};
$('all-pdfs').onclick = () => {
  const files = active.invoices.map(({ filename, pdf }) => ({ name: filename, bytes: pdf }));
  download('invoices.zip', 'application/zip', storeZip(files));
};
$('batch-source').onclick = async () => {
  const job = active;
  $('batch-source').disabled = true;
  message('export-error', '');
  try {
    const files = [...await sources('batch')];
    if (job !== active) return;
    files.push({ name: 'invoices.csv', bytes: bytes(job.text) },
      { name: 'invoice.css', bytes: job.styles },
      { name: '.gitignore', bytes: bytes('.venv/\n__pycache__/\nnode_modules/\noutput/\ninvoices.csv\n') });
    const project = files.map(file => ({ ...file, name: 'fullbleed-invoice-batch/' + file.name }));
    download('fullbleed-invoice-batch.zip', 'application/zip', storeZip(project));
  } catch {
    if (job === active) message('export-error', 'Could not load project files. Check your connection and try again.');
  } finally {
    if (job === active) $('batch-source').disabled = false;
  }
};
for (const key of ['example', 'clear', 'open-csv', 'paste-rows']) $(key).disabled = false;
sample();
