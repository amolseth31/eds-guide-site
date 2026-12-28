import { t } from './i18n.js';
import { playSound, isMuted, setMuted } from './sound.js';
import { getTheme, setTheme } from './theme.js';
import { answer, summarizePage, starterQuestions } from './assistant.js';

const GREETING = /^(hi|hello|hey|hallo|你好|moin|thanks|thank you|danke|谢谢)\b/i;
const THEME_WORDS = /(theme|mode|dark|light|dunkel|hell|modus|深色|浅色|暗|亮|主题|模式)/i;
const WANT_DARK = /(dark|dunkel|night|深色|暗)/i;
const WANT_LIGHT = /(light|bright|hell|day|浅色|亮|白)/i;

/** Returns 'dark', 'light', 'toggle' or null when the text is not a theme command. */
function themeCommand(text) {
  if (!THEME_WORDS.test(text) || text.length > 60 || /\?$/.test(text.trim())) return null;
  if (/(toggle|switch|change|wechsel|切换|换)/i.test(text) && !WANT_DARK.test(text)
    && !WANT_LIGHT.test(text)) return 'toggle';
  if (WANT_DARK.test(text)) return 'dark';
  if (WANT_LIGHT.test(text)) return 'light';
  return /(theme|主题|modus)/i.test(text) ? 'toggle' : null;
}

let panel;
let log;
let input;
let chips;
let busy = false;

function el(tag, cls, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
}

function scrollDown() {
  log.scrollTop = log.scrollHeight;
}

function say(who, node) {
  const row = el('div', `ai-msg ai-${who}`);
  row.append(node);
  log.append(row);
  scrollDown();
  return row;
}

const sourceLink = (title, path) => {
  const a = el('a', 'ai-src', `${t('aiFrom')} ${title}`);
  a.href = path;
  return a;
};

function renderOfficial(box, official) {
  if (!official || !official.items.length) return;
  box.append(el('p', 'ai-lead', t('aiOfficial')));
  official.items.forEach((it) => {
    const card = el('div', 'ai-card');
    card.append(el('strong', '', it.heading), el('p', '', it.text.length > 340 ? `${it.text.slice(0, 339)}…` : it.text));
    const a = el('a', 'ai-src', `${t('aiFrom')} ${it.title} ↗`);
    a.href = it.url;
    a.target = '_blank';
    a.rel = 'noopener';
    card.append(a);
    box.append(card);
  });
}

function renderAnswer({ items, pages, official }) {
  const box = el('div', 'ai-bubble');
  const hasOfficial = official && official.items.length;
  if (!items.length && !hasOfficial) {
    box.append(el('p', '', t('aiNoResult')));
  } else {
    box.append(el('p', 'ai-lead', t('aiFound')));
    items.forEach((it) => {
      const card = el('div', 'ai-card');
      card.append(el('strong', '', it.heading));
      if (it.code) {
        const pre = el('pre');
        pre.append(el('code', '', it.text));
        card.append(pre);
      } else {
        card.append(el('p', '', it.text));
      }
      card.append(sourceLink(it.title, it.path));
      box.append(card);
    });
  }
  renderOfficial(box, official);
  if (pages.length) {
    box.append(el('p', 'ai-related', t('aiRelated')));
    const ul = el('ul', 'ai-links');
    pages.forEach((p) => {
      const li = el('li');
      const a = el('a', '', p.title);
      a.href = p.path;
      li.append(a);
      ul.append(li);
    });
    box.append(ul);
  }
  if (official && official.pages.length) {
    box.append(el('p', 'ai-related', t('aiOfficialRelated')));
    const ul = el('ul', 'ai-links');
    official.pages.forEach((p) => {
      const li = el('li');
      const a = el('a', '', `${p.title} ↗`);
      a.href = p.url;
      a.target = '_blank';
      a.rel = 'noopener';
      li.append(a);
      ul.append(li);
    });
    box.append(ul);
  }
  return box;
}

function renderSummary(s) {
  const box = el('div', 'ai-bubble');
  box.append(el('p', 'ai-lead', `${t('aiSummaryTitle')}: ${s.title}`));
  if (s.lead) box.append(el('p', '', s.lead));
  if (s.points.length) {
    const ul = el('ul', 'ai-points');
    s.points.forEach((p) => {
      const li = el('li');
      li.append(el('strong', '', p.heading));
      if (p.text) li.append(el('span', '', ` ${p.text}`));
      ul.append(li);
    });
    box.append(ul);
  }
  box.append(el('p', 'ai-meta', t('aiReadTime', { n: s.minutes })));
  return box;
}

async function reply(question) {
  if (busy) return;
  busy = true;
  chips.hidden = true;
  say('user', el('div', 'ai-bubble', question));
  const wait = say('bot', el('div', 'ai-bubble ai-typing', '…'));
  try {
    const cmd = themeCommand(question);
    if (cmd) {
      const flipped = getTheme() === 'dark' ? 'light' : 'dark';
      const next = cmd === 'toggle' ? flipped : cmd;
      setTheme(next);
      wait.replaceChildren(el('div', 'ai-bubble', t(next === 'dark' ? 'aiThemeDark' : 'aiThemeLight')));
    } else if (GREETING.test(question.trim())) {
      wait.replaceChildren(el('div', 'ai-bubble', t('aiHello')));
    } else {
      const res = await answer(question);
      wait.replaceChildren(renderAnswer(res));
    }
  } catch (e) {
    wait.replaceChildren(el('div', 'ai-bubble', t('aiNoResult')));
  }
  busy = false;
  playSound('reply');
  log.scrollTop = Math.max(0, wait.offsetTop - 10);
}

function summarize() {
  const s = summarizePage();
  say('user', el('div', 'ai-bubble', t('aiSummarize')));
  const row = say('bot', s ? renderSummary(s) : el('div', 'ai-bubble', t('aiNoResult')));
  log.scrollTop = Math.max(0, row.offsetTop - 10);
  playSound('reply');
  chips.hidden = true;
}

export function closeChat() {
  if (!panel) return;
  panel.hidden = true;
  document.querySelector('.ai-fab')?.setAttribute('aria-expanded', 'false');
  document.querySelector('.ai-fab')?.focus();
}

function build() {
  panel = el('aside', 'ai-chat');
  panel.setAttribute('role', 'dialog');
  panel.setAttribute('aria-label', t('aiTitle'));
  panel.hidden = true;

  const head = el('div', 'ai-head');
  const titles = el('div');
  titles.append(el('strong', '', t('aiTitle')), el('span', '', t('aiSub')));
  const close = el('button', 'ai-close', '×');
  close.type = 'button';
  close.setAttribute('aria-label', t('aiClose'));
  close.addEventListener('click', () => closeChat());
  const tools = el('div', 'ai-tools');
  const snd = el('button', 'ai-sound');
  snd.type = 'button';
  const syncSound = () => {
    const off = isMuted();
    snd.textContent = off ? '🔇' : '🔊';
    snd.setAttribute('aria-pressed', String(!off));
    snd.setAttribute('aria-label', t(off ? 'aiSoundOn' : 'aiSoundOff'));
    snd.title = snd.getAttribute('aria-label');
  };
  snd.addEventListener('click', () => {
    setMuted(!isMuted());
    syncSound();
    playSound('open');
  });
  syncSound();
  tools.append(snd, close);
  head.append(titles, tools);

  log = el('div', 'ai-log');
  log.setAttribute('aria-live', 'polite');
  say('bot', el('div', 'ai-bubble', t('aiGreeting')));

  chips = el('div', 'ai-chips');
  const questions = starterQuestions();
  if (document.querySelector('meta[name="template"][content="guide"]')) {
    const b = el('button', 'ai-chip ai-chip-main', `✦ ${t('aiSummarize')}`);
    b.type = 'button';
    b.addEventListener('click', summarize);
    chips.append(b);
  }
  questions.forEach((q) => {
    const b = el('button', 'ai-chip', q);
    b.type = 'button';
    b.addEventListener('click', () => reply(q));
    chips.append(b);
  });

  const form = el('form', 'ai-form');
  input = el('input');
  input.type = 'text';
  input.placeholder = t('aiPlaceholder');
  input.setAttribute('aria-label', t('aiPlaceholder'));
  input.autocomplete = 'off';
  const send = el('button', '', t('aiSend'));
  send.type = 'submit';
  form.append(input, send);
  form.addEventListener('submit', (e) => {
    e.preventDefault();
    const q = input.value.trim();
    if (!q) return;
    input.value = '';
    reply(q);
  });

  panel.append(head, log, chips, form);
  panel.addEventListener('keydown', (e) => { if (e.key === 'Escape') closeChat(); });
  document.body.append(panel);
}

/**
 * Opens the guide assistant.
 * @param {{question?: string, summarize?: boolean}} opts optional first action
 */
export default function openChat(opts = {}) {
  if (!panel) build();
  panel.hidden = false;
  playSound('open');
  document.querySelector('.ai-fab')?.setAttribute('aria-expanded', 'true');
  document.querySelector('.ai-fab')?.classList.remove('has-badge');
  document.querySelector('.ai-teaser')?.remove();
  if (opts.summarize) summarize();
  else if (opts.question) reply(opts.question);
  input.focus();
}
