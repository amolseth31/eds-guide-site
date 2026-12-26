/**
 * Searchable, filterable list of links. Row: category | title | url | description.
 * @param {Element} block the block
 */
export default function decorate(block) {
  const items = [...block.children].map((row) => {
    const [cat, title, link, desc] = [...row.children];
    const a = link.querySelector('a');
    return {
      cat: cat.textContent.trim(),
      title: title.textContent.trim(),
      url: a ? a.href : link.textContent.trim(),
      desc: desc ? desc.textContent.trim() : '',
    };
  });
  block.textContent = '';
  let query = '';
  let category = '';

  const bar = document.createElement('div');
  bar.className = 'link-hub-bar';
  const input = document.createElement('input');
  input.type = 'search';
  input.placeholder = 'Search the official docs...';
  input.setAttribute('aria-label', 'Search the official docs');
  const chips = document.createElement('div');
  chips.className = 'link-hub-chips';
  const count = document.createElement('p');
  count.className = 'link-hub-count';
  const grid = document.createElement('ul');
  grid.className = 'link-hub-grid';

  const render = () => {
    const shown = items.filter((i) => (!category || i.cat === category)
      && `${i.title} ${i.desc} ${i.cat}`.toLowerCase().includes(query));
    grid.replaceChildren(...shown.map((i) => {
      const li = document.createElement('li');
      const a = document.createElement('a');
      a.href = i.url;
      a.target = '_blank';
      a.rel = 'noopener';
      const pill = document.createElement('span');
      pill.className = 'link-hub-pill';
      pill.textContent = i.cat;
      const t = document.createElement('strong');
      t.textContent = i.title;
      const d = document.createElement('span');
      d.className = 'link-hub-desc';
      d.textContent = i.desc;
      const host = document.createElement('em');
      host.textContent = new URL(i.url).host + new URL(i.url).pathname.replace(/\/$/, '');
      a.append(pill, t, d, host);
      li.append(a);
      return li;
    }));
    count.textContent = `${shown.length} of ${items.length} links`;
  };

  ['All', ...new Set(items.map((i) => i.cat))].forEach((name) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.textContent = name;
    b.setAttribute('aria-pressed', name === 'All' ? 'true' : 'false');
    b.addEventListener('click', () => {
      category = name === 'All' ? '' : name;
      chips.querySelectorAll('button').forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
      render();
    });
    chips.append(b);
  });
  input.addEventListener('input', () => { query = input.value.trim().toLowerCase(); render(); });
  bar.append(input, chips);
  block.append(bar, count, grid);
  render();
}
