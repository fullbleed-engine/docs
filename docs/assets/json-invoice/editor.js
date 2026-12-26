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
  job?.abort();
  job = null;
  if (pdf) URL.revokeObjectURL(pdf);
  pdf = null;
  $('download').removeAttribute('href');
  $('download').setAttribute('aria-disabled', 'true');
  for (const url of previews) URL.revokeObjectURL(url);
  previews = [];
  for (const key of ['page', 'large']) $(key).removeAttribute('src');
  $('page').hidden = true;
  $('waiting').hidden = false;
  $('waiting').textContent = 'Render to see your changes';
  $('counter').textContent = '– / –';
  for (const key of ['next', 'previous', 'zoom', 'project']) $(key).disabled = true;
  $('render').disabled = false;
  $('data').removeAttribute('aria-invalid');
}

async function render() {
  reset();
  const task = new AbortController();
  job = task;
  try {
    let data;
    try { data = JSON.parse($('data').value); }
    catch { throw new Error('Check the JSON for missing quotes, braces or commas.'); }
    if ($('data').value.length > 40000) throw new Error('Keep the JSON below 40,000 characters.');
    const { html, total } = fillInvoice(data, template);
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
    $('project').disabled = saving;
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
  $('render').onclick = render;
  $('previous').onclick = () => showPage(page - 1);
  $('next').onclick = () => showPage(page + 1);
  $('zoom').onclick = () => {
    $('large').src = $('page').src;
    $('large').alt = $('page').alt;
    dialog.showModal();
    dialog.scrollTop = 0;
  };
  $('close').onclick = () => dialog.close();
  $('project').onclick = async () => {
    const snapshot = job;
    const json = $('data').value;
    saving = true;
    $('project').disabled = true;
    message('Packing the source, your JSON and the local engine…');
    try {
      const { downloadProject } = await import('./project.js');
      await downloadProject(runtime, json);
      if (snapshot === job) message('Project downloaded. See README.txt to run it locally.');
    } catch (error) {
      if (snapshot === job) message(error.message, true);
    } finally {
      saving = false;
      $('project').disabled = !pdf;
    }
  };
  await render();
}
start().catch(error => {
  $('waiting').textContent = 'Could not load the editor';
  message(error.message, true);
});
