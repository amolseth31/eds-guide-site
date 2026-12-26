import {
  getLocale, DEFAULT_LOCALE, stripLocale, categoryName,
} from './i18n.js';

async function fetchIndex(url) {
  try {
    const resp = await fetch(url);
    if (!resp.ok) return [];
    return (await resp.json()).data || [];
  } catch (e) {
    return [];
  }
}

/**
 * Guides for the current language. Guides that are not translated yet fall back to English
 * and are flagged with `fallback: true`.
 * @returns {Promise<Object[]>} guide index entries sorted by order
 */
export default async function fetchGuides() {
  const loc = getLocale();
  const english = (await fetchIndex('/query-index.json?limit=500'))
    .filter((e) => e.template === 'guide' && getLocale(e.path) === DEFAULT_LOCALE);
  let list = english;
  if (loc !== DEFAULT_LOCALE) {
    const local = new Map((await fetchIndex(`/${loc}/query-index.json?limit=500`))
      .filter((e) => e.template === 'guide')
      .map((e) => [stripLocale(e.path), e]));
    list = english.map((g) => (local.has(g.path)
      ? { ...local.get(g.path), order: g.order, category: local.get(g.path).category || g.category }
      : { ...g, fallback: true }));
  }
  list = list.map((g) => ({ ...g, category: categoryName(g.category) }));
  return list.sort((a, b) => (parseInt(a.order, 10) || 999) - (parseInt(b.order, 10) || 999));
}
