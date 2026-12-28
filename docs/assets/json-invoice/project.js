// SPDX-License-Identifier: MIT

const utf8 = new TextEncoder();
const local = name => new URL(name, import.meta.url);

async function read(url) {
  const response = await fetch(url, { redirect: 'error', signal: AbortSignal.timeout(30000) });
  if (!response.ok) throw new Error('Could not load the project files. Try again.');
  return new Uint8Array(await response.arrayBuffer());
}

async function digest(bytes) {
  const hash = new Uint8Array(await crypto.subtle.digest('SHA-256', bytes));
  return Array.from(hash, x => x.toString(16).padStart(2, '0')).join('');
}

function writer(runtime) {
  const offline = runtime.href === local('./fullbleed/').href;
  return local(offline ? 'zip-store.js' : '../playground/zip-store.js');
}

export async function downloadNodeProject(runtime, json) {
  const { storeZip } = await import(writer(runtime));
  const source = await read(local('node-project.json'));
  const files = JSON.parse(new TextDecoder().decode(source));
  const entries = Object.entries(files).map(([name, text]) => {
    if (!/^[A-Za-z0-9][A-Za-z0-9.-]*$/.test(name) || name.toLowerCase() === 'invoice.json' ||
        typeof text !== 'string') throw new Error('Invalid Node.js project file.');
    return { name, bytes: utf8.encode(text) };
  });
  entries.push({ name: 'invoice.json', bytes: utf8.encode(json) });
  saveZip(storeZip(entries), 'fullbleed-node-invoice.zip');
}

export async function downloadProject(runtime, json) {
  const offline = runtime.href === local('./fullbleed/').href;
  const zipWriter = writer(runtime);
  const { storeZip } = await import(zipWriter);
  const manifest = await read(new URL('build.json', runtime));
  const build = JSON.parse(new TextDecoder().decode(manifest));
  if (build.schema !== 'fullbleed.browser-assets.v1') throw new Error('Unrecognized runtime manifest.');
  const assets = await Promise.all(Object.entries(build.files).map(async ([name, expected]) => {
    if (!/^(fonts\/)?[a-zA-Z0-9_-]+\.[a-z]+$/.test(name)) throw new Error('Invalid runtime path.');
    const bytes = await read(new URL(name, runtime));
    if (bytes.length !== expected.bytes || await digest(bytes) !== expected.sha256) {
      throw new Error('The runtime changed. Reload the page and try again.');
    }
    return { name: 'fullbleed/' + name, bytes };
  }));
  const source = ['editor.js', 'editor.css', 'project.js', 'invoice.js', 'invoice.html.txt', 'invoice.css',
    'invoice.json', 'launch.json', 'node-project.json', 'mark.svg', 'README.txt'];
  const files = await Promise.all(source.map(async name => ({ name, bytes: await read(local(name)) })));
  const html = new TextDecoder().decode(await read(local('index.html')));
  const index = html.replace('data-runtime="../browser-demo/fullbleed/"', 'data-runtime="./fullbleed/"');
  if (!offline && index === html) throw new Error('Could not configure the offline project.');
  const zip = storeZip([
    { name: 'index.html', bytes: utf8.encode(index) },
    { name: 'zip-store.js', bytes: await read(zipWriter) },
    { name: 'current.json', bytes: utf8.encode(json) },
    { name: 'fullbleed/build.json', bytes: manifest },
    ...files, ...assets,
  ]);
  saveZip(zip, 'fullbleed-json-invoice.zip');
}

function saveZip(zip, filename) {
  const url = URL.createObjectURL(new Blob([zip], { type: 'application/zip' }));
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 60000);
}
