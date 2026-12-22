export default function decorate(block) {
  const ol = document.createElement('ol');
  [...block.children].forEach((row) => {
    const li = document.createElement('li');
    li.append(...[...row.children].flatMap((cell) => [...cell.childNodes]));
    ol.append(li);
  });
  block.replaceChildren(ol);
}
