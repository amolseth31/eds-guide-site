import { t } from './i18n.js';
import { playSound, isMuted, setMuted } from './sound.js';
import { getTheme, setTheme } from './theme.js';
// eslint-disable-next-line import/no-unresolved
import { answer, summarizePage, starterQuestions } from './assistant.js?v=20270102';

const SMALL = [
  ['aiHowAre', /^(how are you|how r u|how('?s| is) it going|how do you do|what'?s up|wie geht'?s( dir)?|wie geht es dir|你好吗|最近怎么样)\b/i],
  ['aiWho', /^(who are you|what are you|what is your name|wer bist du|你是谁)\b/i],
  ['aiCan', /^(what can you do|how can you help|help me|help|was kannst du|你能做什么)\b/i],
  ['aiThanks', /^(thanks|thank you|thx|ty|danke|谢谢)\b/i],
  ['aiBye', /^(bye|goodbye|see you|tschüss|tschuss|再见)\b/i],
  ['aiHello', /^(hi+|hello|hey+|hallo|moin|你好|good (morning|afternoon|evening)|guten (morgen|tag|abend)|namaste|greetings)\b/i],
];

function tokensLeft(rest) {
  return rest.replace(/\b(there|assistant|bot|friend|buddy|pal|please|and|und)\b/gi, '').replace(/[^\p{L}\p{N}]/gu, '').length > 1;
}

/**
 * Splits leading small talk off a message.
 * @param {string} text the message
 * @returns {{keys: string[], rest: string}} replies to give and the remaining question
 */
function smallTalk(text) {
  let rest = text.trim();
  const keys = [];
  for (let i = 0; i < 4; i += 1) {
    const cur = rest;
    const hit = SMALL.find(([, re]) => re.test(cur));
    if (!hit) break;
    if (!keys.includes(hit[0])) keys.push(hit[0]);
    rest = cur.replace(hit[1], '').replace(/^[\s,.!?;:，。！？-]+/, '').trim();
  }
  const only = keys.length && !tokensLeft(rest);
  return { keys, rest: only ? '' : rest };
}

const THEME_WORDS = /(\b(theme|mode|dark|light|dunkel|hell|modus)\b|深色|浅色|暗|亮|主题|模式)/i;
const WANT_DARK = /(\b(dark|dunkel|night)\b|深色|暗)/i;
const WANT_LIGHT = /(\b(light|bright|hell|day)\b|浅色|亮|白)/i;

/** Returns 'dark', 'light', 'toggle' or null when the text is not a theme command. */
function themeCommand(text) {
  if (!THEME_WORDS.test(text) || text.length > 60 || /\?$/.test(text.trim())) return null;
  if (/(\b(toggle|switch|change|wechsel)\b|切换|换)/i.test(text) && !WANT_DARK.test(text)
    && !WANT_LIGHT.test(text)) return 'toggle';
  if (WANT_DARK.test(text)) return 'dark';
  if (WANT_LIGHT.test(text)) return 'light';
  return /(\btheme\b|主题|\bmodus\b)/i.test(text) ? 'toggle' : null;
}

let panel;
let log;
let input;
let chips;
let busy = false;
let lastQuestion = '';

const FOLLOW = /^(and|also|what about|how about|und|und was|wie ist es mit|那|还有)\b/i;

/** A short follow-up such as "and for staging?" is joined to the previous question. */
function withContext(q) {
  const short = q.trim().split(/\s+/).length <= 5;
  return lastQuestion && short && FOLLOW.test(q.trim()) ? `${lastQuestion} ${q}` : q;
}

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

function copyButton(text, label = t('aiCopy')) {
  const copy = el('button', 'ai-copy', label);
  copy.type = 'button';
  copy.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(text); copy.textContent = t('aiCopied'); } catch (e) { copy.textContent = '✕'; }
    setTimeout(() => { copy.textContent = label; }, 1600);
  });
  return copy;
}

function guideCard(it) {
  const card = el('div', 'ai-card');
  card.append(el('strong', '', it.heading));
  if (it.steps) {
    const shown = it.steps.slice(0, 6);
    const ol = el('ol', 'ai-steps');
    shown.forEach((x) => ol.append(el('li', '', x.length > 240 ? `${x.slice(0, 239)}…` : x)));
    card.append(ol);
    if (it.steps.length > shown.length) card.append(el('p', 'ai-meta', t('aiMoreSteps', { n: it.steps.length - shown.length })));
    (it.codes || []).forEach((code) => {
      const pre = el('pre');
      pre.append(el('code', '', code));
      card.append(copyButton(code), pre);
    });
  } else if (it.code) {
    const pre = el('pre');
    pre.append(el('code', '', it.text));
    card.append(copyButton(it.text), pre);
  } else {
    card.append(el('p', '', it.text));
  }
  card.append(sourceLink(it.title, it.path));
  return card;
}

function linkList(heading, links) {
  const wrap = el('div', 'ai-refgroup');
  wrap.append(el('p', 'ai-meta', heading));
  const ul = el('ul', 'ai-links');
  links.forEach((l) => {
    const li = el('li');
    const a = el('a', '', l.ext ? `${l.title} ↗` : l.title);
    a.href = l.url;
    if (l.ext) { a.target = '_blank'; a.rel = 'noopener'; }
    li.append(a);
    ul.append(li);
  });
  wrap.append(ul);
  return wrap;
}

/** The links at the end of an answer: our guides first, then Adobe's docs, each page once. */
function references(items, pages, official, extra = []) {
  const guides = [];
  const add = (list, title, url, ext) => {
    if (!list.some((x) => x.url === url)) list.push({ title, url, ext });
  };
  extra.forEach((g) => add(guides, g.title, g.path, false));
  items.forEach((i) => add(guides, i.title, i.path, false));
  pages.forEach((p) => add(guides, p.title, p.path, false));
  const docs = [];
  if (official) {
    official.items.forEach((i) => add(docs, i.title, i.url, true));
    official.pages.forEach((p) => add(docs, p.title, p.url, true));
  }
  if (!guides.length && !docs.length) return null;
  const box = el('div', 'ai-refs');
  box.append(el('p', 'ai-lead', t('aiReferences')));
  if (guides.length) box.append(linkList(t('aiRefGuides'), guides.slice(0, 4)));
  if (docs.length) box.append(linkList(t('aiRefDocs'), docs.slice(0, 4)));
  const all = [...guides.slice(0, 4), ...docs.slice(0, 4)]
    .map((l) => `${l.title}: ${new URL(l.url, window.location.origin).href}`).join('\n');
  box.append(copyButton(all, t('aiCopyLinks')));
  return box;
}

function playbookCard(pb) {
  const card = el('div', `ai-card ai-playbook ai-${pb.kind}`);
  card.append(el('span', 'ai-kind', t(pb.kind === 'fix' ? 'aiKindFix' : 'aiKindHow')), el('strong', '', pb.title));
  const ol = el('ol', 'ai-steps');
  pb.steps.forEach((x) => ol.append(el('li', '', x)));
  card.append(ol);
  if (pb.tip) card.append(el('p', 'ai-tip', pb.tip));
  card.append(copyButton(pb.steps.map((x, i) => `${i + 1}. ${x}`).join('\n')));
  return card;
}

function renderAnswer({
  items, pages, official, corrected, task, loose, playbooks, onPick,
}) {
  const box = el('div', 'ai-bubble');
  if (corrected) box.append(el('p', 'ai-meta', t('aiShowingFor', { q: corrected })));
  const hasOfficial = official && official.items.length;
  const [main, ...others] = playbooks || [];
  if (main) {
    box.append(el('p', 'ai-lead', t(main.kind === 'fix' ? 'aiFixLead' : 'aiHowLead')), playbookCard(main));
    if (others.length && onPick) {
      box.append(el('p', 'ai-meta', t('aiAlso')));
      const row = el('div', 'ai-chips');
      others.forEach((o) => {
        const b = el('button', 'ai-chip', o.title);
        b.type = 'button';
        b.addEventListener('click', () => onPick(o));
        row.append(b);
      });
      box.append(row);
    }
  }
  if (!items.length && !hasOfficial && !main) {
    box.append(el('p', '', t('aiNoResult')));
  } else {
    if (items.length) {
      let lead = task ? 'aiHowLead' : 'aiFound';
      if (loose) lead = 'aiClosest';
      box.append(el('p', 'ai-lead', t(lead)));
      items.forEach((it) => box.append(guideCard(it)));
    }
    renderOfficial(box, official);
  }
  const refs = references(items, pages, official, main ? main.guides : []);
  if (refs) box.append(refs);
  else {
    const more = el('a', 'ai-src', t('aiOpenDocs'));
    more.href = 'https://www.aem.live/docs/';
    more.target = '_blank';
    more.rel = 'noopener';
    box.append(more);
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

function showPlaybook(pb) {
  say('user', el('div', 'ai-bubble', pb.title));
  const row = say('bot', renderAnswer({
    items: [],
    pages: [],
    official: { items: [], pages: pb.docs.map((d) => ({ title: d.title, url: d.url })) },
    playbooks: [pb],
    task: true,
  }));
  log.scrollTop = Math.max(0, row.offsetTop - 10);
  playSound('reply');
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
    } else {
      const talk = smallTalk(question);
      const hello = talk.keys.length ? el('div', 'ai-bubble', talk.keys.map((k) => t(k)).join(' ')) : null;
      if (hello && !talk.rest) {
        wait.replaceChildren(hello);
      } else {
        const asked = talk.rest || question;
        const res = await answer(withContext(asked));
        lastQuestion = asked;
        const out = renderAnswer({ ...res, onPick: showPlaybook });
        if (hello) {
          wait.classList.add('ai-multi');
          wait.replaceChildren(hello, out);
        } else {
          wait.replaceChildren(out);
        }
      }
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
