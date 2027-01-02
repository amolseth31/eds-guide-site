import { t } from './i18n.js';
import { playWhenAllowed } from './sound.js';

const calmMotion = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;

/** Tags the first title section (not a hero or article header) so it gets the animated banner. */
function tagPageHero(main) {
  const sections = [...main.querySelectorAll(':scope > .section')].slice(0, 3);
  const target = sections.find((s) => s.querySelector('h1')
    && !s.matches('.hero, .article-header-container'));
  if (target) target.classList.add('page-hero');
}

/** Fades content in as it scrolls into view. Skipped for reduced motion. */
function initReveal(main) {
  if (calmMotion() || !('IntersectionObserver' in window)) return;
  const sections = [...main.querySelectorAll(':scope > .section')].slice(1);
  const items = [];
  sections.forEach((section) => {
    [...section.querySelectorAll(':scope > div > *')].forEach((el, i) => {
      el.classList.add('reveal');
      el.style.setProperty('--i', Math.min(i, 4));
      items.push(el);
    });
  });
  if (!items.length) return;
  document.documentElement.classList.add('reveal-ready');
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => {
      if (e.isIntersecting) {
        e.target.classList.add('in');
        io.unobserve(e.target);
      }
    });
  }, { rootMargin: '0px 0px -8% 0px', threshold: 0.05 });
  items.forEach((el) => io.observe(el));
}

function initBackToTop() {
  const btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'back-to-top';
  btn.setAttribute('aria-label', t('backToTop'));
  btn.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 19V6M6 12l6-6 6 6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  btn.addEventListener('click', () => window.scrollTo({ top: 0, behavior: calmMotion() ? 'auto' : 'smooth' }));
  document.body.append(btn);
  let ticking = false;
  window.addEventListener('scroll', () => {
    if (ticking) return;
    ticking = true;
    window.requestAnimationFrame(() => {
      btn.classList.toggle('show', window.scrollY > 700);
      ticking = false;
    });
  }, { passive: true });
}

/** Progress bar for long pages. Guide pages already get one from scripts.js. */
function initProgress() {
  if (document.querySelector('.reading-progress')) return;
  const bar = document.createElement('div');
  bar.className = 'reading-progress';
  document.body.append(bar);
  const update = () => {
    const max = document.documentElement.scrollHeight - window.innerHeight;
    bar.style.width = max > 0 ? `${Math.min(100, (window.scrollY / max) * 100)}%` : '0';
  };
  window.addEventListener('scroll', update, { passive: true });
  update();
}

/**
 * Starts the visual extras. Call once the sections exist.
 * @param {Element} main the main element
 */
export default function initUI(main) {
  tagPageHero(main);
  initReveal(main);
  initBackToTop();
  initProgress();
}

let chatModule;
function openAssistant(opts) {
  if (!chatModule) {
    const link = document.createElement('link');
    link.rel = 'stylesheet';
    link.href = `${window.hlx.codeBasePath}/styles/assistant.css?v=20270102`;
    document.head.append(link);
    // eslint-disable-next-line import/no-unresolved
    chatModule = import('./chat.js?v=20270102');
  }
  chatModule.then((m) => m.default(opts));
}
export { openAssistant };

/** A one-time speech bubble that tells visitors the site has an AI assistant. */
function showTeaser(fab) {
  let shown = 0;
  try { shown = parseInt(sessionStorage.getItem('ai-teaser') || '0', 10); } catch (e) { /* ignore */ }
  if (shown >= 3) return;
  setTimeout(() => {
    const panel = document.querySelector('.ai-chat');
    if (panel && !panel.hidden) return;
    try { sessionStorage.setItem('ai-teaser', String(shown + 1)); } catch (e) { /* ignore */ }
    fab.classList.add('has-badge');
    const box = document.createElement('div');
    box.className = 'ai-teaser';
    box.setAttribute('role', 'status');
    const text = document.createElement('button');
    text.type = 'button';
    text.className = 'ai-teaser-text';
    const strong = document.createElement('strong');
    strong.textContent = t('aiTeaserTitle');
    text.append(strong, document.createTextNode(` ${t('aiTeaser')}`));
    text.addEventListener('click', () => { box.remove(); openAssistant(); });
    const close = document.createElement('button');
    close.type = 'button';
    close.className = 'ai-teaser-close';
    close.textContent = '×';
    close.setAttribute('aria-label', t('aiClose'));
    close.addEventListener('click', () => box.remove());
    box.append(text, close);
    document.body.append(box);
    playWhenAllowed('hello');
    setTimeout(() => box.remove(), 14000);
  }, 2000);
}

const SPARK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2l1.9 5.6L19.5 9.5l-5.6 1.9L12 17l-1.9-5.6L4.5 9.5l5.6-1.9zM19 15l.9 2.6 2.6.9-2.6.9L19 22l-.9-2.6-2.6-.9 2.6-.9z" fill="currentColor"/></svg>';

/**
 * Adds the floating assistant button and, on guides, the "Ask / Summarize" buttons.
 * Call after the sections have loaded.
 */
export function initAssistant() {
  if (document.querySelector('.ai-fab')) return;
  const fab = document.createElement('button');
  fab.type = 'button';
  fab.className = 'ai-fab';
  fab.setAttribute('aria-label', t('aiOpen'));
  fab.setAttribute('aria-expanded', 'false');
  fab.innerHTML = `${SPARK}<span>${t('aiOpenShort')}</span>`;
  fab.addEventListener('click', () => {
    const panel = document.querySelector('.ai-chat');
    if (panel && !panel.hidden) chatModule.then((m) => m.closeChat());
    else openAssistant();
  });
  document.body.append(fab);
  showTeaser(fab);

  const anchor = document.querySelector('main .article-header');
  if (anchor) {
    const box = document.createElement('div');
    box.className = 'ai-actions';
    [['aiSummarize', { summarize: true }], ['aiAskPage', { question: '' }]].forEach(([key, opts]) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.innerHTML = `${SPARK}<span>${t(key)}</span>`;
      b.addEventListener('click', () => openAssistant(opts));
      box.append(b);
    });
    (anchor.closest('.article-header-wrapper') || anchor).after(box);
  }
}
