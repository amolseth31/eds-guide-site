export default function decorate(block) {
  const img = block.querySelector('img');
  if (!img) return;
  const cells = [...block.querySelectorAll(':scope > div > div')];
  const captionCell = cells.find((c) => !c.querySelector('img') && c.textContent.trim());
  const caption = captionCell ? captionCell.textContent.trim() : img.alt;
  img.loading = 'lazy';
  const figure = document.createElement('figure');
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'figure-zoom';
  button.setAttribute('aria-label', `Enlarge image: ${caption || 'screenshot'}`);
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
