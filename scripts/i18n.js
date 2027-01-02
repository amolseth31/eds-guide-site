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
    aiOpen: 'Ask the guides',
    aiTeaserTitle: 'Hi, I\'m the guide assistant.',
    aiTeaser: 'AI-powered answers from these guides. Ask me anything.',
    aiSoundOn: 'Turn sound on',
    aiSoundOff: 'Turn sound off',
    aiOfficial: 'From the official AEM docs:',
    aiOfficialRelated: 'Official docs worth reading:',
    aiThemeDark: 'Done. Dark mode is on.',
    aiThemeLight: 'Done. Light mode is on.',
    aiOpenShort: 'Ask AI',
    aiTitle: 'Guide assistant',
    aiSub: 'Answers are taken from these guides',
    aiClose: 'Close',
    aiGreeting: 'Hi! Ask me anything about building an Edge Delivery Services site. I answer from these guides and link to the source.',
    aiKindHow: 'How to',
    aiKindFix: 'Fix',
    aiFixLead: 'Here is how to fix it, step by step:',
    aiAlso: 'Related help:',
    aiClosest: 'I am not sure this is what you asked. Closest matches in the guides:',
    aiHello: 'Hello! What would you like to know about the guides?',
    aiHowAre: "I'm doing well, thank you! How are you?",
    aiWho: "I'm the guide assistant. I answer from these Edge Delivery Services guides and the official Adobe docs.",
    aiCan: 'Ask me how to build a block, set up a site, publish, or fix an issue. I show steps from the guides and link the official docs.',
    aiThanks: "You're welcome! Anything else?",
    aiBye: 'Goodbye! Come back any time.',
    aiPlaceholder: 'Ask a question…',
    aiSend: 'Send',
    aiFound: 'Here is what the guides say:',
    aiFrom: 'From',
    aiRelated: 'Also worth reading:',
    aiNoResult: 'I could not find that in the guides. Try other words, or browse all guides.',
    aiCopy: 'Copy',
    aiCopied: 'Copied',
    aiHowLead: 'Here is how to do it, step by step, from the guides:',
    aiReferences: 'References',
    aiRefGuides: 'Our guides',
    aiRefDocs: 'Adobe official docs',
    aiCopyLinks: 'Copy links',
    aiMoreSteps: '…and {n} more steps in the guide.',
    aiShowingFor: 'Showing results for: {q}',
    aiOpenDocs: 'Search the official Adobe docs ↗',
    aiSummarize: 'Summarize this page',
    aiAskPage: 'Ask AI about this page',
    aiSummaryTitle: 'TL;DR',
    aiReadTime: '{n} min read',
    aiQ1: 'How do I start from my own repository?',
    aiQ2: 'How do I add search?',
    aiQ3: 'How do I add another language?',
    aiQ4: 'What is the difference between preview and live?',
    aiFindTitle: 'What do you want to do?',
    aiFindPlaceholder: 'For example: add a second language',
    aiFindBtn: 'Find guides',
    aiFindWhy: 'Matches: {words}',
    aiFindNone: 'No guide matched. Try different words, or ask the assistant.',
    aiFindAsk: 'Ask the assistant instead',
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
    aiOpen: 'Die Leitfäden fragen',
    aiTeaserTitle: 'Hallo, ich bin der Leitfaden-Assistent.',
    aiTeaser: 'KI-gestützte Antworten aus diesen Leitfäden. Frag mich etwas.',
    aiSoundOn: 'Ton einschalten',
    aiSoundOff: 'Ton ausschalten',
    aiOfficial: 'Aus der offiziellen AEM-Dokumentation:',
    aiOfficialRelated: 'Lesenswert in der offiziellen Dokumentation:',
    aiThemeDark: 'Erledigt. Der Dunkelmodus ist an.',
    aiThemeLight: 'Erledigt. Der Hellmodus ist an.',
    aiOpenShort: 'KI fragen',
    aiTitle: 'Leitfaden-Assistent',
    aiSub: 'Antworten stammen aus diesen Leitfäden',
    aiClose: 'Schließen',
    aiGreeting: 'Hallo! Frag mich alles zum Aufbau einer Edge-Delivery-Services-Seite. Ich antworte aus diesen Leitfäden und verlinke die Quelle.',
    aiKindHow: 'Anleitung',
    aiKindFix: 'Lösung',
    aiFixLead: 'So behebst du es, Schritt für Schritt:',
    aiAlso: 'Verwandte Hilfe:',
    aiClosest: 'Ich bin nicht sicher, ob das passt. Ähnlichste Treffer in den Leitfäden:',
    aiHello: 'Hallo! Was möchtest du über die Leitfäden wissen?',
    aiHowAre: 'Mir geht es gut, danke! Und dir?',
    aiWho: 'Ich bin der Leitfaden-Assistent. Ich antworte aus diesen Edge-Delivery-Services-Leitfäden und der offiziellen Adobe-Dokumentation.',
    aiCan: 'Frag mich, wie man einen Block baut, eine Site einrichtet, veröffentlicht oder ein Problem löst.',
    aiThanks: 'Gern geschehen! Noch etwas?',
    aiBye: 'Tschüss! Komm jederzeit wieder.',
    aiPlaceholder: 'Frage stellen…',
    aiSend: 'Senden',
    aiFound: 'Das steht in den Leitfäden:',
    aiFrom: 'Aus',
    aiRelated: 'Auch lesenswert:',
    aiNoResult: 'Dazu habe ich in den Leitfäden nichts gefunden. Versuche andere Wörter oder durchsuche alle Leitfäden.',
    aiCopy: 'Kopieren',
    aiCopied: 'Kopiert',
    aiHowLead: 'So geht es, Schritt für Schritt, laut den Leitfäden:',
    aiReferences: 'Quellen',
    aiRefGuides: 'Unsere Leitfäden',
    aiRefDocs: 'Offizielle Adobe-Dokumentation',
    aiCopyLinks: 'Links kopieren',
    aiMoreSteps: '…und {n} weitere Schritte im Leitfaden.',
    aiShowingFor: 'Ergebnisse für: {q}',
    aiOpenDocs: 'Offizielle Adobe-Dokumentation durchsuchen ↗',
    aiSummarize: 'Seite zusammenfassen',
    aiAskPage: 'KI zu dieser Seite fragen',
    aiSummaryTitle: 'Kurz gesagt',
    aiReadTime: '{n} Min. Lesezeit',
    aiQ1: 'Wie starte ich mit meinem eigenen Repository?',
    aiQ2: 'Wie füge ich eine Suche hinzu?',
    aiQ3: 'Wie füge ich eine weitere Sprache hinzu?',
    aiQ4: 'Was ist der Unterschied zwischen Vorschau und Live?',
    aiFindTitle: 'Was möchtest du tun?',
    aiFindPlaceholder: 'Zum Beispiel: zweite Sprache hinzufügen',
    aiFindBtn: 'Leitfäden finden',
    aiFindWhy: 'Treffer: {words}',
    aiFindNone: 'Kein Leitfaden gefunden. Versuche andere Wörter oder frage den Assistenten.',
    aiFindAsk: 'Stattdessen den Assistenten fragen',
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
    aiOpen: '向指南提问',
    aiTeaserTitle: '你好，我是指南助手.',
    aiTeaser: '基于 AI 的答案，均来自这些指南。随时问我。',
    aiSoundOn: '开启声音',
    aiSoundOff: '关闭声音',
    aiOfficial: '来自 AEM 官方文档：',
    aiOfficialRelated: '官方文档推荐阅读：',
    aiThemeDark: '好的，已切换到深色模式。',
    aiThemeLight: '好的，已切换到浅色模式。',
    aiOpenShort: '问 AI',
    aiTitle: '指南助手',
    aiSub: '答案均来自这些指南',
    aiClose: '关闭',
    aiGreeting: '你好！可以问我任何关于搭建 Edge Delivery Services 站点的问题。我会根据这些指南回答，并附上来源链接。',
    aiKindHow: '操作步骤',
    aiKindFix: '故障排查',
    aiFixLead: '按以下步骤解决：',
    aiAlso: '相关帮助：',
    aiClosest: '我不确定这是否是你要的。指南中最接近的内容：',
    aiHello: '你好！想了解指南里的哪些内容？',
    aiHowAre: '我很好，谢谢！你呢？',
    aiWho: '我是指南助手，根据这些 Edge Delivery Services 指南和 Adobe 官方文档回答问题。',
    aiCan: '可以问我如何创建区块、搭建站点、发布或排查问题。',
    aiThanks: '不客气！还有其他问题吗？',
    aiBye: '再见！欢迎随时回来。',
    aiPlaceholder: '输入问题…',
    aiSend: '发送',
    aiFound: '指南中是这样说的：',
    aiFrom: '来自',
    aiRelated: '推荐阅读：',
    aiNoResult: '在指南中没有找到相关内容。请换个说法，或浏览全部指南。',
    aiCopy: '复制',
    aiCopied: '已复制',
    aiHowLead: '根据指南，操作步骤如下：',
    aiReferences: '参考链接',
    aiRefGuides: '我们的指南',
    aiRefDocs: 'Adobe 官方文档',
    aiCopyLinks: '复制链接',
    aiMoreSteps: '…指南中还有 {n} 个步骤。',
    aiShowingFor: '显示结果：{q}',
    aiOpenDocs: '搜索 Adobe 官方文档 ↗',
    aiSummarize: '总结本页',
    aiAskPage: '就本页向 AI 提问',
    aiSummaryTitle: '要点',
    aiReadTime: '阅读约 {n} 分钟',
    aiQ1: '如何从自己的代码仓库开始？',
    aiQ2: '如何添加搜索？',
    aiQ3: '如何添加另一种语言？',
    aiQ4: '预览和正式发布有什么区别？',
    aiFindTitle: '你想做什么？',
    aiFindPlaceholder: '例如：添加第二种语言',
    aiFindBtn: '查找指南',
    aiFindWhy: '匹配：{words}',
    aiFindNone: '没有匹配的指南。请换个说法，或询问助手。',
    aiFindAsk: '改为询问助手',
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
    Setup: 'Einrichtung', Launch: 'Go-live', Build: 'Entwicklung', Authoring: 'Authoring', Content: 'Inhalte', Search: 'Suche', Languages: 'Sprachen', Tools: 'Werkzeuge', Blocks: 'Blöcke', Configuration: 'Konfiguration', Resources: 'Ressourcen',
  },
  zh: {
    Setup: '设置', Launch: '上线', Build: '开发', Authoring: '内容创作', Content: '内容', Search: '搜索', Languages: '多语言', Tools: '工具', Blocks: '区块', Configuration: '配置', Resources: '资源',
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
