import { getTheme, setTheme } from '../../scripts/theme.js';
import { t } from '../../scripts/i18n.js';

const SUN = '<svg class="icon-sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M12 2.5v2.4M12 19.1v2.4M2.5 12h2.4M19.1 12h2.4M5.3 5.3l1.7 1.7M17 17l1.7 1.7M5.3 18.7L7 17M17 7l1.7-1.7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>';
const MOON = '<svg class="icon-moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>';

/**
 * Adds a light / dark switch to the nav tools.
 * @param {Element} nav the nav element
 */
export default function addThemeToggle(nav) {
  let tools = nav.querySelector('.nav-tools');
  if (!tools) {
    tools = document.createElement('div');
    tools.className = 'nav-tools';
    nav.append(tools);
  }
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'nav-theme';
  button.innerHTML = SUN + MOON;
  const sync = () => {
    const dark = getTheme() === 'dark';
    button.setAttribute('aria-pressed', String(dark));
    button.setAttribute('aria-label', t(dark ? 'themeToLight' : 'themeToDark'));
    button.title = button.getAttribute('aria-label');
  };
  button.addEventListener('click', () => setTheme(getTheme() === 'dark' ? 'light' : 'dark'));
  document.addEventListener('themechange', sync);
  sync();
  tools.prepend(button);
}
