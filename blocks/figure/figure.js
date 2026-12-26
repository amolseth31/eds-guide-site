import { t } from '../../scripts/i18n.js';

export default function decorate(block) {
  const cells = [...block.querySelectorAll(':scope > div > div')];
  let img = block.querySelector('img');
  if (!img) {
    // image authored as a plain text path (e.g. /images/setup/image1.png) so the
    // content pipeline leaves it alone; the image is served from the code repo
    const pathCell = cells.find((c) => /^\/?images\//.test(c.textContent.trim()));
    if (!pathCell) return;
    img = document.createElement('img');
    const caption0 = cells.find((c) => c !== pathCell);
    img.src = pathCell.textContent.trim().replace(/^(?!\/)/, '/');
    img.alt = caption0 ? caption0.textContent.trim() : '';
    pathCell.replaceChildren(img);
  }
  const captionCell = cells.find((c) => !c.querySelector('img') && c.textContent.trim());
  const caption = captionCell ? captionCell.textContent.trim() : img.alt;
  img.loading = 'lazy';
  const figure = document.createElement('figure');
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'figure-zoom';
  button.setAttribute('aria-label', `${t('enlarge')}: ${caption || ''}`);
  button.append(img);
  figure.append(button);
  if (caption) {
    const fc = document.createElement('figcaption');
    fc.textContent = caption;
    figure.append(fc);
  }
  block.replaceChildren(figure);

  button.addEventListener('click', () => {
    const dlg = document.createElement('dialog');
    dlg.className = 'figure-dialog';
    const big = document.createElement('img');
    big.src = img.currentSrc || img.src;
    big.alt = img.alt;
    dlg.append(big);
    dlg.addEventListener('click', () => dlg.close());
    dlg.addEventListener('close', () => dlg.remove());
    document.body.append(dlg);
    dlg.showModal();
  });
}
