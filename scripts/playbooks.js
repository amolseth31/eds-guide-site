import { localePath } from './i18n.js';

let dataPromise;

/** Loads the hand-written how-to and fix playbooks that ship with the site. */
function load() {
  if (!dataPromise) {
    dataPromise = (async () => {
      try {
        const r = await fetch(`${window.hlx.codeBasePath}/data/playbooks.json?v=20270102`);
        const data = r.ok ? await r.json() : {};
        return (data.playbooks || []).map((p) => ({
          ...p,
          tests: p.when.map((g) => new RegExp(`(^|[^a-z0-9])(${g.join('|')})(?![a-z0-9])`, 'i')),
          veto: p.not ? new RegExp(p.not, 'i') : null,
        }));
      } catch (e) {
        return [];
      }
    })();
  }
  return dataPromise;
}

/**
 * Finds the playbooks that fit a question. Every group of words must match, so a
 * page about "metadata" does not answer a question about creating pages.
 * @param {string} question the question
 * @returns {Promise<Object[]>} matching playbooks, most specific first
 */
export default async function matchPlaybooks(question) {
  const all = await load();
  const text = ` ${question.toLowerCase()} `;
  return all
    .filter((p) => p.tests.every((re) => re.test(text)) && !(p.veto && p.veto.test(text)))
    .map((p) => ({
      ...p,
      score: p.tests.length * 10 + (p.generic ? 0 : 5),
      guides: (p.guides || []).map((g) => ({ ...g, path: localePath(g.path) })),
    }))
    .sort((a, b) => b.score - a.score);
}
