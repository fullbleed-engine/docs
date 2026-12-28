// SPDX-License-Identifier: MIT
import { fillInvoice } from './invoice.js';

const $ = id => document.getElementById(id);
const runtime = new URL(document.documentElement.dataset.runtime, import.meta.url);
const offline = runtime.href === new URL('./fullbleed/', import.meta.url).href;
const examples = document.querySelectorAll('[data-example]');
const dialog = document.querySelector('dialog');
let renderer, template, css, samples;
let job, pdf, previews = [], page = 0;
let saving = false;
let revision = 0;

function syncDownloads() {
  $('project').disabled = $('node-project').disabled = saving || !pdf;
  $('save-json').disabled = !pdf;
}

function message(value, error = false) {
  $('status').textContent = value;
  $('status').classList.toggle('error', error);
}

function showPage(n) {
  if (!previews[n]) return;
  page = n;
  const label = `Invoice page ${page + 1} of ${previews.length}`;
  $('page').src = previews[n];
  $('page').alt = label;
  $('page').hidden = false;
  $('waiting').hidden = true;
  $('counter').textContent = `${page + 1} / ${previews.length}`;
  $('previous').disabled = !n;
  $('next').disabled = n === previews.length - 1;
  $('zoom').disabled = false;
}

function reset() {
  revision++;
  job?.abort();
  job = null;
  if (pdf) URL.revokeObjectURL(pdf);
  pdf = null;
  syncDownloads();
  $('download').removeAttribute('href');
  $('download').setAttribute('aria-disabled', 'true');
  for (const url of previews) URL.revokeObjectURL(url);
  previews = [];
  for (const key of ['page', 'large']) $(key).removeAttribute('src');
  $('page').hidden = true;
  $('waiting').hidden = false;
  $('waiting').textContent = 'Render to see your changes';
  $('counter').textContent = '– / –';
  for (const key of ['next', 'previous', 'zoom']) $(key).disabled = true;
  $('render').disabled = false;
  $('data').removeAttribute('aria-invalid');
}

function invoice(text) {
  if (text.length > 40000) throw new Error('Keep the JSON below 40,000 characters.');
  let data;
  try { data = JSON.parse(text); }
  catch { throw new Error('Check the JSON for missing quotes, braces or commas.'); }
  return fillInvoice(data, template);
}

async function openJson() {
  const file = $('file').files[0];
  if (!file) return;
  $('file').value = '';
  const snapshot = ++revision;
  try {
    if (file.size > 120000) throw new Error('Keep the JSON below 40,000 characters.');
    const text = await file.text();
    if (snapshot !== revision) return;
    // Validate before replacing the last working invoice.
    const layout = invoice(text);
    $('data').value = text;
    $('data').scrollTop = 0;
    await render(layout);
  } catch (error) {
    if (snapshot === revision) message('Could not open file. ' + error.message, true);
  }
}

function saveJson() {
  const url = URL.createObjectURL(new Blob([$('data').value], { type: 'application/json' }));
  const link = document.createElement('a');
  link.href = url;
  link.download = 'invoice.json';
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 60000);
}

async function render(layout) {
  reset();
  const task = new AbortController();
  job = task;
  try {
    const { html, total } = layout ?? invoice($('data').value);
    $('render').disabled = true;
    $('waiting').textContent = 'Rendering…';
    message('Rendering the invoice…');
    const result = await renderer.renderPdf({
      html, css, previewDpi: 96, maxPages: 12, timeoutMs: 30000, signal: task.signal,
    });
    if (job !== task) return;
    previews = result.previews.map(bytes => URL.createObjectURL(new Blob([bytes], { type: 'image/png' })));
    pdf = URL.createObjectURL(new Blob([result.pdf], { type: 'application/pdf' }));
    showPage(0);
    $('download').href = pdf;
    $('download').removeAttribute('aria-disabled');
    syncDownloads();
    message(`${total} USD · ${result.pages} ${result.pages === 1 ? 'page' : 'pages'} · Ready to download`);
  } catch (error) {
    if (job !== task) return;
    $('waiting').textContent = 'No preview';
    $('data').setAttribute('aria-invalid', 'true');
    message(error.message, true);
  } finally {
    if (job === task) $('render').disabled = false;
  }
}

async function load(name) {
  const response = await fetch(new URL(name, import.meta.url));
  if (!response.ok) throw new Error('Could not load ' + name);
  return response.text();
}

async function saveProject(node) {
  const snapshot = job;
  const json = $('data').value;
  saving = true;
  syncDownloads();
  message(node ? 'Packing your JSON and the Node.js starter…' : 'Packing your JSON and the offline editor…');
  try {
    const { downloadProject, downloadNodeProject } = await import('./project.js');
    const download = node ? downloadNodeProject : downloadProject;
    await download(runtime, json);
    if (snapshot === job) message(node
      ? 'Node.js ZIP downloaded. Extract it and open README.md.'
      : 'Browser ZIP downloaded. Extract it and open README.txt.');
  } catch (error) {
    if (snapshot === job) message(error.message, true);
  } finally {
    saving = false;
    syncDownloads();
  }
}

async function start() {
  if (location.protocol === 'file:') throw new Error('Serve the project on localhost as described in README.txt.');
  const [sdk, source, styles, short, long] = await Promise.all([
    import(new URL('client.js', runtime)), load('invoice.html.txt'), load('invoice.css'),
    load('invoice.json'), load('launch.json'),
  ]);
  const face = new FontFace('Inter', 'url("' + new URL('fonts/Inter-Variable.ttf?v=' + sdk.version, runtime).href + '")',
    { weight: '100 900' });
  document.fonts.add(face);
  renderer = sdk.createRenderer({ assetBaseUrl: runtime });
  template = source;
  css = styles.replaceAll('{{ink}}', '#17382e');
  samples = { 'invoice.json': short, 'launch.json': long };
  $('data').value = offline ? await load('current.json') : short;
  $('data').disabled = false;
  for (const button of examples) {
    button.disabled = false;
    button.onclick = () => {
      $('data').value = samples[button.dataset.example];
      $('data').scrollTop = 0;
      render();
    };
  }
  $('data').oninput = () => { reset(); message('Render again to update your download.'); };
  $('render').onclick = () => render();
  $('open-json').disabled = false;
  $('open-json').onclick = () => $('file').click();
  $('file').onchange = openJson;
  $('save-json').onclick = saveJson;
  $('previous').onclick = () => showPage(page - 1);
  $('next').onclick = () => showPage(page + 1);
  $('zoom').onclick = () => {
    $('large').src = $('page').src;
    $('large').alt = $('page').alt;
    dialog.showModal();
    dialog.scrollTop = 0;
  };
  $('close').onclick = () => dialog.close();
  $('project').onclick = () => saveProject(false);
  $('node-project').onclick = () => saveProject(true);
  await render();
}
start().catch(error => {
  $('waiting').textContent = 'Could not load the editor';
  message(error.message, true);
});
