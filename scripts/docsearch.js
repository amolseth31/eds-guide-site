import tokens from './assistant-text.js';

const ORIGIN = 'https://www.aem.live';
let dataPromise;

function load() {
  if (!dataPromise) {
    dataPromise = fetch(`${window.hlx.codeBasePath}/data/aem-docs.json`)
      .then((r) => (r.ok ? r.json() : { pages: [] }))
      .then((j) => {
        const rows = [];
        (j.pages || []).forEach((p) => {
          (p.sections || []).forEach(([heading, text]) => {
            rows.push({
              heading,
              text,
              title: p.title,
              path: p.path,
              set: new Set(tokens(`${heading} ${text}`)),
              head: new Set(tokens(`${heading} ${p.title} ${p.path.replace(/[-/]/g, ' ')}`)),
            });
          });
        });
        return rows;
      })
      .catch(() => []);
  }
  return dataPromise;
}

/**
 * Searches the downloaded official AEM documentation (data/aem-docs.json).
 * @param {string} question the question
 * @returns {Promise<{items: Object[], pages: Object[]}>} best passages and pages
 */
export default async function searchOfficial(question) {
  const rows = await load();
  const q = [...new Set(tokens(question))];
  if (!rows.length || !q.length) return { items: [], pages: [] };
  const df = new Map();
  rows.forEach((r) => r.set.forEach((w) => df.set(w, (df.get(w) || 0) + 1)));
  const wt = (w) => Math.log(1 + rows.length / (1 + (df.get(w) || 0)));
  const total = q.reduce((n, w) => n + wt(w) * 2.5, 0);
  const scored = rows.map((r) => {
    let s = 0;
    q.forEach((w) => {
      if (r.set.has(w)) s += wt(w);
      if (r.head.has(w)) s += wt(w) * 1.5;
    });
    return { ...r, score: s / total };
  }).filter((r) => r.score >= 0.3).sort((a, b) => b.score - a.score);
  if (!scored.length) return { items: [], pages: [] };
  const items = [];
  const seen = new Set();
  scored.forEach((r) => {
    const id = `${r.path}|${r.heading}`;
    if (items.length >= 2 || seen.has(id) || r.score < scored[0].score * 0.6) return;
    seen.add(id);
    items.push({
      heading: r.heading, text: r.text, title: r.title, url: `${ORIGIN}${r.path}`,
    });
  });
  const pages = [];
  scored.forEach((r) => {
    if (pages.length < 3 && !pages.some((p) => p.url === `${ORIGIN}${r.path}`)) {
      pages.push({ title: r.title, url: `${ORIGIN}${r.path}` });
    }
  });
  return { items, pages };
}
