async function fetchIndex(indexUrl) {
  try {
    const resp = await fetch(indexUrl);
    if (!resp.ok) return [];
    const json = await resp.json();
    return json.data || [];
  } catch (e) {
    return [];
  }
}

function renderResults(container, results, query) {
  container.replaceChildren();
  if (!query) return;
  if (!results.length) {
    const p = document.createElement('p');
    p.className = 'search-no-results';
    p.textContent = `No results found for "${query}".`;
    container.append(p);
    return;
  }
  const ul = document.createElement('ul');
  ul.className = 'search-results-list';
  results.forEach((item) => {
    const li = document.createElement('li');
    const a = document.createElement('a');
    a.href = item.path;
    const h3 = document.createElement('h3');
    h3.textContent = item.title || item.path;
    const p = document.createElement('p');
    p.textContent = item.description || '';
    a.append(h3, p);
    li.append(a);
    ul.append(li);
  });
  container.append(ul);
}

export default function decorate(block) {
  const indexUrl = block.querySelector('a')?.getAttribute('href') || '/query-index.json';
  block.innerHTML = `
    <div class="search-box">
      <input type="search" placeholder="Search the guides..." aria-label="Search" />
    </div>
    <div class="search-results" aria-live="polite"></div>`;
  const input = block.querySelector('input');
  const container = block.querySelector('.search-results');
  let indexData = null;
  input.addEventListener('input', async (e) => {
    const q = e.target.value.trim().toLowerCase();
    if (!indexData) indexData = await fetchIndex(indexUrl); // lazy-load on first keystroke
    const matches = indexData.filter((entry) => `${entry.title} ${entry.description} ${entry.tags}`.toLowerCase().includes(q));
    renderResults(container, matches, q);
  });
}
