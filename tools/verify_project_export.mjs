// SPDX-License-Identifier: MIT
// Build actual downloadable projects and independent WASI reference outputs.
import assert from 'node:assert/strict';
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { join, relative } from 'node:path';
import { buildProject } from '../docs/assets/playground/project-export.js';
import { storeZip } from '../docs/assets/playground/zip-store.js';
import { render } from '../docs/assets/playground/renderer.js';
import { exampleSourcePath, prepareExample } from '../docs/assets/playground/examples.js';
import { gradientFixtures, checkGradient } from './playground-fixtures/gradients.mjs';
import { standardFontFixture, checkStandardFonts } from './playground-fixtures/standard-fonts.mjs';
import { defaultStyleFixtures } from './playground-fixtures/default-styles.mjs';
import { preformattedFixtures, preformattedFiles } from './playground-fixtures/preformatted.mjs';
import { pageFontFixtures, pageFontFiles } from './playground-fixtures/page-margin-fonts.mjs';

const root = fileURLToPath(new URL('../', import.meta.url));
const assets = join(root, 'docs/assets/playground');
const output = join(root, 'playground/project-verification');
await mkdir(output, { recursive: true });
const load = path => readFile(join(assets, path));
const hash = data => createHash('sha256').update(data).digest('hex');
const module = await WebAssembly.compile(await load('fullbleed.wasm'));
const fonts = Object.fromEntries(await Promise.all([
  'Inter-Variable.ttf', 'DMSerifDisplay-Regular.ttf', 'DMSerifDisplay-Italic.ttf', 'BebasNeue-Regular.ttf',
].map(async name => [name, await load(`fonts/${name}`)])));
const cases = [];
const fixtures = [['invoice', 1], ['report', 3], ['notice', 1], ['ticket', 1], ['invoice-edited', 1]].map(([name, pages]) => ({ name, pages }));
fixtures.push(...gradientFixtures);
fixtures.push(standardFontFixture);
const editorCases = (await Promise.all(['2.5.22', '2.5.24'].map(async version =>
  JSON.parse(await readFile(join(root, `tools/starter-engine-${version}.json`), 'utf8')).cases))).flat();
fixtures.push(...editorCases);
fixtures.push(...defaultStyleFixtures);
fixtures.push(...JSON.parse(await readFile(join(root, 'tools/playground-fixtures/pagination.json'), 'utf8')).cases);
const quotations = JSON.parse(await readFile(join(root, 'tools/playground-fixtures/generated-quotes-2.5.38.json'), 'utf8'));
assert.equal(quotations.cases.length, 41);
fixtures.push(...quotations.cases.map(item => ({ ...item, name: 'quote-' + item.name, pages: 1 })));
const decorations = JSON.parse(await readFile(join(root, 'tools/playground-fixtures/text-decorations-2.5.40.json'), 'utf8'));
assert.equal(decorations.cases.length, 16);
fixtures.push(...decorations.cases.map(item => ({ ...item, name: 'decoration-' + item.name, pages: 1 })));
fixtures.push(...preformattedFixtures);
fixtures.push(...pageFontFixtures);
fixtures.push(...JSON.parse(await readFile(join(root, 'tools/playground-fixtures/generated-counters-2.5.50.json'), 'utf8')).cases);
const fontCascade = JSON.parse(await readFile(join(root, 'tools/playground-fixtures/font-cascade-2.5.51.json'), 'utf8'));
assert.equal(fontCascade.cases.length, 13);
fixtures.push(...fontCascade.cases);


for (const fixture of fixtures) {
  const { name, pages } = fixture;
  const gradient = Boolean(fixture.probes);
  const standardFonts = name === standardFontFixture.name;
  const custom = typeof fixture.html === 'string';
  const example = gradient ? 'report' : (name === 'invoice-edited' || custom) ? 'invoice' : name;
  let { html, css } = custom ? fixture : prepareExample(example,
    await readFile(join(assets, exampleSourcePath(example, 'html')), 'utf8'),
    await readFile(join(assets, exampleSourcePath(example, 'css')), 'utf8'));
  if (name === 'invoice-edited') {
    html = html.replace('Maple &amp; Finch', 'Cedar &amp; Stone café') + '\n<!-- Saved UTF-8: München & <draft> 😀 -->\n';
    css = css.replaceAll('#17382e', '#17315a');
  }
  const localAssets = fixture.assets || [];
  const snapshot = { name: example, html, css, assets: localAssets };
  const zip = await buildProject(snapshot, load);
  assert.deepEqual(zip, await buildProject(snapshot, load), `${name}: identical sources changed the ZIP`);
  await writeFile(join(output, `${name}.zip`), zip);
  const nodeZip = await buildProject({ ...snapshot, language: 'node' }, load);
  assert.deepEqual(nodeZip, await buildProject({ ...snapshot, language: 'node' }, load), `${name}: identical sources changed the Node ZIP`);
  await writeFile(join(output, `${name}-node.zip`), nodeZip);
  const expected = join(output, `${name}-expected`);
  await mkdir(expected, { recursive: true });
  await writeFile(join(expected, 'input.html'), html);
  await writeFile(join(expected, 'style.css'), css);
  const files = { ...fonts, ...(name.startsWith('preformatted-') ? preformattedFiles : {}),
    ...(name.startsWith('page-font-') ? pageFontFiles : {}),
    'input.html': Buffer.from(html), 'style.css': Buffer.from(css) };
  const result = await render(module, files);
  if (fixture.referencePdfSha256) {
    assert.equal(hash(result.outputs['output.pdf']), fixture.referencePdfSha256, name + ': released core PDF reference');
  }
  let repeat_equal = null;
  if (name.startsWith('preformatted-')) {
    const repeated = await render(module, files);
    assert.deepEqual(repeated.outputs, result.outputs, `${name}: repeated WASI outputs changed`);
    repeat_equal = true;
  }
  const inspection = JSON.parse(Buffer.from(result.outputs['result.json']).toString());
  assert.equal(inspection.pages, pages);
  assert.equal(inspection.missing_glyphs, 0, `${name}: missing glyphs`);
  const color_probes = gradient ? checkGradient(fixture, result.outputs['page-1.png']) : [];
  const standard_font_rows = standardFonts ? checkStandardFonts(result.outputs['page-1.png']) : [];
  for (const [file, bytes] of Object.entries(result.outputs)) await writeFile(join(expected, file), bytes);
  cases.push({ name, pages, missing_glyphs: 0, color_probes, standard_font_rows, zip_sha256: hash(zip), node_zip_sha256: hash(nodeZip), pdf_sha256: hash(result.outputs['output.pdf']),
    repeat_equal, local_assets: localAssets.map(item => ({ path: 'assets/' + item.name, bytes: item.bytes.length, sha256: hash(item.bytes) })) });
}

for (const name of ['../escape', '/absolute', 'C:/drive', 'fonts/../escape', 'fonts\\escape', 'bad\0name']) {
  assert.throws(() => storeZip([{ name, bytes: new Uint8Array() }]), /filename/);
}
assert.throws(() => storeZip([{ name: 'same', bytes: new Uint8Array() }, { name: 'same', bytes: new Uint8Array() }]), /filename/);
const snapshot = { name: 'invoice', html: '<p>Saved text</p>', css: '' };
await assert.rejects(buildProject(snapshot, async path => {
  const bytes = await load(path);
  return path === 'fonts/Inter-Variable.ttf' ? bytes.subarray(1) : bytes;
}), /bundled fonts changed/);
await assert.rejects(buildProject(snapshot, async path => {
  if (path === 'project/render.py') throw new Error('Simulated asset download failure');
  return load(path);
}), /Simulated asset download failure/);
const recovered = await buildProject(snapshot, load); // A failed download must not poison a later attempt.
const nodeSnapshot = { ...snapshot, language: 'node' };
await assert.rejects(buildProject({ ...snapshot, language: 'unknown' }, load), /Choose Python or Node.js/);
await assert.rejects(buildProject(nodeSnapshot, async path => {
  if (path === 'project/node/render.mjs') throw new Error('Simulated Node asset download failure');
  return load(path);
}), /Simulated Node asset download failure/);
await assert.rejects(buildProject(nodeSnapshot, async path => {
  const bytes = await load(path);
  return path === 'fonts/Inter-Variable.ttf' ? bytes.subarray(1) : bytes;
}), /bundled fonts changed/);
for (const changed of ['project/node/package.json', 'project/node/package-lock.json']) {
  await assert.rejects(buildProject(nodeSnapshot, async path => {
    const bytes = await load(path);
    if (path !== changed) return bytes;
    const value = JSON.parse(bytes);
    if (changed.endsWith('/package.json')) value.fullbleed.engineVersion = '0.0.0';
    else value.packages['node_modules/fullbleed'].version = '0.0.0';
    return Buffer.from(JSON.stringify(value));
  }), /refresh the Node.js project version/);
}
const nodeRecovered = await buildProject(nodeSnapshot, load);
// Exercise the production fetch path with a versioned module, as used by the page.
const { buildProject: versionedBuild } = await import('../docs/assets/playground/project-export.js?v=cache-check');
const originalFetch = globalThis.fetch;
const fetched = [];
try {
  globalThis.fetch = async value => {
    const url = new URL(value);
    fetched.push(url);
    return new Response(await load(relative(assets, fileURLToPath(url))), { status: 200 });
  };
  assert.deepEqual(await versionedBuild(snapshot), recovered, 'Versioned asset URLs changed the project bytes');
  assert.deepEqual(await versionedBuild(nodeSnapshot), nodeRecovered, 'Versioned asset URLs changed the Node project bytes');
  assert(fetched.length > 0 && fetched.every(url => url.search === '?v=cache-check'), 'Project assets lost their cache generation');
} finally {
  globalThis.fetch = originalFetch;
}
const result = { ok: true, cases, checks: ['ZIP replay is byte-identical', 'Unsafe and duplicate archive filenames are rejected',
  'Changed font bytes reject the export', 'Asset failure rejects the export and a subsequent attempt succeeds',
  'Project assets preserve the module URL cache generation', 'Python and Node exports preserve replay and failure recovery',
  'Unsupported languages and stale Node engine/package locks are rejected'] };
await writeFile(join(output, 'export-verification.json'), JSON.stringify(result, null, 2) + '\n');
console.log(JSON.stringify(result));
