// SPDX-License-Identifier: MIT
import { pythonTemplates } from './invoice.js';

const encoder = new TextEncoder();
const projectFiles = new Map();
export const bytes = text => encoder.encode(text);

export function download(name, type, data) {
  const link = document.createElement('a');
  const url = URL.createObjectURL(new Blob([data], { type }));
  link.href = url;
  link.download = name;
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 60000);
}

export async function asset(path) {
  const response = await fetch(new URL(path, import.meta.url), { signal: AbortSignal.timeout(30000) });
  if (!response.ok || response.headers.get('content-type')?.includes('text/html')) {
    throw new Error('Missing project file');
  }
  return new Uint8Array(await response.arrayBuffer());
}

export async function sources(language) {
  if (projectFiles.has(language)) return projectFiles.get(language);
  const paths = ['../playground/project/LICENSE.txt'];
  const files = [];
  if (language === 'python' || language === 'batch') {
    paths.push('python/render.py', 'python/requirements.txt');
    if (language === 'python') paths.push('python/README.txt');
    for (const name of ['Inter-Variable.ttf', 'DMSerifDisplay-Regular.ttf',
      'DMSerifDisplay-Italic.ttf', 'BebasNeue-Regular.ttf', 'Inter-OFL.txt',
      'DMSerifDisplay-OFL.txt', 'BebasNeue-OFL.txt']) {
      paths.push('../playground/fonts/' + name);
    }
    for (const [name, text] of Object.entries(pythonTemplates())) files.push({ name, bytes: bytes(text) });
  }
  if (language === 'batch') {
    paths.push('batch/batch.py', 'batch/render.mjs', 'batch/README.txt', 'batch.js', 'invoice.js',
      '../playground/zip-store.js', 'project/package.json', 'project/package-lock.json');
  } else if (language === 'node') {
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
