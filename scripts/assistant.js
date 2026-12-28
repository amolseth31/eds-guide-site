import fetchGuides from './guides.js';
import { getLocale, localePath, t } from './i18n.js';

const STOP = new Set(('a an the and or of to in on for with is are was be do does how what why when where which who can '
  + 'i my me we you your it this that these those from by at as if not no any about into use using get make need want '
  + 'should would could there their its please tell show give add create new another second guide').split(' '));

const stem = (w) => (w.length > 4 ? w.replace(/(ing|ed|es|s)$/, '') : w);

/**
 * Splits text into search words. Latin words are lower-cased and lightly stemmed.
 * Chinese text is split into single characters and pairs.
 * @param {string} text text to split
 * @returns {string[]} words
 */
export function tokens(text) {
  const out = [];
  const words = (text || '').toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g, '')
    .match(/[\p{L}\p{N}]+/gu) || [];
  words.forEach((w) => {
    if (/\p{Script=Han}/u.test(w)) {
      const chars = [...w];
      out.push(...chars);
      for (let i = 0; i < chars.length - 1; i += 1) out.push(chars[i] + chars[i + 1]);
    } else if (w.length > 1 && !STOP.has(w)) {
      out.push(stem(w));
    }
  });
  return out;
}

const clean = (s) => s.replace(/\s+/g, ' ').trim();

let docsPromise;
/** Guide pages plus FAQ and glossary for the current language. */
export function loadDocs() {
  if (!docsPromise) {
    docsPromise = (async () => {
      const guides = await fetchGuides();
      const extra = ['/faq', '/glossary'].map((p) => ({
        path: localePath(p),
        title: p.slice(1).toUpperCase(),
        description: '',
        tags: '',
        extra: true,
      }));
      return [...guides, ...extra].map((d) => ({
        ...d,
        key: d.path.replace(/\/$/, ''),
        tTitle: new Set(tokens(d.title)),
        tTags: new Set(tokens(d.tags)),
        tDesc: new Set(tokens(d.description)),
        tPath: new Set(tokens(d.path.replace(/[-/]/g, ' '))),
      }));
    })();
  }
  return docsPromise;
}

/**
 * Ranks pages by how well their title, tags, description and path match.
 * @param {string} query the question
 * @param {Object[]} docs pages
 * @returns {Object[]} pages with score and matched words, best first
 */
export function rankDocs(query, docs) {
  const q = [...new Set(tokens(query))];
  return docs.map((d) => {
    const hits = [];
    let score = 0;
    q.forEach((w) => {
      let s = 0;
      if (d.tTitle.has(w)) s += 4;
      if (d.tTags.has(w)) s += 3;
      if (d.tPath.has(w)) s += 3;
      if (d.tDesc.has(w)) s += 2;
      if (s) hits.push(w);
      score += s;
    });
    return { ...d, score, hits };
  }).sort((a, b) => b.score - a.score);
}

const chunkCache = new Map();

function chunkify(doc, d) {
  const chunks = [];
  let heading = d.title;
  const skip = (el) => el.closest('pre, tr, li') && !el.matches('pre, tr, li');
  doc.body.querySelectorAll('h1, h2, h3, h4, p, li, pre, tr, div').forEach((el) => {
    if (skip(el)) return;
    if (el.matches('div') && el.querySelector('div, p, ul, ol, pre, table, h1, h2, h3, h4')) return;
    if (el.matches('li') && el.querySelector('ul, ol')) return;
    const text = clean(el.matches('tr')
      ? [...el.children].map((c) => c.textContent).join(' | ') : el.textContent);
    if (!text) return;
    if (el.matches('h1, h2, h3, h4')) {
      heading = text;
    } else if (text.length < 140 && text.endsWith('?')) {
      heading = text;
    } else if (el.matches('pre')) {
      chunks.push({
        heading, text: el.textContent.trim().slice(0, 700), code: true, path: d.key, title: d.title,
      });
    } else if (text.length > 24) {
      chunks.push({
        heading, text, path: d.key, title: d.title,
      });
    }
  });
  return chunks;
}

async function chunksFor(d) {
  if (chunkCache.has(d.key)) return chunkCache.get(d.key);
  let chunks = [];
  try {
    const resp = await fetch(`${d.key}.plain.html`);
    if (resp.ok) chunks = chunkify(new DOMParser().parseFromString(await resp.text(), 'text/html'), d);
  } catch (e) { /* page unreachable: no chunks */ }
  chunkCache.set(d.key, chunks);
  return chunks;
}

function bestSentences(text, q, max = 340) {
  if (text.length <= max) return text;
  const sentences = text.split(/(?<=[.!?。])\s+/);
  let best = 0;
  let bestScore = -1;
  sentences.forEach((s, i) => {
    const st = new Set(tokens(s));
    const sc = q.filter((w) => st.has(w)).length;
    if (sc > bestScore) { bestScore = sc; best = i; }
  });
  let out = sentences[best];
  if (out.length < max / 2 && sentences[best + 1]) out += ` ${sentences[best + 1]}`;
  return out.length > max ? `${out.slice(0, max - 1)}…` : out;
}

const currentKey = () => window.location.pathname.replace(/\/$/, '').replace(/\.html$/, '');

/**
 * Answers a question from the guides. Nothing is generated: every answer is
 * text taken from a guide page, with a link back to it.
 * @param {string} question the question
 * @returns {Promise<{items: Object[], pages: Object[]}>} excerpts and related pages
 */
export async function answer(question) {
  const docs = await loadDocs();
  const ranked = rankDocs(question, docs);
  const here = docs.find((d) => d.key === currentKey());
  const pick = new Map();
  ranked.slice(0, 4).forEach((d) => pick.set(d.key, d));
  if (here) pick.set(here.key, here);
  docs.filter((d) => d.extra && d.key.endsWith('/faq')).forEach((d) => pick.set(d.key, d));
  const all = (await Promise.all([...pick.values()].map(chunksFor))).flat();
  const q = [...new Set(tokens(question))];
  if (!q.length || !all.length) {
    return { items: [], pages: ranked.filter((d) => d.score).slice(0, 3) };
  }

  const df = new Map();
  const sets = all.map((c) => {
    const s = new Set(tokens(`${c.heading} ${c.text}`));
    s.forEach((w) => df.set(w, (df.get(w) || 0) + 1));
    return s;
  });
  const wt = (w) => Math.log(1 + all.length / (1 + (df.get(w) || 0)));
  const total = q.reduce((n, w) => n + wt(w) * 2.5, 0);
  const scored = all.map((c, i) => {
    const head = new Set(tokens(c.heading));
    let s = 0;
    q.forEach((w) => {
      if (sets[i].has(w)) s += wt(w);
      if (head.has(w)) s += wt(w) * 1.5;
    });
    if (here && c.path === here.key) s *= 1.15;
    return { ...c, score: s / total };
  }).filter((c) => c.score >= 0.3).sort((a, b) => b.score - a.score);

  const items = [];
  const seen = new Set();
  scored.forEach((c) => {
    const id = `${c.path}|${c.heading}`;
    if (items.length >= 3 || seen.has(id) || c.score < scored[0].score * 0.55) return;
    seen.add(id);
    items.push({ ...c, text: c.code ? c.text : bestSentences(c.text, q) });
  });
  const pages = ranked.filter((d) => d.score && !items.some((i) => i.path === d.key)).slice(0, 3);
  return { items, pages };
}

/** A short summary of the open page, built from its own headings and first sentences. */
export function summarizePage() {
  const main = document.querySelector('main');
  if (!main) return null;
  const first = (el) => {
    const s = clean(el.textContent).split(/(?<=[.!?。])\s+/)[0];
    return s.length > 170 ? `${s.slice(0, 169)}…` : s;
  };
  const title = clean(document.querySelector('main h1, .article-header h1')?.textContent
    || document.title);
  const lead = [...main.querySelectorAll('p')].find((p) => clean(p.textContent).length > 60
    && !p.closest('.article-header, .callout, .toc, header'));
  const points = [];
  main.querySelectorAll('h2').forEach((h) => {
    if (points.length >= 6 || h.closest('.toc, .related')) return;
    let n = h.nextElementSibling;
    while (n && !n.matches('p, ul, ol, .callout, .steps')) n = n.nextElementSibling;
    points.push({ heading: clean(h.textContent), text: n ? first(n) : '' });
  });
  const minutes = Math.max(1, Math.round(clean(main.textContent).split(' ').length / 200));
  return {
    title, lead: lead ? first(lead) : '', points, minutes,
  };
}

/** Example questions for the chat. Uses the current language. */
export const starterQuestions = () => [t('aiQ1'), t('aiQ2'), t('aiQ3'), t('aiQ4')];
export { getLocale };
