import tokens from './assistant-text.js';

const ORIGIN = 'https://www.aem.live';
let dataPromise;

async function json(name) {
  try {
    const r = await fetch(`${window.hlx.codeBasePath}/data/${name}?v=20270102`);
    return r.ok ? await r.json() : {};
  } catch (e) {
    return {};
  }
}

const urlOf = (path) => (path.startsWith('http') ? path : `${ORIGIN}${path}`);

/**
 * Loads two files that were saved ahead of time. Adobe's site does not allow other sites to read
 * it from the browser, so nothing is fetched from aem.live while the visitor chats.
 * - aem-docs-map.json: a short list of official pages with keywords (always there).
 * - aem-docs.json: the page text, written by tools/fetch-aem-docs.mjs (optional).
 */
function load() {
  if (!dataPromise) {
    dataPromise = (async () => {
      const [map, docs] = await Promise.all([json('aem-docs-map.json'), json('aem-docs.json')]);
      const rows = [];
      (docs.pages || []).forEach((p) => {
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
      const known = (map.pages || []).map((p) => ({
        ...p,
        head: new Set(tokens(`${p.title} ${p.kw} ${p.path.replace(/[-/.:]/g, ' ')}`)),
      }));
      return { rows, known };
    })();
  }
  return dataPromise;
}

/** Official pages from the short list, matched on title and keywords. */
function matchKnown(known, q) {
  return known.map((p) => {
    const hit = q.filter((w) => p.head.has(w));
    return { ...p, hit: hit.length };
  }).filter((p) => p.hit).sort((a, b) => b.hit - a.hit);
}

/**
 * Searches the official AEM documentation that was saved with the site.
 * @param {string} question the question
 * @returns {Promise<{items: Object[], pages: Object[]}>} best passages and pages
 */
export default async function searchOfficial(question) {
  const { rows, known } = await load();
  const q = [...new Set(tokens(question))];
  if (!q.length) return { items: [], pages: [] };
  const pages = [];
  const addPage = (title, url) => {
    if (pages.length < 3 && !pages.some((p) => p.url === url)) pages.push({ title, url });
  };

  const items = [];
  if (rows.length) {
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
    const seen = new Set();
    scored.forEach((r) => {
      const id = `${r.path}|${r.heading}`;
      if (items.length >= 2 || seen.has(id) || r.score < scored[0].score * 0.6) return;
      seen.add(id);
      items.push({
        heading: r.heading, text: r.text, title: r.title, url: urlOf(r.path),
      });
    });
    scored.forEach((r) => addPage(r.title, urlOf(r.path)));
  }
  items.forEach((i) => addPage(i.title, i.url));
  matchKnown(known, q).forEach((p) => addPage(p.title, urlOf(p.path)));
  return { items, pages };
}
