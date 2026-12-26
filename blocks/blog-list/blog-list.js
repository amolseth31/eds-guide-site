import { readBlockConfig } from '../../scripts/aem.js';

async function fetchGuides() {
  try {
    const resp = await fetch('/query-index.json?limit=500');
    if (!resp.ok) return [];
    const json = await resp.json();
    return (json.data || []).filter((e) => e.template === 'guide');
  } catch (e) {
    return [];
  }
}

function imagePath(src) {
  try { return new URL(src, window.location).pathname; } catch (e) { return ''; }
}

function card(entry) {
  const li = document.createElement('li');
  const a = document.createElement('a');
  a.href = entry.path;
  const img = imagePath(entry.image);
  if (img && !img.endsWith('default-meta-image.png')) {
    const pic = document.createElement('img');
    pic.src = img;
    pic.alt = '';
    pic.loading = 'lazy';
    a.append(pic);
  }
  const body = document.createElement('div');
  body.className = 'blog-list-body';
  if (entry.category) {
    const pill = document.createElement('span');
    pill.className = 'blog-list-pill';
    pill.textContent = entry.category;
    body.append(pill);
  }
  const h3 = document.createElement('h3');
  h3.textContent = entry.title;
  const p = document.createElement('p');
  p.textContent = entry.description;
  body.append(h3, p);
  a.append(body);
  li.append(a);
  return li;
}

export default async function decorate(block) {
  const cfg = readBlockConfig(block);
  const limit = parseInt(cfg.limit, 10) || 100;
  const showFilters = cfg.filters !== 'no';
  const related = cfg.related === 'yes';
  block.textContent = '';

  let guides = await fetchGuides();
  const here = window.location.pathname.replace(/\/$/, '');
  guides = guides.filter((g) => g.path.replace(/\/$/, '') !== here);
  guides.sort((a, b) => (parseInt(a.order, 10) || 999) - (parseInt(b.order, 10) || 999));
  if (!guides.length) return;

  const ul = document.createElement('ul');
  ul.className = 'blog-list-grid';
  let query = (new URLSearchParams(window.location.search).get('q') || '').trim().toLowerCase();
  let cat = '';

  const render = () => {
    const shown = guides.filter((g) => (!cat || g.category === cat)
      && `${g.title} ${g.description} ${g.tags}`.toLowerCase().includes(query)).slice(0, limit);
    ul.replaceChildren(...shown.map(card));
    if (!shown.length) {
      const li = document.createElement('li');
      li.className = 'blog-list-empty';
      li.textContent = 'No guides match.';
      ul.append(li);
    }
  };

  if (showFilters && !related) {
    const bar = document.createElement('div');
    bar.className = 'blog-list-bar';
    const input = document.createElement('input');
    input.type = 'search';
    input.placeholder = 'Search the guides...';
    input.setAttribute('aria-label', 'Search guides');
    input.value = query;
    input.addEventListener('input', () => { query = input.value.trim().toLowerCase(); render(); });
    const chips = document.createElement('div');
    chips.className = 'blog-list-chips';
    ['All', ...new Set(guides.map((g) => g.category).filter(Boolean))].forEach((name) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.textContent = name;
      b.setAttribute('aria-pressed', name === 'All' ? 'true' : 'false');
      b.addEventListener('click', () => {
        cat = name === 'All' ? '' : name;
        chips.querySelectorAll('button').forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
        render();
      });
      chips.append(b);
    });
    bar.append(input, chips);
    block.append(bar);
  }
  block.append(ul);
  render();
}
