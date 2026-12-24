export default function decorate(block) {
  const rows = [...block.children];
  const list = document.createElement('div');
  list.className = 'tabs-list';
  list.setAttribute('role', 'tablist');
  const panels = [];
  rows.forEach((row, i) => {
    const [label, content] = row.children;
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'tabs-tab';
    btn.id = `tab-${i}-${Math.random().toString(36).slice(2, 7)}`;
    btn.setAttribute('role', 'tab');
    btn.textContent = label.textContent.trim();
    content.className = 'tabs-panel';
    content.setAttribute('role', 'tabpanel');
    content.setAttribute('aria-labelledby', btn.id);
    btn.addEventListener('click', () => {
      panels.forEach((p) => { p.panel.hidden = true; p.btn.setAttribute('aria-selected', 'false'); });
      content.hidden = false;
      btn.setAttribute('aria-selected', 'true');
    });
    panels.push({ btn, panel: content });
    list.append(btn);
    row.remove();
  });
  block.append(list, ...panels.map((p) => p.panel));
  if (panels.length) panels[0].btn.click();
}
