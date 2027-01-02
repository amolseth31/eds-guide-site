import fetchGuides from './guides.js';
import { getLocale, localePath, t } from './i18n.js';
import tokens from './assistant-text.js';
// eslint-disable-next-line import/no-unresolved
import searchOfficial from './docsearch.js?v=20270102';
// eslint-disable-next-line import/no-unresolved
import matchPlaybooks from './playbooks.js?v=20270102';

export { tokens };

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
  const skip = (el) => (el.closest('pre, tr, li') && !el.matches('pre, tr, li'))
    || (el.closest('ol, .steps') && !el.matches('ol, .steps'));
  doc.body.querySelectorAll('h1, h2, h3, h4, p, li, pre, tr, div, ol').forEach((el) => {
    if (skip(el)) return;
    if (el.matches('ol, div.steps')) {
      const rows = el.matches('ol') ? [...el.children] : [...el.querySelectorAll(':scope > div')];
      const list = rows.map((r) => clean(r.textContent)).filter(Boolean);
      if (list.length > 1) {
        chunks.push({
          heading, steps: list, text: list.join(' '), path: d.key, title: d.title,
        });
      }
      return;
    }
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

/** True when two words differ by one letter added, dropped, changed or swapped. */
function near(a, b) {
  if (Math.abs(a.length - b.length) > 1) return false;
  let i = 0;
  while (i < a.length && a[i] === b[i]) i += 1;
  if (a.length === b.length) {
    const swapped = a[i] === b[i + 1] && a[i + 1] === b[i] && a.slice(i + 2) === b.slice(i + 2);
    return swapped || a.slice(i + 1) === b.slice(i + 1);
  }
  const [long, short] = a.length > b.length ? [a, b] : [b, a];
  return long.slice(i + 1) === short.slice(i);
}

/** Fixes small typos in the question using words that appear in the guides. */
export function fixTypos(question, docs) {
  const vocab = new Set();
  docs.forEach((d) => [d.tTitle, d.tTags, d.tPath, d.tDesc]
    .forEach((set) => set.forEach((w) => vocab.add(w))));
  let changed = false;
  const fixed = question.replace(/[A-Za-z]{5,}/g, (word) => {
    const w = tokens(word)[0];
    if (!w || vocab.has(w)) return word;
    const hit = [...vocab].find((v) => v.length >= 4 && /^[a-z]+$/.test(v) && near(w, v));
    if (!hit) return word;
    changed = true;
    return hit;
  });
  return { text: fixed, changed };
}

/** Questions that ask how to make or set something up get step-by-step answers first. */
const GENERIC = new Set(['how', 'create', 'make', 'add', 'build', 'set', 'setup', 'step', 'steps', 'eds', 'guide', 'page', 'pages',
  'edge', 'delivery', 'service', 'services', 'aem', 'use', 'using', 'want', 'need', 'configure', 'new', 'work', 'site']);
const TASK = /\b(how|create|creating|build|building|make|add|set ?up|setup|configure|configuring|configuration|install|implement|write|steps?|template|enable)\b|如何|怎么|创建|配置|wie |erstellen|einrichten/i;

const currentKey = () => window.location.pathname.replace(/\/$/, '').replace(/\.html$/, '');

/**
 * Answers a question from the guides. Nothing is generated: every answer is
 * text taken from a guide page, with a link back to it.
 * @param {string} question the question
 * @returns {Promise<{items: Object[], pages: Object[]}>} excerpts and related pages
 */
async function searchAnswer(original) {
  const docs = await loadDocs();
  const fix = fixTypos(original, docs);
  const question = fix.text;
  const ranked = rankDocs(question, docs);
  const here = docs.find((d) => d.key === currentKey());
  const pick = new Map();
  ranked.slice(0, 4).forEach((d) => pick.set(d.key, d));
  if (here) pick.set(here.key, here);
  docs.filter((d) => d.extra && d.key.endsWith('/faq')).forEach((d) => pick.set(d.key, d));
  const all = (await Promise.all([...pick.values()].map(chunksFor))).flat();
  const q = [...new Set(tokens(question))];
  const task = TASK.test(question);
  if (!q.length || !all.length) {
    return {
      items: [],
      task,
      pages: ranked.filter((d) => d.score).slice(0, 3),
      official: await searchOfficial(question),
      corrected: fix.changed ? question : '',
    };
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
    if (task && c.steps) s *= 1.35;
    if (task && c.code) s *= 1.1;
    return { ...c, score: s / total };
  }).filter((c) => c.score >= 0.3).sort((a, b) => b.score - a.score);

  if (task && scored.length) {
    const sections = new Map();
    all.forEach((c) => {
      const k = `${c.path}|${c.heading}`;
      if (!sections.has(k)) sections.set(k, []);
      sections.get(k).push(c);
    });
    const best = new Map();
    scored.forEach((c) => {
      const k = `${c.path}|${c.heading}`;
      if (!best.has(k)) best.set(k, c.score);
    });
    const paths = new Set();
    const top = [...best.entries()].filter(([k, sc]) => {
      const path = k.split('|')[0];
      if (sc < scored[0].score * 0.45 || paths.has(path)) return false;
      paths.add(path);
      return true;
    }).slice(0, 3);
    const items = top.map(([k]) => {
      const group = sections.get(k);
      const steps = [];
      const codes = [];
      group.forEach((c) => {
        if (c.steps) steps.push(...c.steps);
        else if (c.code) codes.push(c.text);
        else steps.push(c.text);
      });
      return {
        heading: group[0].heading,
        steps: steps.slice(0, 40),
        codes: codes.slice(0, 2),
        path: group[0].path,
        title: group[0].title,
      };
    });
    const pages = ranked.filter((d) => d.score && !items.some((i) => i.path === d.key)).slice(0, 3);
    const key = q.filter((w) => !GENERIC.has(w));
    const loose = key.length > 0 && !items.some((i) => tokens(`${i.heading} ${i.title}`).some((w) => key.includes(w)));
    return {
      items, pages, task, loose, official: await searchOfficial(question), corrected: fix.changed ? question : '',
    };
  }

  const items = [];
  const seen = new Set();
  scored.forEach((c) => {
    const id = `${c.path}|${c.heading}`;
    if (items.length >= 3 || seen.has(id) || c.score < scored[0].score * 0.55) return;
    seen.add(id);
    items.push({ ...c, text: c.code || c.steps ? c.text : bestSentences(c.text, q) });
  });
  const pages = ranked.filter((d) => d.score && !items.some((i) => i.path === d.key)).slice(0, 3);
  return {
    items, pages, task, official: await searchOfficial(question), corrected: fix.changed ? question : '',
  };
}

/**
 * Answers a question: a matching playbook first, then the guides and official docs.
 * @param {string} original the question
 * @returns {Promise<Object>} playbooks, excerpts, related pages and official passages
 */
export async function answer(original) {
  const books = await matchPlaybooks(original);
  const specific = books.filter((b) => !b.generic);
  if (specific.length) {
    return {
      playbooks: specific.slice(0, 3),
      items: [],
      pages: [],
      official: { items: [], pages: specific[0].docs.map((d) => ({ title: d.title, url: d.url })) },
      task: true,
      corrected: '',
    };
  }
  const res = await searchAnswer(original);
  return books.length ? { ...res, playbooks: books.slice(0, 1) } : res;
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
