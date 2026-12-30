// SPDX-License-Identifier: MIT
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { deflateSync, inflateSync } from 'node:zlib';
import { exampleSourcePath, prepareExample } from '../docs/assets/playground/examples.js';
import { isSourceLink, sourceLink, readSourceLink } from '../docs/assets/playground/source-link.js';

const home = 'https://example.org/nested/docs/playground/';
const page = home + '?private=query#old';
const assets = new URL('../docs/assets/playground/', import.meta.url);
const fragment = bytes => '#code-v1-' + deflateSync(bytes).toString('base64url');
const results = {};

for (const example of ['invoice', 'report', 'notice', 'ticket']) {
  assert.equal(await sourceLink(page, { example }), home + '#' + example);
  assert.equal(isSourceLink('#' + example), false);
  const [html, css] = await Promise.all(['html', 'css'].map(type =>
    readFile(new URL(exampleSourcePath(example, type), assets), 'utf8')));
  if (example === 'ticket') {
    assert.match(html, /Paper &amp; Ink/);
    assert.match(css, /size: 6in 2.5in/);
  }
  const edited = prepareExample(example, html + '\n<p>№ 5 · Café · شرح · 漢字 🧾</p>', css);
  const link = await sourceLink(page, { ...edited, assets: ['not included'] });
  assert.ok(link.startsWith(home + '#code-v1-') && link.length <= 8000);
  assert.deepEqual(await readSourceLink(new URL(link).hash), edited);
  // Check the public format with a second implementation, not just a round trip.
  const json = inflateSync(Buffer.from(link.split('#code-v1-')[1], 'base64url'));
  assert.deepEqual(JSON.parse(json), [edited.html, edited.css]);
  results[example] = link.length;
}
const tiny = ['<p>Receipt ★</p>', 'p { color: navy }'];
assert.deepEqual(await readSourceLink(fragment(JSON.stringify(tiny))), { html: tiny[0], css: tiny[1] });
await assert.rejects(sourceLink(page, { example: 'report', hasAssets: true }), /local assets/);
await assert.rejects(sourceLink(page, { html: 'x'.repeat(49152), css: '' }), /too large/);
const long = Array.from({ length: 6500 }, (_, i) => i).join(',');
await assert.rejects(sourceLink(page, { html: long, css: '' }), /too large/);
const good = fragment(JSON.stringify(tiny));
const bad = [
  '#invoice', '#code-v2-A', '#code-v1-', '#code-v1-$$', '#code-v1-' + 'A'.repeat(8000),
  good.slice(0, -3), good + '=', fragment(Buffer.from([0xff])),
  fragment('null'), fragment('{}'), fragment('["a", 1]'), fragment('["a", "b", "c"]'),
  fragment(JSON.stringify(['x'.repeat(49152), ''])),
];
for (const hash of bad) await assert.rejects(readSourceLink(hash), /invalid/);
console.log({ editedLinkLengths: results, rejectedFragments: bad.length });
