import { fetchPosts } from '../../scripts/blogs.js';
import { t } from '../../scripts/i18n.js';

function mediaEl(post) {
  const wrap = document.createElement('div');
  wrap.className = 'blog-slider-media';
  const m = post.media;
  if (m && m.type === 'image') {
    const img = document.createElement('img');
    img.src = m.src;
    img.alt = '';
    img.loading = 'lazy';
    wrap.append(img);
  } else if (m && m.type === 'video') {
    const v = document.createElement('video');
    v.src = `${m.src}#t=0.1`;
    v.muted = true;
    v.playsInline = true;
    v.preload = 'metadata';
    v.tabIndex = -1;
    wrap.append(v);
    wrap.classList.add('is-video');
  }
  return wrap;
}

function card(post, pagePath) {
  const li = document.createElement('li');
  li.className = 'blog-slider-card';
  const a = document.createElement('a');
  a.href = `${pagePath}#${post.id}`;
  a.append(mediaEl(post));
  const body = document.createElement('div');
  body.className = 'blog-slider-body';
  const h3 = document.createElement('h3');
  h3.textContent = post.title;
  body.append(h3);
  if (post.excerpt) {
    const p = document.createElement('p');
    p.textContent = post.excerpt.length > 130 ? `${post.excerpt.slice(0, 127).trim()}...` : post.excerpt;
    body.append(p);
  }
  if (post.author.name) {
    const by = document.createElement('span');
    by.className = 'blog-slider-author';
    if (post.author.image) {
      const img = document.createElement('img');
      img.src = post.author.image.src;
      img.alt = '';
      img.width = 36;
      img.height = 36;
      img.loading = 'lazy';
      by.append(img);
    }
    const who = document.createElement('span');
    const name = document.createElement('strong');
    name.textContent = post.author.name;
    who.append(name);
    if (post.author.designation) {
      const role = document.createElement('em');
      role.textContent = post.author.designation;
      who.append(role);
    }
    by.append(who);
    body.append(by);
  }
  a.append(body);
  li.append(a);
  return li;
}

function arrow(dir) {
  const b = document.createElement('button');
  b.type = 'button';
  b.className = `blog-slider-nav blog-slider-${dir}`;
  b.setAttribute('aria-label', t(dir === 'prev' ? 'sliderPrev' : 'sliderNext'));
  b.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${dir === 'prev' ? 'M15 5l-7 7 7 7' : 'M9 5l7 7-7 7'}" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
  return b;
}

export default async function decorate(block) {
  const heading = block.textContent.trim();
  const limit = Number(block.dataset.limit) || 8;
  block.textContent = '';
  const { path, posts: fetched } = await fetchPosts();
  // only posts with a priority from 1 to 5, lowest number first (ties keep page order)
  const posts = fetched
    .map((p, n) => ({ ...p, n }))
    .filter((p) => p.priority)
    .sort((a, b) => a.priority - b.priority || a.n - b.n);
  if (!posts.length) {
    block.closest('.blog-slider-wrapper')?.remove();
    return;
  }

  const head = document.createElement('div');
  head.className = 'blog-slider-head';
  if (heading) {
    const h = document.createElement('h2');
    h.textContent = heading;
    head.append(h);
  }
  const all = document.createElement('a');
  all.className = 'blog-slider-all';
  all.href = path;
  all.textContent = t('allBlogs');
  head.append(all);

  const track = document.createElement('ul');
  track.className = 'blog-slider-track';
  track.tabIndex = 0;
  posts.slice(0, limit).forEach((p) => track.append(card(p, path)));

  const prev = arrow('prev');
  const next = arrow('next');
  const stage = document.createElement('div');
  stage.className = 'blog-slider-stage';
  stage.append(prev, track, next);
  block.append(head, stage);

  const step = () => Math.max(260, track.clientWidth * 0.8);
  const update = () => {
    const max = track.scrollWidth - track.clientWidth - 2;
    prev.hidden = track.scrollLeft <= 2;
    next.hidden = track.scrollLeft >= max;
  };
  prev.addEventListener('click', () => track.scrollBy({ left: -step(), behavior: 'smooth' }));
  next.addEventListener('click', () => track.scrollBy({ left: step(), behavior: 'smooth' }));
  track.addEventListener('scroll', update, { passive: true });
  window.addEventListener('resize', update);
  update();
  setTimeout(update, 400);
}
