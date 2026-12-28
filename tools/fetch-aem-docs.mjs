#!/usr/bin/env node
/* eslint-disable no-console */
/**
 * Downloads the technical documents linked from https://www.aem.live/docs/ and writes a
 * compact search file, data/aem-docs.json, that the AI assistant reads. No pages are created.
 *
 * Usage:  node tools/fetch-aem-docs.mjs            (needs Node 18+ and internet access)
 *         node tools/fetch-aem-docs.mjs --max 400  (page limit, default 400)
 *
 * Only short excerpts are stored (600 characters per section) and every result links back to
 * the official page. Check Adobe's terms for the content before you publish the file.
 */
import { writeFile, mkdir } from 'node:fs/promises';

const ORIGIN = 'https://www.aem.live';
const START = ['/docs/', '/developer/tutorial'];
const PREFIXES = ['/docs/', '/developer/'];
const OUT = new URL('../data/aem-docs.json', import.meta.url);
const argMax = process.argv.indexOf('--max');
const MAX = argMax > -1 ? parseInt(process.argv[argMax + 1], 10) : 400;
const UA = 'eds-guide-site docs indexer (personal learning project)';

const sleep = (ms) => new Promise((r) => { setTimeout(r, ms); });
const ENT = {
  '&amp;': '&', '&lt;': '<', '&gt;': '>', '&quot;': '"', '&#39;': "'", '&nbsp;': ' ',
};
const decode = (s) => s.replace(/&(amp|lt|gt|quot|#39|nbsp);/g, (m) => ENT[m]);
const strip = (s) => decode(s.replace(/<(script|style)[\s\S]*?<\/\1>/gi, ' ')
  .replace(/<[^>]+>/g, ' ')).replace(/\s+/g, ' ').trim();

async function get(path, suffix = '') {
  const resp = await fetch(`${ORIGIN}${path.replace(/\/$/, '')}${suffix}`, { headers: { 'user-agent': UA } });
  return resp.ok ? resp.text() : null;
}

function linksIn(html) {
  const found = new Set();
  [...html.matchAll(/href="([^"#?]+)[^"]*"/g)].forEach(([, href]) => {
    let path = href;
    if (href.startsWith(ORIGIN)) path = href.slice(ORIGIN.length);
    if (!path.startsWith('/')) return;
    path = path.replace(/\.html$/, '');
    if (PREFIXES.some((p) => path.startsWith(p)) && !/\.(png|jpe?g|svg|gif|mp4|json|xml|pdf)$/i.test(path)) {
      found.add(path.length > 1 ? path.replace(/\/$/, '') || '/' : path);
    }
  });
  return found;
}

function parse(path, html) {
  const title = strip((html.match(/<h1[^>]*>([\s\S]*?)<\/h1>/i) || [])[1] || path);
  const parts = html.split(/(?=<h[1-3][\s>])/i);
  const sections = [];
  parts.forEach((part) => {
    const head = part.match(/^<h[1-3][^>]*>([\s\S]*?)<\/h[1-3]>/i);
    const heading = head ? strip(head[1]) : title;
    const body = head ? part.slice(head[0].length) : part;
    const text = strip(body.replace(/<\/(p|li|pre|tr|div)>/gi, '$& '));
    if (text.length > 30) sections.push([heading, text.slice(0, 600)]);
  });
  return { path, title, sections };
}

async function main() {
  const queue = [...START];
  const seen = new Set(queue);
  const pages = [];
  while (queue.length && pages.length < MAX) {
    const batch = queue.splice(0, 4);
    // eslint-disable-next-line no-await-in-loop
    await Promise.all(batch.map(async (path) => {
      try {
        const plain = await get(path, '.plain.html');
        const html = plain || await get(path);
        if (!html) { console.log(`skip   ${path}`); return; }
        const page = parse(path, html);
        if (page.sections.length) pages.push(page);
        console.log(`ok     ${path} (${page.sections.length} sections)`);
        // Links are only on the full page, not in .plain.html for nav; read both.
        const full = plain ? await get(path) : html;
        linksIn(`${plain || ''}${full || ''}`).forEach((l) => {
          if (!seen.has(l)) { seen.add(l); queue.push(l); }
        });
      } catch (e) {
        console.log(`error  ${path}: ${e.message}`);
      }
    }));
    // eslint-disable-next-line no-await-in-loop
    await sleep(150);
  }
  pages.sort((a, b) => a.path.localeCompare(b.path));
  await mkdir(new URL('../data/', import.meta.url), { recursive: true });
  await writeFile(OUT, JSON.stringify({
    generated: new Date().toISOString().slice(0, 10), source: `${ORIGIN}/docs/`, pages,
  }));
  console.log(`\nWrote data/aem-docs.json with ${pages.length} pages.`);
  if (!pages.length) console.log('Nothing was fetched. Check your internet connection.');
}

main();
