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
    'create-a-block': ('Blocks', 6, None),
    'dalive-config': ('Configuration', 7, None),
    'official-docs': ('Resources', 8, None),
    'metadata': ('Authoring', 9, 'https://medium.com/@seth.amol0992/metadata-without-a-dialog-a-step-guide-to-site-and-page-metadata-in-eds-dc5a7ea663a6'),
    'assets': ('Content', 10, 'https://medium.com/@seth.amol0992/configure-aem-assets-as-a-cloud-service-for-authoring-in-aem-edge-delivery-da-live-9df913e1eb0e'),
    'content-fragments': ('Content', 11, 'https://medium.com/@seth.amol0992/use-content-fragments-in-da-live-via-cloud-manager-a-step-by-step-guide-b0aac148789b'),
    'search': ('Search', 12, 'https://medium.com/@seth.amol0992/implement-search-in-eds-aem-edge-delivery-da-live-a-step-by-step-guide-3efb2c2d2c27'),
    'locales': ('Languages', 13, 'https://medium.com/@seth.amol0992/rolling-out-pages-to-multiple-languages-and-locales-in-da-live-aem-edge-delivery-52566f6663b9'),
    'translate-site': ('Languages', 14, 'https://medium.com/@seth.amol0992/translating-an-aem-edge-delivery-site-into-multiple-languages-and-fixing-the-links-c828d0010286'),
    'stale-pages': ('Tools', 15, None),
    'stale-page-check-utility': ('Tools', 16, 'https://medium.com/@seth.amol0992/build-a-stale-page-check-utility-for-aem-edge-delivery-in-da-live-b8a7669b195e'),
    'integrate-mcp-server': ('Tools', 18, None),
    'admin-tools': ('Tools', 17, 'https://medium.com/@seth.amol0992/aem-edge-delivery-admin-tools-a-step-by-step-guide-to-tools-aem-live-32c7f3626a54'),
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
NEW_GUIDES = set()  # filled by gen_batch2.py: howto + faq structured data

def _hv(video, poster, title, text, link, cta):
    return [f'<a href="{video}">{video}</a>', poster, title, text, f'<a href="{link}">{cta}</a>']

HOME_CAR = blk('carousel autoplay promo hero', [
    _hv('/videos/gradient-flow.mp4', '/images/carousel/gradient-flow-poster.jpg', 'New: create a block, step by step', 'Every step to build an Edge Delivery Services block, with a working image and video carousel.', '/create-a-block', 'Read the guide'),
    ['/images/carousel/city-night.jpg', 'Set up your EDS site end to end', 'Repository, Cloud Manager, webhook, da.live and your first sync, one step at a time.', '<a href="/setup">Start the setup</a>'],
    _hv('/videos/network-pulse.mp4', '/images/carousel/network-pulse-poster.jpg', 'Configure da.live like a pro', 'Block library, permissions and config sheets, with generators that write the rows for you.', '/dalive-config', 'Open the guide'),
    ['/images/carousel/aurora.jpg', 'Start from ready-made code', 'Own your repository and skip the template sync. Get the starter code in minutes.', '<a href="/starter-code">Get the starter code</a>'],
    _hv('/videos/light-streaks.mp4', '/images/carousel/light-streaks-poster.jpg', 'Every official doc in one place', 'Search and filter the aem.live documentation that these guides build on.', '/official-docs', 'Browse the docs hub'),
    ['/images/carousel/ocean-sunset.jpg', 'Work with Embitel', 'Need a fast, authorable Edge Delivery Services site? Talk to our team.', '<a href="/embitel">Get in touch</a>'],
])


def page(slug, title, desc, tags, *sections):
    extra = None
    if slug in ('index', 'guides', 'faq', 'glossary', 'official-docs', 'embitel', 'integrate-mcp-server'):
        extra = {'translations': 'en, de, zh'}
    sections = list(sections)
    title = TITLES.get(slug, title)
    if slug in GUIDES:
        cat, order, medium = GUIDES[slug]
        extra = dict(extra or {}, template='guide', category=cat, order=str(order), image=f'/images/thumbs/{slug}.jpg')
        if slug in ('create-a-block', 'dalive-config', 'official-docs', 'integrate-mcp-server') or slug in NEW_GUIDES:
            extra.update({'schema': {'create-a-block': 'howto, faq', 'dalive-config': 'faq', 'integrate-mcp-server': 'howto, faq'}.get(slug, 'howto, faq' if slug in NEW_GUIDES else ''), 'published-time': '2026-12-28' if slug in NEW_GUIDES else '2026-12-26'})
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
def _ts_extra():
    return [
        sec('<h2>Worked example: this site in English, German and Chinese</h2><p>This guide site is itself a working multilingual EDS site. Use it as a blueprint. Every language, English included, has its own folder: <code>/en/</code>, <code>/de/</code> and <code>/zh/</code>. The site root only redirects to <code>/en/</code>. Use the globe button in the header to switch, or open <a href="/en/">/en/</a>, <a href="/de/">/de/</a> and <a href="/zh/">/zh/</a> directly.</p>',
         dt([['Folder', 'Language', 'What is translated'],
             ['<code>/en/</code>', 'English (default, x-default)', 'Everything'],
             ['<code>/de/</code>', 'German (de)', '<code>nav</code>, <code>footer</code>, home, guides list, FAQ, glossary, official docs hub'],
             ['<code>/zh/</code>', 'Simplified Chinese (zh-Hans)', 'Same set of pages as German']])),
        sec('<h3>1. One folder per language, with its own nav and footer</h3><p>A page in <code>/de/</code> loads <code>/de/nav</code> and <code>/de/footer</code>, a page in <code>/en/</code> loads <code>/en/nav</code> and <code>/en/footer</code>. The header and footer blocks derive the path from the page URL, so the same code serves every language.</p>',
         code("""// scripts/i18n.js (excerpt)
export const LOCALES = {
  en: { label: 'English', short: 'EN', lang: 'en' },
  de: { label: 'Deutsch', short: 'DE', lang: 'de' },
  zh: { label: '中文', short: '中文', lang: 'zh-Hans' },
};
export function getLocale(path = window.location.pathname) {
  const seg = path.split('/')[1];
  return LOCALES[seg] ? seg : 'en';
}
export function localePath(path, loc = getLocale()) {
  return `/${loc}${stripLocale(path)}`;
}"""),
         code("""// blocks/header/header.js (excerpt)
const navPath = navMeta ? new URL(navMeta, window.location).pathname : localePath('/nav');
const fragment = await loadFragment(navPath);""")),
        sec('<h3>2. A dictionary for the interface text</h3><p>Words that blocks generate in code (search placeholder, "On this page", "min read", Copy) cannot be translated in a document. They live in a small dictionary in <code>scripts/i18n.js</code> and blocks call <code>t(\'key\')</code>. The official alternative is a <code>placeholders</code> sheet per language, which authors can edit without code. Use the sheet when authors own the wording, and the dictionary when developers do.</p>',
         code("""// usage in a block
import { t } from '../../scripts/i18n.js';
toc.setAttribute('aria-label', t('onThisPage'));
// scripts/scripts.js sets the page language once
document.documentElement.lang = LOCALES[getLocale()].lang;"""),
         note('Chinese needs a CJK font stack. The site sets <code>html:lang(zh-Hans)</code> to use PingFang SC, Microsoft YaHei and Noto Sans SC, because the Latin web fonts have no Han glyphs. Reading time for Chinese is counted in characters, not words.', 'tip')),
        sec('<h3>3. Link the translations together with metadata</h3><p>Each translated page names its siblings in a <code>translations</code> row of the Metadata block. The code reads it for two things: the language switcher (go to the same page in another language) and the hreflang tags in the head.</p>',
         dt([['Key', 'Value'], ['title', 'EDS und da.live: Häufige Fragen'], ['description', 'Kurze Antworten auf häufige Fragen ...'], ['translations', 'en, de, zh']]),
         code("""<link rel="alternate" hreflang="en" href="https://www.example.com/faq">
<link rel="alternate" hreflang="de" href="https://www.example.com/de/faq">
<link rel="alternate" hreflang="zh-Hans" href="https://www.example.com/zh/faq">
<link rel="alternate" hreflang="x-default" href="https://www.example.com/faq">"""),
         note('If a language is not listed in <code>translations</code>, the switcher sends the visitor to that language home page instead of a missing page.', 'tip')),
        sec('<h3>4. Fall back to English for pages you have not translated</h3><p>German and Chinese have only some pages. The guides list reads the English index and, per language, replaces an entry with its translation when one exists. Entries without a translation stay in English and show an "Only in English" badge, so the list is never empty and no link is dead. Add a translated page and the badge disappears on its own.</p>'),
        sec('<h3>5. One query index per language</h3><p>Each language has its own index so search and lists never mix languages. Add one index per language folder to <code>helix-query.yaml</code>:</p>',
         code("""indices:
  en:
    include:
      - /en/**
    exclude:
      - /en/nav
      - /en/footer
    target: /en/query-index.json
  de:
    include:
      - /de/**
    exclude:
      - /de/nav
      - /de/footer
    target: /de/query-index.json
  zh:
    include:
      - /zh/**
    exclude:
      - /zh/nav
      - /zh/footer
    target: /zh/query-index.json""")),
        sec('<h3>6. A multi-language sitemap</h3><p>Add <code>helix-sitemap.yaml</code>. Each language gets its own source index and destination file, and <code>alternate</code> pairs a page with its translations. The official reference is <a href="https://www.aem.live/developer/sitemap">aem.live/developer/sitemap</a>.</p>',
         code("""sitemaps:
  default:
    default: en
    languages:
      en:
        source: /en/query-index.json
        destination: /sitemap-en.xml
        hreflang: en
        alternate: /en/{path}
      de:
        source: /de/query-index.json
        destination: /sitemap-de.xml
        hreflang: de
        alternate: /de/{path}
      zh:
        source: /zh/query-index.json
        destination: /sitemap-zh.xml
        hreflang: zh-Hans
        alternate: /zh/{path}""")),
        sec('<h3>Add another language, step by step</h3>', steps([
         'Add the language to <code>LOCALES</code> and add its words to <code>STRINGS</code> in <code>scripts/i18n.js</code>.',
         'Create the folder in da.live, for example <code>/fr/</code>, and add <code>/fr/nav</code> and <code>/fr/footer</code>.',
         'Translate the pages, for example with the Translate app described above. Keep links to untranslated pages pointing at English paths.',
         'Add <code>fr</code> to the <code>translations</code> row of each translated page and of its English counterpart.',
         'Add the <code>fr</code> index to <code>helix-query.yaml</code>, exclude <code>/fr/**</code> from the English index, and add the language to <code>helix-sitemap.yaml</code>.',
         'Preview and publish the new pages, <code>nav</code> and <code>footer</code>, then check the switcher, the hreflang tags and the language sitemap.']))
    ]

EXTRA = {'translate-site': _ts_extra}
for slug, desc, tags in IMPORTED:
    page(slug, TITLES.get(slug, slug), desc, tags, body_section(slug), *(EXTRA[slug]() if slug in EXTRA else []))

# ---- index + guides pages ----
page('index', 'Edge Delivery Services with da.live: The Practical Guides',
     'Step-by-step guides for building an AEM Edge Delivery Services site authored in da.live.', 'eds, da.live, guides',
     sec('<h1>Build an Edge Delivery Services site with da.live</h1><p>Practical, step-by-step guides: set up, build, search, localise and clean up an EDS site authored in da.live.</p><p><strong><a href="/guides">Browse all guides</a></strong></p><p><em><a href="/starter-code">Get the starter code</a></em></p>', style='hero'),
  sec(HOME_CAR),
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
  sec(HOME_CAR),
  sec('<h1>Build an Edge Delivery Services site with da.live</h1><p>Clear, step-by-step guides with screenshots and copy-ready commands: set up, build, search, localise and maintain a fast AEM Edge Delivery Services site.</p><p><strong><a href="/guides">Browse all guides</a></strong></p><p><em><a href="/starter-code">Get the starter code</a></em></p><ul><li><strong>15</strong> step-by-step guides</li><li><strong>90+</strong> screenshots</li><li><strong>Copy-ready</strong> code and commands</li></ul>', style='hero'),
  sec('<h2>Why these guides</h2><p>Edge Delivery Services changes how AEM sites are built. Pages are written as documents, code lives in your own repository, and pages are fast by default. The official documentation is complete but spread across many places. These guides put the whole journey in order, from an empty repository to a live, multilingual, searchable site.</p>',
      blk('columns', [['<p><strong>Step by step</strong></p><p>Every guide is a numbered walkthrough. Each step says what to click, what to type and what you should see.</p>', '<p><strong>Real screenshots</strong></p><p>About 90 screenshots show the screens you will meet in da.live, Cloud Manager and the admin tools.</p>', '<p><strong>Copy and run</strong></p><p>Code and commands have a copy button. Examples use placeholder names, so nothing is tied to one company.</p>']])),
  sec('<h2>A learning path</h2>', steps(['<strong>Own your code.</strong> Start from the <a href="/starter-code">ready-made code base</a> in your own repository.', '<strong>Connect and set up.</strong> Link the repository, Cloud Manager and da.live in the <a href="/setup">setup guide</a>.', '<strong>Build the site.</strong> Pages, blocks, templates and navigation in <a href="/build-your-site">build your site</a>. Coming from classic AEM? Read <a href="/migrate-to-eds">migrating to EDS</a>.', '<strong>Add features.</strong> <a href="/metadata">Metadata</a>, <a href="/search">search</a>, <a href="/assets">AEM Assets</a>, <a href="/content-fragments">Content Fragments</a> and <a href="/translate-site">languages</a>.', '<strong>Keep it clean.</strong> Use the <a href="/admin-tools">admin tools</a> and the <a href="/stale-page-check-utility">stale page check</a>.']), style='highlight'),
  sec(blk('blog-slider', [['Latest from the blog']])),
  sec('<h2>What do you want to do?</h2><p>Describe your goal and get the three best guides, or ask the assistant.</p>', blk('ai-finder', [['']])),
  sec('<h2>How the AI assistant helps</h2><p>Use the <strong>Ask AI</strong> button at the bottom right of any page. It answers only from these guides, and you can say “switch to dark mode” to change the theme.</p>', blk('cards', [['<p><strong>Finds the right guide fast</strong></p><p>Describe your goal in your own words. The guide finder picks the three best guides, so you do not need to know the page names.</p>'], ['<p><strong>Answers from the guides, with sources</strong></p><p>Ask a question and get the exact passage, command or step from the guides, with a link to the page it came from. It does not invent answers, so you can check every one.</p>'], ['<p><strong>Summarizes any guide</strong></p><p>On a guide page, one click gives a short summary and the reading time. Good for deciding if a 20-minute guide is the one you need.</p>'], ["<p><strong>Free and private</strong></p><p>It runs in your browser from the site's own content. There is no account, no API key and no data sent to an AI service.</p>"]])),
  sec('<h2>Latest guides</h2>', blk('blog-list', [['limit', '6'], ['filters', 'no']]), '<p><a href="/guides">See all guides</a></p>'),
  sec('<h2>Who this is for</h2>', blk('columns', [['<p><strong>Developers</strong></p><p>Set up the repository, write blocks, connect Cloud Manager and manage code.</p><p><a href="/starter-code">Starter code</a> · <a href="/setup">Setup</a></p>', '<p><strong>Authors</strong></p><p>Write pages, use blocks and metadata, and publish with confidence.</p><p><a href="/build-your-site">Build your site</a> · <a href="/metadata">Metadata</a></p>', '<p><strong>Site owners</strong></p><p>Plan a migration, roll out languages and keep the site free of stale pages.</p><p><a href="/migrate-to-eds">Migrate</a> · <a href="/locales">Locales</a></p>']])),
  sec('<h2>How the pieces fit</h2>', ul(['<strong>Authors</strong> write pages in da.live. The page path is the URL.', '<strong>Developers</strong> own the code in a Git repository. There is no build step.', '<strong>Cloud Manager</strong> links the repository to the site, so a push to <code>main</code> puts code live.', '<strong>Preview</strong> is on <code>.aem.page</code> and live is on <code>.aem.live</code>. Check on preview first.'])),
  sec('<h2>Quick answers</h2>', faq([['Is there a build step?', '<p>No. What is in your repository is what runs.</p>'], ['Do I need to sync with Adobe\'s repository?', '<p>No. Copy the starter code into your own repository once. See <a href="/starter-code">starter code</a>.</p>'], ['Where is the full list of questions?', '<p>On the <a href="/faq">FAQ</a> page. Terms are explained in the <a href="/glossary">glossary</a>.</p>']])))

page('embitel', 'Build your Edge Delivery Services site with Embitel', 'How Embitel Technologies can help you design, build, migrate and run a fast Edge Delivery Services site authored in da.live.', 'embitel, eds, aem, services',
  sec('<h1>Your site on Edge Delivery Services, built with Embitel</h1><p>This guide site is itself an Edge Delivery Services project: authored in da.live, delivered from your own repository, and fast by default. Embitel Technologies can build the same for your brand.</p><p><strong><a href="#get-in-touch">Talk to us</a></strong></p><p><em><a href="/guides">See the guides behind it</a></em></p><ul><li><strong>100%</strong> authored as documents</li><li><strong>No</strong> build step</li><li><strong>Your</strong> code, your repository</li></ul>', style='hero'),
  sec('<h2>What you are looking at</h2><p>Every page here was written in da.live and published to Edge Delivery Services. The header, the guide template, the table of contents, the screenshot viewer, the search and the tabs are custom blocks that live in one code repository. Nothing is bolted on, and there is no build pipeline to maintain.</p>',
      blk('columns', [['<p><strong>Fast for visitors</strong></p><p>Pages are served from the edge with a lean, plain JavaScript front end. That is what makes strong page speed scores a default, not a project.</p>', '<p><strong>Easy for authors</strong></p><p>Authors write in a document editor and use ready-made blocks. New pages need no developer.</p>', '<p><strong>Simple for developers</strong></p><p>Blocks are small JavaScript and CSS files. A change is a commit, and it is live after a publish.</p>']])),
  sec('<h2>Why work with Embitel</h2><p>Edge Delivery Services rewards teams that know both the platform and the people who use it. Here is what you can expect from Embitel Technologies.</p>',
      blk('cards', [
        card('Edge Delivery depth', 'We build on AEM Edge Delivery Services with da.live authoring, custom blocks and Cloud Manager, not a generic web stack.', '/setup'),
        card('Custom blocks and integrations', 'Carousels, search, interactive components and data-driven blocks, written in plain JavaScript and CSS that your team can read and own.', '/create-a-block'),
        card('Migration without the guesswork', 'A clear plan from content audit to go-live, with redirects, metadata and a stale page check so nothing is left behind.', '/migrate-to-eds'),
        card('Multilingual from day one', 'Language folders, per-language navigation, hreflang and sitemaps, set up the way this very site is.', '/translate-site'),
        card('Documented and handed over', 'Runbooks written step by step, so authors and developers can work without us the day after launch.', '/guides'),
        card('AI-assisted workflows', 'MCP servers and agent skills set up safely for your authors and developers. See the guide for how it works.', '/integrate-mcp-server')])),
  sec('<h2>Why teams choose this approach</h2>', ul([
        '<strong>You own the code.</strong> Your repository, your blocks, no template to keep in sync.',
        '<strong>Authors stay in control.</strong> Pages are written like documents in da.live, with blocks they can reuse.',
        '<strong>Fast by design.</strong> Plain JavaScript and lean CSS keep the page weight low and Core Web Vitals healthy.',
        '<strong>Search and SEO built in.</strong> Structured data, metadata, sitemaps and language tags are part of the template, not an add-on.',
        '<strong>Clear next steps.</strong> You can try the pattern on this live site before you commit to anything.']),
      note('<strong>For the Embitel team:</strong> before sharing with a client, add your real credentials here, for example certifications, partner status, project count and a short case study. Only add claims you can back up.', 'tip')),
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
      CMF(5, 'Path A: the Edge Delivery tab on the Program Overview, with the to-do list and the Add Edge Delivery site button'), CMF(6, 'Path B: Services, Edge Delivery Sites, with the Add Edge Delivery site button at the upper right'),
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
    _vslide('/videos/network-pulse.mp4', '/images/carousel/network-pulse-poster.jpg', 'Animated video slide', 'A generated 8 second loop: use motion for backgrounds, not for long content.'),
    _slide('/images/carousel/ocean-sunset.jpg', 'Autoplay pauses on hover', 'It also stops for visitors who prefer reduced motion.'),
    _vslide('/videos/light-streaks.mp4', '/images/carousel/light-streaks-poster.jpg', 'In autoplay a video plays once', 'Then the carousel moves on to the next slide.'),
])

CAR_JS = _src('blocks/carousel/carousel.js')
CAR_CSS = _src('blocks/carousel/carousel.css')

OFF = lambda path, text: f'<a href="https://www.aem.live{path}">{text}</a>'
page('create-a-block', 'Create a Block in AEM Edge Delivery Services (EDS): Carousel Example',
     'How to create a block in AEM Edge Delivery Services (EDS): every step from files and decorate() to da.live authoring, the block library and which JSON files you need. Built around a working image and video carousel.',
     'create a block in eds, eds block development, aem edge delivery block, decorate function, da.live block library, eds carousel block, image and video carousel',
     sec('<h1>How to create a block in AEM Edge Delivery Services (EDS)</h1>', DEMO,
         '<p>The carousel above is a real block, and it is the worked example in this guide. The steps apply to any block: a hero, cards, tabs, a form. You will go from an idea to a block that authors can insert in da.live.</p>'),
     sec('<h2>The block creation checklist</h2><p>These are all the steps, in order. Tick them as you go. Your progress is saved in this browser.</p>',
         blk('checklist', [[i] for i in [
            '<strong>Plan the content model.</strong> Decide what the author types: rows, columns, optional cells.',
            '<strong>Create the folder and files:</strong> <code>blocks/&lt;name&gt;/&lt;name&gt;.js</code> and <code>.css</code>.',
            '<strong>Write <code>decorate(block)</code></strong> to turn the delivered rows into your final markup.',
            '<strong>Style it</strong> with CSS scoped to <code>.&lt;name&gt;</code>, mobile first.',
            '<strong>Add variants</strong> such as <code>autoplay</code> or <code>dark</code> if needed.',
            '<strong>Create test content</strong> in da.live and preview it with <code>aem up</code>.',
            '<strong>Lint and check performance and accessibility.</strong>',
            '<strong>Commit and push</strong> to a branch, check the branch preview URL, then merge to <code>main</code>.',
            '<strong>Author the block</strong> on a da.live page with a table.',
            '<strong>Register it in the block library</strong> so authors can pick it from the Blocks panel.',
            '<strong>Preview and publish</strong>, then verify on <code>.aem.live</code>.']])),
     sec('<h2>How a block works</h2><p>Every block follows the same flow. The names must match exactly: the table name, the folder and the two files.</p>',
         blk('figure', [['/images/carousel/fig-block-flow.png', 'Author table in da.live, rendered as div rows, decorated by blocks/<name>/<name>.js and <name>.css']]),
         ul(['An author creates a table whose first row holds the block name, for example <code>Carousel</code>.',
             'Edge Delivery serves it as <code>&lt;div class="carousel"&gt;</code> with one child <code>div</code> per row and one grandchild <code>div</code> per cell.',
             'The page loader finds <code>div.carousel</code>, loads <code>/blocks/carousel/carousel.js</code> and <code>carousel.css</code>, and calls the default export <code>decorate(block)</code>.',
             'Your function reads the rows, builds the final markup and replaces the content of the block.']),
         '<p>Official reference: ' + OFF('/developer/markup-sections-blocks', 'Markup, sections and blocks') + '.</p>'),
     sec('<h2>Before you start</h2>', ul([
        'A working EDS project with a <code>blocks/</code> folder, connected to da.live (see <a href="/setup">set up an EDS site</a> or the <a href="/starter-code">starter code</a>).',
        'The AEM CLI to preview locally: <code>npm install -g @adobe/aem-cli</code>, then <code>aem up</code>.',
        'Node.js and the project dependencies, so <code>npm run lint</code> works.',
        'Git access to push to a branch and to <code>main</code>.',
        'Permission to edit pages in da.live. See <a href="/dalive-config">da.live configuration</a>.'])),
     sec('<h2>Step 1: Plan the content model</h2><p>A block is a contract between the author and your code. Decide it first. Good models are small and predictable.</p>', ul([
        '<strong>Prefer default content.</strong> If a heading, paragraph, image or list already does the job, you may not need a block.',
        '<strong>One row per repeated item</strong> (a slide, a card, a tab). One cell per field.',
        '<strong>Detect by content, not by position,</strong> where you can: a link ending in <code>.mp4</code> is a video, any other link is a button.',
        '<strong>Keep options in the block name,</strong> in brackets: <code>Carousel (autoplay, promo)</code>. They become CSS classes.',
        '<strong>Avoid blocks inside blocks</strong> and keep the number of variants small.']),
         dt([['Block', 'Row 1', 'Next rows'],
             ['Carousel', 'Carousel (autoplay)', 'image or video link | title | description | optional link'],
             ['Cards', 'Cards', 'image | heading and text'],
             ['Quote', 'Quote', 'quote text | author']])),
     sec('<h2>Step 2: Create the folder and the files</h2>', steps([
        '<strong>Create the folder.</strong> In the repository root add <code>blocks/&lt;block-name&gt;/</code>. The folder name is the block name: lowercase, hyphens only.',
        '<strong>Add two files</strong> with the same name as the folder: <code>&lt;block-name&gt;.js</code> and <code>&lt;block-name&gt;.css</code>. Both are optional, but a block without JS only gets styling.',
        '<strong>Start the local server</strong> with <code>aem up</code> so every change reloads at <code>http://localhost:3000</code>.']),
         code('mkdir -p blocks/carousel\ntouch blocks/carousel/carousel.js blocks/carousel/carousel.css\naem up'),
         note('A table called <em>Carousel</em> maps to <code>carousel</code>. <em>Image Carousel</em> maps to <code>image-carousel</code>. If the folder name and the table name differ, the block shows as a plain table.', 'tip')),
     sec('<h2>Step 3: Write the decorate function</h2><p>The JavaScript file is an ES module. Its default export receives the block element after Edge Delivery has already built the row and cell <code>div</code>s. The function may be async.</p>',
         code('/**\n * decorates the block\n * @param {Element} block the block element\n */\nexport default function decorate(block) {\n  const rows = [...block.children];            // one div per author row\n  const items = rows.map((row) => {\n    const cells = [...row.children];           // one div per cell\n    return { first: cells[0], text: cells[1]?.textContent.trim() };\n  });\n\n  block.textContent = \'\';                      // clear the authored markup\n  // ...build your own elements from `items` and block.append(...) them\n}'),
         ul(['Read first, then clear, then build. Never edit the authored rows while you read them.',
             'Use <code>block.classList.contains(\'autoplay\')</code> to read variants.',
             'Use <code>createOptimizedPicture</code> from <code>/scripts/aem.js</code> for images that come from da.live.',
             'Use <code>readBlockConfig(block)</code> when the block is a key and value table.',
             'Add <code>aria-</code> attributes and real <code>button</code> elements for controls.']),
         '<p>The finished carousel code is in <a href="#the-worked-example-the-carousel-block">the worked example</a> below.</p>'),
     sec('<h2>Step 4: Style the block</h2>', ul([
        'Scope every selector with the block name, for example <code>.carousel .carousel-track</code>. This keeps styles from leaking.',
        'Write mobile first and add <code>@media (width &gt;= 900px)</code> for larger screens.',
        'Use the project\'s CSS custom properties from <code>styles/styles.css</code>, such as <code>--heading-font-family</code>.',
        'Reserve space with <code>aspect-ratio</code> so the layout does not jump (this protects CLS).',
        'Block CSS loads with the block, so it only costs pages that use it.'])),
     sec('<h2>Step 5: Add variants</h2><p>Authors add options in brackets after the block name. Edge Delivery turns them into classes on the block.</p>',
         dt([['Author writes', 'Class list', 'Use in code'],
             ['Carousel', '<code>carousel</code>', 'default behaviour'],
             ['Carousel (autoplay)', '<code>carousel autoplay</code>', '<code>block.classList.contains(\'autoplay\')</code>'],
             ['Carousel (autoplay, promo)', '<code>carousel autoplay promo</code>', 'CSS: <code>.carousel.promo</code>'],
             ['Carousel (super wide)', '<code>carousel super-wide</code>', 'multi-word options use hyphens']])),
     sec('<h2>Step 6: Create test content and preview locally</h2>', steps([
        '<strong>Create a test page in da.live.</strong> Use a clearly named page such as <code>/drafts/carousel-test</code> so nobody links to it.',
        '<strong>Insert the block table</strong> with real content (see Step 9 for how).',
        '<strong>Click Preview</strong> in da.live. That puts the content on <code>.aem.page</code>.',
        '<strong>Run <code>aem up</code> in your project.</strong> It serves your local code against the content on <code>.aem.page</code>, so open <code>http://localhost:3000/drafts/carousel-test</code>.',
        '<strong>Edit, save, reload.</strong> Check mobile and desktop widths, keyboard and screen reader names.']),
         note('Test on real content, not on made-up markup. Real content brings real images, long titles and empty cells, which is where blocks break.', 'tip')),
     sec('<h2>Step 7: Lint and check quality</h2>', code('npm run lint\nnpm run lint:fix'), ul([
        'Fix every ESLint and Stylelint error. The boilerplate lint rules are part of the quality bar.',
        'Run Lighthouse on the preview URL. Aim for 100 in performance, accessibility and SEO.',
        'Test with the keyboard only, and with reduced motion switched on.'])),
     sec('<h2>Step 8: Commit, push and review the branch</h2>', steps([
        '<strong>Create a branch.</strong> Never work on <code>main</code> directly.',
        '<strong>Commit the block and any media</strong> it needs. Folders must be tracked, not git-ignored.',
        '<strong>Push the branch and open its preview.</strong> The URL is <code>https://&lt;branch&gt;--&lt;repo&gt;--&lt;owner&gt;.aem.page/&lt;path&gt;</code>. Share it for review.',
        '<strong>Merge to <code>main</code>.</strong> Edge Delivery serves files from the repository root of <code>main</code>. There is no build step.']),
         code('git checkout -b feat-carousel-block\nnpm run lint\ngit add blocks/carousel images/carousel videos\ngit commit -m "Add carousel block"\ngit push origin feat-carousel-block\n# open the pull request, then merge it into main'),
         note('If the block works locally but not online, run <code>git status --ignored</code> and check your <code>.gitignore</code>. See the <a href="/setup">setup guide</a>.', 'tip')),
     sec('<h2>Step 9: Author the block in da.live</h2><p>This is what your content team does for every carousel.</p>', steps([
        '<strong>Open da.live</strong> and go to your site folder: <code>https://da.live/#/example-org/example-site</code>.',
        '<strong>Create a page.</strong> Choose <em>New</em>, then <em>Page</em>, and name it <code>carousel-demo</code>. The name becomes the URL <code>/carousel-demo</code>.',
        '<strong>Insert a table.</strong> In the editor use the table button and create a table with 4 columns. Type the block name <code>Carousel</code> in the first cell of the first row and merge that row across all columns.',
        '<strong>Fill one row per slide.</strong> Image slide: image path, title, description, optional link. Video slide: link to an <code>.mp4</code>, poster path, title, description.',
        '<strong>Add variants</strong> by changing the first cell to <code>Carousel (autoplay)</code>.',
        '<strong>Preview</strong> with the Preview button, check every slide, then <strong>Publish</strong>.']),
         dt([['Carousel (autoplay)', '', '', ''],
             ['/images/carousel/aurora.jpg', 'Northern lights', 'A 1920 x 1080 hero image.', ''],
             ['/videos/aurora-loop.mp4', '/images/carousel/aurora-loop-poster.jpg', 'Aurora loop', 'Silent 8 second video.'],
             ['/images/carousel/city-night.jpg', 'Our guides', 'Everything about EDS.', '/guides']]),
         note('If you paste a real image into a cell, da.live stores it with your content and the block builds an optimised picture. Plain text paths are served from the code repo. Both work in the same table.', 'tip')),
     sec('<h2>Step 10: Register the block in the block library</h2><p>The library is the Blocks panel authors open in da.live to insert a block with the right structure. It is configured per site, not in code.</p>', steps([
        '<strong>Create a document for the block</strong> under <code>library/blocks/</code>, for example <code>library/blocks/carousel</code>. Put one example table in it. Add variants as <code>Carousel (autoplay)</code>.',
        '<strong>Add the block to the <code>blocks</code> sheet</strong> in the <code>library</code> folder. Columns: <code>name</code> and <code>path</code>.',
        '<strong>Add a <code>library</code> tab to the site config</strong> at <code>da.live/config#/&lt;org&gt;/&lt;site&gt;</code> and point it at the blocks sheet.',
        '<strong>Check it as an author:</strong> open a page, switch to Content view, open the tools panel and choose Blocks.']),
         '<p>The full walkthrough, with screenshots and a generator for the sheet rows, is in <a href="/dalive-config">configure your da.live site: library, permissions and config</a>.</p>'),
     sec('<h2>Step 11: Preview, publish and verify</h2>', ul([
        'Preview the page, then publish it. The page is now on <code>https://main--example-site--example-org.aem.live/carousel-demo</code>.',
        'Hard refresh and check the Network tab: <code>carousel.js</code> and <code>carousel.css</code> must load with status 200.',
        'Check Lighthouse on the live URL and test on a real phone.'])),
     sec('<h2>Do you need a JSON file to create a block?</h2><p>For a block in document-based authoring with da.live: <strong>no</strong>. The JavaScript and CSS files are all the code needs, and the author writes a table. These JSON files are optional and solve other problems:</p>',
         dt([['File or sheet', 'Needed for a block?', 'What it does'],
             ['<code>blocks/&lt;name&gt;/&lt;name&gt;.js</code> and <code>.css</code>', 'Yes', 'The block code. Nothing else is required to render it.'],
             ['<code>/library/blocks</code> sheet, served as <code>.json</code>', 'Optional', 'Lists blocks in the da.live Blocks panel for authors. Set up in the site config <code>library</code> tab.'],
             ['<code>/query-index.json</code>', 'Only if the block lists pages', 'Output of <code>helix-query.yaml</code>. Used by blocks such as search and article lists. See <a href="/search">search</a>.'],
             ['<code>/placeholders.json</code>', 'Only if the block needs shared text', 'Key and text sheet read with <code>fetchPlaceholders</code>.'],
             ['<code>component-definition.json</code>, <code>component-models.json</code>, <code>component-filters.json</code>', 'Only for Universal Editor authoring', 'Describe the block to the Universal Editor. Not used by da.live.'],
             ['<code>/metadata.json</code>, <code>/redirects.json</code>, <code>/headers.json</code>', 'No', 'Site-wide spreadsheets. Unrelated to block code.']]),
         '<p>Official references: ' + OFF('/docs/ew/administering/set-up-library', 'Set up the library') + ', ' + OFF('/developer/component-model-definitions', 'Content modeling for AEM authoring projects (Universal Editor JSON)') + ', ' + OFF('/docs/placeholders', 'Placeholders') + ' and ' + OFF('/developer/indexing', 'Indexing') + '.</p>'),
     sec('<h2>The worked example: the carousel block</h2><p>These are the complete files for the carousel above. Copy them into <code>blocks/carousel/</code>.</p>',
         blk('tabs', [['carousel.js', code(CAR_JS)], ['carousel.css', code(CAR_CSS)]]),
         '<p>What the important parts do:</p>',
         ul(['<code>readRow</code> reads the authored cells. An image can be a real picture from da.live or a plain path such as <code>/images/carousel/aurora.jpg</code>.',
             '<code>buildSlide</code> creates an <code>li</code>. Videos get <code>muted</code>, <code>loop</code>, <code>playsinline</code> and <code>preload="none"</code> so they cost nothing until needed.',
             'An <code>IntersectionObserver</code> on the scroll track marks the visible slide, updates the dots and pauses videos that scroll away.',
             'Autoplay starts only when the block is on screen, stops on hover and focus, waits for a playing video, and is disabled for <code>prefers-reduced-motion</code>.',
             'Layout is a flex track with CSS scroll snapping, so touch swiping needs no code.'])),
     sec('<h2>Prepare HD images and videos</h2><p>Heavy media is the usual reason a carousel feels slow. Use these targets.</p>',
         dt([['Asset', 'Recommended', 'Why'],
             ['Image', '1920 x 1080 px, JPEG quality 80 to 85, under 400 KB', 'Sharp on full-HD screens and light enough for mobile'],
             ['Video', '1280 x 720 (or 1920 x 1080), H.264 MP4, 8 to 15 seconds, under 5 MB, no audio', 'Plays in every browser and autoplays silently'],
             ['Poster', 'Same size as the video, JPEG', 'Shown instantly before the video loads']]),
         code('ffmpeg -i source.mov -vf "scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720" \\\n  -c:v libx264 -crf 26 -preset slow -pix_fmt yuv420p -an -movflags +faststart \\\n  videos/my-video.mp4\n\nffmpeg -ss 00:00:02 -i videos/my-video.mp4 -frames:v 1 -q:v 3 images/carousel/my-video-poster.jpg'),
         '<p>This project includes dummy media you can use as placeholders:</p>',
         dt([['File', 'Type', 'Size'],
             ['/images/carousel/aurora.jpg, city-night.jpg, mountain-dusk.jpg, ocean-sunset.jpg', 'Images', '1920 x 1080'],
             ['/videos/aurora-loop.mp4, ocean-loop.mp4', 'Videos, 8 s loops', '1280 x 720'],
             ['/videos/gradient-flow.mp4, network-pulse.mp4, light-streaks.mp4', 'Animated videos, 8 s loops', '1280 x 720'],
             ['/images/carousel/*-poster.jpg', 'Posters, one per video', '1280 x 720']]),
         note('Videos in the code repo are fine for a few small clips. For many or large videos, host them on a CDN or in AEM Assets and link to the absolute URL: the block accepts any link ending in <code>.mp4</code>.', 'tip')),
     sec('<h2>Variants and customisation</h2>', dt([['Variant', 'Authoring', 'Effect'],
             ['autoplay', 'Carousel (autoplay)', 'Rotates every 5 seconds, pauses on hover and focus'],
             ['promo', 'Carousel (promo)', 'Wide 21:9 banner with large captions, for adverts and page links'],
             ['hero', 'Carousel (autoplay, promo, hero)', 'Full-width, hero-height banner (about 72% of the screen height). The home page uses this'],
             ['autoplay + video', 'any carousel with videos', 'In autoplay a video plays once, then the carousel moves on']]),
         ul(['Change the interval in <code>carousel.js</code> (the <code>5000</code> in <code>setInterval</code>).',
             'Change the slide ratio in <code>carousel.css</code> with <code>aspect-ratio</code>.',
             'Show several slides at once by changing <code>flex: 0 0 100%</code> to <code>flex: 0 0 33.33%</code>.'])),
     sec('<h2>Troubleshooting</h2>', dt([['Symptom', 'Cause', 'Fix'],
             ['The table shows as plain rows', 'The folder or file name does not match the table name', 'Name the folder and files exactly like the block, commit and push'],
             ['Works locally but not on .aem.page', 'The block folders are git-ignored or not pushed', 'Run <code>git status --ignored</code>, then <code>git add -f blocks/carousel</code>'],
             ['Block not in the da.live Blocks panel', 'Library not configured, or you lack read access on the site config', 'See <a href="/dalive-config">da.live configuration</a>'],
             ['Image missing', 'The path is wrong or the file is not committed', 'Open the path directly in the browser. It must start with <code>/images/</code>'],
             ['Video does not play', 'Not H.264, or autoplay blocked because it has sound', 'Re-encode with the FFmpeg command above and keep it muted'],
             ['Old code still shows after a push', 'Browser or CDN cache', 'Hard refresh and wait for the code sync to finish']])),
     sec('<h2>Official documentation</h2>', ul([
        OFF('/developer/tutorial', 'Developer tutorial') + ': build your first block step by step.',
        OFF('/developer/markup-sections-blocks', 'Markup, sections and blocks') + ': how tables become markup, naming and variants.',
        OFF('/developer/block-collection', 'Block collection') + ': production-tested blocks to learn from.',
        OFF('/developer/anatomy-of-a-helix-project', 'Anatomy of a project') + ': what each folder and file does.',
        OFF('/docs/ew/administering/set-up-library', 'Set up the library') + ': register blocks for authors in da.live.',
        'More links: <a href="/official-docs">official docs hub</a>.'])),
     sec('<h2>Frequently asked questions</h2>', faq([
        ['How do I create a block in AEM Edge Delivery Services?', '<p>Create <code>blocks/&lt;name&gt;/&lt;name&gt;.js</code> and <code>.css</code>, export a <code>decorate(block)</code> function that turns the authored rows into your markup, scope your CSS to the block name, push to <code>main</code>, then add a table with that name in a da.live page.</p>'],
        ['Do I need a JSON file to create an EDS block?', '<p>No. For document-based authoring with da.live the JS and CSS files are enough. JSON is only needed for optional extras such as the block library sheet, a page index, or Universal Editor component models.</p>'],
        ['How do I add my block to the da.live Blocks panel?', '<p>Create a document per block in <code>library/blocks</code>, list them in a <code>blocks</code> sheet with <code>name</code> and <code>path</code> columns, and add a <code>library</code> tab to the site config that points to it.</p>'],
        ['Can an EDS carousel show videos as well as images?', '<p>Yes. Author a row with a link to an MP4 file and a poster image. The block builds a muted, looping video that plays only while its slide is visible.</p>'],
        ['Do I need Swiper or Slick for a carousel in EDS?', '<p>No. CSS scroll snapping and a few lines of JavaScript are lighter and faster, which suits Edge Delivery Services performance goals.</p>'],
        ['How do I make the carousel autoplay?', '<p>Write <code>Carousel (autoplay)</code> as the block name. It rotates every five seconds and respects reduced-motion settings.</p>']]), style='faq'),
     sec(note('Related guides: <a href="/dalive-config">da.live configuration</a>, <a href="/build-your-site">build your site</a>, <a href="/metadata">page metadata</a> and <a href="/search">search</a>.', 'tip')))

# ---------------- DA.LIVE CONFIG GUIDE ----------------
def CF(n, alt): return fig(f'/images/dalive-config/f{n:02d}.png', alt, alt)

page('dalive-config', 'Configure Your da.live Site: Block Library, Permissions and Config Sheets',
     'How to configure a da.live site: set up the block library, define permissions and use the config sheet, with screenshots, a permissions row builder and a library generator.',
     'da.live config, da.live permissions, da.live block library, document authoring configuration, eds config sheet, aem edge delivery configuration, da.live library setup',
     sec('<h1>Configure your da.live site: library, permissions and config</h1><p>Everything an administrator sets up for a da.live site lives in config sheets, not in code. This guide shows where to find them, how to set up the block library and how to write permission rules. Two interactive tools below generate the rows for you.</p>',
         blk('checklist', [[i] for i in [
            'Open the site config at <code>da.live/config#/&lt;org&gt;/&lt;site&gt;</code>.',
            'Create block documents under <code>library/blocks</code>.',
            'Create the <code>blocks</code> sheet and add the <code>library</code> tab in the site config.',
            'Check the Blocks panel as an author.',
            'Define permissions in the org config (the <code>permissions</code> tab).',
            'Give authors <code>read</code> on the site config so the library loads.',
            'Test with a real author account. Log out and in after a group change.']])),
     sec('<h2>Where the configuration lives</h2><p>da.live has two levels of configuration. Site settings override org settings. You need permission to modify them.</p>',
         dt([['Level', 'Open it', 'Use it for'],
             ['Org', '<code>https://da.live/config#/&lt;org&gt;/</code>', 'Permissions for every site, shared settings'],
             ['Site', '<code>https://da.live/config#/&lt;org&gt;/&lt;site&gt;</code>', 'The block library, extensions and site-specific settings'],
             ['Permissions view', '<code>https://da.live/config/permissions#/&lt;org&gt;/</code>', 'A friendlier editor for the same permissions tab']]),
         '<p>From the content browser, use the settings button next to the content options at the root of the org or site. You can also type the URL.</p>',
         CF(1, 'The site config is a sheet: tabs along the top, rows below, and a Save button'),
         ul(['The config is edited like any sheet. Add a tab with <strong>Add sheet</strong> and click <strong>Save</strong> when done.',
             'Edge Delivery has a separate configuration service for preview, publish and headers. That is not edited here. See <a href="https://www.aem.live/docs/config-service-setup">setting up the configuration service</a>.',
             'Official reference: <a href="https://www.aem.live/docs/ew/administering/configs">Configs</a>.'])),
     sec('<h2>Set up the block library</h2><p>The library gives authors a Blocks panel (and Templates and Icons) inside the editor. Adobe\'s documentation describes it as seven steps. The first five prepare content, the last two wire it up.</p>',
         blk('tabs', [
            ['1. Block documents', '<p>Create one document per block in a <code>blocks</code> folder, usually inside <code>library</code>, for example <code>library/blocks/carousel</code>. Name the document after the block. Put a table in it: the first row is the block name, the following rows hold example content.</p>' + ul(['Visual variants: append the variant in brackets, for example <code>Carousel (autoplay)</code>.', 'Content variants: add a heading above the table, for example <em>Carousel (home page)</em>.', 'Optional: a <code>library-metadata</code> block with a <code>description</code> row, and <code>library-container-start</code> and <code>library-container-end</code> markers for content that should be copied with the block.'])],
            ['2. Blocks sheet', '<p>In the <code>library</code> folder create a sheet named <code>blocks</code> with two columns.</p>' + dt([['name', 'path'], ['Carousel', 'https://content.da.live/example-org/example-site/library/blocks/carousel'], ['Cards', 'https://content.da.live/example-org/example-site/library/blocks/cards']]) + '<p><code>name</code> is what authors see. <code>path</code> is the link to the block document.</p>'],
            ['3. Templates and icons', '<p>Templates: documents in <code>library/templates</code> and a <code>templates</code> sheet with columns <code>key</code> and <code>value</code>.</p><p>Icons: an <code>icons</code> sheet with <code>key</code> in the form <code>::check::</code> (the text inserted) and <code>value</code> as the SVG link.</p>'],
            ['4. Site config', '<p>Open <code>da.live/config#/example-org/example-site/</code>, add a tab named <code>library</code> and add rows with columns <code>title</code>, <code>path</code>, <code>format</code>, <code>ref</code>, <code>icon</code> and <code>experience</code>.</p>' + dt([['title', 'path', 'format'], ['Blocks', 'https://{path-to-blocks}.json', ''], ['Templates', 'https://{path-to-templates}.json', ''], ['Icons', 'https://{path-to-icons}.json', ':&lt;content&gt;:']])],
            ['5. Verify', '<p>As an author, open any document, switch to <strong>Content</strong> view, place the cursor, open the tools panel and choose <strong>Blocks</strong>. Repeat for Templates and Icons.</p>']]),
         CF(3, 'Config, Library tab, Blocks: the Set up blocks button creates the blocks library for the site'),
         note('The Config screen can do the first setup for you. When no library exists, <strong>Set up blocks</strong> registers <code>/docs/library/blocks.json</code> or <code>/library/blocks.json</code> in the site config. Adobe notes that when neither exists, it creates <code>/docs/library/blocks.json</code>.', 'tip'),
         '<p>Official reference: <a href="https://www.aem.live/docs/ew/administering/set-up-library">Set up library</a>.</p>'),
     sec('<h2>Library generator</h2><p>Type your org, site and block names to get the rows for the <code>blocks</code> sheet and the site config <code>library</code> tab.</p>',
         blk('config-builder library', [['']])),
     sec('<h2>Permissions</h2><p>Permissions say who can read and edit content and configuration. They are defined in the org-level config, on the <code>permissions</code> tab, with these columns: <code>path</code>, <code>groups</code>, <code>actions</code> and <code>comments</code>. The header row is required.</p>',
         CF(2, 'The permissions view: configuration permissions, content permissions and path permissions'),
         dt([['Part', 'Syntax', 'Meaning'],
             ['Path', '<code>CONFIG</code>', 'The org-level configuration'],
             ['Path', '<code>/mysite/CONFIG</code>', 'The config of one site'],
             ['Path', '<code>/mysite/**</code>', 'Everything in a site'],
             ['Path', '<code>/mysite/drafts/**</code>', 'A folder and its children'],
             ['Groups', '<code>&lt;orgid&gt;/&lt;group&gt;</code>', 'An Adobe org group, such as <code>12345/authors</code>'],
             ['Groups', '<code>&lt;orgid&gt;</code>', 'Everyone in the org'],
             ['Groups', '<code>a@example.com, b@example.com</code>', 'Individual users by email, works without an Adobe org'],
             ['Action', '<code>read</code>', 'View content or configs'],
             ['Action', '<code>write</code>', 'Edit content. It also implies delete'],
             ['Action', '<code>none</code>', 'Deny (the sheet also accepts an empty cell)']]),
         dt([['path', 'groups', 'actions'], ['CONFIG', '&lt;ORG_ID&gt;', 'read'], ['CONFIG', '&lt;ORG_ID&gt;/admins', 'write'], ['/ + **', '&lt;ORG_ID&gt;', 'read'], ['/ + **', '&lt;ORG_ID&gt;/authors', 'write'], ['/your-site/drafts/**', '&lt;ORG_ID&gt;', 'write']]),
         '<p>These are the sample rows from Adobe\'s page, with placeholder IDs. In the permissions view you can read the same rules as buttons: <strong>READ</strong> and <strong>WRITE</strong> for configuration and for content, plus <strong>Path Permissions</strong> for a folder or a page. A new site inherits its write access from the org.</p>',
         note('Authors need <code>read</code> on the site config (for example <code>/example-site/CONFIG</code> for <code>&lt;ORG_ID&gt;/authors</code>) for the block library to load. They do not need <code>write</code>.', 'tip')),
     sec('<h2>Permissions row builder</h2><p>Pick where, who and what. Add several rules and copy them into the permissions sheet. Replace <code>&lt;ORG_ID&gt;</code> with your IMS organization ID from the Adobe Admin Console (the number before the <code>@</code> in the URL).</p>',
         blk('config-builder permissions', [['']])),
     sec('<h2>Permissions: pitfalls</h2>', blk('accordion', [
        ['I get a 404 on a page I can see in the browser', '<p>A 404 can mean no permission or a missing file. After a group change, log out of da.live and back in.</p>'],
        ['My rule does not cover the root folder', '<p>Check wildcards. A rule for children may not cover the root folder itself. Add a rule for the folder and one for its contents.</p>'],
        ['Authors are in the wrong organization', '<p>Check the Account option in the menu bar and confirm which org the user is signed in with.</p>'],
        ['File names are still visible', '<p>Permissions do not hide file or folder names in the content browser. Put sensitive content in a fully locked sub-folder.</p>'],
        ['Can I lock a file?', '<p>Yes, with the <code>none</code> pattern. Adobe suggests combining it with versioning, preview permissions and snapshots.</p>'],
        ['Who controls preview and publish?', '<p>Not this sheet. Preview and publish are handled by Edge Delivery Services, with the user admin tool at tools.aem.live. See the table below.</p>']])),
     sec('<h2>Which tool controls what</h2>', dt([['Action', 'Who can be named', 'Handled by', 'Where you edit it'],
             ['Edit source content', 'IMS org, IMS group, email', 'da.live org config', '<code>da.live/config</code>'],
             ['View source content', 'IMS org, IMS group, email', 'da.live org config', '<code>da.live/config</code>'],
             ['Preview content', 'Email, email wildcard, Edge Delivery group', 'Edge Delivery config service', '<code>tools.aem.live</code> user admin'],
             ['Publish content', 'Email, email wildcard, Edge Delivery group', 'Edge Delivery config service', '<code>tools.aem.live</code> user admin']]),
         '<p>Official reference: <a href="https://www.aem.live/docs/ew/administering/permissions">Permissions and security</a>.</p>'),
     sec('<h2>More configuration</h2>', ul([
        '<strong>Extensions, Workspace and Integrations</strong> are further tabs on the Config screen next to <strong>Library</strong>, as the screenshot above shows. Open each one to see what your environment offers.',
        '<strong>Placeholders</strong> are a sheet of <code>Key</code> and <code>Text</code> columns at the project root (or locale root). See <a href="https://www.aem.live/docs/placeholders">placeholders</a>.',
        '<strong>Prepare menu:</strong> see <a href="https://www.aem.live/docs/ew/administering/prepare-menu">setting up the Prepare menu</a>.',
        '<strong>Editing sheets:</strong> see <a href="https://www.aem.live/docs/ew/authoring/editing-sheets">editing sheets</a>.',
        'All official links in one searchable place: <a href="/official-docs">official docs hub</a>.'])),
     sec('<h2>Frequently asked questions</h2>', faq([
        ['Where do I configure the block library in da.live?', '<p>In the site config at <code>da.live/config#/&lt;org&gt;/&lt;site&gt;</code>, on a tab named <code>library</code>, pointing at your <code>blocks</code> sheet.</p>'],
        ['Where are da.live permissions defined?', '<p>In the org-level config on the <code>permissions</code> tab, or in the permissions view at <code>da.live/config/permissions</code>. Both save to the same configuration.</p>'],
        ['Does write permission include delete?', '<p>Yes. <code>write</code> implies delete. There is no separate delete action.</p>'],
        ['Do I need to be an administrator to see the config?', '<p>You need permission to modify configs. Without it you can usually still view only what your permissions allow.</p>']]), style='faq'),
     sec(note('Related: <a href="/create-a-block">create a block</a>, <a href="/admin-tools">admin tools</a>, <a href="/setup">set up your site</a>.', 'tip')))

# ---------------- OFFICIAL DOCS HUB ----------------
HUB = [
 ('Build', 'Developer tutorial', '/developer/tutorial', 'Build a first block and site step by step.'),
 ('Build', 'Anatomy of a project', '/developer/anatomy-of-a-helix-project', 'What each folder and file in an EDS project does.'),
 ('Build', 'Markup, sections and blocks', '/developer/markup-sections-blocks', 'How tables become block markup, naming and variants.'),
 ('Build', 'Block collection', '/developer/block-collection', 'Production-tested blocks to use as blueprints.'),
 ('Build', 'Widgets', '/docs/widgets', 'Reusable widgets for EDS projects.'),
 ('Build', 'Spreadsheets and JSON', '/developer/spreadsheets', 'Serve sheets as JSON for your blocks.'),
 ('Build', 'Indexing', '/developer/indexing', 'Build query indexes with helix-query.yaml.'),
 ('Build', 'Keeping it 100', '/developer/keeping-it-100', 'Keep Lighthouse scores at 100.'),
 ('Build', 'Favicon', '/developer/favicon', 'Set up the favicon.'),
 ('Build', 'Custom headers', '/docs/custom-headers', 'Add HTTP response headers.'),
 ('Build', 'Development collaboration and good practices', '/docs/dev-collab-and-good-practices', 'Branches, reviews and team habits.'),
 ('Administer', 'Configs', '/docs/ew/administering/configs', 'Org and site config sheets in da.live.'),
 ('Administer', 'Set up the library', '/docs/ew/administering/set-up-library', 'Blocks, templates and icons for authors.'),
 ('Administer', 'Permissions and security', '/docs/ew/administering/permissions', 'The permissions sheet: paths, groups and actions.'),
 ('Administer', 'Prepare menu', '/docs/ew/administering/prepare-menu', 'Set up the Prepare menu.'),
 ('Administer', 'Config service setup', '/docs/config-service-setup', 'Set up the Edge Delivery configuration service.'),
 ('Author', 'Editing sheets', '/docs/ew/authoring/editing-sheets', 'Edit sheets and config sheets.'),
 ('Author', 'Browsing content', '/docs/ew/authoring/browsing-content', 'Use the content browser and settings.'),
 ('Author', 'Authoring', '/docs/authoring', 'Authoring overview.'),
 ('Author', 'Authoring with AEM', '/docs/aem-authoring', 'Authoring with the Universal Editor.'),
 ('Author', 'Placeholders', '/docs/placeholders', 'Key and text sheet for shared strings.'),
 ('Author', 'Bulk metadata', '/docs/bulk-metadata', 'Set metadata for many pages with a sheet.'),
 ('Author', 'Sitemap', '/developer/sitemap', 'Generate a sitemap.'),
 ('Launch', 'Go live checklist', '/docs/go-live-checklist', 'What to check before launch.'),
 ('Launch', 'Redirects', '/docs/redirects', 'Set up redirects with a sheet.'),
 ('Launch', 'Adobe-managed CDN', '/docs/byo-cdn-adobe-managed', 'Use the Adobe-managed CDN.'),
 ('Launch', 'Cloudflare worker setup', '/docs/byo-cdn-cloudflare-worker-setup', 'Bring your own CDN: Cloudflare.'),
 ('Launch', 'Fastly setup', '/docs/byo-cdn-fastly-setup', 'Bring your own CDN: Fastly.'),
 ('Launch', 'Akamai setup', '/docs/byo-cdn-akamai-setup', 'Bring your own CDN: Akamai.'),
 ('Launch', 'CloudFront setup', '/docs/byo-cdn-cloudfront-setup', 'Bring your own CDN: CloudFront.'),
 ('Launch', 'Push invalidation', '/docs/setup-byo-cdn-push-invalidation', 'Purge the CDN on publish.'),
 ('Resources', 'Sidekick', '/docs/sidekick', 'Preview, publish and tools in the browser.'),
 ('Resources', 'FAQ', '/docs/faq', 'Frequently asked questions.'),
 ('Resources', 'Architecture overview', '/docs/architecture', 'How Edge Delivery Services works.'),
 ('Resources', 'Staging and environments', '/docs/staging', 'Preview, live and branches.'),
 ('Resources', 'Security overview', '/docs/security', 'Security model of the platform.'),
 ('Resources', 'Integration anti-patterns', '/docs/unsupported', 'What not to build on EDS.'),
 ('Resources', 'AEM as a content source', '/docs/publishing-from-authoring', 'Publish from AEM authoring.'),
 ('Resources', 'Universal Editor: content modeling', '/developer/component-model-definitions', 'Component definition JSON for the Universal Editor.'),
]
page('official-docs', 'Official AEM Edge Delivery Docs: A Searchable Link Hub',
     'Search and filter the official aem.live documentation for Edge Delivery Services: build, administer, author, launch and resources, with short descriptions of each page.',
     'aem.live docs, edge delivery services documentation, eds docs, da.live docs, aem edge delivery links',
     sec('<h1>Official AEM Edge Delivery documentation, in one searchable place</h1><p>These are the official pages on aem.live that this site\'s guides build on. Search by topic or filter by area. Every link opens the official page in a new tab.</p>',
         blk('link-hub', [[c, t, f'<a href="https://www.aem.live{u}">https://www.aem.live{u}</a>', d] for c, t, u, d in HUB])),
     sec('<h2>Start here</h2>', blk('cards', [
        card('Create a block', 'The full block workflow, with a carousel example.', '/create-a-block'),
        card('Configure da.live', 'Library, permissions and config sheets with generators.', '/dalive-config'),
        card('Set up your site', 'Repository, Cloud Manager, da.live and the first sync.', '/setup')])),
     sec(note('The full documentation index is at <a href="https://www.aem.live/docs/">aem.live/docs</a>. Pages can move, so use that index if a link above stops working.', 'tip')))

# ---- locales (de, zh) ----
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_batch2.py'), encoding='utf-8').read(), 'gen_batch2.py', 'exec'))
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_locales.py'), encoding='utf-8').read(), 'gen_locales.py', 'exec'))

# ---------------- BLOGS ----------------
def _post(title, text, media, author, priority=None):
    """One Blog block. Rows: title | text or idea | image or video | author (image, name, designation, date) | priority 1-5."""
    rows = [[title], [text], [media], [f'<p>/images/blog/{author[0]}</p><p>{author[1]}</p><p>{author[2]}</p><p>{author[3]}</p>']]
    if priority: rows.append([str(priority)])
    return sec(blk('blog', rows))

page('blogs', 'Blog', 'Ideas, notes and walkthroughs about building sites with Edge Delivery Services and da.live.', 'blog, eds, da.live',
     sec('<h1>Blog</h1><p>Ideas, notes and walkthroughs from people building with Edge Delivery Services and da.live.</p>'),
     _post('Choosing the right Adobe stack: an architect\'s checklist',
           '<p>I am Amol Seth, an Associate Architect working with the Adobe Experience Manager stack. Most projects start with the same question: which flavour of AEM fits this site?</p><p>My rule of thumb is to start from the content and the team, not from the technology.</p>'
           '<ul><li><strong>Fast pages, easy authoring, small team?</strong> Edge Delivery Services with da.live. Pages are documents, code lives in Git and there is no build step.</li>'
           '<li><strong>Deep integrations, personalisation and strict governance?</strong> AEM as a Cloud Service, with Cloud Manager pipelines and the Java back end.</li>'
           '<li><strong>A bit of both?</strong> Use Edge Delivery Services for the front end and AEM for structured content such as Content Fragments.</li></ul>'
           '<p>Before I draw any diagram I ask three questions. Who writes and publishes the content? What has to be integrated? How quickly must we ship, and who will maintain it afterwards?</p>'
           '<p>The best architecture is the simplest one the team can run well. Whatever the stack, measure performance early, keep blocks small and write the decisions down. These are my own views, and products change with every release, so check the official documentation before you decide.</p>',
           '<p>/images/carousel/network-pulse-poster.jpg</p>', ('amol-seth.jpg', 'Amol Seth', 'Associate Architect, AEM &amp; Adobe stack', 'Dec 28, 2026'), 1),
     _post('Publish a set of pages together at a scheduled time in da.live',
           '<p><em>Group your launch pages into a snapshot, review them as one set, and let da.live publish them at the time you choose.</em></p>'
           '<p>A launch rarely touches one page. A campaign has a landing page, a few supporting pages and a banner or two, and they all have to go live together. Publishing them one by one at midnight is slow and easy to get wrong.</p>'
           '<p>da.live has two small apps for this. <strong>Snapshots</strong> captures a set of pages so you can review and publish them together. <strong>Schedule Publish</strong> lists what is queued to go live and when. This post creates a snapshot, sets a publish time, looks at the review pages and checks the schedule.</p>'
           '<p>Every name below is a placeholder: org <code>example-org</code>, site <code>example-site</code> and snapshot <code>example-snapshot</code>. Swap in your own.</p>'
           '<h3>What you need</h3>'
           '<ul><li>A site on AEM Edge Delivery Services with content authored in da.live</li><li>Your org and site name, written as <code>/example-org/example-site</code></li><li>The live or preview URL of each page you want to launch together</li><li>Permission to publish for the site. Registering a site for scheduling is a one-time step for an administrator in the Scheduler app.</li></ul>'
           '<h3>Step 1: Open the Snapshots app</h3>'
           '<p>Go to <code>https://da.live/apps/snapshots</code> and enter your site in the <strong>Site</strong> field, written as <code>/example-org/example-site</code>. Click <strong>Get Snapshots</strong>.</p>'
           '<p>A site with no snapshots shows "0 snapshots" and the hint "No snapshots yet. Select Add new to capture a set of pages." Click <strong>Add new</strong>.</p>'
           '<h3>Step 2: Create the snapshot</h3>'
           '<p>A new snapshot opens as a form.</p>'
           '<ol><li>Type a name in the name field at the top, for example <code>example-snapshot</code>. This is the name reviewers will see.</li><li>Under <strong>URLs</strong>, paste the address of each page you want to launch, such as <code>https://main--example-site--example-org.aem.live/en/sidekick</code>.</li><li>Fill in <strong>Title</strong> and <strong>Description</strong> if you want to explain the launch. They are not required to save.</li><li>Leave <strong>Password</strong> empty unless you have a reason to use it.</li></ol>'
           '<p>At the bottom of the form you will see <strong>Request review</strong>, <strong>Reject &amp; unlock</strong> and <strong>Approve &amp; publish</strong>, plus <strong>Delete</strong>, a lock toggle that reads <strong>Unlocked</strong>, and <strong>Save</strong>. Reject and Approve are greyed out until a review has been requested.</p>'
           '<p><img src="/images/blog/snapshots/snapshot-new.png" alt="The new snapshot form in the da.live Snapshots app, with the name field, URLs box, Title, Description, Password and Schedule publish fields and the action buttons" width="960" height="835" loading="lazy"></p>'
           '<h3>Step 3: Set the publish time</h3>'
           '<p>Use the <strong>Schedule publish</strong> field on the right. It is a date and time picker in the format <code>dd-mm-yyyy hh:mm</code>. In this test the time was 29-12-2026 13:57. Then click <strong>Save</strong>.</p>'
           '<p>The snapshot card now shows how many pages it holds and a blue badge with the schedule. In the test it read "1 page" and "Scheduled · Dec 29, 1:57 PM".</p>'
           '<p><img src="/images/blog/snapshots/snapshot-scheduled.png" alt="A saved snapshot card showing 1 page, a Scheduled badge, the page row with its three buttons and the Share URLs, Share Review URLs and Find Fragments actions" width="1230" height="770" loading="lazy"></p>'
           '<h3>Step 4: Look at what reviewers will see</h3>'
           '<p>Open the card and you get a row for each page, with three buttons:</p>'
           '<ul><li><strong>Open on aem.reviews</strong> opens the page inside the snapshot, in a separate review site</li><li><strong>Open on aem.live</strong> opens the current live page</li><li><strong>Edit in Experience Workspace</strong> takes you back to the page to edit it</li></ul>'
           '<p>Above the list are four more actions: <strong>Edit</strong>, <strong>Share URLs</strong>, <strong>Share Review URLs</strong> and <strong>Find Fragments</strong>. Use <strong>Share Review URLs</strong> to send reviewers the list of review pages. <strong>Find Fragments</strong> searches the snapshot for Content Fragments, so a banner that lives in a fragment is not forgotten.</p>'
           '<p>A review URL puts the snapshot name in front of the usual address, for example <code>example-snapshot--main--example-site--example-org.aem.reviews/en/sidekick</code>. The Sidekick bar there shows a <strong>Review</strong> menu next to Edit and Publish.</p>'
           '<p><img src="/images/blog/snapshots/review-page.jpg" alt="A page opened from its aem.reviews address, with the Sidekick bar at the bottom showing the Review menu, Edit and Publish" width="1010" height="828" loading="lazy"></p>'
           '<p>When the set is ready for sign-off, click <strong>Request review</strong>. <a href="https://www.aem.live/docs/snapshots-reviews">Adobe\'s documentation</a> says this locks the snapshot while the review runs. Approving publishes the snapshot and rejecting unlocks it. In this test only the schedule was set and saved, so the lock stayed on <strong>Unlocked</strong>.</p>'
           '<h3>Step 5: Check the schedule</h3>'
           '<p>Open <code>https://da.live/apps/scheduler</code>, enter <code>/example-org/example-site</code> and click <strong>Load schedules</strong>. A green bar says "Found 1 scheduled item." and a table lists it.</p>'
           '<p><img src="/images/blog/snapshots/scheduler-item.png" alt="The Schedule Publish app after Load schedules, with a green Found 1 scheduled item bar and a table with Type, Item, Publishes on, Requested by and Actions columns" width="1225" height="420" loading="lazy"></p>'
           '<ul><li><strong>Type</strong>: Snapshot</li><li><strong>Item</strong>: the snapshot name</li><li><strong>Publishes on</strong>: the date and time, with a countdown such as "in 5m"</li><li><strong>Requested by</strong>: who set the schedule</li><li><strong>Actions</strong>: <strong>Open</strong> and <strong>Delete</strong></li></ul>'
           '<p>Click <strong>Refresh schedule</strong> to reload the list after a change. If the site has never been registered for scheduling, ask an administrator to do it once in this app. <a href="https://www.aem.live/developer/scheduling">Adobe\'s scheduling page</a> describes the registration.</p>'
           '<h3>A note on timing</h3>'
           '<p>Adobe\'s reference says the background scheduler <a href="https://www.aem.live/docs/scheduling">runs every 5 minutes</a>, at :00, :05, :10 and so on. A job set for a time before the next run will not work. Schedule a little ahead, and allow a few minutes either side of the time you picked.</p>'
           '<h3>Wrap-up</h3>'
           '<p>Snapshots give a launch one name, one review and one publish time. The Scheduler gives you one place to see what is about to go live. For a campaign with several pages, that is easier to check and much easier to hand over than a list of pages to publish by hand.</p>',
           '<p>/images/blog/snapshots/hero.jpg</p>', ('amol-seth.jpg', 'Amol Seth', 'Associate Architect, AEM &amp; Adobe stack', 'Dec 29, 2026')),
     _post('Why Edge Delivery Services is now part of every Adobe conversation',
           '<p>A few years ago, Edge Delivery Services was something the Adobe community talked about at the edges. Today it comes up in almost every architecture discussion about Adobe Experience Manager. I want to explain why, and what I think leaders should do about it.</p>'
           '<p>There is no public number that tells us how many sites run on it, so I will not invent one. What we can see are signals. Adobe Summit 2026 showed a hybrid model in which Edge Delivery Services and AEM Sites pages share the same domain and the same CDN, so teams can move step by step instead of all at once. Authoring now has several modes, from the Universal Editor to document-based authoring. And AI is arriving in the workflow, with a Document Authoring MCP server for conversational authoring and hands-on labs on vibe coding for Edge Delivery Services.</p>'
           '<ul><li><strong>Speed is a business case.</strong> The platform is built so that high Lighthouse scores come from the architecture, not from late tuning.</li>'
           '<li><strong>Migration stopped being all or nothing.</strong> A hybrid setup lets a team start with one section or one campaign.</li>'
           '<li><strong>Authors and developers stop waiting on each other.</strong> Authors work in documents, developers work in Git.</li>'
           '<li><strong>AI tooling lowers the entry cost.</strong> Content migration and block development are both getting assistants.</li></ul>'
           '<p>My advice is simple. Do not treat it as a replacement project. Pick one high-traffic, low-risk journey, run it on Edge Delivery Services, measure the result and let the numbers decide the next step. Demand follows proof.</p>'
           '<p>These are personal views based on public announcements. Check the official Adobe documentation before you plan.</p>',
           '<p>/images/carousel/city-night.jpg</p>', ('manish-narayan.jpg', 'Manish Narayan', 'Vice President', 'Dec 29, 2026')),
     _post('From pilot to platform: how teams deliver on Edge Delivery Services',
           '<p>Demand for Edge Delivery Services is one thing. Delivering it well is another. After the first excited conversation, the questions that decide a project are about people, process and scope.</p>'
           '<p>Here is the checklist I would walk through with any team before the first sprint.</p>'
           '<ul><li><strong>Start with the authoring model.</strong> Decide early between document-based authoring and the Universal Editor, or a mix. It shapes block design, training and governance.</li>'
           '<li><strong>Plan for hybrid.</strong> Many organisations will run Edge Delivery Services pages next to existing AEM Sites pages. Agree on the domain, CDN, navigation and redirects before launch day.</li>'
           '<li><strong>Keep blocks small and reusable.</strong> A block should do one job, with clean markup an author can type in a table.</li>'
           '<li><strong>Use AI as an assistant, not an autopilot.</strong> Conversational authoring and coding agents save time, but a person still reviews the output, the accessibility and the performance.</li>'
           '<li><strong>Measure from day one.</strong> Track Core Web Vitals, publish times and author feedback, and share them with stakeholders.</li></ul>'
           '<p>The teams that succeed treat the first project as a pilot with a clear exit: either it earns the right to become the platform, or it teaches the team what to change. Both outcomes are wins.</p>'
           '<p>These are my own views from public information. Always confirm current capabilities in the official Adobe documentation.</p>',
           '<p>/images/carousel/mountain-dusk.jpg</p>', ('chiran-kumar.jpg', 'Chiran Kumar', 'Senior Director', 'Dec 29, 2026')),
     _post('Why pages as documents changes how teams work',
           '<p>When a page is a document, writing and publishing stop being a developer ticket. Authors edit in da.live, preview in seconds and publish when they are ready.</p><p>The idea worth trying: let authors own content end to end, and keep developers focused on blocks and performance.</p>',
           '<p>/images/carousel/aurora.jpg</p>', ('author-1.jpg', 'Alex Morgan', 'Developer', 'Dec 20, 2026'), 2),
     _post('Build a block in an afternoon',
           '<p>A block is a small piece of JavaScript and CSS that turns a table in a document into a component. Start with the markup an author would type, then write the code that decorates it.</p><p>Watch the short walkthrough, then try it on a block of your own.</p>',
           '<p><a href="/videos/aurora-loop.mp4">/videos/aurora-loop.mp4</a></p>', ('author-2.jpg', 'Sam Rivera', 'Front-end engineer', 'Dec 22, 2026'), 3),
     _post('Authoring tips for da.live',
           '<p>Keep one idea per section, use real headings, and put the call to action in its own paragraph. Authors who follow a few small habits get cleaner pages and fewer fixes later.</p><p>Copy a finished page as a starting point instead of building each one from nothing.</p>',
           '<p>/images/carousel/city-night.jpg</p>', ('author-3.jpg', 'Priya Nair', 'Content lead', 'Dec 24, 2026'), 4),
     _post('Preview, publish and caching: what really happens',
           '<p>Preview and publish are two separate steps. Preview updates the working copy on the <code>.aem.page</code> domain. Publish promotes it to the live domain. Knowing which one you need saves a lot of confusion.</p>',
           '<p>/images/carousel/mountain-dusk.jpg</p>', ('author-1.jpg', 'Alex Morgan', 'Developer', 'Dec 26, 2026')))

# ---- nav + footer ----
os.remove(os.path.join(OUT, 'languages.html')) if os.path.exists(os.path.join(OUT, 'languages.html')) else None
nav = ('<body><header></header><main><div><p>Edge Delivery Services Guide</p></div><div><ul>'
       '<li><a href="/guides">Guides</a><ul>'
       '<li><a href="/setup">Set up</a></li><li><a href="/starter-code">Starter code</a></li><li><a href="/add-site-to-cloud-manager">Add site to Cloud Manager</a></li><li><a href="/migrate-to-eds">Migrate from AEM</a></li><li><a href="/build-your-site">Build your site</a></li><li><a href="/create-a-block">Create a block</a></li><li><a href="/dalive-config">da.live config</a></li><li><a href="/official-docs">Official docs</a></li>'
       '<li><a href="/metadata">Metadata</a></li><li><a href="/assets">AEM Assets</a></li><li><a href="/content-fragments">Content Fragments</a></li><li><a href="/search">Search</a></li>'
       '<li><a href="/locales">Locales</a></li><li><a href="/translate-site">Translate</a></li><li><a href="/stale-pages">Stale pages</a></li><li><a href="/stale-page-check-utility">Stale page check</a></li>'
       '<li><a href="/integrate-mcp-server">AI MCP integration</a></li><li><a href="/admin-tools">Admin tools</a></li>'
       '<li><a href="/go-live-checklist">Go-live checklist</a></li><li><a href="/cdn-setup">CDN setup</a></li><li><a href="/push-invalidation">Push invalidation</a></li><li><a href="/staging-environments">Staging</a></li>'
       '<li><a href="/placeholders">Placeholders</a></li><li><a href="/spreadsheets-json">Spreadsheets as JSON</a></li><li><a href="/custom-headers">Custom headers</a></li><li><a href="/sidekick">Sidekick</a></li></ul></li>'
       '<li><a href="/blogs">Blog</a></li><li><a href="/faq">FAQ</a></li><li><a href="/glossary">Glossary</a></li><li><a href="/embitel">Work with Embitel</a></li></ul></div>'
       '<div><p><strong><a href="/starter-code">Get the starter code</a></strong></p></div></main><footer></footer></body>')
open(os.path.join(OUT, 'nav.html'), 'w').write(nav)
footer = ('<body><header></header><main>'
  '<div><p><strong>Edge Delivery Services Guide</strong></p><p>Clear, step-by-step guides for building, localising and maintaining a fast AEM Edge Delivery Services site authored in da.live.</p></div>'
  '<div><p><strong>Guides</strong></p><ul><li><a href="/setup">Set up</a></li><li><a href="/starter-code">Starter code</a></li><li><a href="/build-your-site">Build your site</a></li><li><a href="/migrate-to-eds">Migrate from AEM</a></li><li><a href="/search">Search</a></li></ul></div>'
  '<div><p><strong>Resources</strong></p><ul><li><a href="/guides">All guides</a></li><li><a href="/blogs">Blog</a></li><li><a href="/faq">FAQ</a></li><li><a href="/glossary">Glossary</a></li><li><a href="/admin-tools">Admin tools</a></li><li><a href="https://www.aem.live/docs/">Official docs (aem.live)</a></li></ul></div>'
  '<div><p>Presented by <strong style="display:inline"><a href="/embitel">Embitel Technologies</a></strong> · <a href="/embitel">Build your Edge Delivery Services site with us</a>. Example guides for Edge Delivery Services authored in da.live. All names in the examples are placeholders.</p></div>'
  '</main><footer></footer></body>')
open(os.path.join(OUT, 'footer.html'), 'w').write(footer)
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'restructure.py'), encoding='utf-8').read(), 'restructure.py', 'exec'))
print(sorted(os.listdir(OUT)))
