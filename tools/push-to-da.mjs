// Uploads content/*.html to da.live and (optionally) previews them.
// Usage: DA_TOKEN=<your-auth-token> node tools/push-to-da.mjs <org> <site> [--preview]
// DA_TOKEN: a da.live IMS bearer token. ADMIN_TOKEN: admin.hlx.page x-auth-token (only for --preview).
import { readdir, readFile } from 'node:fs/promises';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const [org, site, flag] = process.argv.slice(2);
if (!org || !site || !process.env.DA_TOKEN) {
  console.error('Usage: DA_TOKEN=... node tools/push-to-da.mjs <org> <site> [--preview]');
  process.exit(1);
}
const dir = join(dirname(fileURLToPath(import.meta.url)), '..', 'content');
for (const file of (await readdir(dir)).filter((f) => f.endsWith('.html'))) {
  const slug = file.replace('.html', '');
  const form = new FormData();
  form.append('data', new Blob([await readFile(join(dir, file))], { type: 'text/html' }), file);
  const res = await fetch(`https://admin.da.live/source/${org}/${site}/${slug}.html`, {
    method: 'POST', headers: { Authorization: `Bearer ${process.env.DA_TOKEN}` }, body: form,
  });
  console.log(res.ok ? 'uploaded' : `FAILED ${res.status}`, slug);
  if (res.ok && flag === '--preview') {
    const p = await fetch(`https://admin.hlx.page/preview/${org}/${site}/main/${slug === 'index' ? '' : slug}`, {
      method: 'POST', headers: { 'x-auth-token': process.env.ADMIN_TOKEN || '' },
    });
    console.log(p.ok ? '  previewed' : `  preview FAILED ${p.status}`);
  }
}
