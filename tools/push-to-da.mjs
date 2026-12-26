// Uploads images/, icons/ and content/*.html to da.live and (optionally) previews the pages.
// Usage: DA_TOKEN=<your-auth-token> node tools/push-to-da.mjs <org> <site> [--preview] [--no-assets]
// DA_TOKEN: a da.live IMS bearer token. ADMIN_TOKEN: admin.hlx.page x-auth-token (only for --preview).
import { readdir, readFile } from 'node:fs/promises';
import { join, dirname, extname } from 'node:path';
import { fileURLToPath } from 'node:url';

const args = process.argv.slice(2);
const flags = args.filter((a) => a.startsWith('--'));
const [org, site] = args.filter((a) => !a.startsWith('--'));
if (!org || !site || !process.env.DA_TOKEN) {
  console.error('Usage: DA_TOKEN=... node tools/push-to-da.mjs <org> <site> [--preview] [--no-assets]');
  process.exit(1);
}
const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const auth = { Authorization: `Bearer ${process.env.DA_TOKEN}` };
const TYPES = {
  '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.gif': 'image/gif', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.html': 'text/html',
};

async function walk(base, rel = '') {
  const out = [];
  for (const e of await readdir(join(base, rel), { withFileTypes: true })) {
    const p = join(rel, e.name);
    if (e.isDirectory()) out.push(...await walk(base, p));
    else out.push(p);
  }
  return out;
}

async function upload(daPath, filePath, type) {
  const form = new FormData();
  form.append('data', new Blob([await readFile(filePath)], { type }), daPath.split('/').pop());
  return fetch(`https://admin.da.live/source/${org}/${site}/${daPath}`, { method: 'POST', headers: auth, body: form });
}

if (!flags.includes('--no-assets')) {
  for (const folder of ['images', 'icons']) {
    let files = [];
    try { files = await walk(join(root, folder)); } catch { console.log(`skip ${folder}/ (not found)`); }
    for (const f of files) {
      const type = TYPES[extname(f).toLowerCase()];
      if (!type) continue;
      const daPath = `${folder}/${f.split('\\').join('/')}`;
      const res = await upload(daPath, join(root, folder, f), type);
      console.log(res.ok ? 'uploaded' : `FAILED ${res.status}`, daPath);
    }
  }
}

const dir = join(root, 'content');
// includes locale folders such as content/de and content/zh
for (const file of (await walk(dir)).filter((f) => f.endsWith('.html') || f.endsWith('.json'))) {
  const isJson = file.endsWith('.json');
  const slug = isJson ? file.split('\\').join('/') : file.split('\\').join('/').replace('.html', '').replace(/(^|\/)index$/, '$1').replace(/\/$/, '') || 'index';
  const daPath = `${file.split('\\').join('/')}`;
  const res = await upload(daPath, join(dir, file), isJson ? 'application/json' : 'text/html');
  console.log(res.ok ? 'uploaded' : `FAILED ${res.status}`, daPath);
  if (res.ok && flags.includes('--preview')) {
    const p = await fetch(`https://admin.hlx.page/preview/${org}/${site}/main/${slug === 'index' ? '' : slug}`, {
      method: 'POST', headers: { 'x-auth-token': process.env.ADMIN_TOKEN || '' },
    });
    console.log(p.ok ? '  previewed' : `  preview FAILED ${p.status}`);
  }
}
