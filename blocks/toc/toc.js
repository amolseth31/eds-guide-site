export default function decorate(block) {
  const heads = [...document.querySelectorAll('main .section:not(.toc-container, .blog-list-container) h2')];
  heads.forEach((h) => {
    if (!h.id) h.id = h.textContent.trim().toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  });
  if (heads.length < 2) {
    block.closest('.section')?.remove();
    return;
  }
  const nav = document.createElement('nav');
  nav.setAttribute('aria-label', 'On this page');
  const title = document.createElement('p');
  title.className = 'toc-title';
  title.textContent = 'On this page';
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
    new IntersectionObserver(([e]) => section.classList.toggle('visible', !e.isIntersecting)).observe(hero);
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
