// SPDX-License-Identifier: MIT
// v1 is a UTF-8 JSON pair [html, css], zlib-compressed and base64url encoded.
// It deliberately contains no PDF, local assets, project settings or earlier edits.
const { builtInExamples } = await import(`./examples.js${new URL(import.meta.url).search}`);
const prefix = '#code-v1-';
const maxLink = 8000;
const maxBytes = 48 * 1024;
const tooBig = 'This source is too large for a link. Shorten it or use Download project.';
const invalid = 'This source link is incomplete or invalid. Ask for the full link or a project ZIP.';

export function isSourceLink(hash) {
  return hash.startsWith('#code-');
}

function encode(bytes) {
  return btoa(String.fromCharCode(...bytes)).replaceAll('+', '-').replaceAll('/', '_').replace(/=+$/, '');
}

export async function sourceLink(page, { html, css, example, hasAssets }) {
  if (hasAssets) throw new Error('This document has local assets. Use Download project to include those files.');
  const url = new URL(page);
  url.username = url.password = '';
  url.search = '';
  url.hash = '';
  if (builtInExamples.includes(example)) {
    url.hash = example;
    return url.href;
  }
  if (typeof CompressionStream === 'undefined') {
    throw new Error('This browser cannot compress source links. Use Download project instead.');
  }
  const bytes = new TextEncoder().encode(JSON.stringify([html, css]));
  if (bytes.length > maxBytes) throw new Error(tooBig);
  const stream = new Blob([bytes]).stream().pipeThrough(new CompressionStream('deflate'));
  const compressed = new Uint8Array(await new Response(stream).arrayBuffer());
  if (compressed.length > maxLink) throw new Error(tooBig);
  url.hash = prefix + encode(compressed);
  if (url.href.length > maxLink) throw new Error(tooBig);
  return url.href;
}

export async function readSourceLink(hash) {
  if (typeof DecompressionStream === 'undefined') {
    throw new Error('This browser cannot open compressed links. Ask for a project ZIP.');
  }
  try {
    if (!hash.startsWith(prefix) || hash.length > maxLink) throw new Error();
    const payload = hash.slice(prefix.length);
    if (!/^[A-Za-z0-9_-]+$/.test(payload)) throw new Error();
    const raw = atob(payload.replaceAll('-', '+').replaceAll('_', '/'));
    const bytes = Uint8Array.from(raw, ch => ch.charCodeAt(0));
    if (encode(bytes) !== payload) throw new Error();

    // Bound the decoded size as we read. Never trust a length from the sender.
    const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('deflate'));
    const reader = stream.getReader();
    const out = new Uint8Array(maxBytes);
    let size = 0;
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      if (value.length > maxBytes - size) {
        await reader.cancel();
        throw new Error();
      }
      out.set(value, size);
      size += value.length;
    }
    const pair = JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(out.subarray(0, size)));
    if (!Array.isArray(pair) || pair.length !== 2 || !pair.every(part => typeof part === 'string')) {
      throw new Error();
    }
    return { html: pair[0], css: pair[1] };
  } catch {
    throw new Error(invalid);
  }
}
