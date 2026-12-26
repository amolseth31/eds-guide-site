let guidesPromise;

function loadGuides() {
  if (!guidesPromise) {
    guidesPromise = fetch('/query-index.json?limit=500')
      .then((r) => (r.ok ? r.json() : { data: [] }))
      .then((j) => (j.data || []).filter((e) => e.template === 'guide')
        .sort((a, b) => (parseInt(a.order, 10) || 999) - (parseInt(b.order, 10) || 999)))
      .catch(() => []);
  }
  return guidesPromise;
}

function matches(g, q) {
  const words = q.split(/\s+/).filter(Boolean);
  const hay = `${g.title} ${g.description} ${g.tags} ${g.category}`.toLowerCase();
  return words.every((w) => hay.includes(w));
}

/**
 * Adds a live guide search to the header nav (same index as the /guides page).
 * @param {Element} nav the nav element
 */
export default function addNavSearch(nav) {
  let tools = nav.querySelector('.nav-tools');
  if (!tools) {
    tools = document.createElement('div');
    tools.className = 'nav-tools';
    nav.append(tools);
  }
  const wrap = document.createElement('form');
  wrap.className = 'nav-search';
  wrap.setAttribute('role', 'search');
  wrap.action = '/guides';
  wrap.innerHTML = `<svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="8.5" cy="8.5" r="5.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M13 13l4.5 4.5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
    <input type="search" name="q" placeholder="Search guides" autocomplete="off" aria-label="Search guides" aria-controls="nav-search-results" aria-expanded="false">
    <ul id="nav-search-results" class="nav-search-results" role="listbox" hidden></ul>`;
  tools.prepend(wrap);

  const input = wrap.querySelector('input');
  const list = wrap.querySelector('ul');
  let active = -1;

  const close = () => {
    list.hidden = true;
    input.setAttribute('aria-expanded', 'false');
    active = -1;
  };
  const setActive = (i) => {
    const items = [...list.querySelectorAll('li[data-href]')];
    items.forEach((li, n) => li.classList.toggle('active', n === i));
    active = i;
  };

  const render = async () => {
    const q = input.value.trim().toLowerCase();
    if (!q) { close(); return; }
    const found = (await loadGuides()).filter((g) => matches(g, q)).slice(0, 6);
    list.replaceChildren();
    if (!found.length) {
      const li = document.createElement('li');
      li.className = 'nav-search-empty';
      li.textContent = 'No guides match.';
      list.append(li);
    }
    found.forEach((g) => {
      const li = document.createElement('li');
      li.className = 'nav-search-item';
      li.setAttribute('role', 'option');
      li.dataset.href = g.path;
      const a = document.createElement('a');
      a.href = g.path;
      a.className = 'nav-search-link';
      const t = document.createElement('strong');
      t.textContent = g.title;
      const d = document.createElement('span');
      d.textContent = g.category || '';
      a.append(t, d);
      li.append(a);
      list.append(li);
    });
    list.hidden = false;
    input.setAttribute('aria-expanded', 'true');
    active = -1;
  };

  input.addEventListener('input', render);
  input.addEventListener('focus', () => { if (input.value.trim()) render(); });
  input.addEventListener('keydown', (e) => {
    const n = list.querySelectorAll('li[data-href]').length;
    if (e.key === 'ArrowDown' && n) { e.preventDefault(); setActive((active + 1) % n); }
    if (e.key === 'ArrowUp' && n) { e.preventDefault(); setActive((active - 1 + n) % n); }
    if (e.key === 'Escape') { e.stopPropagation(); close(); input.blur(); }
    if (e.key === 'Enter' && active >= 0) {
      e.preventDefault();
      window.location.href = list.querySelectorAll('li[data-href]')[active].dataset.href;
    }
  });
  document.addEventListener('click', (e) => { if (!wrap.contains(e.target)) close(); });
  wrap.addEventListener('submit', (e) => {
    if (!input.value.trim()) e.preventDefault();
  });
}
