/**
 * Data table. First row is the header row, every other row is a data row.
 * Authored as a block so da.live does not rewrite it.
 * @param {Element} block The block element
 */
export default function decorate(block) {
  const rows = [...block.children];
  if (!rows.length) return;
  const table = document.createElement('table');
  const thead = document.createElement('thead');
  const tbody = document.createElement('tbody');
  rows.forEach((row, i) => {
    const tr = document.createElement('tr');
    [...row.children].forEach((cell) => {
      const el = document.createElement(i === 0 ? 'th' : 'td');
      if (i === 0) el.scope = 'col';
      el.append(...cell.childNodes);
      tr.append(el);
    });
    (i === 0 ? thead : tbody).append(tr);
  });
  table.append(thead, tbody);
  const wrap = document.createElement('div');
  wrap.className = 'data-table-scroll';
  wrap.append(table);
  block.replaceChildren(wrap);
}
