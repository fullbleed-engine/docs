// Keep the index usable as ordinary links before this script runs.
(() => {
  const toolbar = document.querySelector("#tool-filters");
  const query = document.querySelector("#tool-query");
  const clear = document.querySelector("#tool-clear");
  const status = toolbar.querySelector('[role="status"]');
  const groups = [...toolbar.querySelectorAll("[data-filter]")];
  const empty = document.querySelector("#tool-empty");
  const normalize = value => value.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase().trim();
  const tools = [...document.querySelectorAll("#tool-list li")].map(item => ({
    item,
    groups: item.dataset.group.split(" "),
    formats: normalize(item.querySelector(".tool-format").textContent).split(" · "),
    search: normalize(item.querySelector(".tool-detail").textContent + " " +
      item.querySelector(".tool-format").textContent + " " + item.dataset.terms),
  }));

  function filter() {
    const hash = location.hash.slice(1);
    const group = groups.some(button => button.dataset.filter === hash) ? hash : "all";
    for (const button of groups) {
      button.setAttribute("aria-pressed", String(button.dataset.filter === group));
    }

    // A filename can contain personal information. Only use its extension and
    // never put the search query or filename in a link or browser storage.
    const value = normalize(query.value);
    const suffix = value.match(/\.([a-z0-9]+)$/);
    const extension = suffix?.[1] || "";
    const format = { jpeg: "jpg", htm: "html", markdown: "md" }[extension] || extension;
    const words = value.replace(/\s+to pdf$/, "").split(/\s+/);
    let count = 0;
    for (const tool of tools) {
      const inGroup = group === "all" || tool.groups.includes(group);
      const matches = format ? tool.formats.includes(format) :
        words.every(word => tool.search.includes(word));
      tool.item.hidden = !(inGroup && matches);
      if (!tool.item.hidden) count++;
    }
    status.textContent = count === 1 ? "1 tool" : count + " tools";
    clear.hidden = !query.value;
    empty.hidden = count !== 0;
  }

  function choose(group) {
    const url = new URL(location.href);
    url.hash = group === "all" ? "" : group;
    if (url.href !== location.href) history.pushState(null, "", url);
    filter();
  }

  for (const button of groups) {
    button.addEventListener("click", () => choose(button.dataset.filter));
  }
  query.addEventListener("input", filter);
  clear.addEventListener("click", () => {
    query.value = "";
    filter();
    query.focus();
  });
  document.querySelector("#tool-reset").addEventListener("click", () => {
    query.value = "";
    choose("all");
    query.focus();
  });
  window.addEventListener("hashchange", filter);
  window.addEventListener("pageshow", filter);
  filter();
  toolbar.hidden = false;
})();
