# Batch 2 guides: launch, CDN, push invalidation, placeholders, spreadsheets, headers, staging, Sidekick.
# Runs inside gen_content.py (shares its helpers). Dummy names only: example-org, example-site, www.example.com.
GUIDES.update({
    'go-live-checklist': ('Launch', 19, None),
    'cdn-setup': ('Launch', 20, None),
    'push-invalidation': ('Launch', 21, None),
    'staging-environments': ('Launch', 22, None),
    'placeholders': ('Build', 23, None),
    'spreadsheets-json': ('Build', 24, None),
    'custom-headers': ('Build', 25, None),
    'sidekick': ('Authoring', 26, None),
})
NEW_GUIDES.update(['go-live-checklist', 'cdn-setup', 'push-invalidation', 'staging-environments', 'placeholders', 'spreadsheets-json', 'custom-headers', 'sidekick'])
B2 = lambda n, alt, cap=None: fig(f'/images/batch2/{n}.png', alt, cap or alt)
ORIGIN = 'main--example-site--example-org.aem.live'
TOKEN_NOTE = note('<strong>Never paste a real token into a chat, a ticket or a public repo.</strong> This guide uses <code>&lt;your-auth-token&gt;</code> as a stand-in. Keep real tokens in an environment variable or a password manager.', 'warning')

# ======================= GO LIVE CHECKLIST =======================
page('go-live-checklist', 'Go-Live Checklist for AEM Edge Delivery Services: Every Step Before and After Launch',
     'A practical launch checklist for an Edge Delivery Services site: QA, Lighthouse, redirects, sitemap, HTTPS redirect, CDN, push invalidation, and what to check after go-live. With commands you can copy.',
     'go live, launch checklist, eds launch, lighthouse 100, redirects, sitemap, cdn, push invalidation',
     sec('<h1>Go-live checklist for Edge Delivery Services</h1><p>Launching is mostly preparation. This guide turns the official launch checklist into steps you can follow in order, with the commands to test each one. Do the work in three phases: before go-live, on go-live day, and after.</p>',
         note('<strong>What you will do:</strong> check quality and speed, prepare redirects and SEO files, point your CDN at the <code>main</code> branch, test HTTPS, tell the Edge Delivery on-call team, then validate production. Plan about half a day, plus DNS time.'),
         B2('golive-phases', 'The three phases of a launch')),
     sec('<h2>Before you start</h2>', ul(['Your site works on <code>https://main--example-site--example-org.aem.live</code> and has been reviewed by the content owners.',
         'You know which CDN will serve production. If not, read <a href="/cdn-setup">Set up a CDN</a> first.',
         'You can change DNS for the domain, or you know who can.']),
         '<p>Official reference: ' + OFF('/docs/go-live-checklist', 'Go-Live Checklist') + '.</p>'),
     sec('<h2>Phase 1. Before go-live</h2>',
         '<h3>Step 1. Content and design QA</h3><p>Compare every key page on the <code>.aem.live</code> URL with the design. Include accessibility and SEO checks. Once this is signed off, avoid last-minute changes to the code or to where content lives.</p>',
         '<h3>Step 2. Check performance</h3><p>Open <a href="https://pagespeed.web.dev/">PageSpeed Insights</a>, enter your <code>.aem.live</code> URL and test both mobile and desktop. The goal is a Lighthouse score of 100.</p>', B2('golive-psi', 'PageSpeed Insights with four scores of 100'),
         '<h3>Step 3. Check analytics</h3><p>Open the <code>.aem.live</code> site with your analytics and tag tools running. Confirm events fire and data appears in the dashboards. Tell your analysts in advance: a relaunch can move pageviews, bounce rate and time on page. Checkout, transactions and form submissions should stay flat in a lift-and-shift.</p>',
         '<h3>Step 4. Add Operational Telemetry</h3><p>Add Operational Telemetry (OpTel) before launch, ideally early, so you can compare before and after.</p>',
         '<h3>Step 5. Prepare redirects for retired URLs</h3><p>Create a spreadsheet named <code>redirects</code> (<code>redirects.xlsx</code> on SharePoint) in the content root. Use two columns: <code>Source</code> and <code>Destination</code>. Add every old URL that has value, for example links that Google Search Console shows as backlinks.</p>',
         dt([['Source', 'Destination'], ['/old-products', '/products'], ['/about-us.html', '/about'], ['/blog/2019/old-post', '/blog/new-post']]),
         '<p>Preview and publish the sheet, then test one redirect:</p>', code('curl -sI https://main--example-site--example-org.aem.live/old-products | head -3'),
         '<p>Expect a <code>301</code> with a <code>location</code> header that points to <code>/products</code>.</p>',
         '<h3>Step 6. Check sitemap and robots.txt</h3>', ul(['Edge Delivery builds sitemaps from the query index. Large sites should have one. See <a href="/search">Implement search</a> for the index.', 'Multilingual sites should add hreflang entries to the sitemap. See <a href="/translate-site">Translate a site</a>.', 'Edge Delivery serves different <code>robots.txt</code> files for preview and live, and for the production CDN. The default production file allows crawling of <code>/</code> and points to the sitemap.']),
         code('curl -s https://main--example-site--example-org.aem.live/sitemap.xml | head -20\ncurl -s https://main--example-site--example-org.aem.live/robots.txt'),
         '<h3>Step 7. Check canonical URLs</h3><p>A canonical URL must return a <code>2xx</code> HTML response, never a <code>3xx</code> or <code>4xx</code>. Test the canonical of a few pages:</p>',
         code('curl -s https://main--example-site--example-org.aem.live/products | grep -i canonical\ncurl -s -o /dev/null -w "%{http_code}\\n" https://www.example.com/products'),
         '<h3>Step 8. Add a favicon</h3><p>Put <code>favicon.ico</code> (or <code>favicon.svg</code> plus a <code>&lt;link rel="icon"&gt;</code> in <code>head.html</code>) in your repository so browser tabs look finished.</p>',
         '<h3>Step 9. Decide who can preview and publish</h3><p>By default authors do not need to sign in to use the Sidekick. If you want to control who can preview and publish, configure author authentication. See <a href="/sidekick">Author with the Sidekick</a>.</p>',
         '<h3>Step 10. Check SharePoint access</h3><p>If your content lives in SharePoint, set up dedicated access that you control, so the project does not depend on one person\'s account. (Not needed for da.live.)</p>'),
     sec('<h2>Phase 2. Go-live day</h2>',
         '<h3>Step 11. Point the CDN at the main branch</h3><p>Near the end, point your CDN at the <code>aem.live</code> endpoint. Production always uses the <code>main</code> branch, so the origin looks like <code>' + ORIGIN + '</code>. Follow <a href="/cdn-setup">Set up a CDN</a> for Cloudflare, Akamai, Fastly, CloudFront or the Adobe-managed CDN. Test on a staging hostname first, including <code>www</code> to apex and apex to <code>www</code> redirects.</p>', B2('cdn-flow', 'The CDN sits between visitors and the aem.live origin'),
         '<h3>Step 12. Redirect HTTP to HTTPS</h3><p>The CDN must permanently redirect HTTP to HTTPS and keep the hostname, path and query string. This is not on by default everywhere. In Akamai add an explicit Redirect rule. In Cloudflare turn on <strong>Always Use HTTPS</strong>. Test both the apex and the <code>www</code> hostname:</p>',
         code('curl -sI http://www.example.com/some/path?x=1\ncurl -sI http://example.com/some/path?x=1'), B2('golive-https', 'A correct 301 redirect keeps the path and query string'),
         '<p>You must see <code>301 Moved Permanently</code> and a <code>Location</code> header with <code>https://</code> and the same path and query string.</p>',
         '<h3>Step 13. Turn on push invalidation</h3><p>Set up push invalidation so a publish clears the CDN cache. Then publish a small change and confirm it shows on the production domain. See <a href="/push-invalidation">Push invalidation</a>.</p>',
         '<h3>Step 14. Tell the Edge Delivery on-call team</h3><p>Before go-live, email <strong>aemgolives@adobe.com</strong>. The Edge Delivery team monitors the platform 24/7. Use this template:</p>',
         code('Subject: Go-live notice: www.example.com\n\nAEM URL(s): https://main--example-site--example-org.aem.live\nProduction domain: www.example.com\nPlanned go-live: 2027-02-01 09:00 UTC\nPrimary contact: <name>, <phone or email>\nCollaboration channel: <Teams or Slack link>'),
         '<p>Multi-tenant incidents are posted on status.adobe.com.</p>'),
     sec('<h2>Phase 3. After go-live</h2>',
         steps(['<strong>Performance.</strong> Test the production URL in PageSpeed Insights again. A CDN can cost points. Common causes are HTTP/1.1, weak origin caching, bot detection and scripts the CDN injects.',
                '<strong>Google Search Console.</strong> If you uploaded a sitemap, check the coverage report for several weeks. Watch clicks, impressions, backlinks and crawl errors.',
                '<strong>Martech and analytics.</strong> Some tags depend on the hostname. Confirm the important tags fire on production and keep collecting data.',
                '<strong>404 report.</strong> Watch 404 errors for several weeks, then add redirects to popular pages. Use your analytics and the Slack bot report as sources.']),
         '<h3>Print this checklist</h3><p>Tick the items as you go. Your progress is saved in this browser.</p>',
         blk('checklist', [[i] for i in ['Content and design QA signed off', 'Lighthouse 100 on mobile and desktop', 'Analytics and tags verified', 'OpTel added', 'Redirects sheet published and tested', 'Sitemap and robots.txt checked', 'Canonical URLs return 2xx', 'Favicon added', 'CDN points to the main branch', 'HTTP to HTTPS redirect returns 301', 'Push invalidation tested', 'On-call team emailed', 'Production Lighthouse re-checked', 'Search Console and 404 report monitored']])),
     sec('<h2>Troubleshooting</h2>', dt([['Problem', 'Likely cause', 'Fix'],
         ['Old page still shows on the domain', 'Push invalidation is not set up, or you published from a branch other than main', 'Set it up as in the push invalidation guide, then publish again'],
         ['HTTP does not redirect', 'The CDN rule is missing', 'Add the redirect rule (Akamai) or turn on Always Use HTTPS (Cloudflare)'],
         ['Lighthouse score drops on production', 'CDN adds bot protection or scripts', 'Disable those features for the site']]),
         faq([['Do I need a staging environment?', '<p>Usually not. Branch URLs give you a testing environment per branch. See <a href="/staging-environments">Staging and environments</a>.</p>'],
              ['Which branch does production use?', '<p>Always <code>main</code>.</p>']])))

# ======================= CDN SETUP =======================
page('cdn-setup', 'Set Up a CDN for AEM Edge Delivery Services: Cloudflare, Akamai, Fastly, CloudFront or Adobe-Managed',
     'Step-by-step setup for five CDN options in front of an Edge Delivery Services site, with the exact settings, headers and test commands.',
     'cdn, byo cdn, cloudflare, akamai, fastly, cloudfront, adobe managed cdn, eds production domain',
     sec('<h1>Set up a CDN for your Edge Delivery site</h1><p>To serve your site from your own domain, a CDN sits in front of the <code>aem.live</code> origin. This guide gives the settings for the five options Adobe documents. Pick one, follow its section, then test.</p>',
         note('<strong>What you will do:</strong> choose a CDN, point it at <code>' + ORIGIN + '</code>, add the three required settings (the origin host, the <code>X-Push-Invalidation</code> header, and header clean-up), redirect HTTP to HTTPS and test. About 45 minutes per CDN.'),
         B2('cdn-flow', 'Visitor, CDN, Edge Delivery origin')),
     sec('<h2>Choose your CDN</h2>', dt([['Option', 'Pick it when', 'You manage'],
         ['Cloudflare', 'You already use Cloudflare, or want a low-cost start', 'DNS, a Worker, variables, routes'],
         ['Akamai', 'Your company standard is Akamai', 'A Property Manager property with behaviors'],
         ['Fastly', 'You prefer VCL and fine control', 'A service with VCL snippets'],
         ['CloudFront', 'You run on AWS', 'A distribution, policies and a function'],
         ['Adobe-managed CDN', 'You have an AEM Sites licence and want the CDN included', 'Cloud Manager settings and DNS']]),
         '<h3>Rules that apply to all of them</h3>', ul(['Production always points to the <code>main</code> branch, so the origin hostname starts with <code>main--</code>. This enables caching and push invalidation.', 'Edge Delivery does not need a Web Application Firewall. Its shared infrastructure ends the requests a WAF would normally filter.', 'Test on a staging hostname before you switch production DNS.', 'Then set up <a href="/push-invalidation">push invalidation</a> and run the <a href="/go-live-checklist">go-live checklist</a>.'])),
     sec('<h2>Cloudflare</h2><p>This is the dashboard-only path. It uses a Worker that Adobe publishes.</p>',
         '<h3>Step 1. Add the domain</h3><p>Add your domain to Cloudflare and choose a plan. The Free plan is enough to start.</p>',
         '<h3>Step 2. Create the DNS record</h3><p>Go to <strong>DNS → Records → Add record</strong>. Create a <code>CNAME</code>. Name: <code>www</code> (or <code>@</code> for the bare domain). Target: your origin hostname without <code>https://</code>. Make sure the record is <strong>Proxied</strong>. The exact target matters little because the Worker serves the content.</p>', B2('cf-dns', 'A proxied CNAME record'),
         '<h3>Step 3. Turn on HTTPS redirect</h3><p>Go to <strong>SSL/TLS → Edge Certificates</strong>, scroll to <strong>Always Use HTTPS</strong> and turn it on.</p>',
         '<h3>Step 4. Set caching</h3>', ul(['<strong>Caching → Configuration:</strong> Caching Level <em>Standard</em>, Browser Cache TTL <em>Respect Existing Headers</em>.', '<strong>Caching → Cache Rules:</strong> create a rule. When the hostname contains your domain, set <em>Eligible for cache</em>. Under Browser TTL add <em>Respect Origin TTL</em>. (“Enable Origin Cache Control” is on by default on Free, Pro and Business plans.)']),
         '<h3>Step 5. Create the Worker</h3><p>Go to <strong>Workers &amp; Pages → Overview → Create</strong>. Create a Worker named <code>aem-worker</code>, click <strong>Deploy</strong>, then <strong>Edit code</strong>. Replace the code with the contents of <code>src/index.mjs</code> from Adobe\'s repository, then <strong>Deploy</strong> and <strong>Save and Deploy</strong>. If you use a <code>content-security-policy</code> with <code>strict-dynamic</code> and cached nonces, use the latest Worker code.</p>',
         code('git clone https://github.com/adobe/aem-cloudflare-prod-worker.git\ncd aem-cloudflare-prod-worker\ncat src/index.mjs   # copy this into the Cloudflare code editor'),
         '<h3>Step 6. Add the variables</h3><p>Open the Worker, then <strong>Settings → Variables</strong>.</p>', B2('cf-worker', 'Worker variables'),
         dt([['Variable', 'Value', 'Notes'], ['<code>ORIGIN_HOSTNAME</code>', '<code>' + ORIGIN + '</code>', 'Required'], ['<code>PUSH_INVALIDATION</code>', '<code>enabled</code>', 'Default. Use <code>disabled</code> for non-production sites behind Cloudflare'], ['<code>ORIGIN_AUTHENTICATION</code>', 'your site token (starts with <code>hlx_</code>)', 'Only with token-based Site Authentication']]),
         '<h3>Step 7. Add the route</h3><p>Open <strong>Triggers → Add route</strong>. Enter <code>www.example.com/*</code> (or <code>example.com/*</code>) to match your DNS record. Never use <code>*.example.com/*</code>: it exposes the site on any subdomain and creates duplicate content.</p>', B2('cf-route', 'Route that matches the DNS record'),
         '<h3>Step 8. Block extra ports (paid plans)</h3><p>Cloudflare exposes sites on additional network ports by default. On a paid plan, block traffic on those ports for production to avoid duplicate content.</p>'),
     sec('<h2>Akamai</h2><p>Configure a property in <strong>Property Manager</strong>. Edit the default rule unless you know you need a child rule.</p>',
         '<h3>Step 1. Origin server</h3>', B2('ak-origin', 'Origin Server behavior'),
         ul(['<strong>Origin Server Hostname:</strong> <code>' + ORIGIN + '</code>', '<strong>Forward Host Header:</strong> Origin Hostname. <strong>Cache Key Hostname:</strong> Incoming Host Header.', '<strong>Send True Client IP Header:</strong> No. <strong>Use SNI TLS Extension:</strong> Yes.', '<strong>Trust:</strong> Akamai-managed Certificate Authorities Sets, and Akamai Certificate Store enabled. Do <strong>not</strong> pin specific certificates. The certificate renews regularly and pinning would cause errors after it expires.']),
         '<h3>Step 2. Remove the Vary header</h3><p>Add the behavior <strong>Remove Vary Header</strong> and turn it on.</p>',
         '<h3>Step 3. Add the request headers</h3><p>Add <strong>Modify Outgoing Request Header</strong> three times, keeping “avoid duplicate headers” on. Each uses Action <em>Modify</em> and Header Name <em>Other</em>.</p>', B2('ak-headers', 'Three outgoing request headers'),
         code('X-Forwarded-Host   = {{builtin.AK_HOST}}\nX-BYO-CDN-Type     = akamai\nX-Push-Invalidation = enabled'),
         '<h3>Step 4. Caching and HTTP/2</h3>', ul(['<strong>Caching:</strong> Caching Option <em>Honor origin Cache-Control</em>. Enhanced RFC support <em>No</em>, Honor private <em>No</em>, Honor must-revalidate <em>No</em>.', 'Add the <strong>HTTP/2</strong> behavior.']),
         '<h3>Step 5. Redirect HTTP to HTTPS (before go-live)</h3>', steps(['In the rule list click <strong>+ Rules</strong>, then <strong>Blank Rule Template</strong>. Name it <code>Redirect to HTTPS</code> and click <strong>Insert Rule</strong>.', 'Click <strong>+ Match</strong>: Request Protocol, is, HTTP.', 'Click <strong>+ Behavior → Redirect</strong>: Response Code 301, Destination Protocol HTTPS, Destination Hostname Same as Request, Destination Path Same as Request, Query String Expand.']),
         '<h3>Step 6. Strip a response header</h3><p>Add another blank rule named <code>Conditionally strip headers</code>. Match: <em>If Path Does not match one of</em> <code>*.plain.html</code>. Behavior: <strong>Modify Outgoing Response Header</strong>, Action <em>Remove</em>, header name <em>Other</em>, custom name <code>X-Robots-Tag</code>.</p>',
         note('<strong>Do not enable</strong> Akamai mPulse (it can stop a Lighthouse 100 and Edge Delivery already has RUM), Bot Manager Premier or similar WAF products (they slow rendering), and turn <strong>SureRoute off</strong> (it adds load with no latency gain).', 'warning'),
         '<p>Only with token-based Site Authentication: add a <em>Modify Outgoing Request Header</em> with Header <code>Authorization</code> and value <code>token &lt;your-auth-token&gt;</code>.</p>'),
     sec('<h2>Fastly</h2>',
         steps(['In the Fastly UI choose <strong>Create Service → CDN</strong>.', 'Add your production domain, for example <code>www.example.com</code>.', 'Add the origin host <code>' + ORIGIN + '</code>. Keep the defaults for override default host, compression and Force TLS &amp; HSTS.', 'Click <strong>Edit configuration → clone version 1 to edit</strong>. Open <strong>Origins → Hosts</strong>, click the pencil, set <strong>Shielding</strong> to <em>Ashburn Metro (IAD)</em> (optional, recommended) and click <strong>Update</strong>.']),
         B2('fa-origin', 'Origin host with shielding'),
         '<h3>VCL snippets</h3><p>Create these snippets under <strong>Settings → VCL Snippets</strong>:</p>', dt([['Snippet', 'What it does'], ['<code>recv</code> (first edge node only)', 'Saves the query string in the <code>X-QS</code> request header, then removes it from the URL. It keeps query strings for media files, images (gif, png, jpg, jpeg, webp), <code>.json</code> files and <code>/.auth</code>.'], ['<code>miss</code> and <code>pass</code>', 'Set <code>X-BYO-CDN-Type</code> to <code>fastly</code> and <code>X-Push-Invalidation</code> to <code>enabled</code>.'], ['<code>deliver</code> (first edge node only)', 'Adds the saved query string back to the <code>Location</code> header of redirects (301, 302, 303, 307, 308).'], ['<code>deliver</code> (second)', 'Removes <code>Age</code>, and removes <code>X-Robots-Tag</code> unless the path ends in <code>.plain.html</code>.']]),
         '<p>Use these two as written. They are short and match Adobe\'s behavior:</p>', code('# snippet type: miss, and again for pass\nset bereq.http.X-BYO-CDN-Type = "fastly";\nset bereq.http.X-Push-Invalidation = "enabled";'),
         code('# snippet type: deliver (the second one)\nunset resp.http.Age;\nif (req.url.path !~ "\\.plain\\.html$") {\n  unset resp.http.X-Robots-Tag;\n}'),
         note('Copy the <code>recv</code> and first <code>deliver</code> snippets from ' + OFF('/docs/byo-cdn-fastly-setup', 'Adobe\'s Fastly page') + '. They are longer and Adobe keeps them up to date. Check my two snippets against the page too.', 'tip'),
         '<p><strong>Activate</strong> the version. Only with token-based Site Authentication, add a header under <strong>Content → Headers</strong>: Name <code>Origin Authentication</code>, Type <em>Request / Set</em>, Destination <code>http.Authorization</code>, Source <code>"token &lt;your-auth-token&gt;"</code> (with quotes), Ignore if set <em>no</em>, Priority <code>10</code>.</p>'),
     sec('<h2>AWS CloudFront</h2>',
         '<h3>Step 1. Cache policy</h3><p>Go to <strong>Policies → Cache → Create cache policy</strong>. Name <code>aem-cache-policy</code>, Default TTL <code>300</code> seconds, headers and cookies <em>None</em>, compression Gzip and Brotli. Under query strings choose <em>Include specified query strings</em> and add these seven:</p>',
         code('width\nheight\nformat\noptimize\nlimit\noffset\nsheet'), B2('aw-cache', 'The cache policy form'),
         '<h3>Step 2. Origin request policy</h3><p>Under <strong>Policies → Origin request</strong> create <code>aem-origin-request-policy</code> with headers and cookies <em>None</em> and the same seven query strings.</p>',
         '<h3>Step 3. Create the distribution</h3>', steps(['Open <strong>Distributions → Create distribution</strong>. Choose any plan except Free: the Free plan cannot invalidate by cache tag.', 'Enter a name and choose <em>Single website or app</em>. If your DNS is not in Route 53, skip domain setup for now.', 'Origin type <em>Other</em>, origin domain <code>' + ORIGIN + '</code>. Choose <em>Customize origin settings</em> and keep protocol and timeout defaults.', 'Choose <em>Customize cache settings</em> and select the cache policy and origin request policy from steps 1 and 2.', 'On the security page choose <em>Do not enable security protections</em>.', 'Create the distribution and <strong>save the distribution ID</strong>.']),
         '<h3>Step 4. Custom origin headers</h3><p>Open the distribution, <strong>Origins → select origin → Edit → Add custom header</strong>:</p>', B2('aw-headers', 'Custom origin headers'),
         '<h3>Step 5. Invalidate by cache tag</h3><p>Open <strong>General → Edit</strong>, select <em>Use cache tags for cache invalidation</em>, keep the default header <code>x-amz-meta-cache-tag</code> and save.</p>',
         '<h3>Step 6. Strip headers with a function</h3><p>Go to <strong>Functions → Create function</strong>. Name <code>stripHeaders</code>, runtime <code>cloudfront-js-2.0</code>. In the Build tab paste:</p>',
         code("function handler(event) {\n  var response = event.response;\n  var request = event.request;\n  var headers = response.headers;\n\n  // always remove Age\n  delete headers['age'];\n\n  // remove X-Robots-Tag unless the request is for a .plain.html file\n  if (!request.uri.endsWith('.plain.html')) {\n    delete headers['x-robots-tag'];\n  }\n  return response;\n}"),
         '<p>Save, open the <strong>Publish</strong> tab and click <strong>Publish function</strong>. Under <em>Associated distributions</em> click <strong>Add association</strong>: your distribution, event type <em>Viewer response</em>, cache behavior <em>Default (*)</em>.</p>',
         '<p>Only with token-based Site Authentication: add an origin custom header <code>Authorization</code> with the value <code>token &lt;your-auth-token&gt;</code>.</p>'),
     sec('<h2>Adobe-managed CDN</h2><p>Included with an Edge Delivery Services entitlement. You need a domain you own, DNS access, and a certificate (your own, or one Adobe requests from Let\'s Encrypt). HTTPS is required and IPv6 is not supported.</p>',
         dt([['Option', 'Use it when', 'Redirects'], ['1. Proxy from an existing AEM environment', 'You migrate part of a site and proxy some paths to Edge Delivery with <code>originSelectors</code>', 'A redirect rule sends the apex to <code>www</code>. Others go in the redirects sheet'], ['2. New Edge Delivery site, no AEM environment', 'Edge Delivery on its own', 'Apex to <code>www</code> is automatic. Others go in the redirects sheet']]),
         steps(['In Cloud Manager, <strong>install or request a certificate</strong> for both the <code>www</code> and the apex domain.', 'In Cloud Manager, <strong>add both domains</strong>.', '<strong>Add a CDN configuration</strong> that maps your domain to the Edge Delivery site. Production must map to <code>main</code>, so the origin starts with <code>main--</code>.', '<strong>Set up push invalidation</strong> with the call below.', '<strong>Update DNS at go-live.</strong>']),
         code('curl -X POST https://admin.hlx.page/config/example-org/sites/example-site/cdn.json \\\n  -H \'content-type: application/json\' \\\n  -H \'x-auth-token: <your-auth-token>\' \\\n  --data \'{ "prod": { "host": "www.example.com", "type": "managed" } }\''),
         '<h3>DNS at go-live</h3>', B2('managed-dns', 'DNS records for the managed CDN'),
         ul(['Lower long TTLs (12 hours or more) to about an hour, or even 60 seconds, a day before. Restore them afterwards.', 'Keep the old site live until the TTL expires. For a timed launch, use a temporary holding page you can swap by publishing.']), TOKEN_NOTE),
     sec('<h2>Test your CDN</h2><p>Replace <code>www.example.com</code> with your domain.</p>',
         code('# 1. The page loads through the CDN\ncurl -sI https://www.example.com/ | head -5\n\n# 2. HTTP redirects to HTTPS and keeps path and query\ncurl -sI "http://www.example.com/some/path?x=1" | head -3\n\n# 3. A missing page returns 404, not 200\ncurl -s -o /dev/null -w "%{http_code}\\n" https://www.example.com/this-page-does-not-exist\n\n# 4. Robots header is removed on normal pages\ncurl -sI https://www.example.com/ | grep -i x-robots-tag || echo "no x-robots-tag (good)"'),
         dt([['Check', 'Expected'], ['1', '<code>HTTP/2 200</code>'], ['2', '<code>301</code> and a <code>https://</code> Location with the same path and query string'], ['3', '<code>404</code>'], ['4', 'No <code>x-robots-tag</code> header']]),
         faq([['Which branch must the CDN use?', '<p>Always <code>main</code>. Push invalidation only fires for origins whose hostname contains <code>main--</code>.</p>'], ['Do I need a WAF?', '<p>Adobe says Edge Delivery does not need one.</p>'], ['What next?', '<p>Set up <a href="/push-invalidation">push invalidation</a> and go through the <a href="/go-live-checklist">go-live checklist</a>.</p>']]),
         '<p>Official references: ' + OFF('/docs/byo-cdn-cloudflare-worker-setup', 'Cloudflare') + ', ' + OFF('/docs/byo-cdn-akamai-setup', 'Akamai') + ', ' + OFF('/docs/byo-cdn-fastly-setup', 'Fastly') + ', ' + OFF('/docs/byo-cdn-cloudfront-setup', 'CloudFront') + ', ' + OFF('/docs/byo-cdn-adobe-managed', 'Adobe-managed CDN') + '.</p>'))

# ======================= PUSH INVALIDATION =======================
CF_BODY = '{\n  "prod": {\n    "host": "www.example.com",\n    "type": "cloudflare",\n    "plan": "enterprise",\n    "zoneId": "<zone-id>",\n    "apiToken": "<cloudflare-api-token>"\n  }\n}'
def cfg(body): return code("curl --request POST \\\n  --url https://admin.hlx.page/config/example-org/sites/example-site/cdn.json \\\n  --header 'content-type: application/json' \\\n  --header 'x-auth-token: <your-auth-token>' \\\n  --data '" + body + "'")
page('push-invalidation', 'Push Invalidation for AEM Edge Delivery Services: Keep Your Production CDN Fresh',
     'Set up push invalidation so publishing on Edge Delivery Services clears your production CDN. Exact config calls for Cloudflare, Fastly, CloudFront, Akamai and the Adobe-managed CDN.',
     'push invalidation, cdn purge, cache tag, cloudflare, fastly, cloudfront, akamai, eds',
     sec('<h1>Push invalidation: keep your CDN fresh</h1><p>When an author publishes, your production CDN may still hold the old page. <strong>Push invalidation</strong> fixes that. Edge Delivery tells your CDN to purge the changed content, by URL and by cache tag, so visitors see updates right away and you can use long cache times.</p>',
         note('<strong>What you will do:</strong> create a purge-only credential in your CDN, save it in the site configuration, make the CDN send the <code>X-Push-Invalidation</code> header, validate with the AEM tool and test with a real publish. About 30 minutes.'),
         B2('pi-flow', 'Publish triggers a purge of the production CDN')),
     sec('<h2>How it works</h2>', ul(['It triggers only for changes on origins whose hostname contains <code>main</code>, for example <code>' + ORIGIN + '</code>. Changes on other branches do not trigger it.', 'The CDN must send the header <code>X-Push-Invalidation: enabled</code> to the origin. This also enables long cache TTLs.', 'Edge Delivery purges <strong>by URL</strong> and <strong>by cache tag</strong>. Cloudflare plans below Enterprise cannot purge by URL or tag, so every content publish triggers a Purge All.']),
         '<h3>Before you start</h3>', ul(['Your CDN works with the origin. See <a href="/cdn-setup">Set up a CDN</a>.', 'You have an admin token for the site. Treat it like a password.', 'You can send HTTP requests, for example with <code>curl</code>.']), TOKEN_NOTE),
     sec('<h2>Step 1. Create a purge-only credential in your CDN</h2><p>Use the smallest permission that can purge, limited to the production service or zone. Pick your CDN:</p>',
         '<h3>Cloudflare</h3>', steps(['Open <strong>My Profile → API Tokens → Create Token → Create Custom Token</strong>.', 'Name it, for example <code>Production site purge token</code>.', 'Permissions: <strong>Zone → Cache Purge → Purge</strong>.', 'Zone Resources: <strong>Include → Specific zone →</strong> your production zone.', 'Continue to the summary, create the token and copy it. It is shown once.']), B2('pi-cf-token', 'Cloudflare custom token with Cache Purge permission'),
         '<h3>Fastly</h3>', steps(['Open <code>manage.fastly.com/account/personal/tokens</code> and click <strong>Create Token</strong>.', 'Name it <code>Production Site Purge Token</code>.', 'Choose <strong>A specific service</strong> and select your production service.', 'Tick <strong>Purge select content (purge_select)</strong>. This allows purging by URL or surrogate key.', 'Set expiry to <strong>Never expire</strong>, create the token and copy it. It is shown once.']),
         '<h3>CloudFront</h3>', steps(['In AWS open <strong>IAM → Policies → Create policy</strong>. Service <strong>CloudFront</strong>, action <strong>CreateInvalidation</strong>. Under <em>Add ARNs</em> enter your distribution ID. Name it, for example <code>AEMExampleSiteInvalidate</code>.', 'Open <strong>IAM → Users → Create user</strong>, name it <code>Invalidator</code>, choose <em>Attach policies directly</em> and select the policy.', 'Open the user, <strong>Security credentials → Create access key</strong>, choose <em>Third-party service</em>, tick the confirmation and copy the <strong>Access key ID</strong> and <strong>Secret access key</strong>. The secret is shown once.']),
         '<h3>Akamai</h3>', steps(['In Control Center open <strong>Identity &amp; Access Management</strong> and create an API client with <em>custom permissions</em> for <strong>Fast Purge</strong>. Use the permissions shown in Adobe\'s page.', 'Copy the four values Akamai generates: <code>host</code> (an <code>akaa-…luna.akamaiapis.net</code> address), <code>client_token</code>, <code>client_secret</code> and <code>access_token</code>.']),
         '<h3>Adobe-managed CDN</h3><p>No credential is needed. You only save the configuration in step 2.</p>'),
     sec('<h2>Step 2. Save the CDN configuration</h2><p>Send a <code>POST</code> to the configuration service. The body is keyed by environment. Use <code>prod</code> for production. Replace <code>example-org</code> and <code>example-site</code> with your values.</p>',
         '<h3>Cloudflare</h3>', cfg(CF_BODY),
         ul(['<code>plan</code> is <code>free</code>, <code>pro</code>, <code>business</code> or <code>enterprise</code> (default <code>free</code>). Only enterprise gets purge by URL and cache key. Other plans purge everything on every content publish.']), B2('pi-curl', 'A successful config call returns HTTP 200'),
         '<h3>Fastly</h3>', cfg('{\n  "prod": {\n    "host": "www.example.com",\n    "type": "fastly",\n    "serviceId": "<fastly-service-id>",\n    "authToken": "<fastly-api-token>"\n  }\n}'),
         '<h3>CloudFront</h3>', cfg('{\n  "prod": {\n    "host": "www.example.com",\n    "type": "cloudfront",\n    "distributionId": "<distribution-id>",\n    "accessKeyId": "<access-key-id>",\n    "secretAccessKey": "<secret-access-key>",\n    "tagInvalidationEnabled": true\n  }\n}'),
         ul(['Set <code>tagInvalidationEnabled</code> to <code>true</code> only if you turned on cache tags on the distribution (see <a href="/cdn-setup">CDN setup</a>). Otherwise use <code>false</code>. Without tags, tag-based invalidations purge everything.']),
         '<h3>Akamai</h3>', cfg('{\n  "prod": {\n    "host": "www.example.com",\n    "type": "akamai",\n    "endpoint": "<your-host>.purge.akamaiapis.net",\n    "clientSecret": "<client-secret>",\n    "clientToken": "<client-token>",\n    "accessToken": "<access-token>"\n  }\n}'),
         '<h3>Adobe-managed CDN</h3>', cfg('{\n  "prod": {\n    "host": "www.example.com",\n    "type": "managed"\n  }\n}'),
         note('A <code>401</code> usually means the token is missing or not valid. A <code>403</code> usually means the account lacks permission for this site.', 'tip')),
     sec('<h2>Step 3. Make the CDN send the opt-in header</h2><p>Your CDN must send this header to the origin on every request. The <a href="/cdn-setup">CDN setup guide</a> adds it for each vendor.</p>', code('X-Push-Invalidation: enabled'),
         ul(['<strong>Non-production</strong> sites behind a CDN: send <code>x-push-invalidation: disabled</code>. They then rely on the origin cache headers and short TTLs.', 'Cloudflare: the Worker variable <code>PUSH_INVALIDATION</code> is <code>enabled</code> by default.'])),
     sec('<h2>Step 4. Store credentials as secrets (optional, recommended)</h2><p>Instead of the raw value, a credential field can point to a stored secret. These fields accept it: Fastly <code>authToken</code>, Cloudflare <code>apiToken</code>, Akamai <code>clientSecret</code>, <code>clientToken</code> and <code>accessToken</code>, CloudFront <code>accessKeyId</code> and <code>secretAccessKey</code>. The fields <code>host</code>, <code>serviceId</code>, <code>zoneId</code> and <code>endpoint</code> stay plain.</p>',
         steps(['<code>POST</code> to <code>https://admin.hlx.page/config/example-org/sites/example-site/secrets.json</code> (use <code>/config/example-org/secrets.json</code> for an organization-wide secret) with the body from ' + OFF('/docs/setup-byo-cdn-push-invalidation', 'Adobe\'s secrets example') + ': a description and the credential value. The response contains the secret <code>id</code>.', 'In the CDN config set the field to <code>secret:&lt;id&gt;</code>, for example <code>"apiToken": "secret:&lt;secret-id&gt;"</code>.']),
         note('If a referenced secret does not exist, the credential counts as not set and push invalidation fails for that CDN until you correct the reference.', 'warning'),
         '<h3>Use a different branch</h3><p>If a production-like CDN uses an origin on another branch, add <code>"branch": "&lt;branch&gt;"</code> inside <code>prod</code>. It must match the branch in the CDN\'s origin hostname. Without it only <code>main</code> triggers invalidation.</p>'),
     sec('<h2>Step 5. Validate and test</h2>',
         steps(['Open the AEM validation tool: <code>https://tools.aem.live/tools/push-invalidation/index.html?type=cloudflare</code>. Change <code>type</code> to <code>fastly</code>, <code>akamai</code> or <code>cloudfront</code> for your CDN. Enter your org and site and run the check.', 'Publish a small visible change, such as a changed word, from the Sidekick.', 'Open the production domain and confirm the change appears without a manual purge.']),
         B2('pi-tool', 'The validation tool shows green when the credentials work'),
         code('# before publishing\ncurl -s https://www.example.com/ | grep -c "old wording"\n\n# publish the change, wait a few seconds, then:\ncurl -s https://www.example.com/ | grep -c "new wording"'),
         dt([['Symptom', 'Likely cause', 'Fix'], ['Change appears only after a manual purge', 'The credential, zone or distribution ID is wrong, or the policy scope is too narrow', 'Re-check the IDs and the permission, then run the validation tool'], ['Nothing happens when you publish from a branch', 'Only main triggers it', 'Merge to main, or set the branch option'], ['Everything is purged on every publish', 'Cloudflare plan is not enterprise, or CloudFront tag invalidation is off', 'Expected on those setups, or enable cache tags'], ['401 or 403 on the config call', 'Missing token or role', 'Use an admin token for the site']]),
         faq([['Does push invalidation work on preview?', '<p>It targets your production CDN. It fires for <code>main</code> origins only.</p>'], ['Do I still need to set cache headers?', '<p>No. The header <code>X-Push-Invalidation: enabled</code> enables the long TTLs.</p>']]),
         '<p>Official reference: ' + OFF('/docs/setup-byo-cdn-push-invalidation', 'Setup BYO CDN push invalidation') + '.</p>'))

# ======================= PLACEHOLDERS =======================
PH_JS = """const toCamelCase = (name) => name
  .replace(/[^\\w\\s-]/g, ' ')
  .trim()
  .toLowerCase()
  .replace(/[-\\s]+(.)?/g, (m, c) => (c ? c.toUpperCase() : ''));

const cache = {};

/**
 * Loads the placeholders sheet and returns an object: { readMore: 'Read more', ... }
 * @param {string} prefix folder of the language, for example '/de'. Empty for the root.
 */
export async function fetchPlaceholders(prefix = '') {
  if (!cache[prefix]) {
    cache[prefix] = fetch(`${prefix}/placeholders.json`)
      .then((resp) => (resp.ok ? resp.json() : { data: [] }))
      .then((json) => {
        const placeholders = {};
        (json.data || [])
          .filter((row) => row.Key)
          .forEach((row) => { placeholders[toCamelCase(row.Key)] = row.Text; });
        return placeholders;
      })
      .catch(() => ({}));
  }
  return cache[prefix];
}"""
page('placeholders', 'Manage Text with Placeholders in AEM Edge Delivery Services: One Spreadsheet for Every String',
     'Create a placeholders spreadsheet, publish it as JSON and use the strings in your blocks. Includes a tested JavaScript helper and multilingual setup.',
     'placeholders, eds placeholders, multilingual, translations, spreadsheet json, da.live',
     sec('<h1>Manage text with placeholders</h1><p>Do not hard-code words such as “Read more”, “Search” or a copyright line in your blocks. Put them in one spreadsheet. Authors change the text without touching code, and each language gets its own set.</p>',
         note('<strong>What you will do:</strong> create a <code>placeholders</code> sheet in da.live, publish it, check the JSON, add a small helper to your code, use it in a block and add a second language. About 20 minutes.'),
         B2('ph-sheet', 'A placeholders sheet with Key and Text columns')),
     sec('<h2>Before you start</h2>', ul(['A working site with da.live as the content source. See <a href="/build-your-site">Build your site</a>.', 'You can edit code in the repository.']), '<p>Official reference: ' + OFF('/docs/placeholders', 'Placeholders') + '.</p>'),
     sec('<h2>Step 1. Create the spreadsheet</h2>',
         steps(['In da.live open your site\'s root folder. Click <strong>New → Sheet</strong> and name it <code>placeholders</code>. (In SharePoint the file is <code>placeholders.xlsx</code>, in Google Drive it is <code>placeholders</code>.)', 'Add the header row with exactly two columns: <code>Key</code> and <code>Text</code>.', 'Add one row per string.']),
         dt([['Key', 'Text'], ['Read more', 'Read more'], ['Search placeholder', 'Search the guides…'], ['Contact us', 'Contact us'], ['Copyright', '© 2026 Example Org']]),
         ul(['<code>Key</code> is the identifier. Edge Delivery converts it so it is easy to use in code.', '<code>Text</code> is the literal text.', 'Put the file in the <strong>project root</strong>. For a multilingual site put one in <strong>each language root</strong>, for example <code>/de/placeholders</code>.'])),
     sec('<h2>Step 2. Preview and publish</h2>', steps(['Open the sheet in da.live and click <strong>Preview</strong>, then check the JSON below.', 'Have the content owners review it on the <code>.aem.page</code> preview.', 'Click <strong>Publish</strong> when they approve.']),
         code('curl -s https://main--example-site--example-org.aem.page/placeholders.json'), B2('ph-json', 'The sheet as JSON'),
         '<p>The structure has <code>total</code>, <code>offset</code>, <code>limit</code>, <code>columns</code>, <code>data</code> and <code>:type</code>. See <a href="/spreadsheets-json">Spreadsheets as JSON</a> for the details.</p>'),
     sec('<h2>Step 3. Add the helper to your code</h2><p>Create <code>scripts/placeholders.js</code>. It loads the JSON once per language and turns each <code>Key</code> into a camelCase property.</p>', code(PH_JS), B2('ph-keys', 'How a Key becomes a property'),
         note('I tested this helper with a mock response. Keys like <code>Read more</code>, <code>Search placeholder</code> and <code>Contact-us</code> became <code>readMore</code>, <code>searchPlaceholder</code> and <code>contactUs</code>, and rows with an empty key were ignored.', 'tip')),
     sec('<h2>Step 4. Use it in a block</h2><p>Example: a “Read more” link in <code>blocks/teaser/teaser.js</code>.</p>',
         code("import { fetchPlaceholders } from '../../scripts/placeholders.js';\n\nexport default async function decorate(block) {\n  const placeholders = await fetchPlaceholders();\n  const link = block.querySelector('a');\n  if (link) link.textContent = placeholders.readMore || 'Read more';\n}"),
         '<p>Always give a fallback text so the block still works if the sheet is missing.</p>'),
     sec('<h2>Step 5. Add a second language</h2>', steps(['Create <code>/de/placeholders</code> with the same keys and German text.', 'Preview and publish it.', 'Call <code>fetchPlaceholders(\'/de\')</code> on German pages. Use the language folder of the current page:']),
         code("const lang = window.location.pathname.split('/')[1];\nconst prefix = ['de', 'zh'].includes(lang) ? `/${lang}` : '';\nconst placeholders = await fetchPlaceholders(prefix);"),
         dt([['Problem', 'Cause', 'Fix'], ['Property is undefined', 'Key name differs, for example a typo or extra space', 'Open placeholders.json and compare the Key text'], ['Old text still shows', 'Changed but not published', 'Preview and publish the sheet again'], ['404 for placeholders.json', 'Sheet is not published or has another name', 'Name it exactly placeholders and publish']]),
         faq([['Can I use HTML in the Text column?', '<p>Treat it as plain text. Set it with <code>textContent</code>, not <code>innerHTML</code>.</p>'], ['Do all sites need placeholders?', '<p>No. Depending on your content structure they may not be in use.</p>']])))

# ======================= SPREADSHEETS AS JSON =======================
SHEET_JS = """/**
 * Fetches every row of a published sheet, 500 rows at a time.
 * @param {string} path for example '/jobs.json'
 * @param {string} sheet optional sheet name without the shared- prefix
 */
export async function fetchAllRows(path, sheet = '') {
  const rows = [];
  const limit = 500;
  let offset = 0;
  let total = Infinity;
  while (offset < total) {
    const params = new URLSearchParams({ limit, offset });
    if (sheet) params.set('sheet', sheet);
    // eslint-disable-next-line no-await-in-loop
    const resp = await fetch(`${path}?${params}`);
    if (!resp.ok) break;
    // eslint-disable-next-line no-await-in-loop
    const json = await resp.json();
    rows.push(...json.data);
    total = json.total;
    offset += limit;
  }
  return rows;
}

// A cell that holds a list arrives as a string. Turn it back into an array:
export const toArray = (value) => {
  try { return JSON.parse(value); } catch (e) { return []; }
};"""
page('spreadsheets-json', 'Serve Data from Spreadsheets as JSON in AEM Edge Delivery Services',
     'Turn a da.live, Excel or Google sheet into a JSON endpoint. Sheet names, the sheet parameter, paging, arrays and a tested fetch helper.',
     'spreadsheet json, eds json, shared sheet, limit offset, da.live sheet, data in eds',
     sec('<h1>Spreadsheets as JSON</h1><p>Edge Delivery turns a published spreadsheet into a JSON file. Your blocks can read it with <code>fetch</code>, which makes a sheet a simple, author-friendly database for job lists, product tables, redirects, settings and more.</p>',
         note('<strong>What you will do:</strong> create a sheet with two named tabs, publish it, read it from a URL, choose a tab, page through large sheets and use the data in code. About 20 minutes.'),
         B2('sp-sheets', 'A workbook with shared and private sheets')),
     sec('<h2>How it works</h2>', ul(['You <strong>preview</strong> a spreadsheet. Edge Delivery converts it to JSON and serves it at the same path with <code>.json</code>. A sheet <code>/redirects</code> becomes <code>/redirects.json</code>.', 'With one sheet, that sheet is used.', 'With several sheets, <strong>only sheets whose names start with <code>shared-</code></strong> are delivered. All other sheets stay private.', 'A sheet named <code>shared-default</code> is delivered as the single default sheet.']), '<p>Official reference: ' + OFF('/developer/spreadsheets', 'Spreadsheets') + '.</p>'),
     sec('<h2>Step 1. Create the sheet</h2>', steps(['In da.live click <strong>New → Sheet</strong> and name it <code>jobs</code>.', 'Rename the first tab to <code>shared-jobs</code> and add a header row, then data rows.', 'Optional: add a tab <code>shared-articles</code> for a second list, and a tab <code>notes</code> for private notes.']),
         dt([['title', 'location', 'tags'], ['Front-end developer', 'Remote', '["web","eds"]'], ['Content author', 'Berlin', '["da.live"]']])),
     sec('<h2>Step 2. Preview and publish</h2>', steps(['Click <strong>Preview</strong> in da.live. This creates the JSON on <code>.aem.page</code>.', 'Click <strong>Publish</strong> to make it available on <code>.aem.live</code>.']), code('curl -s "https://main--example-site--example-org.aem.page/jobs.json?sheet=jobs"'), B2('sp-json', 'A single sheet as JSON'),
         dt([['Field', 'Meaning'], ['<code>total</code>', 'Number of rows available'], ['<code>offset</code>, <code>limit</code>', 'Which rows were returned'], ['<code>columns</code>', 'The header names'], ['<code>data</code>', 'One object per row'], ['<code>:type</code>', '<code>sheet</code> for one sheet, <code>multi-sheet</code> for several']])),
     sec('<h2>Step 3. Choose one or several sheets</h2>', dt([['URL', 'Result'], ['<code>/jobs.json</code>', 'The default sheet, or all shared sheets if there is no <code>shared-default</code>'], ['<code>/jobs.json?sheet=jobs</code>', 'Sheet <code>shared-jobs</code> as a single sheet'], ['<code>/jobs.json?sheet=jobs&amp;sheet=articles</code>', 'Both sheets in multi-sheet format']]), B2('sp-multi', 'Multi-sheet format with :names')),
     sec('<h2>Step 4. Page through big sheets</h2><p>Use <code>limit</code> and <code>offset</code>. If you give no <code>limit</code>, Edge Delivery returns at most <strong>1000 rows</strong>. In a multi-sheet response both apply to every sheet. Very large JSON can be slow or impossible to deliver in one response, so page it or split the sheet.</p>',
         code('curl -s "https://main--example-site--example-org.aem.page/jobs.json?sheet=jobs&limit=2&offset=2"')),
     sec('<h2>Step 5. Use the data in code</h2><p>Create <code>scripts/sheets.js</code> with this helper. It pages automatically and converts list cells.</p>', code(SHEET_JS),
         note('Cells cannot hold real arrays. A cell with a list arrives as the string <code>["web","eds"]</code>. Use <code>toArray()</code> (or <code>JSON.parse</code>) to get the array back.'),
         code("import { fetchAllRows, toArray } from '../../scripts/sheets.js';\n\nexport default async function decorate(block) {\n  const rows = await fetchAllRows('/jobs.json', 'jobs');\n  const ul = document.createElement('ul');\n  rows.forEach((row) => {\n    const li = document.createElement('li');\n    li.textContent = `${row.title} (${row.location}) ${toArray(row.tags).join(', ')}`;\n    ul.append(li);\n  });\n  block.replaceChildren(ul);\n}"),
         dt([['Problem', 'Cause', 'Fix'], ['Sheet missing from the JSON', 'Tab name does not start with shared- (in a multi-sheet workbook)', 'Rename the tab'], ['404 on the .json URL', 'The sheet is not previewed or published', 'Preview and publish it'], ['Only 1000 rows arrive', 'Default limit', 'Use limit and offset']]),
         faq([['Is a sheet a secure place for private data?', '<p>No. Anything you publish is public. Put private data elsewhere.</p>'], ['Do the same rules apply to Excel and Google Sheets?', '<p>Yes. Preview the sheet, then read its <code>.json</code> URL.</p>']])))

# ======================= CUSTOM HEADERS =======================
page('custom-headers', 'Add Custom HTTP Headers in AEM Edge Delivery Services (CORS and More)',
     'Set custom HTTP response headers with the configuration service: URL patterns, a CORS example, how to test and the security warning.',
     'custom headers, http headers, cors, access-control-allow-origin, config service, eds headers',
     sec('<h1>Add custom HTTP headers</h1><p>Sometimes a response needs an extra header, most often CORS so another site may call your fragments or JSON. In Edge Delivery you set headers in the site configuration. No code change is needed.</p>',
         note('<strong>What you will do:</strong> write a headers configuration, send it with one API call, check the header with <code>curl</code>, and learn when it takes effect. About 10 minutes.'), TOKEN_NOTE),
     sec('<h2>How it works</h2>', ul(['Headers live in a <code>headers</code> object of the site configuration. Each key is a URL pattern, each value is a list of <code>{ "key", "value" }</code> headers.', 'Patterns are matched against the URL path. A <code>*</code> can be a prefix or suffix and <code>**</code> matches deep paths. Examples: <code>/foo/**</code> and <code>**/bar/**</code>.', 'Headers apply to both preview and live.']), '<p>Official reference: ' + OFF('/docs/custom-headers', 'Custom Headers') + '.</p>'),
     sec('<h2>Step 1. Write the configuration</h2><p>This example lets <code>https://www.example.com</code> read your fragments from the browser:</p>',
         code('{\n  "/fragments/**": [\n    {\n      "key": "access-control-allow-origin",\n      "value": "https://www.example.com"\n    }\n  ]\n}'),
         note('<strong>Avoid <code>*</code> for <code>access-control-allow-origin</code>.</strong> On protected preview and live environments it may expose authors who are signed in through the Sidekick to cross-site request forgery. Limit the header to specific URLs and origins.', 'warning')),
     sec('<h2>Step 2. Send it to the configuration service</h2>', code("curl -X POST \\\n  https://admin.hlx.page/config/example-org/sites/example-site/headers.json \\\n  -H 'content-type: application/json' \\\n  -H 'x-auth-token: <your-auth-token>' \\\n  --data '{\n    \"/fragments/**\": [\n      { \"key\": \"access-control-allow-origin\", \"value\": \"https://www.example.com\" }\n    ]\n  }'"), B2('hd-post', 'A successful call returns 200'),
         '<p>To read or remove the headers later, use the same <code>headers.json</code> path with the methods listed in the ' + OFF('/docs/admin.html', 'Admin API reference') + '.</p>'),
     sec('<h2>Step 3. Check the header</h2>', code('curl -sI https://main--example-site--example-org.aem.live/fragments/footer.plain.html | grep -i access-control'), B2('hd-check', 'The header appears on the response'),
         ul(['Content changes purge the caches automatically and take effect right away.', 'Changes to <strong>code</strong> resources take effect only after a code sync: update <code>main</code>, or trigger a resync through the Admin API.'])),
     sec('<h2>More examples</h2>', code('{\n  "/**": [\n    { "key": "x-content-type-options", "value": "nosniff" },\n    { "key": "referrer-policy", "value": "strict-origin-when-cross-origin" }\n  ],\n  "/api/**": [\n    { "key": "access-control-allow-origin", "value": "https://www.example.com" },\n    { "key": "access-control-allow-methods", "value": "GET" }\n  ]\n}'),
         note('Adobe does not publish a list of allowed or blocked headers. Test every header you add with <code>curl -I</code>.', 'tip'),
         dt([['Problem', 'Cause', 'Fix'], ['Header is missing', 'Pattern does not match the path', 'Test the pattern: /fragments/** matches /fragments/footer'], ['401 or 403', 'Token missing or role missing', 'Use an admin token'], ['Browser still blocks the request', 'Origin differs from the value', 'Match scheme, host and port exactly']]),
         faq([['Is there a visual editor?', '<p>Adobe points to an HTTP Headers Editor tool and to command-line steps in the configuration service documentation.</p>'], ['Do headers apply on my CDN domain?', '<p>The CDN passes through origin headers unless your CDN rules change them.</p>']])))

# ======================= STAGING =======================
page('staging-environments', 'Staging and Environments in AEM Edge Delivery Services: Do You Really Need Staging?',
     'How preview, live and branch URLs replace a staging environment, how to protect main, and when a staging CDN makes sense.',
     'staging, environments, branches, preview, aem.page, aem.live, branch protection, staging cdn',
     sec('<h1>Staging and environments</h1><p>In classic setups a staging environment protects production. Edge Delivery gives every branch its own testing environment, so most teams do not need a separate staging site. This guide shows the setup that replaces it.</p>',
         note('<strong>What you will do:</strong> understand the three kinds of URL, protect <code>main</code>, test a change on a branch URL and decide whether you need a staging CDN. About 20 minutes.'), B2('st-envs', 'Preview, live and branch URLs')),
     sec('<h2>The environments you already have</h2>', ul(['<code>*.aem.page</code> is the <strong>content preview</strong>. Authors check content here before publishing.', '<code>*.aem.live</code> serves <strong>published content</strong> and the <code>main</code> branch.', 'Every branch has its own URL: <code>&lt;branch&gt;--&lt;site&gt;--&lt;org&gt;.aem.live</code>. Use it to test code.']),
         note('Do not use <code>.aem.page</code> as a code staging site. It favors immediacy, while <code>.aem.live</code> favors cacheability, so the two behave differently. It is a preview for content.', 'warning'), '<p>Official reference: ' + OFF('/docs/staging', 'Staging &amp; Environments') + '.</p>'),
     sec('<h2>Step 1. Protect the main branch</h2><p>In GitHub open <strong>Settings → Branches → Add branch ruleset</strong> (or branch protection rule) for <code>main</code> and turn on:</p>', ul(['Require a pull request before merging', 'Require status checks to pass (for example your lint job)', 'Require branches to be up to date before merging']), B2('st-flow', 'Feature branch, pull request, main, CDN')),
     sec('<h2>Step 2. Test a change on its own branch</h2>', code('git checkout -b my-feature\n# edit code\nnpm run lint\ngit add -A && git commit -m "Add teaser block"\ngit push -u origin my-feature'),
         '<p>Open the branch URL. Use dashes in branch names so the URL stays valid:</p>', code('https://my-feature--example-site--example-org.aem.live/'),
         '<p>Share this link in the pull request. Reviewers see the real code with the real content. When the checks pass and a reviewer approves, merge into <code>main</code>.</p>'),
     sec('<h2>Step 3. Check content before publishing</h2>', steps(['An author edits the page and clicks <strong>Preview</strong>.', 'The team reviews it on the <code>.aem.page</code> URL.', 'After approval the author clicks <strong>Publish</strong>.']), '<p>The Sidekick switches between these environments. See <a href="/sidekick">Author with the Sidekick</a>.</p>'),
     sec('<h2>Step 4. Decide if you need a staging CDN</h2><p>Only add one when your CDN setup is complex: rewrite rules, custom edge code or several origins. Then:</p>', ul(['Use a hostname that mirrors production, for example <code>stage.example.com</code> for <code>www.example.com</code>.', 'Use <code>*.aem.live</code> as the origin, so you test real content and caching.', 'Purge it yourself. The built-in CDN integration purges production on publish and merge, not your staging CDN.', 'For branch tests mirror the URL structure: <code>my-feature.stage.example.com</code> points to <code>my-feature--example-site--example-org.aem.live</code>.', 'Do not create a separate <code>staging</code> branch mapped to its own CDN site.']), B2('st-cdn', 'A staging CDN mirrors production'),
         faq([['Where do configuration and content promotion fit in?', '<p>Edge Delivery has no separate promotion step. Code goes through branches and pull requests. Content goes from preview to live with Publish.</p>'], ['Can I test push invalidation on staging?', '<p>Use the <code>x-push-invalidation: disabled</code> header on non-production CDNs, as described in <a href="/push-invalidation">Push invalidation</a>.</p>']])))

# ======================= SIDEKICK =======================
page('sidekick', 'AEM Sidekick Guide: Install, Preview, Publish, Unpublish and Bulk Actions',
     'Install the AEM Sidekick, add your project, preview and publish pages, use bulk actions and unpublish or delete safely.',
     'sidekick, aem sidekick, preview, publish, unpublish, bulk publish, chrome extension, eds authoring',
     sec('<h1>Author with the AEM Sidekick</h1><p>The Sidekick is the browser toolbar that authors use to preview and publish. It works on your preview and live sites and in the online document editors.</p>',
         note('<strong>What you will do:</strong> install it, add your project, preview and publish a page, use bulk actions and learn how to unpublish and delete safely. About 15 minutes.'), B2('sk-toolbar', 'The Sidekick toolbar')),
     sec('<h2>Step 1. Install the Sidekick</h2>', steps(['Open the Chrome Web Store and search for <strong>AEM Sidekick</strong>. It works in Google Chrome and Chromium-based browsers.', 'Click <strong>Add to Chrome</strong>.', 'For <strong>Microsoft Edge</strong>, first open <code>edge://extensions</code> and enable <em>Allow extensions from other stores</em>, then install from the Chrome Web Store.', 'Pin the extension so the icon is always next to the address bar.']), '<p>Official reference: ' + OFF('/docs/sidekick', 'Sidekick') + '.</p>'),
     sec('<h2>Step 2. Add your project</h2><p>The Sidekick finds standard project URLs by itself. For a custom domain, add the project:</p>', steps(['Open a source document or a project URL, for example <code>https://main--example-site--example-org.aem.page/</code>.', 'Click the Sidekick icon, then the menu <strong>≡</strong>, then <strong>Add this project</strong>.', 'To remove it later, open <strong>≡</strong> and choose <strong>Remove this project</strong>.']),
         ul(['<strong>Migrating from Sidekick v6?</strong> Enable both versions, right-click the extension icon and choose <em>Import projects from AEM Sidekick v6</em>.', '<strong>Manage projects (experimental):</strong> <strong>≡ → Manage projects</strong> opens Project Admin with links to the content, preview and production URLs.'])),
     sec('<h2>Step 3. Know the toolbar</h2>', dt([['Part', 'What it does'], ['Drag handle (Adobe logo)', 'Moves the toolbar. Position resets on resize or reload'], ['Environment switcher', 'Jumps between Source, Preview, Live and Production'], ['Actions', 'Update or publish. They change with the mode'], ['Menu ≡', 'Add or manage projects, dark or light mode, help'], ['Sign in', 'Needed with author authentication, and always needed to unpublish or delete'], ['Close ✕', 'Hides it. Reopen with the extension icon']]),
         '<p>Where it works: <code>.aem.page</code>, <code>.aem.live</code>, production and custom domains (add the project), and in Google Docs, Sheets, Word and Excel online depending on your setup. In da.live you can also use da.live\'s own Preview and Publish buttons.</p>'),
     sec('<h2>Step 4. Preview and publish a page</h2>', dt([['Mode', 'Label', 'Buttons'], ['Source', '(default when editing)', '<strong>Preview</strong> regenerates the preview and opens it in a new tab'], ['Preview', 'blue', '<strong>Edit</strong> opens the source. <strong>Update</strong> forces a refresh. <strong>Publish</strong> pushes the preview to live and production'], ['Live', 'green (only if there is no production environment)', '<strong>Edit</strong>, <strong>Publish</strong>'], ['Production', 'green', '<strong>Publish</strong>']]),
         steps(['Edit the page and click <strong>Preview</strong>.', 'Check the result on the <code>.aem.page</code> URL. Use <strong>Update</strong> if something looks stale.', 'Click <strong>Publish</strong>.']),
         '<p>Sheets show a JSON view in preview (the first 1000 rows load, and Search covers the whole sheet). <strong>Show changes</strong> displays a diff with green added lines and red removed lines.</p>'),
     sec('<h2>Step 5. Bulk preview and publish</h2><p>In Google Drive or SharePoint select several files, then use the Sidekick:</p>', B2('sk-bulk', 'Bulk actions on selected files'),
         ul(['<strong>Bulk Preview</strong>, <strong>Bulk Publish</strong> (you confirm first) and <strong>Copy URLs</strong>.', 'Green means success: you can copy or open the URLs. Red means failure: click <strong>Details</strong>.', 'Publishable media: MP4, PDF, SVG, JPG and PNG.', 'In SharePoint, selections of more than 60 files may not work. Split them.'])),
     sec('<h2>Step 6. Unpublish and delete safely</h2><p>Both are in the ellipsis menu of a published page or its preview. Both need you to sign in. Neither can be undone.</p>', B2('sk-unpublish', 'Unpublish and Delete in the menu'),
         dt([['Action', 'Result', 'Role needed'], ['<strong>Unpublish</strong>', 'Removes the page from live and production. The preview stays', '<code>publish</code>'], ['<strong>Delete</strong>', 'Removes the page from all environments. Only possible from preview. You type <code>DELETE</code> to confirm', '<code>publish</code> or <code>author</code>']]),
         note('If a page is deleted in the editor without unpublishing, it stays live. See <a href="/stale-pages">Find stale pages</a>.', 'tip'),
         dt([['Problem', 'Fix'], ['The Sidekick does not appear', 'Click the extension icon, check the project was added and the site is allowed'], ['Publish is greyed out', 'Sign in, or ask for the publish role'], ['Page changed but live looks old', 'Use Update on preview, then Publish again']]),
         '<p>More: ' + OFF('/docs/sidekick-errors', 'Sidekick error messages') + ', ' + OFF('/developer/sidekick-development', 'Customization for developers') + ', ' + OFF('/docs/authentication-setup-authoring', 'Author authentication setup') + '.</p>',
         faq([['Does the Sidekick work with da.live?', '<p>Yes on the preview and live sites. da.live also has its own Preview and Publish buttons.</p>'], ['Is there a Reload button?', '<p>The nearest equivalent is <strong>Update</strong> in Preview mode.</p>']])))
