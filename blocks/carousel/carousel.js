import { createOptimizedPicture } from '../../scripts/aem.js';

const IMAGE_PATH = /^\/?[\w\-./]+\.(jpe?g|png|webp|gif|avif)$/i;
const VIDEO_PATH = /\.(mp4|webm|mov)(\?.*)?$/i;

/**
 * Reads one authored row and returns { media, poster, text } for it.
 * Authored layouts (one row per slide):
 *   image slide: | image | caption (optional) |
 *   video slide: | link to .mp4 | poster image (optional) | caption (optional) |
 * Any other link in a row becomes a call-to-action button on the slide.
 */
function readRow(row) {
  const cells = [...row.children];
  const links = [...row.querySelectorAll('a[href]')];
  const videoLink = links.find((a) => VIDEO_PATH.test(a.getAttribute('href')));
  const cta = links.find((a) => a !== videoLink);
  const video = videoLink ? videoLink.getAttribute('href') : '';
  const textOf = (c) => c.textContent.trim();
  let image = null;
  let imageCell = null;
  cells.forEach((c) => {
    if (image) return;
    const pic = c.querySelector('picture, img');
    if (pic) { image = pic; imageCell = c; return; }
    if (!c.querySelector('a') && IMAGE_PATH.test(textOf(c))) {
      const img = document.createElement('img');
      img.src = textOf(c).replace(/^(?!\/)/, '/');
      image = img;
      imageCell = c;
    }
  });
  const textCells = cells.filter((c) => c !== imageCell && !c.querySelector('a')
    && c.textContent.trim() && !IMAGE_PATH.test(textOf(c)));
  return {
    video, image, textCells, cta,
  };
}

function buildSlide(row, index, total) {
  const {
    video, image, textCells, cta,
  } = readRow(row);
  const li = document.createElement('li');
  li.className = 'carousel-slide';
  li.setAttribute('role', 'group');
  li.setAttribute('aria-roledescription', 'slide');
  li.setAttribute('aria-label', `${index + 1} of ${total}`);
  const text = textCells.map((c) => c.textContent.trim()).filter(Boolean);
  const alt = text[0] || '';

  if (video) {
    const v = document.createElement('video');
    v.src = video;
    v.muted = true;
    v.loop = true;
    v.playsInline = true;
    // decorative looping video: no pause, seek, volume, fullscreen or download controls
    v.controls = false;
    v.removeAttribute('controls');
    v.disablePictureInPicture = true;
    v.setAttribute('controlsList', 'nodownload nofullscreen noplaybackrate noremoteplayback');
    v.addEventListener('contextmenu', (e) => e.preventDefault());
    v.preload = 'none';
    v.setAttribute('aria-label', alt || 'Video');
    if (image) v.poster = image.currentSrc || image.src || image.querySelector('img').src;
    li.append(v);
    li.classList.add('carousel-video');
  } else if (image) {
    const img = image.tagName === 'PICTURE' ? image.querySelector('img') : image;
    if (image.tagName === 'PICTURE') {
      const pic = createOptimizedPicture(img.src, alt, index === 0, [{ media: '(min-width: 900px)', width: '2000' }, { width: '900' }]);
      li.append(pic);
    } else {
      img.alt = alt;
      img.loading = index === 0 ? 'eager' : 'lazy';
      img.decoding = 'async';
      li.append(img);
    }
  }

  if (text.length) {
    const cap = document.createElement('div');
    cap.className = 'carousel-caption';
    const [title, ...rest] = text;
    const h = document.createElement('strong');
    h.textContent = title;
    cap.append(h);
    if (rest.length) {
      const p = document.createElement('span');
      p.textContent = rest.join(' ');
      cap.append(p);
    }
    if (cta) {
      const a = document.createElement('a');
      a.className = 'carousel-cta';
      a.href = cta.getAttribute('href');
      a.textContent = cta.textContent.trim() || 'Learn more';
      cap.append(a);
    }
    li.append(cap);
  }
  return li;
}

export default function decorate(block) {
  const rows = [...block.children];
  const autoplay = block.classList.contains('autoplay');
  const slides = rows.map((row, i) => buildSlide(row, i, rows.length));
  block.textContent = '';
  if (!slides.length) return;

  block.setAttribute('role', 'region');
  block.setAttribute('aria-roledescription', 'carousel');
  block.setAttribute('aria-label', 'Image and video carousel');

  const track = document.createElement('ul');
  track.className = 'carousel-track';
  track.tabIndex = 0;
  track.append(...slides);
  block.append(track);

  const dots = document.createElement('div');
  dots.className = 'carousel-dots';
  let current = 0;

  const show = (i, smooth = true) => {
    const n = (i + slides.length) % slides.length;
    track.scrollTo({ left: slides[n].offsetLeft - track.offsetLeft, behavior: smooth ? 'smooth' : 'auto' });
  };

  if (slides.length > 1) {
    const mk = (cls, label, dir) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.className = `carousel-nav ${cls}`;
      b.setAttribute('aria-label', label);
      b.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${dir > 0 ? 'M9 5l7 7-7 7' : 'M15 5l-7 7 7 7'}" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
      b.addEventListener('click', () => show(current + dir));
      return b;
    };
    block.append(mk('carousel-prev', 'Previous slide', -1), mk('carousel-next', 'Next slide', 1));
    slides.forEach((s, i) => {
      const d = document.createElement('button');
      d.type = 'button';
      d.setAttribute('aria-label', `Go to slide ${i + 1}`);
      d.addEventListener('click', () => show(i));
      dots.append(d);
    });
    block.append(dots);
  }

  const syncActive = (i) => {
    current = i;
    slides.forEach((s, n) => {
      s.classList.toggle('active', n === i);
      s.toggleAttribute('inert', false);
      const v = s.querySelector('video');
      if (v && n !== i) v.pause();
    });
    [...dots.children].forEach((d, n) => d.setAttribute('aria-current', n === i ? 'true' : 'false'));
    const v = slides[i].querySelector('video');
    if (v && autoplay === false && v.dataset.started !== 'yes') {
      v.dataset.started = 'yes';
    }
    if (v) v.play().catch(() => {});
  };

  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => { if (e.isIntersecting) syncActive(slides.indexOf(e.target)); });
  }, { root: track, threshold: 0.6 });
  slides.forEach((s) => io.observe(s));
  syncActive(0);
  const motionOk = !window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const first = slides[0].querySelector('video');
  if (first && !(autoplay && motionOk)) first.pause();
  if (autoplay && motionOk && slides.length > 1) {
    // in autoplay mode a video plays once, then the carousel moves on
    slides.forEach((sl) => {
      const v = sl.querySelector('video');
      if (!v) return;
      v.loop = false;
      v.addEventListener('ended', () => show(slides.indexOf(sl) + 1));
    });
  }

  track.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowRight') { e.preventDefault(); show(current + 1); }
    if (e.key === 'ArrowLeft') { e.preventDefault(); show(current - 1); }
  });

  if (autoplay && slides.length > 1 && motionOk) {
    let timer;
    const stop = () => { clearInterval(timer); timer = null; };
    const start = () => {
      stop();
      timer = setInterval(() => {
        const v = slides[current].querySelector('video');
        if (v && !v.paused) return; // let a playing video finish its view
        show(current + 1);
      }, 5000);
    };
    block.addEventListener('mouseenter', stop);
    block.addEventListener('mouseleave', start);
    block.addEventListener('focusin', stop);
    block.addEventListener('focusout', start);
    new IntersectionObserver(([e]) => (e.isIntersecting ? start() : stop())).observe(block);
  }
}
