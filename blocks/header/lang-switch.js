import { getMetadata } from '../../scripts/aem.js';
import {
  LOCALES, DEFAULT_LOCALE, getLocale, localePath, stripLocale, t,
} from '../../scripts/i18n.js';

/**
 * Adds a language switcher to the nav. A language links to the same page when the page
 * lists it in its `translations` metadata, otherwise to that language's home page.
 * @param {Element} nav the nav element
 */
export default function addLangSwitch(nav) {
  let tools = nav.querySelector('.nav-tools');
  if (!tools) {
    tools = document.createElement('div');
    tools.className = 'nav-tools';
    nav.append(tools);
  }
  const current = getLocale();
  const here = stripLocale(window.location.pathname);
  const translated = (getMetadata('translations') || '').split(',').map((c) => c.trim());

  const wrap = document.createElement('div');
  wrap.className = 'nav-lang';
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'nav-lang-btn';
  button.setAttribute('aria-haspopup', 'true');
  button.setAttribute('aria-expanded', 'false');
  button.setAttribute('aria-label', t('language'));
  button.innerHTML = `<svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="8" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M2 10h16M10 2c-3 3-3 13 0 16M10 2c3 3 3 13 0 16" fill="none" stroke="currentColor" stroke-width="1.6"/></svg><span>${LOCALES[current].short}</span>`;
  const menu = document.createElement('ul');
  menu.hidden = true;
  menu.className = 'nav-lang-menu';
  Object.entries(LOCALES).forEach(([code, info]) => {
    const li = document.createElement('li');
    li.className = 'nav-lang-item';
    const a = document.createElement('a');
    const sameLang = code === current;
    const hasPage = code === DEFAULT_LOCALE || translated.includes(code);
    a.href = hasPage ? localePath(here, code) : localePath('/', code);
    a.className = 'nav-lang-link';
    a.lang = info.lang;
    a.hreflang = info.lang;
    a.textContent = info.label;
    if (sameLang) a.setAttribute('aria-current', 'true');
    li.append(a);
    menu.append(li);
  });
  const close = () => { menu.hidden = true; button.setAttribute('aria-expanded', 'false'); };
  button.addEventListener('click', () => {
    menu.hidden = !menu.hidden;
    button.setAttribute('aria-expanded', String(!menu.hidden));
  });
  document.addEventListener('click', (e) => { if (!wrap.contains(e.target)) close(); });
  wrap.addEventListener('keydown', (e) => { if (e.key === 'Escape') { close(); button.focus(); } });
  wrap.append(button, menu);
  tools.prepend(wrap);
}
