function el(tag, props = {}, children = []) {
  const n = document.createElement(tag);
  Object.entries(props).forEach(([k, v]) => {
    if (k === 'text') n.textContent = v; else n[k] = v;
  });
  n.append(...children);
  return n;
}

function field(label, control) {
  return el('label', { className: 'cb-field' }, [el('span', { text: label }), control]);
}

function select(options, value) {
  const s = el('select');
  options.forEach(([v, t]) => s.append(el('option', { value: v, text: t })));
  s.value = value;
  return s;
}

async function copy(text, btn) {
  const old = btn.textContent;
  try { await navigator.clipboard.writeText(text); btn.textContent = 'Copied'; } catch (e) { btn.textContent = 'Press Ctrl+C'; }
  setTimeout(() => { btn.textContent = old; }, 1600);
}

function buildPermissions() {
  const rules = [];
  const orgId = el('input', { value: '<ORG_ID>', type: 'text' });
  const site = el('input', { value: 'example-site', type: 'text' });
  const scope = select([
    ['/ + **', 'Everything in the org (Adobe sample syntax)'],
    ['/{site}/**', 'One whole site'],
    ['/{site}/CONFIG', 'One site config only'],
    ['/{site}/drafts/**', 'A folder in a site (drafts)'],
    ['CONFIG', 'Org configuration'],
  ], '/{site}/**');
  const who = select([
    ['org', 'Everyone in the Adobe org'],
    ['group', 'An org group'],
    ['email', 'Specific emails'],
  ], 'group');
  const group = el('input', { value: 'authors', type: 'text' });
  const emails = el('input', { value: 'author@example.com', type: 'text' });
  const action = select([['read', 'read: view'], ['write', 'write: edit (includes delete)'], ['none', 'none: deny']], 'write');
  const groupField = field('Group name', group);
  const emailField = field('Emails (comma separated)', emails);
  const add = el('button', { type: 'button', className: 'cb-primary', text: 'Add rule' });
  const out = el('div', { className: 'cb-out' });
  const warn = el('p', { className: 'cb-warn' });

  const toggle = () => {
    groupField.hidden = who.value !== 'group';
    emailField.hidden = who.value !== 'email';
  };
  const path = () => scope.value.replace('{site}', site.value.trim() || 'example-site');
  const groups = () => {
    const o = orgId.value.trim() || '<ORG_ID>';
    if (who.value === 'org') return o;
    if (who.value === 'group') return `${o}/${group.value.trim() || 'authors'}`;
    return emails.value.trim();
  };

  const render = () => {
    const tsv = ['path\tgroups\tactions', ...rules.map((r) => `${r.path}\t${r.groups}\t${r.actions}`)].join('\n');
    const table = el('table');
    table.append(el('thead', {}, [el('tr', {}, ['path', 'groups', 'actions', ''].map((h) => el('th', { text: h })))]));
    const body = el('tbody');
    rules.forEach((r, i) => {
      const rm = el('button', { type: 'button', text: 'Remove', className: 'cb-link' });
      rm.addEventListener('click', () => { rules.splice(i, 1); render(); });
      body.append(el('tr', {}, [el('td', { text: r.path }), el('td', { text: r.groups }), el('td', { text: r.actions }), el('td', {}, [rm])]));
    });
    table.append(body);
    const cp = el('button', { type: 'button', className: 'cb-primary', text: 'Copy rows for the sheet' });
    cp.addEventListener('click', () => copy(tsv, cp));
    out.replaceChildren(rules.length ? table : el('p', { className: 'cb-empty', text: 'No rules yet. Pick a scope, who and an action, then click Add rule.' }), ...(rules.length ? [cp] : []));
    const hasOrgWide = rules.some((r) => r.path.startsWith('/ +'));
    warn.textContent = hasOrgWide ? 'Check wildcards: a rule for children may not cover the root folder. Compare with the sample table on the official permissions page.' : '';
  };
  add.addEventListener('click', () => { rules.push({ path: path(), groups: groups(), actions: action.value }); render(); });
  who.addEventListener('change', toggle);
  toggle();
  render();
  return [
    el('div', { className: 'cb-grid' }, [
      field('Org ID (Adobe Admin Console)', orgId), field('Site name', site), field('Where', scope),
      field('Who', who), groupField, emailField, field('Action', action),
    ]),
    add, out, warn,
  ];
}

function buildLibrary() {
  const org = el('input', { value: 'example-org', type: 'text' });
  const site = el('input', { value: 'example-site', type: 'text' });
  const names = el('textarea', { rows: 5, value: 'Carousel\nCards\nColumns' });
  const out = el('div', { className: 'cb-out' });

  const render = () => {
    const o = org.value.trim() || 'example-org';
    const s = site.value.trim() || 'example-site';
    const list = names.value.split('\n').map((n) => n.trim()).filter(Boolean);
    const slug = (n) => n.toLowerCase().replace(/\s+/g, '-');
    const blocks = ['name\tpath', ...list.map((n) => `${n}\thttps://content.da.live/${o}/${s}/library/blocks/${slug(n)}`)].join('\n');
    const cfg = ['title\tpath\tformat', `Blocks\thttps://main--${s}--${o}.aem.page/library/blocks.json\t`].join('\n');
    const mk = (title, hint, text) => {
      const pre = el('pre', {}, [el('code', { text })]);
      const b = el('button', { type: 'button', className: 'cb-primary', text: 'Copy' });
      b.addEventListener('click', () => copy(text, b));
      return el('div', { className: 'cb-card' }, [el('strong', { text: title }), el('p', { text: hint }), pre, b]);
    };
    out.replaceChildren(
      mk('1. The blocks sheet', 'Create a sheet named blocks in the library folder in da.live. One document per block goes in library/blocks/.', blocks),
      mk('2. The library tab in the site config', 'Open the site config, add a tab named library and paste this row. Adjust the path to the published URL of your blocks sheet.', cfg),
    );
  };
  [org, site, names].forEach((n) => n.addEventListener('input', render));
  render();
  return [el('div', { className: 'cb-grid' }, [field('Org', org), field('Site', site), field('Block names (one per line)', names)]), out];
}

/**
 * Interactive generator. Variants: permissions, library.
 * @param {Element} block the block
 */
export default function decorate(block) {
  const mode = block.classList.contains('library') ? 'library' : 'permissions';
  block.textContent = '';
  const title = mode === 'library' ? 'Library sheet generator' : 'Permissions row builder';
  const note = mode === 'library'
    ? 'Type your org, site and block names. Copy the generated rows into da.live.'
    : 'Build rows for the permissions tab, then paste them into the sheet. Nothing is sent anywhere.';
  const body = mode === 'library' ? buildLibrary() : buildPermissions();
  block.append(el('p', { className: 'cb-title', text: title }), el('p', { className: 'cb-note', text: note }), ...body);
}
