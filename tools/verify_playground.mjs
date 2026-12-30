// Verify real rendering across the native and WASI builds of the released crate.
import assert from 'node:assert/strict';
import { readFile, writeFile, mkdir, mkdtemp } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { join, dirname } from 'node:path';
import { render } from '../docs/assets/playground/renderer.js';
import { exampleSourcePath, prepareExample } from '../docs/assets/playground/examples.js';
import { gradientFixtures, checkGradient } from './playground-fixtures/gradients.mjs';
import { standardFontFixture, checkStandardFonts } from './playground-fixtures/standard-fonts.mjs';
import { preformattedFixtures, preformattedFiles } from './playground-fixtures/preformatted.mjs';
import { pageFontSource, pageFontFixtures, pageFontFiles } from './playground-fixtures/page-margin-fonts.mjs';

const root = fileURLToPath(new URL('../', import.meta.url));
const engine = join(root, 'playground/engine');
const assets = join(root, 'docs/assets/playground');
const evidence = join(root, 'playground/verification');
await mkdir(evidence, { recursive: true });
const build = spawnSync('cargo', ['build', '--release', '--locked'], { cwd: engine, stdio: 'inherit' });
assert.equal(build.status, 0, 'Native wrapper build failed');
const exe = join(engine, 'target/release', process.platform === 'win32' ? 'fullbleed-playground.exe' : 'fullbleed-playground');
const wasmBytes = await readFile(join(assets, 'fullbleed.wasm'));
const module = await WebAssembly.compile(wasmBytes);
const imports = WebAssembly.Module.imports(module);
assert(imports.every(item => item.module === 'wasi_snapshot_preview1'), 'Unexpected host capabilities');
assert(imports.every(item => !item.name.startsWith('sock_')), 'Unexpected socket import');
// Inspect the actual module's declared memory ceiling, not just its build settings.
let cursor = 8, memoryMaximum;
const leb = () => {
  let value = 0, shift = 0, byte;
  do { byte = wasmBytes[cursor++]; value += (byte & 127) * 2 ** shift; shift += 7; } while (byte & 128);
  return value;
};
while (cursor < wasmBytes.length) {
  const section = wasmBytes[cursor++], length = leb(), end = cursor + length;
  if (section === 5) {
    assert.equal(leb(), 1, 'Expected one bounded linear memory');
    const flags = leb(); leb();
    assert.equal(flags, 1, 'Expected an explicit unshared memory maximum');
    memoryMaximum = leb() * 65536;
  }
  cursor = end;
}
assert.equal(memoryMaximum, 268435456, 'WASM memory limit missing or incorrect');
const hash = data => createHash('sha256').update(data).digest('hex');
const fonts = Object.fromEntries(await Promise.all(['Inter-Variable.ttf', 'DMSerifDisplay-Regular.ttf', 'DMSerifDisplay-Italic.ttf', 'BebasNeue-Regular.ttf']
  .map(async name => [name, await readFile(join(assets, 'fonts', name))])));
const manifest = JSON.parse(await readFile(join(assets, 'build.json'), 'utf8'));
const report = { engine: manifest.engine.version, preview_source: 'finalized_pdf', platform: process.platform, node: process.version, wasm_sha256: hash(wasmBytes), wasm_memory_maximum: memoryMaximum, fixtures: [], checks: ['Module declares a 256 MiB memory ceiling and no socket imports'] };

async function fixture(name, html, css, expectedPages, gradient, standardFonts = false, extraFiles = {}) {
  const files = { ...fonts, ...extraFiles, 'input.html': Buffer.from(html), 'style.css': Buffer.from(css) };
  // Retain the exact prepared inputs for other language bindings to replay.
  await writeFile(join(evidence, `${name}.html`), html);
  await writeFile(join(evidence, `${name}.css`), css);
  const nativeDir = await mkdtemp(join(evidence, `${name}-native-`));
  for (const [file, data] of Object.entries(files)) {
    const target = join(nativeDir, file);
    await mkdir(dirname(target), { recursive: true });
    await writeFile(target, data);
  }
  const native = spawnSync(exe, [], { cwd: nativeDir, encoding: 'utf-8', timeout: 30000 });
  assert.equal(native.status, 0, native.stderr);
  const result = await render(module, files);
  const info = JSON.parse(new TextDecoder().decode(result.outputs['result.json']));
  assert.equal(info.engine, manifest.engine.version, `${name} engine version`);
  assert.equal(info.pages, expectedPages, `${name} page count`);
  assert.equal(info.missing_glyphs, 0, `${name} glyph coverage`);
  const hashes = {};
  for (const [file, data] of Object.entries(result.outputs)) {
    const nativeBytes = await readFile(join(nativeDir, file));
    assert.equal(hash(data), hash(nativeBytes), `${name}/${file}: native/WASI mismatch`);
    hashes[file] = hash(data);
  }
  const pdf = result.outputs['output.pdf'];
  if (gradient?.referencePdfSha256) {
    assert.equal(hash(pdf), gradient.referencePdfSha256, name + ': released core PDF reference');
  }
  assert.equal(new TextDecoder().decode(pdf.slice(0, 5)), '%PDF-');
  const rerun = await render(module, files);
  for (const [file, expectedHash] of Object.entries(hashes)) {
    assert.equal(hash(rerun.outputs[file]), expectedHash, `${name}/${file}: nondeterministic rerender`);
  }
  const color_probes = gradient ? checkGradient(gradient, result.outputs['page-1.png']) : [];
  const standard_font_rows = standardFonts ? checkStandardFonts(result.outputs['page-1.png']) : [];
  report.fixtures.push({ name, pages: expectedPages, missing_glyphs: 0, native_wasi_equal: true, repeat_equal: true, hashes,
    color_probes, standard_font_rows, memory_bytes: result.memory,
    source_files: { html: `${name}.html`, css: `${name}.css`, html_sha256: hash(Buffer.from(html)), css_sha256: hash(Buffer.from(css)),
      local_assets: Object.entries(extraFiles).filter(([name]) => name.startsWith('assets/'))
        .map(([path, bytes]) => ({ path, bytes: bytes.length, sha256: hash(bytes) })) } });
  return { files, pdfHash: hash(pdf), memory: result.memory, hashes };
}

let invoice;
for (const [name, pages] of [['invoice', 1], ['report', 3], ['notice', 1], ['ticket', 1]]) {
  const { html, css } = prepareExample(name,
    await readFile(join(assets, exampleSourcePath(name, 'html')), 'utf-8'),
    await readFile(join(assets, exampleSourcePath(name, 'css')), 'utf-8'));
  const result = await fixture(name, html, css, pages);
  if (name === 'invoice') {
    invoice = { ...result, html, css };
    const edited = await fixture('invoice-edited', html.replace('Maple &amp; Finch', 'Cedar &amp; Stone'), css.replaceAll('#17382e', '#17315a'), 1);
    assert.notEqual(edited.pdfHash, result.pdfHash, 'Editing source did not change the PDF');
    report.checks.push('Text and palette edits change output and preserve native/WASI equality');
  }
}
for (const gradient of gradientFixtures) {
  await fixture(gradient.name, gradient.html, gradient.css, gradient.pages, gradient);
}
report.checks.push('Linear, translucent, and hard radial gradient interiors match expected colors');
report.checks.push('Twelve radial endpoint cases match released core PDF bytes and native outer-color probes');
await fixture(standardFontFixture.name, standardFontFixture.html, standardFontFixture.css, 1, null, true);
report.checks.push('All 12 unembedded Latin standard font faces have visible preview text');
const editorCases = (await Promise.all(['2.5.22', '2.5.24'].map(async version =>
  JSON.parse(await readFile(join(root, `tools/starter-engine-${version}.json`), 'utf8')).cases))).flat();
for (const item of editorCases) {
  await fixture(item.name, item.html, item.css, item.pages);
}
const pagination = JSON.parse(await readFile(join(root, 'tools/playground-fixtures/pagination.json'), 'utf8'));
for (const item of pagination.cases) {
  await fixture(item.name, item.html, item.css, item.pages);
}
const quotationFixtures = JSON.parse(await readFile(join(root, 'tools/playground-fixtures/generated-quotes-2.5.38.json'), 'utf8'));
assert.equal(quotationFixtures.cases.length, 41);
for (const item of quotationFixtures.cases) {
  await fixture('quote-' + item.name, item.html, item.css, 1);
}
report.checks.push('Nested and suppressed quotation fixtures preserve native/WASI and repeat equality; independent readers check their exact text');
const decorations = JSON.parse(await readFile(join(root, 'tools/playground-fixtures/text-decorations-2.5.40.json'), 'utf8'));
assert.equal(decorations.cases.length, 16);
for (const item of decorations.cases) {
  await fixture('decoration-' + item.name, item.html, item.css, 1);
}
report.checks.push('Text decoration fixtures preserve native/WASI and repeat equality; independent readers check geometry and pixels');
for (const item of preformattedFixtures) {
  await fixture(item.name, item.html, item.css, item.pages, null, false, preformattedFiles);
}
report.checks.push('Seventeen imported-font wrapping, no-wrap and whitespace cases preserve native/WASI and repeat equality');
for (const specimen of pageFontSource.cases) {
  const pair = [];
  for (const kind of ['control', 'alias']) {
    const item = pageFontFixtures.find(row => row.name === `page-font-${specimen.name}-${kind}`);
    pair.push(await fixture(item.name, item.html, item.css, item.pages, null, false, pageFontFiles));
  }
  assert.deepEqual(pair[0].hashes, pair[1].hashes, `${specimen.name}: alias changed the PDF or page previews`);
}
report.checks.push('Eight registered page-font alias/control pairs match in PDF and preview bytes, including inherited weights and named pages');
const counters = JSON.parse(await readFile(join(root, 'tools/playground-fixtures/generated-counters-2.5.50.json'), 'utf8'));
assert.equal(counters.cases.length, 5);
for (const item of counters.cases) await fixture(item.name, item.html, item.css, item.pages);
report.checks.push('Five generated-counter witnesses preserve native/WASI and repeat equality; independent readers check the saved text');
const fontCascade = JSON.parse(await readFile(join(root, 'tools/playground-fixtures/font-cascade-2.5.51.json'), 'utf8'));
assert.equal(fontCascade.cases.length, 13);
for (const item of fontCascade.cases) await fixture(item.name, item.html, item.css, item.pages);
report.checks.push('Thirteen font-cascade witnesses preserve native/WASI and repeat equality; independent readers check actual text-font selections');
report.checks.push('Clipped tables, forced page breaks and moving footnotes preserve native/WASI and repeat equality');
report.checks.push('Released layout and visibility cases preserve native/WASI and repeat equality; independent PDF/preview checks run in the browser gate');
await assert.rejects(render(module, { ...fonts, 'input.html': Buffer.from('x'.repeat(200001)), 'style.css': Buffer.from('') }), /200 KB/);
report.checks.push('Oversized source rejected by the Rust adapter');
await assert.rejects(render(module, { ...fonts, 'input.html': Buffer.from('<div>Page</div>'.repeat(7)), 'style.css': Buffer.from('@page {size:A4} div{break-after:page}') }), /1 to 6 pages/);
report.checks.push('Seven-page document rejected by the Rust adapter');
const recovery = await render(module, invoice.files);
assert.equal(hash(recovery.outputs['output.pdf']), invoice.pdfHash, 'A failed render contaminated the next job');
report.checks.push('A valid render after failures reproduces the original PDF');
report.ok = true;
const output = JSON.stringify(report, null, 2) + '\n';
await writeFile(join(evidence, 'verification.json'), output);
await writeFile(join(assets, 'verification.json'), output);
console.log(JSON.stringify({ ok: true, fixtures: report.fixtures.map(f => ({name:f.name, pages:f.pages})), checks: report.checks }));
