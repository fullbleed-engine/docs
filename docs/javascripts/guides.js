/* The guide directory stays readable and linked without JavaScript. */
(() => {
  const directory = document.querySelector('#guide-directory');
  const filters = document.querySelector('#guide-filters');
  if (!directory || !filters) return;

  const search = filters.querySelector('input[type=search]');
  const choices = [...filters.querySelectorAll('button[data-stack]')];
  const status = filters.querySelector('[role=status]');
  const reset = filters.querySelector('[data-reset]');
  const empty = document.querySelector('#no-guides');
  const stacks = new Set(choices.map(button => button.dataset.stack));
  const normalize = value => value.normalize('NFKD').toLowerCase()
    .replace(/[\u0300-\u036f]/g, '').replace(/c#/g, 'csharp')
    .replace(/\.net\b/g, ' dotnet').replace(/[^a-z0-9]+/g, ' ').trim();
  const terms = value => normalize(value).split(/\s+/).filter(Boolean)
    .map(term => term === 'ts' ? 'typescript' : term);
  const aliases = {
    javascript: 'js',
    node: 'nodejs npm javascript js',
    browser: 'web javascript js',
    python: 'py pip',
    go: 'golang',
    rust: 'cargo',
    dotnet: 'csharp nuget',
    php: 'composer',
    cli: 'terminal command line'
  };
  const groups = [...directory.querySelectorAll('h2')].map(heading => {
    const list = heading.nextElementSibling;
    const rows = [...list.children].map(item => {
      const link = item.querySelector('a[data-for]');
      const tags = link.dataset.for.split(' ');
      if (tags.includes('node') || tags.includes('browser')) tags.push('javascript');
      const text = normalize([link.textContent, link.dataset.search || '',
        ...tags, ...tags.map(tag => aliases[tag] || '')].join(' '));
      return {item, tags, text, words: new Set(text.split(' '))};
    });
    return {heading, list, rows};
  });
  const total = groups.reduce((count, group) => count + group.rows.length, 0);
  if (!total) return;

  let stack = 'all';
  function render() {
    const query = terms(search.value).filter(term => !['a', 'an', 'from', 'in', 'to', 'with', 'pdf', 'pdfs'].includes(term));
    let found = 0;
    for (const {heading, list, rows} of groups) {
      let visible = 0;
      for (const {item, tags, text, words} of rows) {
        const matches = (stack === 'all' || tags.includes(stack))
          && query.every(term => term.length <= 2 ? words.has(term) : text.includes(term));
        item.hidden = !matches;
        if (matches) visible++;
      }
      heading.hidden = list.hidden = visible === 0;
      found += visible;
    }
    for (const button of choices) {
      button.setAttribute('aria-pressed', String(stack === button.dataset.stack));
    }
    status.textContent = found === total ? `All ${total} guides` : `${found} of ${total} guides`;
    empty.hidden = found > 0;
    reset.disabled = stack === 'all' && !search.value;
  }

  function update(push = false) {
    const state = new URLSearchParams();
    if (stack !== 'all') state.set('stack', stack);
    if (search.value.trim()) state.set('q', search.value.trim());
    const url = new URL(location.href);
    url.searchParams.delete('stack');
    url.hash = state.toString();
    render();
    if (url.href !== location.href) {
      history[push ? 'pushState' : 'replaceState'](history.state, '', url);
    }
  }

  function restore() {
    const state = new URLSearchParams(location.hash.slice(1));
    const selected = state.get('stack') || new URLSearchParams(location.search).get('stack');
    stack = stacks.has(selected) ? selected : 'all';
    search.value = (state.get('q') || '').slice(0, search.maxLength);
    render();
  }

  for (const button of choices) {
    button.addEventListener('click', () => {
      stack = button.dataset.stack;
      update(true);
    });
  }
  reset.addEventListener('click', () => {
    search.value = '';
    stack = 'all';
    update(true);
    search.focus();
  });
  filters.addEventListener('submit', event => event.preventDefault());
  search.addEventListener('input', () => update());
  window.addEventListener('popstate', restore);
  window.addEventListener('hashchange', restore);
  window.addEventListener('pageshow', restore);
  restore();
  filters.hidden = false;
})();
