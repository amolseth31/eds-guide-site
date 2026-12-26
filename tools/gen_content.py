"""Generates da.live-ready page sources into ../content. Run: python3 tools/gen_content.py"""
import os, html, re
OUT = os.path.join(os.path.dirname(__file__), '..', 'content')
import shutil
shutil.rmtree(OUT, ignore_errors=True)
BASE = 'https://main--example-site--example-org.aem.page'

def blk(name, rows):
    """rows: list of rows; each row a list of cell HTML strings."""
    body = ''.join('<div>' + ''.join(f'<div>{c}</div>' for c in r) + '</div>' for r in rows)
    return f'<div class="{name}">{body}</div>'

def meta(title, desc, tags='', extra=None):
    rows = [['title', title], ['description', desc]]
    if tags: rows.append(['tags', tags])
    for k, v in (extra or {}).items(): rows.append([k, v])
    return blk('metadata', rows)

def code(s): return f'<pre><code>{html.escape(s)}</code></pre>'
def ul(items): return '<ul>' + ''.join(f'<li>{i}</li>' for i in items) + '</ul>'
def dt(rows): return blk('data-table', rows)
def steps(items): return blk('steps', [[i] for i in items])
def note(t, kind=''): return blk('callout' + (' ' + kind if kind else ''), [[t]])
def faq(pairs): return blk('accordion', [[q, a] for q, a in pairs])
def sec(*parts, style=None):
    s = ''.join(parts)
    if style: s += blk('section-metadata', [['style', style]])
    return f'<div>{s}</div>'

GUIDES = {
    # slug: (category, order, medium url or None)
    'setup': ('Setup', 1, 'https://medium.com/@seth.amol0992/how-to-set-up-an-aem-edge-delivery-services-site-with-cloud-manager-github-enterprise-and-da-live-9b54f727bb4c'),
    'starter-code': ('Setup', 2, None),
    'add-site-to-cloud-manager': ('Setup', 3, None),
    'migrate-to-eds': ('Setup', 4, None),
    'build-your-site': ('Authoring', 5, 'https://medium.com/@seth.amol0992/building-an-aem-edge-delivery-site-in-da-live-step-by-step-81242bf4879f'),
    'create-carousel-block': ('Blocks', 6, None),
    'metadata': ('Authoring', 7, 'https://medium.com/@seth.amol0992/metadata-without-a-dialog-a-step-guide-to-site-and-page-metadata-in-eds-dc5a7ea663a6'),
    'assets': ('Content', 8, 'https://medium.com/@seth.amol0992/configure-aem-assets-as-a-cloud-service-for-authoring-in-aem-edge-delivery-da-live-9df913e1eb0e'),
    'content-fragments': ('Content', 9, 'https://medium.com/@seth.amol0992/use-content-fragments-in-da-live-via-cloud-manager-a-step-by-step-guide-b0aac148789b'),
    'search': ('Search', 10, 'https://medium.com/@seth.amol0992/implement-search-in-eds-aem-edge-delivery-da-live-a-step-by-step-guide-3efb2c2d2c27'),
    'locales': ('Languages', 11, 'https://medium.com/@seth.amol0992/rolling-out-pages-to-multiple-languages-and-locales-in-da-live-aem-edge-delivery-52566f6663b9'),
    'translate-site': ('Languages', 12, 'https://medium.com/@seth.amol0992/translating-an-aem-edge-delivery-site-into-multiple-languages-and-fixing-the-links-c828d0010286'),
    'stale-pages': ('Tools', 13, None),
    'stale-page-check-utility': ('Tools', 14, 'https://medium.com/@seth.amol0992/build-a-stale-page-check-utility-for-aem-edge-delivery-in-da-live-b8a7669b195e'),
    'admin-tools': ('Tools', 15, 'https://medium.com/@seth.amol0992/aem-edge-delivery-admin-tools-a-step-by-step-guide-to-tools-aem-live-32c7f3626a54'),
}
TITLES = {
    'migrate-to-eds': 'Migrating an AEM Site to AEM Edge Delivery Services (EDS) in da.live: A Step-by-Step Guide',
    'metadata': 'Metadata Without a Dialog: A Step Guide to Site and Page Metadata in EDS',
    'assets': 'Configure AEM Assets as a Cloud Service for Authoring in AEM Edge Delivery (da.live)',
    'content-fragments': 'Use Content Fragments in da.live via Cloud Manager: A Step-by-Step Guide',
    'search': 'Implement Search in EDS (AEM Edge Delivery, da.live): A Step-by-Step Guide',
    'admin-tools': 'AEM Edge Delivery Admin Tools: A Step-by-Step Guide to tools.aem.live',
    'build-your-site': 'Building an AEM Edge Delivery Site in da.live, Step by Step',
    'translate-site': 'Translating an AEM Edge Delivery Site into Multiple Languages and Fixing the Links',
    'stale-pages': 'AEM Edge Delivery: Find and Unpublish Pages Deleted Without Unpublishing',
    'stale-page-check-utility': 'Build a Stale Page Check Utility for AEM Edge Delivery in da.live',
    'locales': 'Rolling Out Pages to Multiple Languages and Locales in da.live (AEM Edge Delivery)',
    'setup': 'How to Set Up an AEM Edge Delivery Services (EDS) Site with Cloud Manager, GitHub Enterprise and da.live',
}
SUMMARY_ONLY = set()

def page(slug, title, desc, tags, *sections):
    extra = None
    sections = list(sections)
    title = TITLES.get(slug, title)
    if slug in GUIDES:
        cat, order, medium = GUIDES[slug]
        extra = {'template': 'guide', 'category': cat, 'order': str(order), 'image': f'/images/thumbs/{slug}.jpg'}
        if slug == 'create-carousel-block':
            extra.update({'schema': 'howto, faq', 'published-time': '2026-12-26'})
        if medium:
            if slug in SUMMARY_ONLY:
                msg = f'This page is a summary. Read the full step-by-step article, with all screenshots, on <a href="{medium}">Medium</a>.'
            else:
                msg = f'Also published on <a href="{medium}">Medium</a>.'
            sections.append(sec(note(msg, 'tip')))
    doc = '<body><header></header><main>' + ''.join(sections) + sec(meta(title, desc, tags, extra)) + '</main><footer></footer></body>'
    path = os.path.join(OUT, slug + '.html')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w').write(doc)

def imported(slug):
    from bs4 import BeautifulSoup
    html = open(os.path.join(os.path.dirname(__file__), '..', 'content-src', slug + '.body.html')).read()
    soup = BeautifulSoup(html, 'html.parser')
    pat = re.compile(r'not verif|did not verify|could not verify|open items to confirm', re.I)
    for h in soup.find_all(['h2', 'h3']):
        if h.parent is None or not pat.search(h.get_text()): continue
        if h.get_text().startswith('Safety'):
            h.string = 'Safety and troubleshooting'; continue
        level = int(h.name[1])
        for sib in list(h.find_next_siblings()):
            if sib.name in ('h2', 'h3') and int(sib.name[1]) <= level: break
            sib.decompose()
        h.decompose()
    return str(soup)

def card(title, text, link):
    return [f'<p><strong>{title}</strong></p><p>{text}</p><p><a href="{link}">Read the guide</a></p>']

# ---------------- HOME ----------------
page('index', 'Edge Delivery Services with da.live: The Practical Guides',
     'Step-by-step guides for building an AEM Edge Delivery Services site authored in da.live.', 'eds, da.live, guides',
     sec('<h1>Build an Edge Delivery Services site with da.live</h1><p>Practical, step-by-step guides: set up, build, search, localise and clean up an EDS site authored in da.live.</p><p><strong><a href="/build-your-site">Start building</a></strong></p><p><em><a href="/starter-code">Get the starter code</a></em></p>', style='hero'),
     sec('<h2>Find a guide</h2>', blk('search', [['<a href="/query-index.json">/query-index.json</a>']])),
     sec('<h2>What is covered</h2>', blk('cards', [
        card('Own your code', 'Start from a ready-made code base in your own repo, connected with Bring Your Own Git.', '/starter-code'),
        card('Build your site', 'Pages, blocks, templates, navigation, JSON data, redirects and robots.txt.', '/build-your-site'),
        card('Search', 'Query index, verification and a client-side search block.', '/search'),
        card('Languages', 'Language folders, translation, link fixing, switcher and hreflang.', '/translate-site'),
        card('Metadata', 'Page and site metadata without a dialog.', '/metadata'),
        card('Stale pages', 'Find and unpublish pages that were deleted without being unpublished.', '/stale-pages'),
        card('Content Fragments', 'Show AEM Content Fragments in an EDS block.', '/content-fragments'),
        card('Assets', 'Images and media in an EDS site.', '/assets'),
        card('Admin tools', 'Sidekick, Bulk Operations, Page Status, Traverse and Translate.', '/admin-tools')])),
     sec('<h2>How the pieces fit</h2>', ul([
        '<strong>Authors</strong> write pages in da.live. The page path is the URL.',
        '<strong>Developers</strong> own the code in a Git repository. There is no build step.',
        '<strong>Preview</strong> is on <code>.aem.page</code> and live is on <code>.aem.live</code>. Check on preview first.']), style='highlight'))

# ---------------- STARTER CODE ----------------
page('starter-code', 'Start an EDS Site from a Ready-Made Code Base, Without Syncing to Adobe\'s Repo',
     'Create your own repo, copy a ready-made code base into it and connect it with Bring Your Own Git.', 'eds, byo git, starter, repository',
     sec('<h1>Start from a ready-made code base</h1><p>Use your own repository and a ready-made code base. Nothing in your repo points back to a template repo, so there is nothing to sync or upgrade from outside.</p>'),
     sec('<h2>The flow</h2>', steps([
        '<strong>Create your own empty repository</strong> on your Git provider.',
        '<strong>Get the starter code base.</strong> Clone it with <code>--depth 1</code> into a scratch folder, or download the ZIP.',
        '<strong>Copy the files without the <code>.git</code> folder</strong> into your repo, run <code>npm install</code> and <code>npm run lint</code>, then commit and push.',
        '<strong>Connect the repo with Bring Your Own Git</strong> in Cloud Manager and the Admin API.',
        '<strong>Prove nothing links to the starter:</strong> <code>git remote -v</code> shows only your remote.'])),
     sec('<h2>Copy without history</h2>', code('git clone --depth 1 https://github.com/example-org/eds-starter.git starter-download\nrsync -a --exclude .git starter-download/ my-site/\ncd my-site && npm install && npm run lint\ngit add -A && git commit -m "Import starter code" && git push'),
         note('Windows has no rsync by default. Use <code>robocopy starter-download my-site /E /XD .git</code>.', 'tip')),
     sec('<h2>Connect with Bring Your Own Git</h2><p>Prerequisites: an <code>aem.live</code> org registered in the config service, an admin user, a Cloud Manager API key, an Admin API <code>x-auth-token</code> and a <code>main</code> branch.</p>', steps([
        'Add the repository in Cloud Manager and wait for READY. <em>Configure Webhook</em> shows your <code>&lt;program-id&gt;</code> and <code>&lt;repository-id&gt;</code>.',
        'Create the webhook in your Git provider with the Cloud Manager API key and a webhook secret.',
        'POST the code source to <code>https://admin.hlx.page/config/&lt;org&gt;/sites/&lt;site&gt;/code.json</code> with type <code>byogit</code>.',
        'Link the site in Cloud Manager. The secret is shown once, so store it.',
        'POST the secret to <code>.../secrets/cm-byog.json</code>.',
        'Run <em>Sync Code</em> in Cloud Manager and check the job at <code>https://admin.hlx.page/job/&lt;org&gt;/&lt;site&gt;/main/code</code>.',
        'Verify: open <code>https://main--example-site--example-org.aem.page/scripts/aem.js</code>.']),
         code('curl -X POST "https://admin.hlx.page/config/<org>/sites/<site>/code.json" \\\n  -H "x-auth-token: <your-auth-token>" -H "Content-Type: application/json" \\\n  -d \'{"source":{"url":"https://cm-repo.adobe.io/api","raw_url":"https://cm-repo.adobe.io/api/raw","owner":"<program-id>","repo":"<repository-id>","type":"byogit","secretId":"cm-byog"}}\''),
         note('One repository links to one site. For several sites on one code base, use repoless. <code>Unable to fetch hlxignore: 401</code> means the secret is wrong.', 'warning')))

# ---------------- BUILD YOUR SITE ----------------
page('build-your-site', 'Build an EDS Site in da.live, Step by Step',
     'Pages, blocks, templates, navigation, JSON data, redirects, sitemap, headers and robots.txt.', 'eds, da.live, blocks, navigation, json',
     sec('<h1>Build your site, step by step</h1><p>EDS has no build step, so what is in your repository is what runs. Every change goes through preview first.</p>'),
     sec('<h2>1. Pages in da.live</h2><p>A da.live document becomes a page. Its path is its URL, so <code>/products/overview</code> in da.live is <code>/products/overview</code> on the site. The document named <code>index</code> is the home page of its folder.</p>',
         ul(['Names: lowercase letters, numbers and hyphens only. No spaces, underscores or extension.',
             '<strong>Default content:</strong> headings, paragraphs, lists, images, links. No code needed.',
             '<strong>Sections:</strong> separated by a horizontal rule.',
             '<strong>Blocks:</strong> tables whose first row is the block name, mapped to <code>blocks/&lt;name&gt;/</code>.']),
         steps(['Open <a href="https://da.live">da.live</a>, then your org and site folder.', 'Choose <em>New</em>, then <em>Document</em>, and name it <code>index</code>.', 'Add a Metadata block at the bottom, then preview and publish with the Sidekick.'])),
     sec('<h2>2. Create a block</h2><p>A block is a CSS class on a div plus two files: <code>blocks/&lt;name&gt;/&lt;name&gt;.js</code> with a default <code>decorate(block)</code> function, and a matching CSS file.</p>',
         code('export default function decorate(block) {\n  const ul = document.createElement(\'ul\');\n  [...block.children].forEach((row) => {\n    const li = document.createElement(\'li\');\n    li.append(...row.firstElementChild.childNodes);\n    ul.append(li);\n  });\n  block.replaceChildren(ul);\n}'),
         note('Scope every CSS selector with the block class, so one block cannot restyle another.', 'tip')),
     sec('<h2>3. Navigation, templates and data</h2>', ul([
        '<strong>Header and footer</strong> load from <code>/nav</code> and <code>/footer</code> by default. Keep them out of the search index.',
        '<strong>Templates:</strong> a page template (a starting document) and a code template (a <code>template</code> metadata value that loads template-specific styles). Most sites need both.',
        '<strong>JSON:</strong> EDS serves page indexes and spreadsheet-style data as JSON. A block can fetch it, for example an article list built from <code>/blog/query-index.json</code>.']), style='highlight'),
     sec('<h2>4. Redirects, metadata, sitemap, headers and robots.txt</h2>', ul([
        '<strong>Redirects</strong> need a source and destination list.', '<strong>Sitemap</strong> is built from the index.', '<strong>robots.txt</strong> controls crawlers.',
        'Before pointing your domain at the site, run a go-live checklist: redirects, metadata, sitemap, robots.txt and headers.'])),
     sec('<h2>Where it goes wrong</h2>', faq([
        ['My block shows as a plain table.', '<p>The block code is not on the branch you are previewing, or the block name does not match the folder name.</p>'],
        ['A change is not on the live URL.', '<p>Preview and publish are separate. Click Publish after checking the <code>.aem.page</code> URL.</p>']])))

# ---------------- SEARCH ----------------
page('search', 'Search in EDS with da.live: Query Index and a Search Block',
     'Configure the query index, verify its output and add a client-side search block.', 'eds, search, query index',
     sec('<h1>Search in EDS with da.live</h1><p>Search runs in the browser. EDS builds a lightweight JSON index whenever pages are published, and a block fetches and filters it.</p>'),
     sec('<h2>How it works</h2>', ul([
        'Spreadsheet-based index storage is not used with da.live. EDS serves the index directly as JSON, by default at <code>/query-index.json</code>.',
        'Publishing or unpublishing a document updates the index entry for that path.',
        'You can define several indexes, for example a global one and <code>/blog/query-index.json</code>, to keep payloads small.'])),
     sec('<h2>Step 1: configure the index</h2><p>Put <code>helix-query.yaml</code> in the repository root. This project includes one.</p>',
         code('version: 1\nindices:\n  site:\n    include:\n      - /**\n    exclude:\n      - /nav\n      - /footer\n      - /fragments/**\n    target: /query-index.json\n    properties:\n      title:\n        select: head > meta[property="og:title"]\n        value: attribute(el, "content")\n      description:\n        select: head > meta[name="description"]\n        value: attribute(el, "content")'),
         '<p>If you manage configuration through the Configuration Service instead, upload the definition to <code>https://admin.hlx.page/config/&lt;org&gt;/sites/&lt;site&gt;/content/query.yaml</code>.</p>'),
     sec('<h2>Step 2: verify</h2>', ul([
        'Locally: <code>aem up --print-index</code> shows the extracted properties.',
        'One page: <code>https://admin.hlx.page/index/&lt;org&gt;/&lt;site&gt;/&lt;branch&gt;/&lt;path&gt;</code>.',
        'Published feed: <code>https://main--example-site--example-org.aem.live/query-index.json</code> returns <code>total</code>, <code>offset</code>, <code>limit</code> and <code>data</code>.',
        'After changing index rules, republish the affected pages or use the Bulk Operations app.'])),
     sec('<h2>Step 3: the search block</h2><p>This project ships a <code>search</code> block in <code>blocks/search/</code>. Add it to any page; an optional link in the block points to another index. Try it on the <a href="/">home page</a>.</p>',
         note('Fetch the index on the first keystroke, not on page load, so the initial page stays fast. For sites over roughly 500 to 1,000 pages, page through <code>?offset=&amp;limit=500</code> or split indexes by language.', 'tip')))

# ---------------- LANGUAGES ----------------
page('languages', 'Translate an EDS Site into Multiple Languages and Fix the Links',
     'Language folders, the Traverse and Translate apps, link fixing, a language switcher and hreflang.', 'eds, translation, localization, hreflang',
     sec('<h1>Translate an EDS site and fix the links</h1><p>Plan the structure, copy the content, translate, repoint the links, then add the switcher and hreflang.</p>'),
     sec('<h2>The order of work</h2>', steps([
        '<strong>Plan</strong> the language and market structure. The AEM documentation recommends language-first folders, with a market folder only where content really differs.',
        '<strong>Create language folders</strong> such as <code>/en</code> and copy the pages, nav and footer into them. Old root URLs return 404 unless you add redirects.',
        '<strong>Translate</strong> with the Translate app, working from a URL list produced by the Traverse app.',
        '<strong>Change the links</strong> in pages, menus and code so each language links within its own folder.',
        '<strong>Add a language switcher</strong>, translated labels and the right <code>lang</code> attribute.',
        '<strong>Set up hreflang</strong>, per-language sitemaps and redirects.'])),
     sec('<h2>Traverse and Translate in da.live</h2>', ul([
        'Open <em>Apps</em> in the da.live sidebar, then <em>Traverse</em>: enter <code>/example-org/example-site/en</code>, select <em>Crawl</em>, then <em>Copy list</em>.',
        'Open <em>Translate</em>: enter a project title such as <code>example-site-fr</code>, paste the URL list, check the validated URLs, choose the target language and select <em>Create project</em>.',
        'On the project page, select <em>Send all for translation</em>. The status updates as documents come back.']), style='highlight'),
     sec('<h2>Fixing the links</h2><p>Header and footer load from <code>/nav</code> and <code>/footer</code>, so create <code>/fr/nav</code>, <code>/fr/footer</code>, <code>/de/nav</code> and <code>/de/footer</code> for each language. Then test:</p>',
         steps(['Open the French home page on the <code>.aem.page</code> URL.', 'Click every header and footer item. Each URL must start with <code>/fr/</code>.', 'Inspect three body links and confirm the same, then repeat for German.']),
         note('The code samples in the guide are typical patterns, not copied from a specific repository. Test them in your project.', 'warning')))

# ---------------- METADATA ----------------
page('metadata', 'Metadata Without a Dialog: Site and Page Metadata in EDS',
     'How the Metadata block fills the page head, and how site-wide metadata applies defaults to many pages.', 'eds, metadata, seo',
     sec('<h1>Metadata without a dialog</h1><p>In da.live there is no metadata dialog. You add metadata as a block in the document, and it fills the page <code>&lt;head&gt;</code>. Visitors never see the block.</p>'),
     sec('<h2>Page metadata</h2><p>Add a block named <code>Metadata</code> at the bottom of the page. Two columns: key on the left, value on the right.</p>',
         code('Metadata\ntitle        | Home - Example Site\ndescription  | One sentence that appears in search results.\nimage        | https://main--example-site--example-org.aem.live/media/social.jpg\ntemplate     | landing'),
         ul(['<code>title</code> and <code>description</code> feed the page head and search results.', '<code>image</code> is the social sharing image.', '<code>template</code> is optional and loads template-specific code or styles.'])),
     sec('<h2>Site-wide metadata</h2><p>A metadata sheet applies default values to many pages at once, matched by URL pattern such as <code>/**</code>. A value set on the page itself wins over the sheet.</p>', style='highlight'),
     sec('<h2>Section Metadata</h2><p>A <code>Section Metadata</code> block at the end of a section styles that section. The value becomes a CSS class.</p>', code('main .section.highlight {\n  background-color: var(--light-color);\n}')))

# ---------------- STALE PAGES ----------------
page('stale-pages', 'Find and Unpublish Pages Deleted Without Unpublishing',
     'Why deleted pages stay live, and a da.live app that compares the live index with da.live to find them.', 'eds, unpublish, stale pages, da.live app',
     sec('<h1>Find and unpublish pages deleted without unpublishing</h1><p>Deleting a document in da.live does not remove the page from the live site. Outdated prices, discontinued products and old press releases can stay indexed by search engines.</p>'),
     sec('<h2>The safe order for removing a page</h2>', steps(['Unpublish the page so it leaves the live site.', 'Remove the preview if you want the <code>.aem.page</code> copy gone too.', 'Delete the source document in da.live.'])),
     sec('<h2>How the tool finds stale pages</h2>', ul([
        '<strong>List A, what is live:</strong> every row in the site\'s <code>full-index.json</code>.',
        '<strong>List B, what exists in da.live:</strong> every page document, found by walking the folder tree with the DA Admin API.',
        '<strong>The diff:</strong> any path in A that is missing from B is stale.',
        '<strong>The action:</strong> review, export, then unpublish. The tool never decides alone.'])),
     sec('<h2>Use it</h2>', steps([
        'Open the tool from da.live at <code>https://da.live/app/example-org/example-site/tools/stale-page-check</code>.',
        'Check the banner says you are signed in through da.live.',
        'Enter the org, the repo and the live index URL, such as <code>https://www.example.com/full-index.json</code>, then select <em>Scan</em>.',
        'Compare the live count and the da.live count in the log.',
        'Review the list, open a few pages, then use <em>Copy paths</em> or <em>Download .txt</em>.',
        'Unpublish the confirmed pages, then rerun the scan. They should be gone.']),
         note('Sanity-check the counts before trusting the list. If the stale count is close to the live count, the da.live listing probably failed.', 'warning')),
     sec('<h2>Mistakes worth knowing</h2>', faq([
        ['Calling the API from the wrong place', '<p>Calling the DA Admin API straight from a page was blocked by the browser (CORS). Running as a da.live app lets the tool reuse the author\'s token.</p>'],
        ['Reading only part of the live index', '<p>Large sites do not fit in one default response. Page through the index until you have <code>total</code> rows.</p>'],
        ['A misleading status label', '<p>"not yet checked" read like a result. It was renamed "not yet unpublished".</p>']])))

# ---------------- CONTENT FRAGMENTS ----------------
page('content-fragments', 'Show AEM Content Fragments in an Edge Delivery Services Block',
     'Overview of using AEM as a Cloud Service Content Fragments as structured content in EDS blocks.', 'eds, content fragments, aem',
     sec('<h1>Content Fragments in an EDS block</h1><p>Content Fragments hold structured content in AEM as a Cloud Service. An EDS block can read them from the AEM Publish tier and render them on a page authored in da.live.</p>'),
     sec('<h2>Rules for a safe block</h2>', ul([
        'Treat the response as untrusted data: write text with <code>textContent</code>, not <code>innerHTML</code>.',
        'Handle failures: show nothing or a short message when the request fails, never a broken page.',
        'Fetch lazily so the page stays fast.']),
         note('This page is a short overview. The full guide, the block code and the mock-endpoint test are in the Content Fragments guide. Update this page from that guide before publishing.', 'warning')))

# ---------------- ASSETS ----------------
page('assets', 'Images and Media in an Edge Delivery Services Site',
     'How images are authored in da.live and optimised for delivery.', 'eds, assets, images, media',
     sec('<h1>Images and media</h1><p>Images added to a da.live document are served from the site as media. The <code>createOptimizedPicture</code> helper in the code base produces responsive pictures, as the cards block does.</p>'),
     sec('<h2>Good habits</h2>', ul([
        'Always write alt text.', 'Keep the first image on a page, the largest-contentful one, light and not lazy-loaded.', 'Use descriptive lowercase file names.']),
         note('This page is a short overview. Update it from the Assets guide before publishing.', 'warning')))

# ---------------- ADMIN TOOLS ----------------
page('admin-tools', 'Admin Tools for Edge Delivery Services: Sidekick, Bulk Operations and More',
     'The tools authors and admins use to preview, publish, translate and clean up an EDS site.', 'eds, admin, sidekick, bulk operations',
     sec('<h1>Admin tools</h1><p>Day-to-day work happens in a handful of tools.</p>'),
     sec(blk('cards', [
        ['<p><strong>Sidekick</strong></p><p>Preview, publish and unpublish a single page from da.live.</p>'],
        ['<p><strong>Bulk Operations</strong></p><p>Preview, publish, unpublish or unpreview many pages. Also used to re-index after changing index rules.</p>'],
        ['<p><strong>Page Status</strong></p><p>The Bulk Page Status viewer on tools.aem.live shows the state of many pages.</p>'],
        ['<p><strong>Traverse and Translate</strong></p><p>Crawl a folder for a URL list, then send it for translation. See <a href="/translate-site">languages</a>.</p>'],
        ['<p><strong>Stale page check</strong></p><p>Finds pages deleted without unpublishing. See <a href="/stale-pages">stale pages</a>.</p>']])))

# ---------------- FAQ ----------------
page('faq', 'EDS and da.live FAQ',
     'Short answers to common questions about EDS projects authored in da.live.', 'eds, faq',
     sec('<h1>Frequently asked questions</h1>', faq([
        ['Is there a build step?', '<p>No. What is in your repository is what runs. Commit built output if you use a bundler.</p>'],
        ['What is the difference between .aem.page and .aem.live?', '<p>Preview and live. Check changes on <code>.aem.page</code>, then publish to <code>.aem.live</code>.</p>'],
        ['Do I have to sync with a template repository?', '<p>No. Copy the starter code into your own repo. See <a href="/starter-code">starter code</a>.</p>'],
        ['Why is my page not in search?', '<p>Check <code>helix-query.yaml</code> includes and excludes, then republish the page. See <a href="/search">search</a>.</p>'],
        ['I deleted a page but it is still live.', '<p>Deleting does not unpublish. See <a href="/stale-pages">stale pages</a>.</p>']])))


# ================= STAGE 2: imported guides, new pages, index, nav =================
def body_section(slug): return '<div>' + imported(slug) + '</div>'

page('build-your-site', 'Building an AEM Edge Delivery Site in da.live, Step by Step',
     'Pages, blocks, block library, templates, navigation, JSON data, redirects, sitemap, headers and robots.txt.', 'eds, da.live, blocks, navigation, json',
     body_section('build-your-site'))
page('translate-site', 'Translating an AEM Edge Delivery Site into Multiple Languages and Fixing the Links',
     'Language folders, the Traverse and Translate apps, link fixing, a language switcher, hreflang, sitemaps and redirects.', 'eds, translation, localization, hreflang',
     body_section('translate-site'))
page('stale-pages', 'AEM Edge Delivery: Find and Unpublish Pages Deleted Without Unpublishing',
     'Why deleted pages stay live, how to find them and how to unpublish them safely.', 'eds, unpublish, stale pages, da.live',
     body_section('stale-pages'))
page('stale-page-check-utility', 'Build a Stale Page Check Utility for AEM Edge Delivery in da.live',
     'Build a da.live app that compares the live index with da.live to find and unpublish stale pages.', 'eds, da.live app, unpublish, utility',
     body_section('stale-page-check-utility'))

page('locales', 'Rolling Out Pages to Multiple Languages and Locales in da.live (AEM Edge Delivery)',
     'Roll pages out to several languages and locales in da.live.', 'eds, localization, locales, da.live',
     sec('<p>This guide is about rolling pages out to several languages and locales in da.live. The step-by-step article is on Medium (link at the end of this page). For the translate-and-fix-links workflow, read <a href="/translate-site">Translating an Edge Delivery Site into Multiple Languages</a>.</p>'))

page('setup', 'How to Set Up an AEM Edge Delivery Services (EDS) Site with Cloud Manager, GitHub Enterprise and da.live',
     'Create a repo, add it in Cloud Manager, link it with Bring Your Own Git, and author content in da.live.', 'eds, cloud manager, github, byo git, da.live',
     sec('<p>This is the shape of the setup: code lives in your Git repository, Cloud Manager links the repository to your site, and content is authored in da.live. A push to <code>main</code> puts code live, and Publish puts content live.</p>',
         blk('callout', [['<strong>Placeholders used here:</strong> org <code>example-org</code>, site <code>example-site</code>, <code>&lt;program-id&gt;</code>, <code>&lt;repository-id&gt;</code>, <code>&lt;your-auth-token&gt;</code>.']])),
     sec('<h2>The setup in order</h2>', steps([
        '<strong>Create a private repository</strong> with a <code>main</code> branch and put the site code in it. Start from the <a href="/starter-code">ready-made code base</a>.',
        '<strong>Add the repository in Cloud Manager.</strong> On the Repositories page choose <em>Add Repository</em>, select <em>Private Repository</em>, and enter the repository URL, which must end in <code>.git</code>.',
        '<strong>Validate ownership.</strong> For a github.com repository, install the Cloud Manager GitHub app on the repo, then click <em>Generate</em> in the dialog and create the secret file it asks for in the default branch. The file is named <code>.well-known/adobe/cloud-manager-challenge</code>. Click <em>Validate</em>. The secret is shown once.',
        '<strong>Create the site in the config service</strong> with your da.live content source, so the site exists before you link the code.',
        '<strong>Add the Edge Delivery site in Cloud Manager</strong> from the Edge Delivery tab. Site ownership verification is only needed later for custom domains and the CDN.',
        '<strong>Link the code with Bring Your Own Git.</strong> Post the <code>byogit</code> code source to the config service, then in Cloud Manager use <em>More</em>, <em>Bring your own Git</em>, choose the repo and confirm to get a one-time secret. Save it as the <code>cm-byog</code> secret.',
        '<strong>Sync the code.</strong> In Cloud Manager use <em>More</em>, <em>Sync code</em>, choose <code>main</code>. Then open <code>https://main--example-site--example-org.aem.page/scripts/aem.js</code>. It should load.',
        '<strong>Create pages in da.live</strong>, preview them on <code>.aem.page</code> and publish to <code>.aem.live</code>.'])),
     sec('<h2>Create the site config</h2>', code('curl -X PUT "https://admin.hlx.page/config/example-org/sites/example-site.json" \\\n  -H "content-type: application/json" \\\n  -H "x-auth-token: <your-auth-token>" \\\n  --data \'{"version":1,"code":{"owner":"example-org","repo":"example-site"},"content":{"source":{"url":"https://content.da.live/example-org/example-site/","type":"markup"}}}\''),
         '<p>Adobe\'s config-service setup page shows this call. It uses a temporary code location that the next steps replace.</p>'),
     sec('<h2>Link the code with Bring Your Own Git</h2>', code('curl -X POST "https://admin.hlx.page/config/example-org/sites/example-site/code.json" \\\n  -H "content-type: application/json" \\\n  -H "x-auth-token: <your-auth-token>" \\\n  --data \'{"source":{"url":"https://cm-repo.adobe.io/api","raw_url":"https://cm-repo.adobe.io/api/raw","owner":"<program-id>","repo":"<repository-id>","type":"byogit","secretId":"cm-byog"}}\''),
         code('curl -X POST "https://admin.hlx.page/config/example-org/sites/example-site/secrets/cm-byog.json" \\\n  -H "content-type: application/json" \\\n  -H "x-auth-token: <your-auth-token>" \\\n  --data \'{"value":"<secret from cloud manager>"}\''),
         blk('callout warning', [['The secret from Cloud Manager is shown once and must never be committed or shared. If you reconfigure the site, Cloud Manager creates a new one.']])),
     sec('<h2>Common problems</h2>', faq([
        ['The config call returns 404.', '<p>The site is not in the config service yet. Create it first, then link the code.</p>'],
        ['Code Sync or the config service says the org does not exist.', '<p>The org is created when the AEM Code Sync app is installed on a repository, by the GitHub user who installs it.</p>'],
        ['The live URL shows 404.', '<p>Nothing is published yet. Preview and publish a page, and publish <code>nav</code> and <code>footer</code> so the menu appears.</p>']])),
     sec('<h2>Sources</h2>', ul(['<a href="https://www.aem.live/developer/byo-git">Bring Your Own Git</a>', '<a href="https://aem.live/docs/config-service-setup">Setting up the configuration service</a>', '<a href="https://experienceleague.adobe.com/en/docs/experience-manager-cloud-service/content/implementing/using-cloud-manager/managing-code/byo-github">Add a private GitHub Cloud repository in Cloud Manager</a>', '<a href="https://experienceleague.adobe.com/en/docs/experience-manager-cloud-service/content/implementing/using-cloud-manager/edge-delivery-sites/config-edge-delivery-site-with-byog">Configure an Edge Delivery site to use an external Git repository</a>'])))

# starter-code: tabs for the copy command
page('starter-code', "Start an EDS Site from a Ready-Made Code Base, Without Syncing to Adobe's Repo",
     'Create your own repo, copy a ready-made code base into it and connect it with Bring Your Own Git.', 'eds, byo git, starter, repository',
     sec('<p>Use your own repository and a ready-made code base. Nothing in your repo points back to a template repo, so there is nothing to sync or upgrade from outside.</p>'),
     sec('<h2>The flow</h2>', steps([
        '<strong>Create your own empty repository</strong> on your Git provider, with a <code>main</code> branch.',
        '<strong>Get the starter code base.</strong> Clone it with <code>--depth 1</code> into a scratch folder, or download the ZIP.',
        '<strong>Copy the files without the <code>.git</code> folder</strong> into your repo, run <code>npm install</code> and <code>npm run lint</code>, then commit and push.',
        '<strong>Connect the repo</strong> as described in <a href="/setup">the setup guide</a>: validate it in Cloud Manager and link it with Bring Your Own Git.',
        '<strong>Check that nothing links to the starter:</strong> <code>git remote -v</code> shows only your remote.'])),
     sec('<h2>Copy without history</h2>', code('git clone --depth 1 https://github.com/example-org/eds-starter.git starter-download'),
         blk('tabs', [['Mac / Linux', code('rsync -a --exclude .git starter-download/ my-site/')], ['Windows', code('robocopy starter-download my-site /E /XD .git')]]),
         code('cd my-site\nnpm install\nnpm run lint\ngit add -A\ngit commit -m "Import starter code"\ngit push origin main')))


# ================= STAGE 3: all imported guides =================
IMPORTED = [
 ('setup', 'Build the whole setup, from an empty repository to a live site: repository, token, Cloud Manager, webhook, Edge Delivery site and first sync.', 'eds, cloud manager, github, byo git, da.live'),
 ('search', 'Add search to an EDS site: the query index, a search block, indexing rules and testing.', 'eds, search, query index, block'),
 ('content-fragments', 'Use AEM Content Fragments as structured content in da.live pages through Cloud Manager.', 'eds, content fragments, aem, da.live'),
 ('assets', 'Connect AEM Assets as a Cloud Service so authors can pick assets in da.live.', 'eds, aem assets, da.live, images'),
 ('locales', 'Roll pages out to several languages and locales in da.live with the Translate and Rollout tools.', 'eds, localization, locales, da.live'),
 ('translate-site', 'Language folders, the Traverse and Translate apps, link fixing, a language switcher, hreflang, sitemaps and redirects.', 'eds, translation, localization, hreflang'),
 ('stale-pages', 'Why deleted pages stay live, how to find them and how to unpublish them safely.', 'eds, unpublish, stale pages, da.live'),
 ('stale-page-check-utility', 'Build a da.live app that compares the live index with da.live to find and unpublish stale pages.', 'eds, da.live app, unpublish, utility'),
 ('admin-tools', 'Operate a site from tools.aem.live: bulk preview and publish, index and cache tools, redirects and more.', 'eds, admin tools, tools.aem.live'),
 ('migrate-to-eds', 'Plan and run a migration from an AEM site to Edge Delivery Services, from content audit to go-live.', 'eds, migration, aem, da.live'),
]
for slug, desc, tags in IMPORTED:
    page(slug, TITLES.get(slug, slug), desc, tags, body_section(slug))

# ---- index + guides pages ----
page('index', 'Edge Delivery Services with da.live: The Practical Guides',
     'Step-by-step guides for building an AEM Edge Delivery Services site authored in da.live.', 'eds, da.live, guides',
     sec('<h1>Build an Edge Delivery Services site with da.live</h1><p>Practical, step-by-step guides: set up, build, search, localise and clean up an EDS site authored in da.live.</p><p><strong><a href="/guides">Browse all guides</a></strong></p><p><em><a href="/starter-code">Get the starter code</a></em></p>', style='hero'),
     sec(blk('carousel autoplay promo', [
        ['/images/carousel/mountain-dusk.jpg', 'New: create a carousel block', 'Build an image and video carousel for Edge Delivery Services, with full code and HD sample media.', '<a href="/create-carousel-block">Read the guide</a>'],
        ['/images/carousel/city-night.jpg', 'Set up your EDS site end to end', 'Repository, Cloud Manager, webhook, da.live and your first sync, one step at a time.', '<a href="/setup">Start the setup</a>'],
        ['/images/carousel/aurora.jpg', 'Start from ready-made code', 'Own your repository and skip the template sync. Get the starter code in minutes.', '<a href="/starter-code">Get the starter code</a>'],
        ['/images/carousel/ocean-sunset.jpg', 'Add search to your site', 'Query index, indexing rules and a client-side search block.', '<a href="/search">See how</a>'],
        ['/images/carousel/city-night.jpg', 'Work with Embitel', 'Need a fast, authorable Edge Delivery Services site? Talk to our team.', '<a href="/embitel">Get in touch</a>']])),
     sec('<h2>Latest guides</h2>', blk('blog-list', [['limit', '6'], ['filters', 'no']]), '<p><a href="/guides">See all guides</a></p>'),
     sec('<h2>A learning path</h2>', steps([
        '<strong>Own your code.</strong> Start from the <a href="/starter-code">ready-made code base</a> in your own repository.',
        '<strong>Connect and set up.</strong> Link the repo and da.live in the <a href="/setup">setup guide</a>.',
        '<strong>Build the site.</strong> Pages, blocks, templates and navigation in <a href="/build-your-site">build your site</a>.',
        '<strong>Add features.</strong> <a href="/search">Search</a>, <a href="/translate-site">languages</a>, <a href="/metadata">metadata</a>, Content Fragments and Assets.',
        '<strong>Keep it clean.</strong> Use the <a href="/admin-tools">admin tools</a> and the <a href="/stale-page-check-utility">stale page check</a>.']), style='highlight'),
     sec('<h2>How the pieces fit</h2>', ul([
        '<strong>Authors</strong> write pages in da.live. The page path is the URL.',
        '<strong>Developers</strong> own the code in a Git repository. There is no build step.',
        '<strong>Preview</strong> is on <code>.aem.page</code> and live is on <code>.aem.live</code>. Check on preview first.'])))

page('guides', 'All Guides', 'Every Edge Delivery Services guide, with search and filters.', 'eds, guides',
     sec('<h1>All guides</h1><p>Filter by topic or search by keyword.</p>', blk('blog-list', [['limit', '100']])))


# ================= STAGE 4: full-detail pages (metadata, starter-code, faq, glossary, home) =================
def fig(path, alt, caption=''):
    return blk('figure', [[f'<p>{path}</p>', caption or alt]])

page('metadata', 'Metadata Without a Dialog', 'Set page and site metadata in Edge Delivery Services with a site-wide sheet and a Metadata block. No dialog, no code.', 'eds, metadata, seo, da.live',
  sec('<p>In classic AEM, page metadata such as the title, description, Open Graph tags and robots rules lived in a Page Properties dialog. A developer had to build the dialog and an author had to find it. Adding a field meant a dialog change and a deployment.</p><p>Edge Delivery Services drops that contract. Metadata is content. You set it at two levels, a site-wide sheet and a per-page block, with a clear rule for which one wins. None of it needs code.</p>',
      note('<strong>What you will do:</strong> create a site-wide <code>metadata</code> sheet, check the tags it produces, add a Metadata block to one page, check that page, and learn how the two levels combine. About 15 minutes.')),
  sec('<h2>How metadata works in EDS</h2><p>Every row of metadata becomes a <code>&lt;meta&gt;</code> tag in the <code>&lt;head&gt;</code> of the page. The property name becomes the tag name and the cell value becomes the content. A few properties have special treatment:</p>',
      ul(['<code>title</code> sets the page title and also fills <code>og:title</code> and <code>twitter:title</code>.', '<code>description</code> sets the description and the matching Open Graph and Twitter tags.', '<code>image</code> sets the social sharing image. A relative path is turned into a full address.', '<code>robots</code> controls indexing, for example <code>noindex</code>.', '<code>template</code> and <code>theme</code> are read by <code>scripts.js</code>, which adds them as classes on the page, so you can style a group of pages differently.']),
      '<p>Any other property you add becomes a meta tag with that name. Property names are lower-cased automatically.</p>'),
  sec('<h2>Step 1: Create the site-wide sheet</h2>', steps([
        'In da.live, open your site and choose <strong>New</strong>, then <strong>Sheet</strong>. Name it <code>metadata</code> and create it at the root of the site.',
        'The sheet opens with a <code>data</code> tab. Use <strong>Add sheet</strong> only if you need more than one tab.',
        'In the first column, type the header <code>URL</code>. Every other column is a metadata property that you want to apply to many pages, for example <code>robots</code>, <code>header</code> or <code>title:suffix</code>.',
        'In row 2 enter <code>/**</code> in the URL column. This pattern matches every page. Fill in the values for the properties you want everywhere.',
        'Preview and publish the sheet like any other document.']),
      fig('/images/metadata/site-sheet.png', 'The site-wide metadata sheet', 'The site-wide sheet. One row with the pattern /** applies its values to every page.'),
      '<h3>Patterns in the URL column</h3>',
      ul(['<code>/**</code> matches every page on the site.', '<code>/blog/**</code> matches every page under <code>/blog</code>.', '<code>/products/widget</code> matches one exact page.']),
      '<p>Use a second row with a narrower pattern to set values for one section. For example, a row for <code>/blog/**</code> can set a different <code>title:suffix</code> for blog pages.</p>',
      note('<code>title:suffix</code> is worth setting once here. Leave it empty on each page and every page title gets the same brand suffix added automatically.', 'tip')),
  sec('<h2>Step 2: Confirm the sheet works</h2>', steps([
        'Open any published page of the site.',
        'Open the browser developer tools and choose <strong>Elements</strong>.',
        'Expand <code>&lt;head&gt;</code>. Each column of the sheet should appear as a meta tag.']),
      code('<meta name="header" content="full">\n<meta name="robots" content="index, follow">'),
      '<p>No code was shipped for those tags. They exist only because of what is in the sheet. If a tag is missing, check that the sheet is published, that the first column header is exactly <code>URL</code>, and that the pattern in the row matches the page address.</p>'),
  sec('<h2>Step 3: Add metadata to one page</h2>', '<p>Use the page level for values that must differ from page to page, such as the real title and description.</p>', steps([
        'Open the page in the da.live editor and scroll to the bottom.',
        'Insert a table with two columns. In the first cell of the first row type <code>Metadata</code>. This makes it a Metadata block.',
        'Add one row per property. The left cell is the name and the right cell is the value.',
        'Preview the page.']),
      fig('/images/metadata/metadata-block.png', 'A Metadata block in a page', 'The Metadata block at the end of a page. The first row names the block.'),
      note('Do not hide required information only in metadata. The Metadata block does not appear on the page. Visitors see it only through search results and shared links.', 'tip')),
  sec('<h2>Step 4: Check the page head</h2>', '<p>Preview the page and look at <code>&lt;head&gt;</code> again. The table you authored has been turned into real tags before the page reached the browser. The values from the site-wide sheet are still there too, because the two levels combine.</p>',
      fig('/images/metadata/table-to-head.png', 'From table to head', 'The authored table becomes meta tags. The header tag still comes from the site-wide sheet.'),
      ul(['The <code>title</code> row also filled <code>og:title</code> and <code>twitter:title</code>.', 'The brand suffix from <code>title:suffix</code> was added to the page title.', 'Setting page values did not remove the site-wide values. Properties you did not set on the page stay as the sheet defined them.'])),
  sec('<h2>Which value wins</h2>', '<p>If the same property is set in the site-wide sheet and in the page Metadata block, the page value wins. A more specific row in the sheet also wins over a broader row for the same property.</p>',
      fig('/images/metadata/precedence.png', 'Metadata precedence', 'The most specific value wins: page block over sheet, narrow pattern over broad pattern.'),
      '<p>A good rule: set broad defaults once in the sheet, and use the page block only for what is truly specific to that page.</p>'),
  sec('<h2>Where to use what</h2>', blk('columns', [['<p><strong>Use the site-wide sheet for</strong></p><ul><li>robots defaults</li><li>title suffix</li><li>header and footer variants</li><li>site verification tags</li><li>defaults for a whole section</li></ul>', '<p><strong>Use the page block for</strong></p><ul><li>the page title</li><li>the page description</li><li>the sharing image</li><li>a noindex on one page</li><li>a different template for one page</li></ul>']])),
  sec('<h2>Common problems</h2>', faq([
        ['A column in my sheet does not appear in the page head.', '<p>Check that the sheet is published, not only previewed on the live site. Check that the first column header is <code>URL</code> and that the URL pattern matches the page. Names are lower-cased, so look for the lower-case tag.</p>'],
        ['My page value does not replace the sheet value.', '<p>The page block must be named exactly <code>Metadata</code> in its first cell. Preview the page again after saving. The page value always wins when it is present.</p>'],
        ['The sharing image does not show on social networks.', '<p>Check that <code>image</code> is set and that the file is published. Social networks cache the old preview. Use the network\'s own debugger to refresh it.</p>'],
        ['The title shows the suffix twice.', '<p>Remove the suffix from the page title. The <code>title:suffix</code> setting adds it for you.</p>']])),
  sec('<h2>Checklist</h2>', ul(['The <code>metadata</code> sheet exists at the site root and is published.', 'The first column header is <code>URL</code>.', 'Each page has its own title and description in a Metadata block.', 'The head of a published page shows both site-wide and page tags.', 'Pages that must not be indexed carry <code>robots: noindex</code>.']), style='highlight'),
  sec('<h2>Sources</h2>', ul(['<a href="https://www.aem.live/docs/bulk-metadata">Bulk metadata (aem.live)</a>', '<a href="https://www.aem.live/developer/markup-reference">Markup reference (aem.live)</a>', '<a href="https://www.aem.live/developer/anatomy-of-a-project">The anatomy of a project (aem.live)</a>'])))

SC_BYOG = "curl -X POST https://admin.hlx.page/config/<org>/sites/<site>/code.json \\\n  -H 'content-type: application/json' \\\n  -H 'x-auth-token: <your-auth-token>' \\\n  --data '{\n    \"source\": {\n      \"url\": \"https://cm-repo.adobe.io/api\",\n      \"raw_url\": \"https://cm-repo.adobe.io/api/raw\",\n      \"owner\": \"<program-id>\",\n      \"repo\": \"<repository-id>\",\n      \"type\": \"byogit\",\n      \"secretId\": \"cm-byog\"\n    }\n  }'"
SC_SECRET = "curl -X POST https://admin.hlx.page/config/<org>/sites/<site>/secrets/cm-byog.json \\\n  -H 'content-type: application/json' \\\n  -H 'x-auth-token: <your-auth-token>' \\\n  --data '{\"value\": \"<secret from cloud manager>\"}'"
SC_JOB = "curl -X GET https://admin.hlx.page/job/<org>/<site>/main/code \\\n  -H 'x-auth-token: <your-auth-token>'"
page('starter-code', "Start an EDS Site from a Ready-Made Code Base, Without Syncing to Adobe's Repo", 'Create your own repository from Adobe\'s open-source AEM boilerplate, keep it independent of Adobe\'s repository, connect it, and start building.', 'eds, byo git, boilerplate, repository',
  sec('<p>Every Edge Delivery Services site needs a code repository. Adobe publishes a ready-made, open-source starting point for it: the <a href="https://github.com/adobe/aem-boilerplate">AEM boilerplate</a>. Adobe\'s developer tutorial calls creating your repository from it the fastest and easiest way to follow AEM best practices.</p><p>This guide shows how to take that code base once, so that your project is <strong>your own repository</strong> with its own history. Nothing in it points back to Adobe\'s repository, so there is nothing to sync. Then it connects the repository to Edge Delivery and starts building.</p>',
      note('<strong>Placeholders used here:</strong> <code>example-org</code> is your GitHub user or organization, <code>example-site</code> is your repository and site name, <code>&lt;program-id&gt;</code> and <code>&lt;repository-id&gt;</code> come from Cloud Manager. Replace them with your own values.')),
  sec('<h2>Choose your route</h2>', dt([['Your situation', 'Use', 'Why'], ['Code lives on github.com', 'Route A: Use this template', 'One click on GitHub. The new repository is independent: it is not a fork and has no link to the boilerplate.'], ['Code lives on GitHub Enterprise, Bitbucket, GitLab or Azure DevOps', 'Route B: Copy the files', 'Those hosts connect through Cloud Manager\'s Bring Your Own Git. You copy the boilerplate files into an empty repository on your host.']]),
      '<p>Both routes end with the same files in a repository you own. After that, follow Step 3 (connect) and Step 4 (build).</p>'),
  sec('<h2>What is in the boilerplate</h2><p>The boilerplate holds what an Edge Delivery site needs and little else. The exact list changes over time, so check the repository, but you can expect:</p>',
      ul(['<code>blocks/</code>: one folder per block, each with its JavaScript and CSS. The boilerplate ships a few standard blocks such as header, footer, hero, cards, columns and fragment.', '<code>scripts/</code>: <code>aem.js</code> (the core library, do not edit), <code>scripts.js</code> and <code>delayed.js</code>', '<code>styles/</code>: global CSS and the fonts CSS', '<code>head.html</code>: shared content for the page head', '<code>fonts/</code> and <code>icons/</code>: static assets', '<code>404.html</code> and <code>favicon.ico</code>: the error page and the site icon', '<code>package.json</code> and the lint settings, so you can run <code>npm run lint</code>', '<code>LICENSE</code>: the code is open source under the Apache license, so keep the license file', '<code>README.md</code> and <code>fstab.yaml</code>']),
      note('<strong>Content source:</strong> the boilerplate\'s <code>fstab.yaml</code> points at a sample content source. For da.live the mountpoint normally looks like <code>https://content.da.live/example-org/example-site/</code>. If you manage the site in the configuration service, set the content source there instead. Check the <a href="https://www.aem.live/docs/">aem.live documentation</a> for the form your setup needs.', 'tip')),
  sec('<h2>Step 1: Create your repository</h2>',
      '<h3>Route A: Use this template (github.com)</h3>', steps(['Open <a href="https://github.com/adobe/aem-boilerplate">github.com/adobe/aem-boilerplate</a> while signed in to GitHub.', 'Click <strong>Use this template</strong>, then <strong>Create a new repository</strong>.', 'Choose the owner (your user or organization) and name the repository <code>example-site</code>. Keep the name short, because it becomes part of the preview address.', 'Adobe recommends a public repository. Choose <strong>Create repository</strong>.', 'Clone it: <code>git clone https://github.com/example-org/example-site.git</code>']),
      '<p>A repository created from a template starts with a single new commit and no connection to the template. Run <code>git remote -v</code>. It lists only your own <code>origin</code>.</p>',
      '<h3>Route B: Copy the files into an empty repository</h3>', steps(['On your Git host choose <strong>New repository</strong>, set the name to <code>example-site</code> and leave README, <code>.gitignore</code> and license unchecked. Make sure it has a <code>main</code> branch.', 'Clone your empty repository and change into it.', 'Download the boilerplate once into a scratch folder: <code>git clone --depth 1 https://github.com/adobe/aem-boilerplate.git starter-download</code>. You only read from it. Do not fork it and do not push to it.', 'Copy the files <strong>without</strong> the hidden <code>.git</code> folder. That folder holds the history and the remote address, so leaving it out keeps your project unlinked.']),
      blk('tabs', [['macOS / Linux', code('rsync -a --exclude .git ../starter-download/ ./')], ['Windows (Command Prompt)', code('robocopy ..\\starter-download . /E /XD .git') + '<p>Robocopy reports a number lower than 8 as success.</p>']]),
      '<p>Run <code>git remote -v</code>. It should list only your own repository.</p>'),
  sec('<h2>Step 2: Check the code and push it</h2>', '<p>Route A already has the files on <code>main</code>, so you only need to check them. Route B ends with a commit and a push.</p>', code('npm install\nnpm run lint\n# Route B only:\ngit add .\ngit commit -m "Import AEM boilerplate"\ngit push origin main'), '<p>Lint should finish without errors. If Git says your branch is <code>master</code>, run <code>git branch -M main</code> before pushing.</p>'),
  sec('<h2>Step 3: Connect the repository to Edge Delivery</h2>', '<p>Edge Delivery has to read your code from somewhere, so the repository is still connected. Owning the code removes the link to the boilerplate, not the link to Edge Delivery.</p>',
      '<h3>Route A: github.com</h3><p>Install the <a href="https://github.com/apps/aem-code-sync/installations/new">AEM Code Sync</a> GitHub app on the repository. It syncs your pushes to Edge Delivery. Then open <code>https://main--example-site--example-org.aem.page/</code> to confirm the code is served.</p>',
      '<h3>Route B: other Git hosts, with Bring Your Own Git</h3><p>Adobe recommends GitHub or GitHub Enterprise Cloud. If your organization cannot use GitHub for source code, Cloud Manager acts as an intermediary for your own Git host. The full click-by-click walkthrough with screenshots is in the <a href="/setup">setup guide</a>. This is the short version.</p>',
      note('<strong>Before you start you need:</strong> an <code>aem.live</code> org registered in the configuration service, with an admin user who can change site configuration (sites made with Cloud Manager\'s one-click option do not grant admin rights, so start with the developer tutorial); a github.com org with the same name as your <code>aem.live</code> org, even if your code lives elsewhere; a Cloud Manager API key; an Admin API <code>x-auth-token</code>; and a repository with a <code>main</code> branch on a supported host.'),
      steps(['<strong>Add the repository in Cloud Manager.</strong> Wait until its status is READY. Open <em>Configure Webhook</em> and note the <code>&lt;program-id&gt;</code> and <code>&lt;repository-id&gt;</code>.', '<strong>Create the webhook</strong> in your Git host with the Cloud Manager URL and a webhook secret. If the repository is not public, Adobe says to email <code>cloudmanager_byog@adobe.com</code> from your Adobe ID email to get Cloud Manager\'s IP list.', '<strong>Point the site at the repository</strong> with the request below.', '<strong>Link the site in Cloud Manager.</strong> Onboard the site, choose <em>Bring Your Own Git</em>, select the repository and confirm. Cloud Manager checks that <code>url</code>, <code>owner</code> and <code>repo</code> match. Copy the secret it shows now, because it is shown once.', '<strong>Store the secret</strong> in the site configuration with the second request.', '<strong>Trigger the first sync.</strong> In Cloud Manager open the site\'s menu, choose <em>Sync Code</em> and pick <code>main</code>.']),
      code(SC_BYOG), code(SC_SECRET),
      '<p>Check the sync job, then open <code>https://main--example-site--example-org.aem.page/scripts/aem.js</code>. You should see the JavaScript file, not an error page. Syncing is asynchronous, so use a private window.</p>', code(SC_JOB),
      note('The secret is shown once. Never commit it or share it. Reconfiguring the site creates a new secret. A repository can be linked to only one site: linking it to another site revokes the first configuration and its secret. For several sites on one code base, use repoless: POST the same <code>code.json</code> for the second site with the same <code>owner</code> and <code>repo</code>, leave out <code>secretId</code> and do not create a secret.', 'warning')),
  sec('<h2>Step 4: Connect da.live and build</h2><p>Point your da.live site at the same <code>example-org</code> and <code>example-site</code> pair, author a page, add blocks under <code>blocks/</code> and publish. The <a href="/build-your-site">build guide</a> walks through that part.</p><h3>Run it locally</h3>', code('npm install -g @adobe/aem-cli\naem up'), '<p>The site opens at <code>http://localhost:3000</code>.</p>'),
  sec('<h2>Why there is no sync with Adobe\'s repository</h2><p>After Step 1 your repository holds a full copy of the code. It has no Git link to the boilerplate, so nothing is pulled in and there is no upgrade routine. You can prove it:</p>', code('git remote -v\ngit log --oneline'), '<p>You should see only your own <code>origin</code>. With Route A the history starts with one commit made by GitHub from the template. With Route B it starts with your own commit.</p><p><strong>Trade-off:</strong> you will not receive boilerplate fixes automatically. If you want a newer version later, download the boilerplate again and copy over the files you want by hand, reviewing each change first. Never overwrite <code>scripts/aem.js</code> blindly without checking what changed.</p>'),
  sec('<h2>Rules to follow</h2>', ul(['Do not edit <code>scripts/aem.js</code>. Put your own code in new files.', 'Use short branch names without slashes. Branch names are part of the preview address, and each part of an address is limited to 63 characters.', 'Merging to <code>main</code> goes live right away, so protect <code>main</code> with required pull requests and a passing lint check.', 'Commit built output if you add a build step. Edge Delivery runs whatever is committed.'])),
  sec('<h2>Troubleshooting</h2>', faq([
        ['aem.js shows an error page.', '<p>For Route A, check that the AEM Code Sync app is installed on the repository. For Route B, check that the webhook is delivering events to Cloud Manager, then check the latest sync job. The error <code>Unable to fetch hlxignore: 401</code> means the <code>cm-byog</code> secret is wrong. Also check that the org and site names in the address match your configuration.</p>'],
        ['A change does not show on the preview.', '<p>Check that the file is not listed in <code>.gitignore</code>, that you pushed the branch, and that you are using a private window.</p>'],
        ['A block shows as a plain table.', '<p>The block\'s folder and file names must match the block name, and the files must be committed.</p>'],
        ['git remote -v shows the boilerplate\'s address.', '<p>The <code>.git</code> folder was copied (Route B). Start again from a fresh clone of your own repository.</p>'],
        ['403 Forbidden when posting code.json or the secret.', '<p>Your user is probably not an admin of the configuration service for this org. Adobe notes that sites created with Cloud Manager\'s one-click option do not grant admin rights automatically.</p>']])),
  sec('<h2>Sources</h2>', ul(['<a href="https://github.com/adobe/aem-boilerplate">AEM boilerplate repository (GitHub)</a>', '<a href="https://experienceleague.adobe.com/en/docs/experience-manager-edge-delivery/using/build/tutorial">Getting Started: Developer Tutorial (Adobe)</a>', '<a href="https://www.aem.live/developer/byo-git">Bring Your Own Git (aem.live)</a>', '<a href="https://experienceleague.adobe.com/en/docs/experience-manager-cloud-service/content/implementing/using-cloud-manager/edge-delivery-sites/config-edge-delivery-site-with-byog">Configure an Edge Delivery site to use an external Git repository (Adobe)</a>', '<a href="https://experienceleague.adobe.com/en/docs/experience-cloud-kcs/kbarticles/ka-49212">AEM Code Sync app domain compatibility (Adobe)</a>', '<a href="https://www.aem.live/developer/anatomy-of-a-project">The anatomy of a project (aem.live)</a>'])))

FAQ_GROUPS = [
 ('Getting started', [
  ['What is Edge Delivery Services?', '<p>Edge Delivery Services (EDS) is the way AEM delivers websites straight from the edge with very fast pages. Content comes from documents, code comes from a Git repository, and there is no build step between them.</p>'],
  ['What is da.live?', '<p>da.live is a browser-based authoring tool for Edge Delivery. You write pages like documents, add blocks with the library, and preview and publish from the same place.</p>'],
  ['Do I need AEM to use Edge Delivery?', '<p>Not for the basics. You need a code repository, a content source such as da.live and the Edge Delivery services. AEM becomes involved when you use AEM Assets or Content Fragments, or when you manage the repository through Cloud Manager.</p>'],
  ['Where do I start?', '<p>Follow the learning path on the <a href="/">home page</a>: <a href="/starter-code">starter code</a>, <a href="/setup">setup</a>, then <a href="/build-your-site">build your site</a>.</p>']]),
 ('Code and repositories', [
  ['Is there a build step?', '<p>No. What is in your repository is what runs. Commit the built output if you use a bundler.</p>'],
  ['Do I have to sync with a template repository?', '<p>No. Create your repository from the AEM boilerplate once, then it is independent. See <a href="/starter-code">starter code</a>.</p>'],
  ['Why must the repository name be short?', '<p>The repository, site and branch names become parts of the preview address. Each part of an address is limited to 63 characters.</p>'],
  ['Which Git providers work with Bring Your Own Git?', '<p>Adobe\'s documentation lists GitHub Enterprise, Bitbucket, GitLab and Azure DevOps. A private github.com repository can also be added in Cloud Manager. The <a href="/setup">setup guide</a> shows the full flow.</p>'],
  ['Can I edit scripts/aem.js?', '<p>No. It is the core library. Put your own code in <code>scripts.js</code>, <code>delayed.js</code> or your own block files.</p>']]),
 ('Authoring and publishing', [
  ['What is the difference between .aem.page and .aem.live?', '<p>Preview and live. Check changes on <code>.aem.page</code>, then publish to <code>.aem.live</code>.</p>'],
  ['How do I add a block to a page?', '<p>Insert a table in the da.live editor and type the block name in the first row, or choose the block from the library. See <a href="/build-your-site">build your site</a>.</p>'],
  ['Where do I set the page title and description?', '<p>In a Metadata block at the end of the page, with site-wide defaults in the <code>metadata</code> sheet. See <a href="/metadata">metadata</a>.</p>'],
  ['I deleted a page but it is still live.', '<p>Deleting a source document does not unpublish the page. See <a href="/stale-pages">stale pages</a> and the <a href="/stale-page-check-utility">stale page check utility</a>.</p>'],
  ['My menu or footer is empty.', '<p>Publish the <code>nav</code> and <code>footer</code> documents. Pages load them from those paths.</p>']]),
 ('Search, languages and content', [
  ['Why is my page not in search?', '<p>Check <code>helix-query.yaml</code> includes and excludes, then republish the page. See <a href="/search">search</a>.</p>'],
  ['How do I make a version of the site in another language?', '<p>A language is a folder, such as <code>/de</code> or <code>/fr</code>. See <a href="/translate-site">translate your site</a> and <a href="/locales">roll out locales</a>.</p>'],
  ['Can authors pick images from AEM Assets?', '<p>Yes, with AEM Assets as a Cloud Service connected to da.live. See <a href="/assets">AEM Assets</a>.</p>'],
  ['Can I reuse structured content?', '<p>Yes. AEM Content Fragments can feed blocks through a delivery endpoint. See <a href="/content-fragments">Content Fragments</a>.</p>'],
  ['Where do I find bulk preview and publish?', '<p>In the admin tools at tools.aem.live. See <a href="/admin-tools">admin tools</a>.</p>']]),
 ('Errors and access', [
  ['I get a 401 from the Admin API.', '<p>The token expired or belongs to the wrong account. Sign in again and copy a fresh token. Tokens expire after about an hour.</p>'],
  ['The config call returns 404.', '<p>The site does not exist in the configuration service yet. Create it first, then link the code. See <a href="/setup">setup</a>.</p>'],
  ['The live URL shows 404.', '<p>Nothing is published at that path. Preview and publish a page. The root address needs the <code>index</code> page published.</p>'],
  ['The styles do not load.', '<p>Check that <code>head.html</code> links the stylesheet and that the code sync finished. Open <code>/styles/styles.css</code> on the preview address.</p>']]),
]
page('faq', 'EDS and da.live FAQ', 'Short answers to common questions about Edge Delivery Services projects authored in da.live.', 'eds, faq',
  sec('<h1>Frequently asked questions</h1><p>Short answers, with links to the full guides. Open a question to read the answer.</p>'),
  *[sec(f'<h2>{g}</h2>', faq(qs)) for g, qs in FAQ_GROUPS])

page('glossary', 'Glossary', 'Plain-language definitions of the terms used in the Edge Delivery Services guides.', 'eds, glossary, terms',
  sec('<h1>Glossary</h1><p>The terms you meet in the guides, in plain language.</p>'),
  sec('<h2>Platform</h2>', faq([
    ['Edge Delivery Services (EDS)', '<p>The AEM way to deliver sites from the edge. Pages are built from documents and a code repository, with no build step.</p>'],
    ['da.live', '<p>The browser authoring tool for Edge Delivery. Content is stored as documents and sheets.</p>'],
    ['Cloud Manager', '<p>The AEM tool that manages repositories, programs and pipelines. In these guides it links your repository to Edge Delivery.</p>'],
    ['Bring Your Own Git (BYO Git)', '<p>A setup where your own Git repository is the code source for Edge Delivery, linked through Cloud Manager.</p>'],
    ['AEM Code Sync', '<p>A GitHub app that syncs a github.com repository to Edge Delivery. It is the alternative to Bring Your Own Git and it creates the org for the first admin.</p>'],
    ['Configuration service', '<p>The service behind <code>admin.hlx.page/config</code> where org and site settings live.</p>']])),
  sec('<h2>Content</h2>', faq([
    ['Block', '<p>A reusable piece of a page, authored as a table and decorated by JavaScript and CSS in the <code>blocks/</code> folder.</p>'],
    ['Section', '<p>A part of a page separated by a horizontal rule in the document. Sections can carry a style through a Section Metadata block.</p>'],
    ['Default content', '<p>Headings, paragraphs, lists, links and images outside blocks.</p>'],
    ['Metadata block', '<p>A table at the end of a page that sets its title, description, image and other properties. See <a href="/metadata">metadata</a>.</p>'],
    ['Fragment', '<p>A page whose content is included inside other pages, such as the navigation and the footer.</p>'],
    ['Content Fragment', '<p>Structured content authored in AEM as a Cloud Service and delivered as JSON. See <a href="/content-fragments">Content Fragments</a>.</p>']])),
  sec('<h2>Delivery</h2>', faq([
    ['Preview (.aem.page)', '<p>The address where you check a page before it goes live.</p>'],
    ['Live (.aem.live)', '<p>The published address that visitors reach through the CDN.</p>'],
    ['Query index', '<p>A JSON list of published pages, built from <code>helix-query.yaml</code>. Search and listing blocks read it. See <a href="/search">search</a>.</p>'],
    ['Sidekick', '<p>The browser extension for preview, publish and other page actions.</p>'],
    ['hreflang', '<p>A tag that tells search engines which language version of a page to show. See <a href="/translate-site">translate your site</a>.</p>'],
    ['Stale page', '<p>A page that is still live although its source document was deleted. See <a href="/stale-pages">stale pages</a>.</p>']])))

# ---------------- richer HOME ----------------
page('index', 'Edge Delivery Services with da.live: The Practical Guides', 'Step-by-step guides for building an AEM Edge Delivery Services site authored in da.live.', 'eds, da.live, guides',
  sec('<h1>Build an Edge Delivery Services site with da.live</h1><p>Clear, step-by-step guides with screenshots and copy-ready commands: set up, build, search, localise and maintain a fast AEM Edge Delivery Services site.</p><p><strong><a href="/guides">Browse all guides</a></strong></p><p><em><a href="/starter-code">Get the starter code</a></em></p><ul><li><strong>15</strong> step-by-step guides</li><li><strong>90+</strong> screenshots</li><li><strong>Copy-ready</strong> code and commands</li></ul>', style='hero'),
  sec(blk('carousel autoplay promo', [
  ['/images/carousel/mountain-dusk.jpg', 'New: create a carousel block', 'Build an image and video carousel for Edge Delivery Services, with full code and HD sample media.', '<a href="/create-carousel-block">Read the guide</a>'],
     ['/images/carousel/city-night.jpg', 'Set up your EDS site end to end', 'Repository, Cloud Manager, webhook, da.live and your first sync, one step at a time.', '<a href="/setup">Start the setup</a>'],
     ['/images/carousel/aurora.jpg', 'Start from ready-made code', 'Own your repository and skip the template sync. Get the starter code in minutes.', '<a href="/starter-code">Get the starter code</a>'],
     ['/images/carousel/ocean-sunset.jpg', 'Add search to your site', 'Query index, indexing rules and a client-side search block.', '<a href="/search">See how</a>'],
     ['/images/carousel/city-night.jpg', 'Work with Embitel', 'Need a fast, authorable Edge Delivery Services site? Talk to our team.', '<a href="/embitel">Get in touch</a>']])),
  sec('<h2>Why these guides</h2><p>Edge Delivery Services changes how AEM sites are built. Pages are written as documents, code lives in your own repository, and pages are fast by default. The official documentation is complete but spread across many places. These guides put the whole journey in order, from an empty repository to a live, multilingual, searchable site.</p>',
      blk('columns', [['<p><strong>Step by step</strong></p><p>Every guide is a numbered walkthrough. Each step says what to click, what to type and what you should see.</p>', '<p><strong>Real screenshots</strong></p><p>About 90 screenshots show the screens you will meet in da.live, Cloud Manager and the admin tools.</p>', '<p><strong>Copy and run</strong></p><p>Code and commands have a copy button. Examples use placeholder names, so nothing is tied to one company.</p>']])),
  sec('<h2>A learning path</h2>', steps(['<strong>Own your code.</strong> Start from the <a href="/starter-code">ready-made code base</a> in your own repository.', '<strong>Connect and set up.</strong> Link the repository, Cloud Manager and da.live in the <a href="/setup">setup guide</a>.', '<strong>Build the site.</strong> Pages, blocks, templates and navigation in <a href="/build-your-site">build your site</a>. Coming from classic AEM? Read <a href="/migrate-to-eds">migrating to EDS</a>.', '<strong>Add features.</strong> <a href="/metadata">Metadata</a>, <a href="/search">search</a>, <a href="/assets">AEM Assets</a>, <a href="/content-fragments">Content Fragments</a> and <a href="/translate-site">languages</a>.', '<strong>Keep it clean.</strong> Use the <a href="/admin-tools">admin tools</a> and the <a href="/stale-page-check-utility">stale page check</a>.']), style='highlight'),
  sec('<h2>Latest guides</h2>', blk('blog-list', [['limit', '6'], ['filters', 'no']]), '<p><a href="/guides">See all guides</a></p>'),
  sec('<h2>Who this is for</h2>', blk('columns', [['<p><strong>Developers</strong></p><p>Set up the repository, write blocks, connect Cloud Manager and manage code.</p><p><a href="/starter-code">Starter code</a> · <a href="/setup">Setup</a></p>', '<p><strong>Authors</strong></p><p>Write pages, use blocks and metadata, and publish with confidence.</p><p><a href="/build-your-site">Build your site</a> · <a href="/metadata">Metadata</a></p>', '<p><strong>Site owners</strong></p><p>Plan a migration, roll out languages and keep the site free of stale pages.</p><p><a href="/migrate-to-eds">Migrate</a> · <a href="/locales">Locales</a></p>']])),
  sec('<h2>How the pieces fit</h2>', ul(['<strong>Authors</strong> write pages in da.live. The page path is the URL.', '<strong>Developers</strong> own the code in a Git repository. There is no build step.', '<strong>Cloud Manager</strong> links the repository to the site, so a push to <code>main</code> puts code live.', '<strong>Preview</strong> is on <code>.aem.page</code> and live is on <code>.aem.live</code>. Check on preview first.'])),
  sec('<h2>Quick answers</h2>', faq([['Is there a build step?', '<p>No. What is in your repository is what runs.</p>'], ['Do I need to sync with Adobe\'s repository?', '<p>No. Copy the starter code into your own repository once. See <a href="/starter-code">starter code</a>.</p>'], ['Where is the full list of questions?', '<p>On the <a href="/faq">FAQ</a> page. Terms are explained in the <a href="/glossary">glossary</a>.</p>']])))

page('embitel', 'Build your Edge Delivery Services site with Embitel', 'How Embitel Technologies can help you design, build, migrate and run a fast Edge Delivery Services site authored in da.live.', 'embitel, eds, aem, services',
  sec('<h1>Your site on Edge Delivery Services, built with Embitel</h1><p>This guide site is itself an Edge Delivery Services project: authored in da.live, delivered from your own repository, and fast by default. Embitel Technologies can build the same for your brand.</p><p><strong><a href="#get-in-touch">Talk to us</a></strong></p><p><em><a href="/guides">See the guides behind it</a></em></p><ul><li><strong>100%</strong> authored as documents</li><li><strong>No</strong> build step</li><li><strong>Your</strong> code, your repository</li></ul>', style='hero'),
  sec('<h2>What you are looking at</h2><p>Every page here was written in da.live and published to Edge Delivery Services. The header, the guide template, the table of contents, the screenshot viewer, the search and the tabs are custom blocks that live in one code repository. Nothing is bolted on, and there is no build pipeline to maintain.</p>',
      blk('columns', [['<p><strong>Fast for visitors</strong></p><p>Pages are served from the edge with a lean, plain JavaScript front end. That is what makes strong page speed scores a default, not a project.</p>', '<p><strong>Easy for authors</strong></p><p>Authors write in a document editor and use ready-made blocks. New pages need no developer.</p>', '<p><strong>Simple for developers</strong></p><p>Blocks are small JavaScript and CSS files. A change is a commit, and it is live after a publish.</p>']])),
  sec('<h2>How an engagement can run</h2>', steps([
    '<strong>Discover.</strong> Review your current site, content types, integrations and goals, and agree what moves to Edge Delivery Services.',
    '<strong>Design and model.</strong> Map each template and component to a block, and agree the content model authors will use.',
    '<strong>Build.</strong> Set up your repository, da.live site and Cloud Manager connection, then build the blocks and styles. The <a href="/setup">setup guide</a> and <a href="/starter-code">starter code</a> show the pattern.',
    '<strong>Migrate.</strong> Bring content across with the importer and review it page by page. See <a href="/migrate-to-eds">migrating from AEM</a>.',
    '<strong>Launch.</strong> Preview, test, publish, set up redirects, metadata, search and languages. See <a href="/build-your-site">build your site</a> and <a href="/locales">locales</a>.',
    '<strong>Support.</strong> Train authors, hand over runbooks, and keep the site healthy, for example with the <a href="/stale-pages">stale page checks</a>.'])),
  sec('<h2>What a client gets</h2>', blk('cards', [
    card('A working site, not a slide', 'A live example like this one, on your branding, that your team can click through before committing.', '/guides'),
    card('Documented by design', 'Step-by-step runbooks for authors and developers, written the way these guides are.', '/setup'),
    card('Ready for many languages', 'Locale folders, translation setup and link fixing handled from day one.', '/translate-site')])),
  sec('<h2 id="get-in-touch">Get in touch</h2><p>Tell us about your site and we will show you what it looks like on Edge Delivery Services.</p><ul><li>Email: <a href="mailto:contact@example.com">contact@example.com</a> (placeholder)</li><li>Web: <a href="https://www.example.com">www.example.com</a> (placeholder)</li></ul>',
      note('<strong>Presented by Embitel Technologies.</strong> Contact details above are placeholders. Replace them with the real sales contact before sharing with a client.', 'tip')))

CMF = lambda n, alt, cap=None: fig(f'/images/cloud-manager/f{n:02d}.png', alt, cap or alt)
CURL_BYOG = "curl -X POST https://admin.hlx.page/config/<org>/sites/<site>/secrets/cm-byog.json \\\n  -H 'content-type: application/json' \\\n  -H 'x-auth-token: <your-auth-token>' \\\n  --data '{\"value\": \"<secret-from-cloud-manager>\"}'"
CURL_TOKEN = "curl -X POST 'https://ims-na1.adobelogin.com/ims/token/v3' \\\n  -H 'Content-Type: application/x-www-form-urlencoded' \\\n  -d 'client_id=<CLIENT_ID>' -d 'client_secret=<CLIENT_SECRET>' \\\n  -d 'grant_type=client_credentials' -d 'scope=<SCOPES>'\n\ncurl 'https://cloudmanager.adobe.io/api/programs' \\\n  -H 'Authorization: Bearer <ACCESS_TOKEN>' \\\n  -H 'x-api-key: <CLIENT_ID>' \\\n  -H 'x-gw-ims-org-id: <ORG_ID>@AdobeOrg'"
POST_SITE = "POST https://cloudmanager.adobe.io/api/programs/<program-id>/sites\n{\n  \"name\": \"example-site-dev\",\n  \"repository\": { \"url\": \"https://github.com/example-org/example-site\", \"branchName\": \"dev\" },\n  \"siteType\": \"EDS\"\n}"
ADOBE = 'https://experienceleague.adobe.com/en/docs/experience-manager-cloud-service/content/implementing/using-cloud-manager/edge-delivery-sites/'
page('add-site-to-cloud-manager', 'Add an Edge Delivery Site to Cloud Manager', 'Register an Edge Delivery Services site in a Cloud Manager program, verify repository ownership, and automate it with the Cloud Manager API.', 'cloud manager, eds, api, onboarding',
  sec('<h2>Overview</h2><p>An Edge Delivery Services site lives outside Cloud Manager. The code is in a GitHub repository, the content is in a source such as da.live, and the site is served from <code>aem.page</code> (preview) and <code>aem.live</code> (live). Adding the site to Cloud Manager registers it against an AEM as a Cloud Service program. Adobe describes this onboarding as required and recommends it as the supported path.</p><p>This guide covers adding an existing site, the one-click alternative that creates a new site, and the API route for scripting it.</p>',
      note('<strong>Good to know:</strong> the program must be created with an Edge Delivery Services licence first. Ownership of the repository is proven with a challenge file on <code>main</code>. A site with Helix authentication cannot be verified until authentication is off briefly. All names are placeholders and the screenshots are illustrative mock-ups.')),
  sec('<h2>Architecture and flow</h2><p>Authors write content, developers push code, an admin registers the site in Cloud Manager, and Edge Delivery Services serves visitors. Cloud Manager does not host the site. It records it against the program and checks that you own the repository.</p>',
      CMF(1, 'How the pieces fit together'), CMF(2, 'End-to-end flow for adding an Edge Delivery site'),
      '<p>The origin follows a fixed pattern: <code>https://&lt;branch&gt;--&lt;site&gt;--&lt;org&gt;.aem.live</code>.</p>',
      dt([['Part', 'Meaning', 'Example'], ['branch', 'Git branch that is served', 'main'], ['site', 'EDS site (repository) name', 'example-site'], ['org', 'GitHub organization or user', 'example-org'], ['Preview URL', 'Same host on aem.page', 'https://main--example-site--example-org.aem.page'], ['Live URL', 'Same host on aem.live', 'https://main--example-site--example-org.aem.live']])),
  sec('<h2>Prerequisites and permissions</h2>', ul(['A Cloud Manager program created <strong>with an Edge Delivery Services licence</strong>.', 'An existing EDS site with a GitHub repository and a reachable origin, for example <code>https://main--example-site--example-org.aem.live</code>.', 'Permission to merge a pull request to <code>main</code> in that repository.', 'Access to Cloud Manager at experience.adobe.com.']),
      dt([['Task', 'Role or access needed'], ['Add or edit programs, one-click site creation', 'Business Owner, or permission to add or edit programs'], ['Create an API integration', 'System Administrator or API Developer role for the organization'], ['Call the Cloud Manager API', 'Product profile (Cloud Manager role) chosen when the API was added']]),
      '<p>The API Developer role is separate from the Cloud Manager Developer product profiles. Granting one does not grant the other.</p>',
      note('<strong>Tip from Adobe:</strong> to create a new site that uses AEM authoring with the Universal Editor, use the one-click option below instead of registering an existing site.', 'tip')),
  sec('<h2>Add the site in Cloud Manager</h2>',
      '<h3>Step 1. Sign in to Cloud Manager</h3><p>Sign in at experience.adobe.com. Under <strong>Quick access</strong> click <strong>Experience Manager</strong>, then <strong>Cloud Manager</strong> in the left panel.</p>', CMF(3, 'Quick access, Experience Manager, Cloud Manager'),
      '<h3>Step 2. Select your organization and program</h3><p>Choose the organization in the upper-right corner. On the <strong>My Programs</strong> console open the program that has the Edge Delivery Services licence.</p>', CMF(4, 'My Programs console with the organization selector'),
      '<h3>Step 3. Open the Add dialog</h3><p>Two ways reach the same dialog.</p>', ul(['<strong>Path A.</strong> On the Program Overview, open the <strong>Edge Delivery</strong> tab and click <strong>Add Edge Delivery site</strong> near the lower-right corner.', '<strong>Path B.</strong> Open the menu icon in the upper-left corner, choose <strong>Edge Delivery Sites</strong> under <strong>Services</strong>, then click <strong>Add Edge Delivery site</strong> in the upper-right corner.']),
      CMF(5, 'Path A: the Edge Delivery tab'), CMF(6, 'Path B: Services, Edge Delivery Sites'),
      '<h3>Step 4. Fill in the dialog</h3>', dt([['Field', 'Required', 'What to enter'], ['Site Name', 'Yes', 'A unique identifier inside Cloud Manager, for example example-site.'], ['Edge Delivery origin', 'Yes', 'The content source URL with branch, site and organization.'], ['Site description', 'No', 'Free text.']]),
      '<p>Click <strong>Add</strong> in the lower-right corner.</p>', CMF(7, 'The Add Edge Delivery site dialog'),
      note('The Add dialog has no branch picker. A community answer says the branch can be set through the API (see the API section).')),
  sec('<h2>Verify repository ownership</h2>',
      '<h3>Step 5. Read the Verify dialog</h3><p>After <strong>Add</strong>, Cloud Manager shows <strong>Verify repository ownership</strong> with the <strong>Repository URL</strong> and a challenge code.</p>', CMF(8, 'Verify repository ownership dialog'),
      '<h3>Step 6. Add the challenge file</h3>', steps(['On the <code>main</code> branch of the repository, add a file at <code>well-known/adobe/cloudmanager-challenge.txt</code>. Adobe\'s page says not to add a leading period. If your dialog shows a different path, copy the dialog\'s path exactly.', 'Paste the code from the dialog into that file.', 'Create a pull request and merge it to <code>main</code>.']),
      CMF(9, 'Creating the challenge file in GitHub'), CMF(10, 'Merging the pull request to main'),
      '<h3>Step 7. Click Verify</h3><p>Back in Cloud Manager click <strong>Verify</strong>. Cloud Manager reads the file and checks the origin.</p>', CMF(11, 'What happens during verification'),
      note('<strong>Helix authentication:</strong> if the site uses it, the challenge file cannot be reached. Turn authentication off, click Verify, then turn it on again.', 'warning'),
      '<h3>Step 8. Confirm the result</h3><p>The status turns into a green circle with a white check mark. Click the info icon to see the verified Repository URL and the Preview and Production URLs.</p>', CMF(12, 'Site shown as Verified'), CMF(13, 'Site details with repository, preview and production URLs')),
  sec('<h2>After verification</h2><h3>Bring your own Git (community-documented)</h3><p>If your code is in your own GitHub repository, a partner walkthrough describes the next step: open the three dots menu on the verified site, choose <strong>Bring your own Git</strong>, and store the generated secret with the admin API.</p>', CMF(14, 'The site menu with Bring your own Git'),
      code(CURL_BYOG),
      note('Treat the auth token and the secret as passwords. This part comes from a partner blog, not Adobe\'s page. Check it against current Adobe documentation first.', 'warning'),
      '<h3>One repository, several sites</h3><p>To serve several branches from one repository, create one Cloud Manager site per branch, each with its own origin URL.</p>', CMF(15, 'One repository, one Cloud Manager site per branch')),
  sec('<h2>Alternative: create a new site with one click</h2><p>Adobe says this provisions the required infrastructure, integrates with GitHub and configures document and asset storage in Google Drive. It needs the Business Owner role (or permission to add or edit programs) and an available Edge Delivery Services licence.</p>',
      steps(['Sign in, choose the organization and open the program.', 'Open the menu, then <strong>Program</strong>, then <strong>Overview</strong>, and click the <strong>Edge Delivery</strong> tab.', 'In the <strong>Edge Delivery to-do list</strong>, under <strong>Add Edge Delivery site</strong>, click <strong>Create site now</strong>.', 'Enter a <strong>Project name</strong>.', 'Choose <strong>Doc Authoring</strong> (default; content in Google Drive or SharePoint) or <strong>AEM Authoring</strong> (Universal Editor, needs an existing Author environment and a template).', 'Click <strong>Create site now</strong>. When validation ends the site shows a green dot and Verified.']),
      CMF(16, 'Create Edge Delivery site dialog'),
      note('Adobe positions one-click provisioning for proof-of-concept sites and prototypes, and recommends a dedicated Edge Delivery Services organization for production.')),
  sec('<h2>Adobe API integration for site creation</h2><p>Everything above can also be done through the Cloud Manager API, which suits scripts and repeatable setups. It needs an API integration: a project in the Adobe Developer Console that holds the credentials and decides what the caller may do.</p>', CMF(17, 'One-time setup in the Adobe Developer Console'),
      '<h3>Create the API integration</h3><p>You need the System Administrator or API Developer role.</p>', steps(['Open the Adobe Developer Console and create or select a project.', 'Click <strong>Add to Project</strong>, then <strong>API</strong>.', 'Under <strong>Experience Cloud</strong> select <strong>Cloud Manager</strong> and click <strong>Next</strong>.', 'Select <strong>OAuth Server-to-Server</strong>.', 'Choose one or more <strong>Product Profiles</strong>. The profile gives the integration its Cloud Manager role, so pick the least privilege that covers your calls.', 'Click <strong>Save configured API</strong>.']),
      CMF(18, 'Add to Project, then API'), CMF(19, 'Choosing the authentication type'), CMF(20, 'Selecting the product profile'),
      '<p>The result is a Client ID (the API key) and an Organization ID, needed for every call, and a Client Secret and Scopes, needed to get an access token.</p>', CMF(21, 'Credential values to copy'),
      note('Service Account (JWT) credentials are deprecated and stopped working after 1 January 2025. Use OAuth Server-to-Server.', 'warning'),
      '<h3>Get a token and call the API</h3><p>OAuth Server-to-Server uses the client credentials grant. There is no refresh token: request a new token with the same client ID, secret and scopes. Every Cloud Manager call needs three headers: <code>Authorization: Bearer</code>, <code>x-api-key</code> (Client ID) and <code>x-gw-ims-org-id</code> (Organization ID).</p>', CMF(22, 'Authentication and call sequence'),
      code(CURL_TOKEN),
      '<p>Keep the secret in a secrets manager or an untracked <code>.env</code> file. Never commit it or paste it into chat.</p>',
      '<h3>Creating the site through the API</h3><p>A community answer on Adobe Experience League shows the call below. Treat it as unverified: it is a forum post, not Adobe reference documentation. Check the current Cloud Manager API reference first.</p>',
      code(POST_SITE),
      steps(['Create the API integration once and store the credentials safely.', 'Request a token.', 'Create the site with a POST to the program\'s sites resource.', 'Commit the challenge file to <code>main</code> and merge. The ownership check still applies.', 'Poll until the site is verified, then continue with domain mapping and publishing.'])),
  sec('<h2>Troubleshooting</h2>', dt([['Symptom', 'Likely cause', 'Fix'], ['Verification fails', 'Challenge file missing on main, wrong path, or PR not merged', 'Check the exact path and code in the dialog, and that the file is on main.'], ['Verification fails with a 404', 'The origin does not resolve (community report)', 'Open https://main--site--org.aem.live/ first. Any 200 page is enough.'], ['Site uses Helix authentication', 'Challenge file cannot be reached', 'Turn authentication off, verify, turn it on again.'], ['No Edge Delivery tab', 'Program has no Edge Delivery Services licence', 'Create the program with the licence.'], ['API returns 401 or 403', 'Expired token, missing header, or profile lacks the role', 'Request a new token and check all three headers and the profile.']]),
      '<h3>Sources</h3>', ul([f'<a href="{ADOBE}add-edge-delivery-site">Add an Edge Delivery site to Cloud Manager (Adobe)</a>', f'<a href="{ADOBE}create-edge-delivery-site">Create your first Edge Delivery site with one click (Adobe)</a>', '<a href="https://developer.adobe.com/experience-cloud/cloud-manager/guides/getting-started/create-api-integration">Creating an API Integration Project (Adobe)</a>', '<a href="https://developer.adobe.com/experience-cloud/cloud-manager/guides/getting-started/authentication/authentication">Cloud Manager API authentication (Adobe)</a>', '<a href="https://experienceleaguecommunities.adobe.com/adobe-experience-manager-sites-8/how-to-configure-multiple-edge-delivery-sites-from-different-branches-of-the-same-github-repository-with-custom-domains-31397">Multiple sites from different branches (community)</a>', '<a href="https://www.tothenew.com/blog/set-up-an-eds-universal-editor-project-in-adobe-experience-cloud-manager-with-a-private-repository/">Bring your own Git walkthrough (partner blog)</a>'])))

# ---------------- CAROUSEL BLOCK GUIDE ----------------
def _src(path):
    return open(os.path.join(os.path.dirname(__file__), '..', path)).read().rstrip()

def _slide(img, title, text, cta=None):
    return [img, title, text] + ([f'<a href="{cta[0]}">{cta[1]}</a>'] if cta else [])

def _vslide(video, poster, title, text):
    return [f'<a href="{video}">{video}</a>', poster, title, text]

DEMO = blk('carousel autoplay', [
    _slide('/images/carousel/mountain-dusk.jpg', 'Image slide', 'A 1920 x 1080 image, lazy loaded, with a caption.'),
    _vslide('/videos/aurora-loop.mp4', '/images/carousel/aurora-loop-poster.jpg', 'Video slide', 'An MP4 with a poster image. It plays when the slide is in view.'),
    _slide('/images/carousel/city-night.jpg', 'Slide with a link', 'Add a link in the row to get a call-to-action button.', ('/build-your-site', 'Build your site')),
    _vslide('/videos/ocean-loop.mp4', '/images/carousel/ocean-loop-poster.jpg', 'Swipe, click or use the arrow keys', 'The track is keyboard accessible and works with touch.'),
    _slide('/images/carousel/ocean-sunset.jpg', 'Autoplay pauses on hover', 'It also stops for visitors who prefer reduced motion.'),
])

CAR_JS = _src('blocks/carousel/carousel.js')
CAR_CSS = _src('blocks/carousel/carousel.css')

page('create-carousel-block', 'Create a Carousel Block in AEM Edge Delivery Services (EDS)',
     'Step-by-step: build a carousel block for images and videos in AEM Edge Delivery Services (EDS), author it in da.live and publish it. Full code and HD sample media.',
     'eds carousel block, aem edge delivery carousel, image and video slider, da.live block, eds block development, edge delivery services',
     sec('<h1>Create a carousel block in AEM Edge Delivery Services (EDS)</h1>', DEMO,
         '<p>The carousel above is the finished block. It shows images and videos, supports links, swipe, keyboard control and autoplay, and needs no library. This guide builds it from scratch, then shows how to author it in da.live.</p>'),
     sec('<h2>What you will build</h2>', ul([
        '<strong>A <code>carousel</code> block</strong> (<code>blocks/carousel/carousel.js</code> and <code>carousel.css</code>) that turns authored table rows into slides.',
        '<strong>Image and video slides</strong>: images from the code repo or da.live, MP4 videos with a poster image.',
        '<strong>Optional call-to-action links</strong> on a slide, and variants: <code>autoplay</code> and <code>promo</code>.',
        '<strong>A da.live page</strong> where authors add, reorder and remove slides in a simple table.']),
         '<p>New to blocks? In Edge Delivery Services a block is a table an author writes in a document. Your JavaScript turns that table into a component. If you have not set up a site yet, start with the <a href="/starter-code">starter code</a> and the <a href="/setup">setup guide</a>.</p>'),
     sec('<h2>How a block works</h2>', '<p>Every block follows the same flow. The names must match exactly: the table name, the folder and the two files.</p>',
         blk('figure', [['/images/carousel/fig-block-flow.png', 'Author table in da.live, rendered as div rows, decorated by blocks/carousel/carousel.js and carousel.css']]),
         ul(['An author creates a table whose first cell says <code>Carousel</code>.',
             'Edge Delivery serves it as <code>&lt;div class="carousel"&gt;</code> with one child <code>div</code> per row and one grandchild <code>div</code> per cell.',
             'The page loader finds <code>div.carousel</code>, loads <code>/blocks/carousel/carousel.js</code> and <code>carousel.css</code>, and calls the default export <code>decorate(block)</code>.',
             'Your function reads the rows, builds the slides and replaces the content of the block.'])),
     sec('<h2>Before you start</h2>', ul([
        'A working EDS project with a <code>blocks/</code> folder, connected to da.live (see <a href="/setup">set up an EDS site</a>).',
        'The AEM CLI to preview locally: <code>npm install -g @adobe/aem-cli</code>, then <code>aem up</code>.',
        'HD sample media. This project ships it: <code>/images/carousel/*.jpg</code> (1920 x 1080) and <code>/videos/*.mp4</code> (1280 x 720, H.264).',
        'A code editor and Git access to push to <code>main</code>.'])),
     sec('<h2>Step 1: Create the block files</h2>', steps([
        '<strong>Create the folder.</strong> In the repository root add <code>blocks/carousel/</code>. The folder name is the block name.',
        '<strong>Add two empty files</strong> with the same name as the folder: <code>carousel.js</code> and <code>carousel.css</code>.',
        '<strong>Start the local server</strong> with <code>aem up</code> so every change reloads at <code>http://localhost:3000</code>.']),
         code('mkdir -p blocks/carousel\ntouch blocks/carousel/carousel.js blocks/carousel/carousel.css\naem up'),
         note('Block names are lowercase and use hyphens. A table called <em>Carousel</em> maps to <code>carousel</code>; <em>Image Carousel</em> maps to <code>image-carousel</code>.', 'tip')),
     sec('<h2>Step 2: Decide the authoring layout</h2><p>Design the table first. Authors should only need to fill in a few obvious cells. One row is one slide:</p>',
         dt([['Row type', 'Cell 1', 'Cell 2', 'Cell 3', 'Cell 4'],
             ['Image slide', 'Image path or image', 'Title', 'Description (optional)', 'Link (optional)'],
             ['Video slide', 'Link to an .mp4 file', 'Poster image', 'Title', 'Description (optional)']]),
         blk('figure', [['/images/carousel/fig-authoring-table.png', 'The authoring table in da.live: one row per slide']]),
         ul(['The code tells slide types apart by content: a link ending in <code>.mp4</code>, <code>.webm</code> or <code>.mov</code> is a video, an image or image path is the picture, any other link is a button.',
             'The block name cell can carry variants in brackets, for example <code>Carousel (autoplay, promo)</code>. They become classes on the block.'])),
     sec('<h2>Step 3: Write carousel.js</h2><p>The function does five jobs: read each row, build a slide, add controls, keep the active slide in sync and optionally autoplay. It uses native scroll snapping, so touch swiping needs no code.</p>',
         code(CAR_JS),
         '<p>What the important parts do:</p>',
         ul(['<code>readRow</code> reads the authored cells. An image can be a real picture from da.live or a plain path such as <code>/images/carousel/aurora.jpg</code>. Plain paths are useful for assets that live in the code repo.',
             '<code>buildSlide</code> creates an <code>li</code>. Videos get <code>muted</code>, <code>loop</code>, <code>playsinline</code> and <code>preload="none"</code> so they cost nothing until needed.',
             'An <code>IntersectionObserver</code> on the scroll track marks the visible slide, updates the dots and pauses videos that scroll away. No scroll listener is needed.',
             'Autoplay only starts when the block is on screen, stops on hover and focus, waits for a playing video, and is disabled for <code>prefers-reduced-motion</code>.'])),
     sec('<h2>Step 4: Write carousel.css</h2><p>The layout is a horizontal flex track with scroll snapping. Each slide is 16:9, so images and videos share one frame and the page never jumps.</p>',
         code(CAR_CSS),
         note('Keep selectors under <code>.carousel</code> so the styles cannot leak into other blocks.', 'tip')),
     sec('<h2>Step 5: Prepare HD images and videos</h2><p>Heavy media is the usual reason a carousel feels slow. Use these targets.</p>',
         dt([['Asset', 'Recommended', 'Why'],
             ['Image', '1920 x 1080 px, JPEG quality 80 to 85, under 400 KB', 'Sharp on full-HD screens and light enough for mobile'],
             ['Video', '1280 x 720 (or 1920 x 1080), H.264 MP4, 8 to 15 seconds, under 5 MB, no audio', 'Plays in every browser and autoplays silently'],
             ['Poster', 'Same size as the video, JPEG', 'Shown instantly before the video loads'],
             ['Format', 'MP4 (H.264 + AAC). Optional WebM', 'Widest support']]),
         '<p>Convert and optimise a video with FFmpeg, then pull a poster frame:</p>',
         code('ffmpeg -i source.mov -vf "scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720" \\\n  -c:v libx264 -crf 26 -preset slow -pix_fmt yuv420p -an -movflags +faststart \\\n  videos/my-video.mp4\n\nffmpeg -ss 00:00:02 -i videos/my-video.mp4 -frames:v 1 -q:v 3 images/carousel/my-video-poster.jpg'),
         '<p>This project includes ready-to-use dummy media:</p>',
         dt([['File', 'Type', 'Size'],
             ['/images/carousel/aurora.jpg', 'Image', '1920 x 1080'],
             ['/images/carousel/city-night.jpg', 'Image', '1920 x 1080'],
             ['/images/carousel/mountain-dusk.jpg', 'Image', '1920 x 1080'],
             ['/images/carousel/ocean-sunset.jpg', 'Image', '1920 x 1080'],
             ['/videos/aurora-loop.mp4', 'Video, 8 s loop', '1280 x 720'],
             ['/videos/ocean-loop.mp4', 'Video, 8 s loop', '1280 x 720'],
             ['/images/carousel/aurora-loop-poster.jpg', 'Poster', '1280 x 720'],
             ['/images/carousel/ocean-loop-poster.jpg', 'Poster', '1280 x 720']]),
         '<p>These are generated sample files made for this guide, free to use as placeholders. Replace them with your own media before going live.</p>'),
     sec('<h2>Step 6: Commit and push the code</h2>', steps([
        '<strong>Check locally.</strong> Run <code>npm run lint</code> and fix any error.',
        '<strong>Commit the block and the media.</strong> The folders must be tracked, not ignored.',
        '<strong>Push to <code>main</code>.</strong> Edge Delivery serves the files from the repository root, there is no build step.']),
         code('npm run lint\ngit add blocks/carousel images/carousel videos\ngit commit -m "Add carousel block"\ngit push origin main'),
         note('Videos on the code repo are fine for a handful of small clips. For many or large videos, host them on a CDN or in AEM Assets and link to the absolute URL, the block accepts any link ending in <code>.mp4</code>.', 'tip')),
     sec('<h2>Step 7: Create the da.live page</h2><p>Now author the block. This is what your content team does for every carousel.</p>', steps([
        '<strong>Open da.live</strong> and go to your site folder: <code>https://da.live/#/example-org/example-site</code>.',
        '<strong>Create a page.</strong> Choose <em>New</em>, then <em>Page</em>, and name it <code>carousel-demo</code>. The name becomes the URL <code>/carousel-demo</code>.',
        '<strong>Add a heading</strong> such as <em>Product highlights</em> so the page has context.',
        '<strong>Insert a table.</strong> In the editor use the table button and create a 4-column table. Type <code>Carousel</code> in the first cell of the first row and merge that row across all columns.',
        '<strong>Fill one row per slide.</strong> For an image slide: image path (for example <code>/images/carousel/aurora.jpg</code>), title, description and an optional link. For a video slide: a link to <code>/videos/aurora-loop.mp4</code>, a poster path, title and description.',
        '<strong>Add variants if needed.</strong> Change the first cell to <code>Carousel (autoplay)</code> for automatic rotation.',
        '<strong>Preview</strong> with the Preview button (opens the <code>.aem.page</code> URL), check every slide, then use <strong>Publish</strong> to go live on <code>.aem.live</code>.']),
         '<p>The authored table looks like this:</p>',
         dt([['Carousel (autoplay)', '', '', ''],
             ['/images/carousel/aurora.jpg', 'Northern lights', 'A 1920 x 1080 hero image.', ''],
             ['/videos/aurora-loop.mp4', '/images/carousel/aurora-loop-poster.jpg', 'Aurora loop', 'Silent 8 second video.'],
             ['/images/carousel/city-night.jpg', 'Our guides', 'Everything about EDS.', '/guides']]),
         note('If you paste a real image into a cell, da.live stores it in your content and the block creates an optimised picture. Plain text paths are served from the code repo. Both work in the same table.', 'tip')),
     sec('<h2>Step 8: Test the block</h2>', ul([
        '<strong>Swipe</strong> on a phone or use trackpad scroll: the slides snap into place.',
        '<strong>Keyboard:</strong> Tab to the slide track, then use the left and right arrow keys. The arrows and dots are real buttons.',
        '<strong>Video:</strong> the video plays when its slide is centred and pauses when you leave it.',
        '<strong>Performance:</strong> run Lighthouse. The first image loads eagerly, the others lazily. LCP should stay under 2.5 s.',
        '<strong>Reduced motion:</strong> turn it on in your operating system, autoplay must stop.'])),
     sec('<h2>Variants and customisation</h2>', dt([['Variant', 'Authoring', 'Effect'],
             ['autoplay', 'Carousel (autoplay)', 'Rotates every 5 seconds, pauses on hover and focus'],
             ['promo', 'Carousel (promo)', 'Wide 21:9 banner with large captions, ideal for adverts and page links'],
             ['both', 'Carousel (autoplay, promo)', 'The home page banner uses this']]),
         ul(['Change the interval in <code>carousel.js</code> (the <code>5000</code> in <code>setInterval</code>).',
             'Change the slide ratio in <code>carousel.css</code> with <code>aspect-ratio</code>.',
             'Show several slides at once by changing <code>flex: 0 0 100%</code> to <code>flex: 0 0 33.33%</code>.'])),
     sec('<h2>Accessibility and performance checklist</h2>', ul([
        'The block is a <code>region</code> with <code>aria-roledescription="carousel"</code>, and each slide is a labelled group.',
        'Every control is a button with an <code>aria-label</code>. Dots expose <code>aria-current</code>.',
        'Videos are muted, so they may autoplay, and show native controls.',
        'Only the first slide loads eagerly. Videos use <code>preload="none"</code> and a poster.',
        'Always fill the title cell: it becomes the image alt text.'])),
     sec('<h2>Troubleshooting</h2>', dt([['Symptom', 'Cause', 'Fix'],
             ['The table shows as plain rows', 'The block folder or file name does not match the table name', 'Name the folder and files exactly <code>carousel</code>, commit them and push'],
             ['Block works locally but not on .aem.page', 'The block folders are git-ignored or not pushed', 'Run <code>git status --ignored</code>, then <code>git add -f blocks/carousel</code>'],
             ['Image missing', 'The path is wrong or the file is not committed', 'Open the path directly in the browser. It must start with <code>/images/</code>'],
             ['Video does not play', 'Not H.264, or it has audio and autoplay is blocked', 'Re-encode with the FFmpeg command above, keep it muted'],
             ['Slides do not snap', 'Another style sets <code>overflow</code> on the track', 'Keep the track styles from Step 4 and test with other CSS disabled'],
             ['Old code still shows after a push', 'Browser or CDN cache', 'Hard refresh and wait for the code sync to finish']])),
     sec('<h2>Frequently asked questions</h2>', faq([
        ['How do I create a carousel block in AEM Edge Delivery Services?', '<p>Create <code>blocks/carousel/carousel.js</code> and <code>carousel.css</code>, export a <code>decorate(block)</code> function that turns the authored rows into slides, commit them to <code>main</code>, then add a table named Carousel in a da.live page.</p>'],
        ['Can an EDS carousel show videos as well as images?', '<p>Yes. Author a row with a link to an MP4 file and a poster image. The block builds a muted, looping video that plays only while its slide is visible.</p>'],
        ['Do I need a JavaScript library such as Swiper or Slick?', '<p>No. CSS scroll snapping and a few lines of JavaScript are lighter and faster, which suits Edge Delivery Services performance goals.</p>'],
        ['Where should I store the images and videos?', '<p>Small assets can live in the code repository. Larger media belongs in da.live, AEM Assets or a CDN. The block accepts any image path and any link that ends in .mp4.</p>'],
        ['How do I make the carousel autoplay?', '<p>Write <code>Carousel (autoplay)</code> in the first cell of the table. It rotates every five seconds and respects reduced-motion settings.</p>']]), style='faq'),
     sec(note('Related guides: <a href="/build-your-site">build your site</a>, <a href="/metadata">page metadata</a>, <a href="/assets">AEM Assets</a> and <a href="/search">search</a>.', 'tip')))

# ---- nav + footer ----
os.remove(os.path.join(OUT, 'languages.html')) if os.path.exists(os.path.join(OUT, 'languages.html')) else None
nav = ('<body><header></header><main><div><p>Edge Delivery Services Guide</p></div><div><ul>'
       '<li><a href="/guides">Guides</a><ul>'
       '<li><a href="/setup">Set up</a></li><li><a href="/starter-code">Starter code</a></li><li><a href="/add-site-to-cloud-manager">Add site to Cloud Manager</a></li><li><a href="/migrate-to-eds">Migrate from AEM</a></li><li><a href="/build-your-site">Build your site</a></li><li><a href="/create-carousel-block">Carousel block</a></li>'
       '<li><a href="/metadata">Metadata</a></li><li><a href="/assets">AEM Assets</a></li><li><a href="/content-fragments">Content Fragments</a></li><li><a href="/search">Search</a></li>'
       '<li><a href="/locales">Locales</a></li><li><a href="/translate-site">Translate</a></li><li><a href="/stale-pages">Stale pages</a></li><li><a href="/stale-page-check-utility">Stale page check</a></li>'
       '<li><a href="/admin-tools">Admin tools</a></li></ul></li>'
       '<li><a href="/faq">FAQ</a></li><li><a href="/glossary">Glossary</a></li><li><a href="/embitel">Work with Embitel</a></li></ul></div>'
       '<div><p><strong><a href="/starter-code">Get the starter code</a></strong></p></div></main><footer></footer></body>')
open(os.path.join(OUT, 'nav.html'), 'w').write(nav)
footer = ('<body><header></header><main>'
  '<div><p><strong>Edge Delivery Services Guide</strong></p><p>Clear, step-by-step guides for building, localising and maintaining a fast AEM Edge Delivery Services site authored in da.live.</p></div>'
  '<div><p><strong>Guides</strong></p><ul><li><a href="/setup">Set up</a></li><li><a href="/starter-code">Starter code</a></li><li><a href="/build-your-site">Build your site</a></li><li><a href="/migrate-to-eds">Migrate from AEM</a></li><li><a href="/search">Search</a></li></ul></div>'
  '<div><p><strong>Resources</strong></p><ul><li><a href="/guides">All guides</a></li><li><a href="/faq">FAQ</a></li><li><a href="/glossary">Glossary</a></li><li><a href="/admin-tools">Admin tools</a></li><li><a href="https://www.aem.live/docs/">Official docs (aem.live)</a></li></ul></div>'
  '<div><p>Presented by <strong style="display:inline"><a href="/embitel">Embitel Technologies</a></strong> · <a href="/embitel">Build your Edge Delivery Services site with us</a>. Example guides for Edge Delivery Services authored in da.live. All names in the examples are placeholders.</p></div>'
  '</main><footer></footer></body>')
open(os.path.join(OUT, 'footer.html'), 'w').write(footer)
print(sorted(os.listdir(OUT)))
