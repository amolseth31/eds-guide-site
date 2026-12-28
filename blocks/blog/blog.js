import { readPost, uniqueSlugs } from '../../scripts/blogs.js';

function buildMedia(media, title) {
  const wrap = document.createElement('div');
  wrap.className = 'blog-media';
  if (media.type === 'video') {
    const v = document.createElement('video');
    v.src = media.src;
    v.controls = true;
    v.playsInline = true;
    v.preload = 'metadata';
    v.setAttribute('aria-label', title);
    wrap.append(v);
  } else if (media.type === 'embed') {
    const f = document.createElement('iframe');
    f.src = media.src;
    f.title = title;
    f.loading = 'lazy';
    f.allow = 'accelerometer; encrypted-media; picture-in-picture';
    f.allowFullscreen = true;
    wrap.append(f);
  } else {
    const img = document.createElement('img');
    img.src = media.src;
    img.alt = media.alt || '';
    img.loading = 'lazy';
    img.decoding = 'async';
    wrap.append(img);
  }
  return wrap;
}

function buildAuthor(author) {
  if (!author.name && !author.image) return null;
  const card = document.createElement('aside');
  card.className = 'blog-author';
  if (author.image) {
    const img = document.createElement('img');
    img.src = author.image.src;
    img.alt = author.name || '';
    img.width = 200;
    img.height = 200;
    img.loading = 'lazy';
    card.append(img);
  }
  const who = document.createElement('p');
  if (author.name) {
    const name = document.createElement('strong');
    name.textContent = author.name;
    who.append(name);
  }
  ['designation', 'date'].forEach((key) => {
    if (!author[key]) return;
    const line = document.createElement('span');
    line.className = `blog-author-${key}`;
    line.textContent = author[key];
    who.append(line);
  });
  card.append(who);
  return card;
}

function highlightHash() {
  const id = decodeURIComponent(window.location.hash.slice(1));
  document.querySelectorAll('.blog.blog-target').forEach((b) => b.classList.remove('blog-target'));
  const el = id ? document.getElementById(id) : null;
  if (!el || !el.classList.contains('blog')) return;
  el.classList.add('blog-target');
  const calm = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  el.scrollIntoView({ behavior: calm ? 'auto' : 'smooth', block: 'start' });
}

export default function decorate(block) {
  const all = [...document.querySelectorAll('main .blog')];
  all.forEach((b) => {
    if (!b.dataset.title) b.dataset.title = (b.firstElementChild ? b.firstElementChild.textContent : '').trim();
  });
  const ids = uniqueSlugs(all.map((b) => b.dataset.title));
  const post = readPost(block);

  block.id = ids[all.indexOf(block)];
  block.textContent = '';
  block.classList.add('blog-post');

  if (post.media) block.append(buildMedia(post.media, post.title));
  const body = document.createElement('div');
  body.className = 'blog-body';
  const main = document.createElement('div');
  main.className = 'blog-main';
  const h2 = document.createElement('h2');
  h2.textContent = post.title;
  main.append(h2);
  if (post.textCell) {
    const text = document.createElement('div');
    text.className = 'blog-text';
    [...post.textCell.childNodes].forEach((n) => text.append(n.cloneNode(true)));
    main.append(text);
  }
  body.append(main);
  const author = buildAuthor(post.author);
  if (author) body.append(author);
  block.append(body);

  // jump to a post that was linked with /blogs#post-id, once the layout has settled
  if (!window.blogHashBound) {
    window.blogHashBound = true;
    window.addEventListener('hashchange', highlightHash);
    window.addEventListener('load', () => setTimeout(highlightHash, 200));
  }
  if (window.location.hash.slice(1) === block.id) setTimeout(highlightHash, 150);
}
