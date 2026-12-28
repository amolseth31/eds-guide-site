import { localePath, DEFAULT_LOCALE, getLocale } from './i18n.js';

const IMAGE_PATH = /^\/?[\w\-./]+\.(jpe?g|png|webp|gif|avif|svg)(\?.*)?$/i;
const VIDEO_PATH = /\.(mp4|webm|mov)(\?.*)?$/i;
const YOUTUBE = /^https?:\/\/(www\.)?(youtube\.com\/watch\?v=|youtu\.be\/)([\w-]{6,})/i;

export function slugify(text) {
  const s = text.toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g, '')
    .replace(/[^\p{L}\p{N}]+/gu, '-')
    .replace(/^-+|-+$/g, '');
  return s || 'post';
}

/** Same title twice gets -2, -3 so every blog keeps its own anchor. */
export function uniqueSlugs(titles) {
  const seen = {};
  return titles.map((title) => {
    const base = slugify(title);
    seen[base] = (seen[base] || 0) + 1;
    return seen[base] > 1 ? `${base}-${seen[base]}` : base;
  });
}

function abs(src, base) {
  try { return new URL(src, base).href; } catch (e) { return src; }
}

function linesOf(cell) {
  if (!cell) return [];
  const paras = [...cell.querySelectorAll('p, li')].filter((p) => !p.querySelector('picture, img'));
  const texts = (paras.length ? paras.map((p) => p.textContent) : [cell.textContent])
    .map((x) => x.trim()).filter((x) => x && !IMAGE_PATH.test(x));
  return texts;
}

function imageIn(cell, base) {
  if (!cell) return null;
  const img = cell.querySelector('img');
  if (img) return { src: abs(img.getAttribute('src'), base), alt: img.alt || '' };
  if (cell.querySelector('a')) return null;
  const candidates = [...cell.querySelectorAll('p, li')].map((p) => p.textContent.trim());
  candidates.push(cell.textContent.trim());
  const txt = candidates.find((c) => IMAGE_PATH.test(c));
  return txt ? { src: abs(txt.replace(/^(?!\/)/, '/'), base), alt: '' } : null;
}

function mediaIn(cell, base) {
  if (!cell) return null;
  const link = cell.querySelector('a[href]');
  const href = link ? link.getAttribute('href') : '';
  if (href && VIDEO_PATH.test(href)) return { type: 'video', src: abs(href, base) };
  const yt = href && href.match(YOUTUBE);
  if (yt) return { type: 'embed', src: `https://www.youtube-nocookie.com/embed/${yt[3]}` };
  const txt = cell.textContent.trim();
  if (!link && VIDEO_PATH.test(txt)) return { type: 'video', src: abs(txt.replace(/^(?!\/)/, '/'), base) };
  const image = imageIn(cell, base);
  return image ? { type: 'image', ...image } : null;
}

/**
 * Splits the author lines into name, designation and date.
 * New layout: name, designation, date. A single "date · designation" line is still understood.
 */
function parseAuthor(lines) {
  const [name = '', second = '', third = ''] = lines;
  if (second.includes('·')) {
    const [date, ...rest] = second.split('·');
    return { name, date: date.trim(), designation: rest.join('·').trim() };
  }
  return { name, designation: second, date: third };
}

/** Priority is a whole number from 1 (shown first) to 5. Anything else means "not featured". */
function parsePriority(cell) {
  const n = Number((cell ? cell.textContent : '').trim());
  return Number.isInteger(n) && n >= 1 && n <= 5 ? n : null;
}

/**
 * Reads one authored Blog block.
 * Rows: title, text, image or video, author (picture, name, designation, date), priority 1-5.
 * Works on the raw block, before it is decorated.
 */
export function readPost(block, base = window.location.href) {
  const rows = [...block.children];
  const cell = (i) => (rows[i] ? rows[i].firstElementChild : null);
  const authorRow = rows[3] ? [...rows[3].children] : [];
  let authorImage = null;
  authorRow.forEach((c) => { authorImage = authorImage || imageIn(c, base); });
  const author = parseAuthor(authorRow.flatMap((c) => linesOf(c)));
  const title = (block.dataset.title || (cell(0) ? cell(0).textContent : '')).trim();
  const textCell = cell(1);
  return {
    title,
    textCell,
    excerpt: textCell ? textCell.textContent.trim().replace(/\s+/g, ' ') : '',
    media: mediaIn(cell(2), base),
    author: { ...author, image: authorImage },
    priority: parsePriority(cell(4)),
  };
}

/** Loads the posts from the Blogs page of the current language, falling back to English. */
export async function fetchPosts() {
  const candidates = [localePath('/blogs')];
  if (getLocale() !== DEFAULT_LOCALE) candidates.push(`/${DEFAULT_LOCALE}/blogs`);
  for (let i = 0; i < candidates.length; i += 1) {
    const path = candidates[i];
    try {
      // eslint-disable-next-line no-await-in-loop
      const resp = await fetch(`${path}.plain.html`);
      if (resp.ok) {
        // eslint-disable-next-line no-await-in-loop
        const doc = new DOMParser().parseFromString(await resp.text(), 'text/html');
        const base = new URL(path, window.location.origin).href;
        const blocks = [...doc.querySelectorAll('.blog')];
        blocks.forEach((b) => {
          const first = b.firstElementChild;
          b.dataset.title = (first ? first.textContent : '').trim();
        });
        const ids = uniqueSlugs(blocks.map((b) => b.dataset.title));
        return {
          path,
          posts: blocks
            .map((b, n) => ({ id: ids[n], ...readPost(b, base) }))
            .filter((p) => p.title),
        };
      }
    } catch (e) {
      // try the next candidate
    }
  }
  return { path: candidates[0], posts: [] };
}
