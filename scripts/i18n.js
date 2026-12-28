/**
 * Locale helpers. Every language, English included, lives in its own folder: /en/, /de/, /zh/.
 * The site root only redirects to /en/ (see the redirects sheet).
 * To add a language: add it to LOCALES, add a column to STRINGS, create the /<code>/ folder.
 */
export const LOCALES = {
  en: { label: 'English', short: 'EN', lang: 'en' },
  de: { label: 'Deutsch', short: 'DE', lang: 'de' },
  zh: { label: '中文', short: '中文', lang: 'zh-Hans' },
};

export const DEFAULT_LOCALE = 'en';

const STRINGS = {
  en: {
    searchPlaceholder: 'Search guides',
    searchLabel: 'Search guides',
    filterPlaceholder: 'Search the guides...',
    noMatch: 'No guides match.',
    moreGuides: 'More guides',
    onThisPage: 'On this page',
    minRead: '{n} min read · Step-by-step guide',
    copy: 'Copy',
    copied: 'Copied',
    pressCtrlC: 'Press Ctrl+C',
    all: 'All',
    language: 'Language',
    inEnglish: 'Only in English',
    enlarge: 'Enlarge image',
    docsSearch: 'Search the official docs...',
    linksCount: '{n} of {total} links',
    reset: 'Reset',
    checklistDone: '{n} of {total} done',
    allBlogs: 'All blogs',
    sliderPrev: 'Previous posts',
    sliderNext: 'Next posts',
    backToTop: 'Back to top',
    themeToDark: 'Switch to dark mode',
    themeToLight: 'Switch to light mode',
  },
  de: {
    searchPlaceholder: 'Anleitungen suchen',
    searchLabel: 'Anleitungen suchen',
    filterPlaceholder: 'Anleitungen durchsuchen...',
    noMatch: 'Keine passenden Anleitungen.',
    moreGuides: 'Weitere Anleitungen',
    onThisPage: 'Auf dieser Seite',
    minRead: '{n} Min. Lesezeit · Schritt-für-Schritt-Anleitung',
    copy: 'Kopieren',
    copied: 'Kopiert',
    pressCtrlC: 'Strg+C drücken',
    all: 'Alle',
    language: 'Sprache',
    inEnglish: 'Nur auf Englisch',
    enlarge: 'Bild vergrößern',
    docsSearch: 'Offizielle Dokumentation durchsuchen...',
    linksCount: '{n} von {total} Links',
    reset: 'Zurücksetzen',
    checklistDone: '{n} von {total} erledigt',
    allBlogs: 'Alle Blogbeiträge',
    sliderPrev: 'Vorherige Beiträge',
    sliderNext: 'Nächste Beiträge',
    backToTop: 'Nach oben',
    themeToDark: 'Dunkelmodus einschalten',
    themeToLight: 'Hellmodus einschalten',
  },
  zh: {
    searchPlaceholder: '搜索指南',
    searchLabel: '搜索指南',
    filterPlaceholder: '搜索指南...',
    noMatch: '没有匹配的指南。',
    moreGuides: '更多指南',
    onThisPage: '本页内容',
    minRead: '阅读约 {n} 分钟 · 分步指南',
    copy: '复制',
    copied: '已复制',
    pressCtrlC: '请按 Ctrl+C',
    all: '全部',
    language: '语言',
    inEnglish: '仅英文',
    enlarge: '放大图片',
    docsSearch: '搜索官方文档...',
    linksCount: '共 {total} 条，显示 {n} 条',
    reset: '重置',
    checklistDone: '已完成 {n} / {total}',
    allBlogs: '全部博客',
    sliderPrev: '上一组文章',
    sliderNext: '下一组文章',
    backToTop: '返回顶部',
    themeToDark: '切换到深色模式',
    themeToLight: '切换到浅色模式',
  },
};

/**
 * The locale of a path: the first folder if it is a known non-default language.
 * @param {string} path a pathname
 * @returns {string} locale code
 */
export function getLocale(path = window.location.pathname) {
  const first = path.split('/')[1];
  return first && LOCALES[first] ? first : DEFAULT_LOCALE;
}

/**
 * Removes the locale folder from a path.
 * @param {string} path a pathname
 * @returns {string} the path without a language folder, e.g. /setup
 */
export function stripLocale(path) {
  const first = path.split('/')[1];
  return first && LOCALES[first] ? path.replace(`/${first}`, '') || '/' : path;
}

/**
 * Builds the path of a page in a language.
 * @param {string} path a path with or without a language folder, e.g. /setup
 * @param {string} loc locale code
 * @returns {string} e.g. /de/setup
 */
export function localePath(path, loc = getLocale()) {
  const base = stripLocale(path);
  return `/${loc}${base}`;
}

/**
 * Looks up a UI string in the current language, falling back to English.
 * @param {string} key string key
 * @param {Object} vars values for {placeholders}
 * @returns {string} the text
 */
export function t(key, vars = {}) {
  const text = (STRINGS[getLocale()] || {})[key] || STRINGS.en[key] || key;
  return text.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? vars[k] : m));
}

const CATEGORIES = {
  de: {
    Setup: 'Einrichtung', Authoring: 'Authoring', Content: 'Inhalte', Search: 'Suche', Languages: 'Sprachen', Tools: 'Werkzeuge', Blocks: 'Blöcke', Configuration: 'Konfiguration', Resources: 'Ressourcen',
  },
  zh: {
    Setup: '设置', Authoring: '内容创作', Content: '内容', Search: '搜索', Languages: '多语言', Tools: '工具', Blocks: '区块', Configuration: '配置', Resources: '资源',
  },
};

/**
 * Translates a guide category name for display.
 * @param {string} name English category name
 * @returns {string} the name in the current language
 */
export function categoryName(name) {
  return (CATEGORIES[getLocale()] || {})[name] || name;
}
