export default function decorate(block) {
  const type = ['warning', 'tip'].find((t) => block.classList.contains(t)) || 'note';
  block.setAttribute('role', 'note');
  block.dataset.type = type;
  const cell = block.querySelector(':scope > div > div');
  if (cell) block.replaceChildren(...cell.childNodes);
}
