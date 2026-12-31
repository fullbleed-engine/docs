// SPDX-License-Identifier: MIT
export const builtInExamples = Object.freeze(['invoice', 'report', 'notice', 'ticket']);

export function isSourceLink(hash) {
  return hash.startsWith('#code-');
}

export function isProjectName(name) {
  return name === 'custom' || builtInExamples.includes(name);
}

export function exampleSourcePath(name, extension) {
  if (!builtInExamples.includes(name) || !['html', 'css'].includes(extension)) {
    throw new Error('Unknown playground example source.');
  }
  const folder = name === 'invoice' || name === 'ticket' ? '.' : '../showcase';
  return `${folder}/${name}.${extension}`;
}

export function prepareExample(name, html, css) {
  // The downloadable showcase notice uses a tagged profile; this browser adapter uses ordinary output.
  if (name === 'notice') {
    html = html.replace('FICTIONAL SERVICE NOTICE / TAGGED DOCUMENT EXAMPLE',
                        'FICTIONAL SERVICE NOTICE / DOCUMENT DESIGN EXAMPLE');
  }
  return { html, css };
}
