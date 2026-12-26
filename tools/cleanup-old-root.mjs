// Removes the OLD root-level pages from da.live and unpublishes them, after the pages moved to /en/.
// Dry run by default: it only prints what it would do.
// Usage: DA_TOKEN=<your-auth-token> ADMIN_TOKEN=<your-auth-token> node tools/cleanup-old-root.mjs <org> <site> [--apply]
const args = process.argv.slice(2);
const apply = args.includes('--apply');
const [org, site] = args.filter((a) => !a.startsWith('--'));
if (!org || !site) {
  console.error('Usage: DA_TOKEN=... ADMIN_TOKEN=... node tools/cleanup-old-root.mjs <org> <site> [--apply]');
  process.exit(1);
}
const OLD = [
  'index', 'nav', 'footer', 'guides', 'faq', 'glossary', 'official-docs', 'embitel',
  'add-site-to-cloud-manager', 'admin-tools', 'assets', 'build-your-site', 'content-fragments',
  'create-a-block', 'create-carousel-block', 'dalive-config', 'languages', 'locales', 'metadata',
  'migrate-to-eds', 'search', 'setup', 'stale-page-check-utility', 'stale-pages', 'starter-code',
  'translate-site',
];
for (const slug of OLD) {
  const webPath = slug === 'index' ? '' : slug;
  console.log(apply ? 'removing' : 'would remove', `/${slug}`);
  if (!apply) continue;
  // unpublish first (needs the page to still be known), then delete the source
  for (const env of ['live', 'preview']) {
    const r = await fetch(`https://admin.hlx.page/${env}/${org}/${site}/main/${webPath}`, {
      method: 'DELETE', headers: { 'x-auth-token': process.env.ADMIN_TOKEN || '' },
    });
    console.log(`  ${env}: ${r.status}`);
  }
  const d = await fetch(`https://admin.da.live/source/${org}/${site}/${slug}.html`, {
    method: 'DELETE', headers: { Authorization: `Bearer ${process.env.DA_TOKEN}` },
  });
  console.log(`  da.live source: ${d.status}`);
}
