import { t } from '../../scripts/i18n.js';

const KEY = 'eds-guide-checklist:';

function load(id) {
  try { return JSON.parse(localStorage.getItem(KEY + id)) || []; } catch (e) { return []; }
}

function save(id, state) {
  try {
    localStorage.setItem(KEY + id, JSON.stringify(state));
  } catch (e) {
    // storage unavailable
  }
}

/**
 * Interactive checklist. One row per item; ticks are remembered in this browser.
 * @param {Element} block the block
 */
export default function decorate(block) {
  const index = [...document.querySelectorAll('.checklist')].indexOf(block);
  const id = `${window.location.pathname}#${index}`;
  const items = [...block.children].map((row) => row.firstElementChild.innerHTML);
  const done = new Set(load(id));
  block.textContent = '';

  const head = document.createElement('div');
  head.className = 'checklist-head';
  const label = document.createElement('strong');
  const bar = document.createElement('div');
  bar.className = 'checklist-bar';
  const fill = document.createElement('span');
  bar.append(fill);
  const reset = document.createElement('button');
  reset.type = 'button';
  reset.textContent = t('reset');
  head.append(label, bar, reset);

  const ul = document.createElement('ul');
  const update = () => {
    const pct = Math.round((done.size / items.length) * 100);
    fill.style.width = `${pct}%`;
    label.textContent = t('checklistDone', { n: done.size, total: items.length });
    block.classList.toggle('complete', done.size === items.length);
    save(id, [...done]);
  };

  items.forEach((html, i) => {
    const li = document.createElement('li');
    const lab = document.createElement('label');
    const cb = document.createElement('input');
    cb.type = 'checkbox';
    cb.checked = done.has(i);
    cb.addEventListener('change', () => {
      if (cb.checked) done.add(i); else done.delete(i);
      li.classList.toggle('done', cb.checked);
      update();
    });
    const text = document.createElement('span');
    text.className = 'checklist-text';
    text.innerHTML = html;
    lab.append(cb, text);
    li.classList.toggle('done', cb.checked);
    li.append(lab);
    ul.append(li);
  });
  reset.addEventListener('click', () => {
    done.clear();
    ul.querySelectorAll('input').forEach((c) => { c.checked = false; c.closest('li').classList.remove('done'); });
    update();
  });
  block.append(head, ul);
  update();
}
