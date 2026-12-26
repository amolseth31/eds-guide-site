import { t } from '../../scripts/i18n.js';

export default function decorate(block) {
  const heads = [...document.querySelectorAll('main .section:not(.toc-container, .blog-list-container) h2')];
  heads.forEach((h) => {
    if (!h.id) h.id = h.textContent.trim().toLowerCase().replace(/[^\p{L}\p{N}]+/gu, '-').replace(/^-|-$/g, '');
  });
  if (heads.length < 2) {
    block.closest('.section')?.remove();
    return;
  }
  const nav = document.createElement('nav');
  nav.setAttribute('aria-label', t('onThisPage'));
  const title = document.createElement('p');
  title.className = 'toc-title';
  title.textContent = t('onThisPage');
  const ul = document.createElement('ul');
  heads.forEach((h) => {
    const li = document.createElement('li');
    const a = document.createElement('a');
    a.href = `#${h.id}`;
    a.textContent = h.textContent;
    li.append(a);
    ul.append(li);
  });
  nav.append(title, ul);
  block.replaceChildren(nav);

  const section = block.closest('.section');
  const hero = document.querySelector('.article-header-container');
  if (section && hero && 'IntersectionObserver' in window) {
    const state = { past: false, ends: new Set() };
    const update = () => section.classList.toggle('visible', state.past && !state.ends.size);
    new IntersectionObserver(([e]) => {
      state.past = !e.isIntersecting;
      update();
    }).observe(hero);
    // hide the floating list once the end of the article (more guides / footer) is reached
    [document.querySelector('.blog-list-container'), document.querySelector('footer')]
      .filter(Boolean).forEach((el) => {
        new IntersectionObserver(([e]) => {
          state.ends[e.isIntersecting ? 'add' : 'delete'](el);
          update();
        }).observe(el);
      });
  }

  if ('IntersectionObserver' in window) {
    const links = new Map(heads.map((h, i) => [h, ul.children[i].firstElementChild]));
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => {
        if (e.isIntersecting) {
          ul.querySelectorAll('a').forEach((a) => a.classList.remove('active'));
          links.get(e.target).classList.add('active');
        }
      });
    }, { rootMargin: '0px 0px -70% 0px' });
    heads.forEach((h) => io.observe(h));
  }
}
