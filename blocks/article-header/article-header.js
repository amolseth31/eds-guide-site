import { getMetadata } from '../../scripts/aem.js';
import { t, getLocale } from '../../scripts/i18n.js';

function readingTime(main) {
  const text = (main.textContent || '').trim();
  // Chinese has no spaces between words: count characters instead
  const units = getLocale() === 'zh' ? text.length / 450 : text.split(/\s+/).length / 200;
  return Math.max(1, Math.round(units));
}

export default function decorate(block) {
  const main = document.querySelector('main');
  const category = getMetadata('category');
  const title = getMetadata('og:title') || document.title;
  const desc = getMetadata('description');
  const image = getMetadata('og:image');
  const tags = (getMetadata('tags') || '').split(',').map((tag) => tag.trim()).filter(Boolean);

  const wrap = document.createElement('div');
  wrap.className = 'article-header-text';
  if (category) {
    const pill = document.createElement('span');
    pill.className = 'article-header-category';
    pill.textContent = category;
    wrap.append(pill);
  }
  const h1 = document.createElement('h1');
  h1.textContent = title;
  wrap.append(h1);
  if (desc) {
    const p = document.createElement('p');
    p.className = 'article-header-desc';
    p.textContent = desc;
    wrap.append(p);
  }
  const meta = document.createElement('p');
  meta.className = 'article-header-meta';
  meta.textContent = t('minRead', { n: readingTime(main) });
  wrap.append(meta);
  if (tags.length) {
    const ul = document.createElement('ul');
    ul.className = 'article-header-tags';
    tags.forEach((tag) => {
      const li = document.createElement('li');
      li.textContent = tag;
      ul.append(li);
    });
    wrap.append(ul);
  }
  block.replaceChildren(wrap);

  if (image) {
    try {
      const src = new URL(image, window.location).pathname;
      const img = document.createElement('img');
      img.src = src;
      img.alt = '';
      img.loading = 'eager';
      const fig = document.createElement('div');
      fig.className = 'article-header-image';
      fig.append(img);
      block.append(fig);
    } catch (e) { /* ignore bad image url */ }
  }
}
