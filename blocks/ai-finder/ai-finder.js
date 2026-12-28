import { loadDocs, rankDocs, tokens } from '../../scripts/assistant.js';
import { t } from '../../scripts/i18n.js';
import { openAssistant } from '../../scripts/ui.js';

function el(tag, cls, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
}

function render(out, question, ranked) {
  out.replaceChildren();
  const top = ranked.filter((d) => d.score && !d.extra).slice(0, 3);
  if (!top.length) {
    out.append(el('p', 'ai-finder-none', t('aiFindNone')));
  } else {
    const ul = el('ul', 'ai-finder-list');
    top.forEach((d) => {
      const li = el('li');
      const a = el('a');
      a.href = d.path;
      a.append(el('strong', '', d.title), el('span', '', d.description || ''));
      const why = [...new Set(d.hits)].join(', ');
      if (why) a.append(el('em', '', t('aiFindWhy', { words: why })));
      li.append(a);
      ul.append(li);
    });
    out.append(ul);
  }
  const ask = el('button', 'ai-finder-ask', `✦ ${t('aiFindAsk')}`);
  ask.type = 'button';
  ask.addEventListener('click', () => openAssistant({ question }));
  out.append(ask);
}

/**
 * Guide finder: type a goal, get the three best guides.
 * @param {Element} block the block
 */
export default function decorate(block) {
  block.replaceChildren();
  const form = el('form', 'ai-finder-form');
  const input = el('input');
  input.type = 'text';
  input.placeholder = t('aiFindPlaceholder');
  input.setAttribute('aria-label', t('aiFindTitle'));
  const btn = el('button', '', t('aiFindBtn'));
  btn.type = 'submit';
  form.append(input, btn);
  const out = el('div', 'ai-finder-out');
  out.setAttribute('aria-live', 'polite');
  const chips = el('div', 'ai-finder-chips');
  [t('aiQ1'), t('aiQ2'), t('aiQ3')].forEach((q) => {
    const c = el('button', '', q);
    c.type = 'button';
    c.addEventListener('click', () => { input.value = q; form.requestSubmit(); });
    chips.append(c);
  });
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const q = input.value.trim();
    if (!tokens(q).length) return;
    render(out, q, rankDocs(q, await loadDocs()));
  });
  block.append(form, chips, out);
}
