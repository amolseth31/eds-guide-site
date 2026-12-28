import {
  loadHeader,
  loadFooter,
  decorateIcons,
  decorateSections,
  decorateBlocks,
  decorateTemplateAndTheme,
  waitForFirstImage,
  loadSection,
  loadSections,
  loadCSS,
  buildBlock,
  getMetadata,
} from './aem.js';
import {
  LOCALES, DEFAULT_LOCALE, getLocale, localePath, stripLocale, t,
} from './i18n.js';
import initUI, { initAssistant } from './ui.js';

if (window.trustedTypes && window.trustedTypes.createPolicy) {
  const innerTT = window.trustedTypes.createPolicy('tt-inner', {
    createHTML: (s) => s, // avoid stack overflow
  });

  window.trustedTypes.createPolicy('default', {
    createHTML: (input, type, sink) => {
      let processedInput = input;
      if (/srcdoc\s*=/i.test(processedInput)) {
        const doc = new DOMParser().parseFromString(innerTT.createHTML(processedInput), 'text/html');
        doc.querySelectorAll('iframe[srcdoc]').forEach((el) => el.removeAttribute('srcdoc'));
        processedInput = doc.body.innerHTML;
      }
      if (sink.includes('createContextualFragment') || sink.includes('Document write')) {
        const doc = new DOMParser().parseFromString(innerTT.createHTML(processedInput), 'text/html');
        doc.querySelectorAll('script').forEach((el) => el.remove());
        processedInput = doc.body.innerHTML;
      }
      return processedInput;
    },
    createScriptURL: (input) => input,
    createScript: (input) => input,
  });
}

/**
 * load fonts.css and set a session storage flag
 */
async function loadFonts() {
  await loadCSS(`${window.hlx.codeBasePath}/styles/fonts.css`);
  try {
    if (!window.location.hostname.includes('localhost')) sessionStorage.setItem('fonts-loaded', 'true');
  } catch (e) {
    // do nothing
  }
}

/**
 * Turns `/widgets/...` links into widget blocks.
 * @param {Element} main The container element
 */
function buildWidgetAutoBlocks(main) {
  const widgetLinks = [...main.querySelectorAll('a[href*="/widgets/"]')];
  widgetLinks.forEach((link) => {
    if (link.closest('.widget')) return;
    const newLink = link.cloneNode(true);
    const widgetBlock = buildBlock('widget', { elems: [newLink] });
    const p = link.closest('p');
    if (
      p
      && p.querySelectorAll('a').length === 1
      && p.querySelector('a') === link
      && p.textContent.trim() === link.textContent.trim()
    ) {
      p.replaceWith(widgetBlock);
    } else {
      link.replaceWith(widgetBlock);
    }
  });
}

/**
 * Builds all synthetic blocks in a container element.
 * @param {Element} main The container element
 */
function buildAutoBlocks(main) {
  try {
    // auto load `*/fragments/*` references
    const fragments = [...main.querySelectorAll('a[href*="/fragments/"]')].filter((f) => !f.closest('.fragment'));
    if (fragments.length > 0) {
      // eslint-disable-next-line import/no-cycle
      import('../blocks/fragment/fragment.js').then(({ loadFragment }) => {
        fragments.forEach(async (fragment) => {
          try {
            const { pathname } = new URL(fragment.href);
            const frag = await loadFragment(pathname);
            fragment.parentElement.replaceWith(...frag.children);
          } catch (error) {
            // eslint-disable-next-line no-console
            console.error('Fragment loading failed', error);
          }
        });
      });
    }
    buildWidgetAutoBlocks(main);
  } catch (error) {
    // eslint-disable-next-line no-console
    console.error('Auto Blocking failed', error);
  }
}

/**
 * Decorates formatted links to style them as buttons.
 * @param {HTMLElement} main The main container element
 */
function decorateButtons(main) {
  main.querySelectorAll('p a[href]').forEach((a) => {
    a.title = a.title || a.textContent;
    const p = a.closest('p');
    const text = a.textContent.trim();

    // quick structural checks
    if (a.querySelector('img') || p.textContent.trim() !== text) return;

    // skip URL display links
    try {
      if (new URL(a.href).href === new URL(text, window.location).href) return;
    } catch { /* continue */ }

    // require authored formatting for buttonization
    const strong = a.closest('strong');
    const em = a.closest('em');
    if (!strong && !em) return;

    p.className = 'button-wrapper';
    a.className = 'button';
    if (strong && em) { // high-impact call-to-action
      a.classList.add('accent');
      const outer = strong.contains(em) ? strong : em;
      outer.replaceWith(a);
    } else if (strong) {
      a.classList.add('primary');
      strong.replaceWith(a);
    } else {
      a.classList.add('secondary');
      em.replaceWith(a);
    }
  });
}

/**
 * Applies Section Metadata blocks: each `style` value becomes a class on the section.
 * @param {Element} main The main element
 */
function decorateSectionMetadata(main) {
  main.querySelectorAll('div.section-metadata').forEach((meta) => {
    const section = meta.closest('.section');
    if (section) {
      [...meta.children].forEach((row) => {
        const [key, value] = [...row.children].map((c) => c.textContent.trim());
        if (key.toLowerCase() === 'style' && value) {
          value.split(',').map((v) => v.trim().toLowerCase().replace(/\s+/g, '-')).filter(Boolean)
            .forEach((cls) => section.classList.add(cls));
        } else if (key) {
          section.dataset[key.toLowerCase().replace(/[^a-z0-9]+/g, '')] = value;
        }
      });
    }
    meta.remove();
  });
}

/**
 * Guide template: adds an article header, table of contents and related guides.
 * @param {Element} main The main element
 */
function buildGuideChrome(main) {
  if (getMetadata('template') !== 'guide' || main !== document.querySelector('main')) return;
  const h1 = main.querySelector('h1');
  if (h1) {
    const section = h1.parentElement;
    h1.remove();
    if (section && section !== main && !section.children.length) section.remove();
  }
  const header = document.createElement('div');
  header.append(buildBlock('article-header', [['']]));
  const toc = document.createElement('div');
  toc.append(buildBlock('toc', [['']]));
  const related = document.createElement('div');
  const title = document.createElement('h2');
  title.textContent = t('moreGuides');
  related.append(title, buildBlock('blog-list', [['related', 'yes'], ['limit', '3']]));
  main.prepend(header, toc);
  main.append(related);
}

/**
 * Adds JSON-LD structured data (TechArticle, plus HowTo and FAQPage when the page asks for them
 * with a `schema` metadata value) so search engines can show rich results.
 * Must run before blocks are decorated, while the authored rows are still intact.
 * @param {Element} main The main element
 */
function addStructuredData(main) {
  if (getMetadata('template') !== 'guide' || main !== document.querySelector('main')) return;
  const text = (el) => (el ? el.textContent.replace(/\s+/g, ' ').trim() : '');
  const schema = (getMetadata('schema') || '').toLowerCase();
  const abs = (u) => {
    try { return new URL(u, window.location.origin).href; } catch (e) { return u; }
  };
  const graph = [{
    '@type': 'TechArticle',
    headline: getMetadata('og:title') || document.title,
    description: getMetadata('description'),
    image: abs(getMetadata('og:image')),
    mainEntityOfPage: window.location.href.split('#')[0],
    keywords: getMetadata('tags'),
    inLanguage: LOCALES[getLocale()].lang,
    ...(getMetadata('published-time') ? { datePublished: getMetadata('published-time') } : {}),
  }];
  if (schema.includes('howto')) {
    const steps = [...main.querySelectorAll('div.steps > div')].map((row) => {
      const strong = row.querySelector('strong');
      const full = text(row);
      return { '@type': 'HowToStep', name: text(strong) || full.slice(0, 80), text: full };
    });
    if (steps.length) {
      graph.push({
        '@type': 'HowTo',
        name: getMetadata('og:title') || document.title,
        description: getMetadata('description'),
        step: steps,
      });
    }
  }
  if (schema.includes('faq')) {
    const items = [...main.querySelectorAll('div.accordion > div')].map((row) => ({
      '@type': 'Question',
      name: text(row.children[0]),
      acceptedAnswer: { '@type': 'Answer', text: text(row.children[1]) },
    })).filter((q) => q.name && q.acceptedAnswer.text);
    if (items.length) graph.push({ '@type': 'FAQPage', mainEntity: items });
  }
  const script = document.createElement('script');
  script.type = 'application/ld+json';
  script.textContent = JSON.stringify({ '@context': 'https://schema.org', '@graph': graph });
  document.head.append(script);
}

/**
 * Adds a copy button to every code block.
 * @param {Element} main The main element
 */
function decorateCodeBlocks(main) {
  main.querySelectorAll('pre').forEach((pre) => {
    if (pre.parentElement.classList.contains('code-wrap')) return;
    const wrap = document.createElement('div');
    wrap.className = 'code-wrap';
    pre.replaceWith(wrap);
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'code-copy';
    btn.textContent = t('copy');
    btn.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(pre.innerText);
        btn.textContent = t('copied');
      } catch (e) {
        btn.textContent = t('pressCtrlC');
      }
      setTimeout(() => { btn.textContent = t('copy'); }, 1800);
    });
    wrap.append(pre, btn);
  });
}

/**
 * Thin reading-progress bar for guide pages.
 */
function decorateTables(main) {
  main.querySelectorAll('table').forEach((table) => {
    if (table.closest('.table-wrap')) return;
    const wrap = document.createElement('div');
    wrap.className = 'table-wrap';
    table.replaceWith(wrap);
    wrap.append(table);
  });
}

function addReadingProgress() {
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
 * Decorates the main element.
 * @param {Element} main The main element
 */
// eslint-disable-next-line import/prefer-default-export
/**
 * Turns [[img:/images/x.png|alt text]] tokens into images served from the code repo.
 * @param {Element} main The main element
 */
function decorateImageTokens(main) {
  const re = /\[\[img:([^|\]]+)\|?([^\]]*)\]\]/g;
  const walker = document.createTreeWalker(main, NodeFilter.SHOW_TEXT);
  const nodes = [];
  while (walker.nextNode()) if (walker.currentNode.nodeValue.includes('[[img:')) nodes.push(walker.currentNode);
  nodes.forEach((node) => {
    const frag = document.createDocumentFragment();
    let last = 0;
    const text = node.nodeValue;
    text.replace(re, (m, src, alt, idx) => {
      frag.append(text.slice(last, idx));
      const img = document.createElement('img');
      img.src = src.trim();
      img.alt = alt.trim();
      img.loading = 'lazy';
      frag.append(img);
      last = idx + m.length;
      return m;
    });
    frag.append(text.slice(last));
    node.replaceWith(frag);
  });
}

// eslint-disable-next-line import/prefer-default-export
export function decorateMain(main) {
  decorateImageTokens(main);
  decorateIcons(main);
  buildAutoBlocks(main);
  addStructuredData(main);
  buildGuideChrome(main);
  decorateSections(main);
  decorateSectionMetadata(main);
  decorateBlocks(main);
  decorateButtons(main);
  decorateCodeBlocks(main);
  decorateTables(main);
}

/**
 * Adds hreflang alternate links for the languages listed in the `translations` metadata,
 * for example `en, de, zh`. English is also the x-default.
 */
function addAlternateLinks() {
  const codes = (getMetadata('translations') || '').split(',').map((c) => c.trim()).filter((c) => LOCALES[c]);
  if (codes.length < 2) return;
  const here = stripLocale(window.location.pathname);
  const add = (hreflang, path) => {
    const link = document.createElement('link');
    link.rel = 'alternate';
    link.hreflang = hreflang;
    link.href = `${window.location.origin}${path}`;
    document.head.append(link);
  };
  codes.forEach((c) => add(LOCALES[c].lang, localePath(here, c)));
  if (codes.includes(DEFAULT_LOCALE)) add('x-default', localePath(here, DEFAULT_LOCALE));
}

/**
 * Loads everything needed to get to LCP.
 * @param {Element} doc The container element
 */
async function loadEager(doc) {
  document.documentElement.lang = LOCALES[getLocale()].lang;
  addAlternateLinks();
  decorateTemplateAndTheme();
  const isGuide = getMetadata('template') === 'guide';
  if (isGuide) {
    await loadCSS(`${window.hlx.codeBasePath}/styles/guide.css`);
    addReadingProgress();
  }
  const main = doc.querySelector('main');
  if (main) {
    decorateMain(main);
    initUI(main);
    document.body.classList.add('appear');
    await loadSection(main.querySelector('.section'), waitForFirstImage);
  }

  try {
    /* if desktop (proxy for fast connection) or fonts already loaded, load fonts.css */
    if (window.innerWidth >= 900 || sessionStorage.getItem('fonts-loaded')) {
      loadFonts();
    }
  } catch (e) {
    // do nothing
  }
}

/**
 * Loads everything that doesn't need to be delayed.
 * @param {Element} doc The container element
 */
async function loadLazy(doc) {
  loadHeader(doc.querySelector('body > header'));

  const main = doc.querySelector('main');
  await loadSections(main);

  const { hash } = window.location;
  const element = hash ? doc.getElementById(hash.substring(1)) : false;
  if (hash && element) element.scrollIntoView();

  loadFooter(doc.querySelector('body > footer'));
  initAssistant();

  loadCSS(`${window.hlx.codeBasePath}/styles/lazy-styles.css`);
  loadFonts();
}

/**
 * Loads everything that happens a lot later,
 * without impacting the user experience.
 */
function loadDelayed() {
  import('./consent-check.js');
  // load anything that can be postponed to the latest here
}

async function loadPage() {
  await loadEager(document);
  await loadLazy(document);
  loadDelayed();
}

loadPage();
