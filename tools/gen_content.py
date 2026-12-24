"""Generates da.live-ready page sources into ../content. Run: python3 tools/gen_content.py"""
import os, html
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
    'migrate-to-eds': ('Setup', 3, None),
    'build-your-site': ('Authoring', 4, 'https://medium.com/@seth.amol0992/building-an-aem-edge-delivery-site-in-da-live-step-by-step-81242bf4879f'),
    'metadata': ('Authoring', 5, 'https://medium.com/@seth.amol0992/metadata-without-a-dialog-a-step-guide-to-site-and-page-metadata-in-eds-dc5a7ea663a6'),
    'assets': ('Content', 6, 'https://medium.com/@seth.amol0992/configure-aem-assets-as-a-cloud-service-for-authoring-in-aem-edge-delivery-da-live-9df913e1eb0e'),
    'content-fragments': ('Content', 7, 'https://medium.com/@seth.amol0992/use-content-fragments-in-da-live-via-cloud-manager-a-step-by-step-guide-b0aac148789b'),
    'search': ('Search', 8, 'https://medium.com/@seth.amol0992/implement-search-in-eds-aem-edge-delivery-da-live-a-step-by-step-guide-3efb2c2d2c27'),
    'locales': ('Languages', 9, 'https://medium.com/@seth.amol0992/rolling-out-pages-to-multiple-languages-and-locales-in-da-live-aem-edge-delivery-52566f6663b9'),
    'translate-site': ('Languages', 10, 'https://medium.com/@seth.amol0992/translating-an-aem-edge-delivery-site-into-multiple-languages-and-fixing-the-links-c828d0010286'),
    'stale-pages': ('Tools', 11, None),
    'stale-page-check-utility': ('Tools', 12, 'https://medium.com/@seth.amol0992/build-a-stale-page-check-utility-for-aem-edge-delivery-in-da-live-b8a7669b195e'),
    'admin-tools': ('Tools', 13, 'https://medium.com/@seth.amol0992/aem-edge-delivery-admin-tools-a-step-by-step-guide-to-tools-aem-live-32c7f3626a54'),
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
SUMMARY_ONLY = {'metadata'}

def page(slug, title, desc, tags, *sections):
    extra = None
    sections = list(sections)
    title = TITLES.get(slug, title)
    if slug in GUIDES:
        cat, order, medium = GUIDES[slug]
        extra = {'template': 'guide', 'category': cat, 'order': str(order), 'image': f'/images/thumbs/{slug}.jpg'}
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
    return open(os.path.join(os.path.dirname(__file__), '..', 'content-src', slug + '.body.html')).read()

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
         note('One repository links to one site. For several sites on one code base, use repoless. <code>Unable to fetch hlxignore: 401</code> means the secret is wrong.', 'warning')),
     sec('<h2>Not verified</h2><p>These steps follow the Bring Your Own Git documentation. They were not run against a real Cloud Manager program in this project, and linking a plain github.com repository this way is not claimed.</p>', style='highlight'))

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
     sec('<h2>What was not verified</h2><p>These steps follow Adobe\'s Cloud Manager and Bring Your Own Git documentation. The author\'s own run used a github.com repository. The article on Medium covers the GitHub Enterprise route.</p>', style='highlight'),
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
         code('cd my-site\nnpm install\nnpm run lint\ngit add -A\ngit commit -m "Import starter code"\ngit push origin main')),
     sec('<h2>Not verified</h2><p>These steps follow the Bring Your Own Git documentation and were not run end to end for this page.</p>', style='highlight'))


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

# ---- nav + footer ----
os.remove(os.path.join(OUT, 'languages.html')) if os.path.exists(os.path.join(OUT, 'languages.html')) else None
nav = ('<body><header></header><main><div><p>Edge Delivery Guides</p></div><div><ul>'
       '<li><a href="/guides">Guides</a><ul>'
       '<li><a href="/setup">Set up</a></li><li><a href="/starter-code">Starter code</a></li><li><a href="/migrate-to-eds">Migrate from AEM</a></li><li><a href="/build-your-site">Build your site</a></li>'
       '<li><a href="/metadata">Metadata</a></li><li><a href="/assets">AEM Assets</a></li><li><a href="/content-fragments">Content Fragments</a></li><li><a href="/search">Search</a></li><li><a href="/locales">Locales</a></li><li><a href="/translate-site">Translate</a></li>'
       '<li><a href="/stale-page-check-utility">Stale page check</a></li><li><a href="/admin-tools">Admin tools</a></li></ul></li>'
       '<li><a href="/faq">FAQ</a></li></ul></div></main><footer></footer></body>')
open(os.path.join(OUT, 'nav.html'), 'w').write(nav)
open(os.path.join(OUT, 'footer.html'), 'w').write('<body><header></header><main><div><p>Example guides for Edge Delivery Services authored in da.live. All names are placeholders.</p></div></main><footer></footer></body>')
print(sorted(os.listdir(OUT)))
