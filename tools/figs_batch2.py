"""Renders the mock-up screenshots and thumbnails for the batch 2 guides.
Dummy data only. Run: python3 tools/figs_batch2.py (needs playwright + Chrome)."""
import asyncio, os
from playwright.async_api import async_playwright
ROOT = os.path.join(os.path.dirname(__file__), '..')
CSS = """<style>*{box-sizing:border-box}body{margin:0;font-family:Inter,Roboto,Arial,sans-serif;background:#f4f6fb;padding:26px;color:#14192b;font-size:16px}
.card{background:#fff;border:1px solid #dde3f0;border-radius:14px;box-shadow:0 6px 24px rgba(20,30,70,.08);overflow:hidden}
.bar{background:#1f3b99;color:#fff;padding:10px 16px;font-weight:600;font-size:15px;display:flex;gap:10px;align-items:center}
.bar.dark{background:#1b1f2e}.bar.cf{background:#f6821f}.bar.ak{background:#00a3e0}.bar.fa{background:#e82c2a}.bar.aw{background:#232f3e}.bar.gr{background:#188038}
.dots span{display:inline-block;width:10px;height:10px;border-radius:50%;background:#ffffff77;margin-right:5px}
table{border-collapse:collapse;width:100%;font-size:15px}th,td{border:1px solid #dde3f0;padding:9px 14px;text-align:left}
th{background:#eaf0ff;color:#1f3b99}td.k{background:#f7f9ff;font-weight:600;font-family:ui-monospace,monospace}
.mono{font-family:ui-monospace,Menlo,Consolas,monospace}.term{background:#0f1730;color:#dbe6ff;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:14.5px;line-height:1.7;padding:16px 20px;white-space:pre-wrap}
.term .p{color:#7fd1ff}.term .g{color:#6ee7a3}.term .y{color:#ffd37f}.term .r{color:#ff8f8f}.term .d{color:#8aa0cf}
.pill{display:inline-block;padding:3px 11px;border-radius:99px;font-size:13px;font-weight:700}.ok{background:#dff7e8;color:#116b36}.warn{background:#fff1d6;color:#8a5a00}.blue{background:#e3ebff;color:#1f3b99}.grey{background:#eceff6;color:#475069}
.row{display:flex;gap:14px;align-items:center}.col{display:flex;flex-direction:column;gap:10px}
.box{border:2px solid #3b63fb;border-radius:12px;padding:12px 16px;background:#fff;font-weight:600;text-align:center}.box small{display:block;color:#566;font-weight:400;font-size:13px;margin-top:3px}
.arrow{font-size:28px;color:#3b63fb;font-weight:700}.lbl{font-size:13px;color:#566;font-weight:600}
.field{margin:10px 18px}.field label{display:block;font-size:13px;color:#566;font-weight:600;margin-bottom:4px}.field .in{border:1px solid #c9d2e8;border-radius:8px;padding:9px 12px;background:#fff;font-size:15px}.field .in.hl{border:2px solid #3b63fb;background:#f3f7ff}
.btn{display:inline-block;background:#3b63fb;color:#fff;padding:8px 18px;border-radius:8px;font-weight:700;font-size:14px}.btn.g{background:#188038}.btn.o{background:#f6821f}
.check{color:#188038;font-weight:800}.x{color:#c0392b;font-weight:800}
.circle{width:92px;height:92px;border-radius:50%;border:8px solid #0cce6b;display:grid;place-items:center;font-size:30px;font-weight:800;color:#0a8a47;margin:auto}
.tab{display:inline-block;padding:7px 16px;border-radius:8px 8px 0 0;background:#e9edf8;border:1px solid #dde3f0;border-bottom:0;font-size:13.5px;margin-right:4px}.tab.on{background:#fff;font-weight:700;color:#1f3b99}
.note{font-size:13px;color:#8a5a00;background:#fff7e0;border:1px solid #ffe2a0;border-radius:8px;padding:6px 10px;margin:10px 18px}
.red{outline:3px solid #ff5a5f;outline-offset:2px;border-radius:6px}
</style>"""
def win(title, body, cls=''): return f"<div class='card'><div class='bar {cls}'><span class='dots'><span></span><span></span><span></span></span>{title}</div>{body}</div>"
def field(label, value, hl=False): return f"<div class='field'><label>{label}</label><div class='in{' hl' if hl else ''}'>{value}</div></div>"
def term(txt, title='Terminal'): return win(title, f"<div class='term'>{txt}</div>", 'dark')
def row(cells, head=False):
    t = 'th' if head else 'td'; return '<tr>' + ''.join(f'<{t}>{c}</{t}>' for c in cells) + '</tr>'

F = {}
# ---------- GO LIVE ----------
F['golive-phases'] = (win('Go-live plan: three phases', """<div style='display:flex;gap:0'>
<div style='flex:1;padding:16px 18px;border-right:1px solid #dde3f0'><div class='pill blue'>BEFORE</div><p style='font-weight:700;margin:10px 0 6px'>Prepare</p>
<div><span class='check'>✓</span> Content and design QA</div><div><span class='check'>✓</span> Lighthouse 100</div><div><span class='check'>✓</span> Analytics tested</div><div><span class='check'>✓</span> Redirects sheet</div><div><span class='check'>✓</span> Sitemap and robots</div><div><span class='check'>✓</span> Canonical URLs</div></div>
<div style='flex:1;padding:16px 18px;border-right:1px solid #dde3f0'><div class='pill warn'>GO-LIVE DAY</div><p style='font-weight:700;margin:10px 0 6px'>Switch</p>
<div><span class='check'>✓</span> CDN points to main branch</div><div><span class='check'>✓</span> HTTP to HTTPS redirect</div><div><span class='check'>✓</span> Push invalidation on</div><div><span class='check'>✓</span> Email the on-call team</div><div><span class='check'>✓</span> DNS updated</div></div>
<div style='flex:1;padding:16px 18px'><div class='pill ok'>AFTER</div><p style='font-weight:700;margin:10px 0 6px'>Validate</p>
<div><span class='check'>✓</span> Lighthouse on production</div><div><span class='check'>✓</span> Search Console</div><div><span class='check'>✓</span> Tags fire on live host</div><div><span class='check'>✓</span> Watch the 404 report</div></div></div>"""), 980)
F['golive-https'] = (term("""<span class='p'>$</span> curl -sI http://www.example.com/some/path?x=1

HTTP/1.1 <span class='g'>301 Moved Permanently</span>
Location: <span class='g'>https://www.example.com/some/path?x=1</span>
Server: example-cdn

<span class='d'># Repeat for the bare domain:</span>
<span class='p'>$</span> curl -sI http://example.com/some/path?x=1
HTTP/1.1 <span class='g'>301 Moved Permanently</span>
Location: <span class='g'>https://example.com/some/path?x=1</span>""", 'Terminal: test the HTTP to HTTPS redirect'), 900)
F['golive-psi'] = (win('PageSpeed Insights: https://main--example-site--example-org.aem.live/', """<div style='padding:18px 24px'><div class='row' style='gap:8px'><span class='pill blue'>Mobile</span><span class='pill grey'>Desktop</span></div>
<div style='display:flex;gap:30px;margin:20px 0 8px'>
<div style='flex:1;text-align:center'><div class='circle'>100</div><p style='font-weight:600'>Performance</p></div>
<div style='flex:1;text-align:center'><div class='circle'>100</div><p style='font-weight:600'>Accessibility</p></div>
<div style='flex:1;text-align:center'><div class='circle'>100</div><p style='font-weight:600'>Best Practices</p></div>
<div style='flex:1;text-align:center'><div class='circle'>100</div><p style='font-weight:600'>SEO</p></div></div></div>"""), 900)
# ---------- CDN ----------
F['cdn-flow'] = (win('How a self-managed CDN sits in front of Edge Delivery', """<div style='padding:26px 20px'><div class='row' style='justify-content:center'>
<div class='box'>Visitor<small>www.example.com</small></div><div class='arrow'>→</div>
<div class='box' style='border-color:#f6821f'>Your CDN<small>Cloudflare, Akamai, Fastly, CloudFront</small></div><div class='arrow'>→</div>
<div class='box'>Edge Delivery origin<small>main--example-site--example-org.aem.live</small></div></div>
<p style='text-align:center;color:#566;margin:18px 0 0'>The CDN always points to the <b>main</b> branch. Push invalidation clears the CDN when you publish.</p></div>"""), 1000)
F['cf-dns'] = (win('Cloudflare dashboard: DNS → Records → Add record', field('Type', 'CNAME') + field('Name', 'www', True) + field('Target', 'main--example-site--example-org.aem.live', True)
  + "<div class='field'><label>Proxy status</label><div class='in hl'><span class='pill' style='background:#fde4cf;color:#a34a00'>☁ Proxied</span></div></div><div style='padding:6px 18px 18px'><span class='btn o'>Save</span></div>", 'cf'), 760)
F['cf-worker'] = (win('Cloudflare: Workers → aem-worker → Settings → Variables', """<table>"""
  + row(['Variable name', 'Value', 'Required'], True)
  + row(["<span class='mono'>ORIGIN_HOSTNAME</span>", "<span class='mono'>main--example-site--example-org.aem.live</span>", "<span class='pill ok'>yes</span>"])
  + row(["<span class='mono'>PUSH_INVALIDATION</span>", "<span class='mono'>enabled</span>", "<span class='pill blue'>production</span>"])
  + row(["<span class='mono'>ORIGIN_AUTHENTICATION</span>", "<span class='mono'>hlx_••••••••</span>", "<span class='pill grey'>only with site authentication</span>"])
  + "</table><div style='padding:12px 18px'><span class='btn o'>Deploy</span></div>", 'cf'), 900)
F['cf-route'] = (win('Cloudflare: Worker → Triggers → Add route', field('Route', 'www.example.com/*', True) + field('Zone', 'example.com')
  + "<div class='note'>Do not use <span class='mono'>*.example.com/*</span>. It exposes the site on any subdomain and creates duplicate content.</div><div style='padding:6px 18px 18px'><span class='btn o'>Add route</span></div>", 'cf'), 760)
F['ak-origin'] = (win('Akamai Property Manager: Default Rule → Origin Server', "<table>"
  + row(['Property', 'Value'], True)
  + row(['Origin Server Hostname', "<span class='mono'>main--example-site--example-org.aem.live</span>"])
  + row(['Forward Host Header', 'Origin Hostname']) + row(['Cache Key Hostname', 'Incoming Host Header'])
  + row(['Send True Client IP Header', 'No']) + row(['Use SNI TLS Extension', 'Yes'])
  + row(['Trust', "Akamai-managed Certificate Authorities Sets <span class='pill ok'>not pinned</span>"]) + row(['Akamai Certificate Store', 'Enabled']) + "</table>", 'ak'), 940)
F['ak-headers'] = (win('Akamai: Behavior → Modify Outgoing Request Header', "<table>"
  + row(['Action', 'Header name', 'New value'], True)
  + row(['Modify', "<span class='mono'>X-Forwarded-Host</span>", "<span class='mono'>{{builtin.AK_HOST}}</span>"])
  + row(['Modify', "<span class='mono'>X-BYO-CDN-Type</span>", "<span class='mono'>akamai</span>"])
  + row(['Modify', "<span class='mono'>X-Push-Invalidation</span>", "<span class='mono'>enabled</span>"])
  + "</table><div class='note'>Keep “Avoid duplicate headers” turned on for all three rows.</div>", 'ak'), 900)
F['fa-origin'] = (win('Fastly: Service → Origins → Hosts → Edit', field('Address', 'main--example-site--example-org.aem.live', True) + field('Override default host', 'default (off)') + field('Shielding', 'Ashburn Metro (IAD)', True)
  + "<div style='padding:6px 18px 18px'><span class='btn' style='background:#e82c2a'>Update</span></div>", 'fa'), 760)
F['aw-cache'] = (win('AWS CloudFront: Policies → Cache → Create cache policy', field('Name', 'aem-cache-policy', True) + field('Default TTL', '300 seconds', True) + field('Headers / Cookies', 'None')
  + field('Query strings', 'Include specified query strings: <span class="mono">width, height, format, optimize, limit, offset, sheet</span>', True) + field('Compression', 'Gzip, Brotli')
  + "<div style='padding:6px 18px 18px'><span class='btn' style='background:#ec7211'>Create</span></div>", 'aw'), 900)
F['aw-headers'] = (win('CloudFront: Distribution → Origins → Edit → Custom headers', "<table>"
  + row(['Header name', 'Value'], True) + row(["<span class='mono'>X-Forwarded-Host</span>", 'www.example.com']) + row(["<span class='mono'>X-BYO-CDN-Type</span>", 'cloudfront'])
  + row(["<span class='mono'>X-Push-Invalidation</span>", 'enabled']) + "</table>", 'aw'), 820)
F['managed-dns'] = (win('Your DNS provider: records for go-live', "<table>"
  + row(['Type', 'Name', 'Value', 'TTL'], True) + row(['CNAME', 'www', "<span class='mono'>cdn.adobeaemcloud.com</span>", '3600'])
  + row(['A', '@ (apex)', "<span class='mono'>151.101.3.10, 151.101.67.10, 151.101.131.10, 151.101.195.10</span>", '3600']) + "</table>"
  + "<div class='note'>Lower the TTL a day before go-live, then restore it afterwards.</div>"), 960)
# ---------- PUSH INVALIDATION ----------
F['pi-flow'] = (win('Push invalidation: what happens when you publish', """<div style='padding:26px 20px'><div class='row' style='justify-content:center'>
<div class='box'>Author clicks Publish<small>Sidekick</small></div><div class='arrow'>→</div>
<div class='box'>main--example-site--example-org.aem.live<small>origin updated</small></div><div class='arrow'>→</div>
<div class='box' style='border-color:#188038'>Edge Delivery calls your CDN purge API<small>by URL and by cache tag</small></div><div class='arrow'>→</div>
<div class='box'>www.example.com<small>fresh content</small></div></div></div>"""), 1160)
F['pi-cf-token'] = (win('Cloudflare: My Profile → API Tokens → Create Custom Token', field('Token name', 'Production site purge token') + "<div class='field'><label>Permissions</label><div class='in hl'>Zone &nbsp;›&nbsp; Cache Purge &nbsp;›&nbsp; Purge</div></div>" + "<div class='field'><label>Zone Resources</label><div class='in hl'>Include &nbsp;›&nbsp; Specific zone &nbsp;›&nbsp; example.com</div></div><div style='padding:6px 18px 18px'><span class='btn o'>Continue to summary</span></div>", 'cf'), 860)
F['pi-curl'] = (term("""<span class='p'>$</span> curl --request POST \\
    --url https://admin.hlx.page/config/example-org/sites/example-site/cdn.json \\
    --header 'content-type: application/json' \\
    --header 'x-auth-token: &lt;your-auth-token&gt;' \\
    --data '{
      "prod": {
        "host": "www.example.com",
        "type": "cloudflare",
        "plan": "enterprise",
        "zoneId": "&lt;zone-id&gt;",
        "apiToken": "secret:&lt;secret-id&gt;"
      }
    }'

<span class='g'>HTTP/2 200</span>""", 'Terminal: save the CDN configuration'), 940)
F['pi-tool'] = (win('tools.aem.live → Push Invalidation', field('CDN type', 'cloudflare') + field('Site', 'example-org / example-site') + "<div style='padding:6px 18px 14px'><span class='btn'>Validate</span></div><div style='margin:0 18px 18px;padding:12px 16px;background:#dff7e8;border-radius:10px;color:#116b36;font-weight:700'>✓ Credentials are valid. Purge by URL and cache tag works.</div>", 'gr'), 760)
# ---------- PLACEHOLDERS ----------
F['ph-sheet'] = (win('placeholders (spreadsheet in the project root)', "<div style='padding:10px 18px 0'><span class='tab on'>helix-default</span><span class='tab'>Sheet2</span></div><table>"
  + row(['Key', 'Text'], True) + row(['Read more', 'Read more']) + row(['Search placeholder', 'Search the guides…']) + row(['Contact us', 'Contact us']) + row(['Copyright', '© 2026 Example Org']) + "</table>"), 820)
F['ph-json'] = (win('https://main--example-site--example-org.aem.page/placeholders.json', "<div class='term'>{\n  \"total\": 4,\n  \"offset\": 0,\n  \"limit\": 4,\n  \"columns\": [\"Key\", \"Text\"],\n  \"data\": [\n    { \"Key\": \"Read more\", \"Text\": \"Read more\" },\n    { \"Key\": \"Search placeholder\", \"Text\": \"Search the guides…\" },\n    { \"Key\": \"Contact us\", \"Text\": \"Contact us\" },\n    { \"Key\": \"Copyright\", \"Text\": \"© 2026 Example Org\" }\n  ],\n  \"<span class='y'>:type</span>\": \"sheet\"\n}</div>", 'dark'), 860)
F['ph-keys'] = (win('Key in the sheet → name in code', "<table>" + row(['Key in the sheet', 'Property in code'], True) + row(['Read more', "<span class='mono'>placeholders.readMore</span>"]) + row(['Search placeholder', "<span class='mono'>placeholders.searchPlaceholder</span>"]) + row(['Contact us', "<span class='mono'>placeholders.contactUs</span>"]) + "</table>"), 760)
# ---------- SPREADSHEETS ----------
F['sp-sheets'] = (win('jobs (workbook) with three sheets', "<div style='padding:10px 18px 0'><span class='tab on'>shared-jobs</span><span class='tab'>shared-articles</span><span class='tab'>notes</span></div><table>"
  + row(['title', 'location', 'tags'], True) + row(['Front-end developer', 'Remote', '[\"web\",\"eds\"]']) + row(['Content author', 'Berlin', '[\"da.live\"]']) + "</table>"
  + "<div class='note'>Only sheets whose names start with <span class='mono'>shared-</span> are delivered. “notes” stays private.</div>"), 860)
F['sp-json'] = (win('https://main--example-site--example-org.aem.page/jobs.json?sheet=jobs', "<div class='term'>{\n  \"total\": 2,\n  \"offset\": 0,\n  \"limit\": 2,\n  \"columns\": [\"title\", \"location\", \"tags\"],\n  \"data\": [\n    { \"title\": \"Front-end developer\", \"location\": \"Remote\",\n      \"tags\": \"[\\\"web\\\",\\\"eds\\\"]\" },\n    { \"title\": \"Content author\", \"location\": \"Berlin\",\n      \"tags\": \"[\\\"da.live\\\"]\" }\n  ],\n  \"<span class='y'>:type</span>\": \"sheet\"\n}</div>", 'dark'), 900)
F['sp-multi'] = (win('jobs.json?sheet=jobs&sheet=articles (multi-sheet)', "<div class='term'>{\n  \"<span class='y'>:names</span>\": [\"jobs\", \"articles\"],\n  \"jobs\":     { \"total\": 2, \"offset\": 0, \"limit\": 2, \"data\": [ … ] },\n  \"articles\": { \"total\": 5, \"offset\": 0, \"limit\": 5, \"data\": [ … ] },\n  \"<span class='y'>:type</span>\": \"multi-sheet\"\n}</div>", 'dark'), 900)
# ---------- CUSTOM HEADERS ----------
F['hd-post'] = (term("""<span class='p'>$</span> curl -X POST \\
    https://admin.hlx.page/config/example-org/sites/example-site/headers.json \\
    -H 'content-type: application/json' \\
    -H 'x-auth-token: &lt;your-auth-token&gt;' \\
    --data '{
      "/fragments/**": [
        { "key": "access-control-allow-origin",
          "value": "https://www.example.com" }
      ]
    }'

<span class='g'>HTTP/2 200</span>""", 'Terminal: set custom headers'), 900)
F['hd-check'] = (term("""<span class='p'>$</span> curl -sI https://main--example-site--example-org.aem.live/fragments/footer.plain.html

HTTP/2 <span class='g'>200</span>
content-type: text/html; charset=utf-8
<span class='g'>access-control-allow-origin: https://www.example.com</span>
cache-control: max-age=7200""", 'Terminal: check the header on the live origin'), 940)
# ---------- STAGING ----------
F['st-envs'] = (win('Environments: one repository, many branches', """<table>"""
  + row(['What', 'URL pattern', 'Use it for'], True)
  + row(["Content preview", "<span class='mono'>https://main--example-site--example-org.aem.page</span>", 'Authors check content before publishing'])
  + row(["Live", "<span class='mono'>https://main--example-site--example-org.aem.live</span>", 'Published content, main branch, CDN origin'])
  + row(["Feature branch", "<span class='mono'>https://my-feature--example-site--example-org.aem.live</span>", 'Test code before the pull request is merged'])
  + "</table>"), 1100)
F['st-flow'] = (win('Code flow without a staging branch', """<div style='padding:26px 20px'><div class='row' style='justify-content:center'>
<div class='box'>feature branch<small>my-feature--…aem.live</small></div><div class='arrow'>→</div>
<div class='box'>Pull request<small>checks must pass</small></div><div class='arrow'>→</div>
<div class='box' style='border-color:#188038'>main<small>main--…aem.live</small></div><div class='arrow'>→</div>
<div class='box' style='border-color:#f6821f'>Production CDN<small>www.example.com</small></div></div></div>"""), 1100)
F['st-cdn'] = (win('Optional staging CDN (only for complex CDN setups)', "<table>"
  + row(['Hostname', 'Origin'], True) + row(["<span class='mono'>www.example.com</span>", "<span class='mono'>main--example-site--example-org.aem.live</span>"])
  + row(["<span class='mono'>stage.example.com</span>", "<span class='mono'>main--example-site--example-org.aem.live</span>"])
  + row(["<span class='mono'>my-feature.stage.example.com</span>", "<span class='mono'>my-feature--example-site--example-org.aem.live</span>"]) + "</table>"
  + "<div class='note'>The staging CDN is not purged automatically. Purge it yourself after a publish or merge.</div>"), 1000)
# ---------- SIDEKICK ----------
F['sk-toolbar'] = (win('Sidekick on a preview page', """<div style='padding:20px'><div style='display:inline-flex;align-items:center;gap:14px;background:#1b1f2e;color:#fff;border-radius:14px;padding:10px 16px'>
<span style='width:26px;height:26px;border-radius:6px;background:#e1251b;display:inline-block'></span>
<span class='pill' style='background:#3b63fb;color:#fff'>Preview ▾</span><span style='font-weight:600'>Edit</span><span style='font-weight:600'>Update</span><span class='pill' style='background:#188038;color:#fff'>Publish</span><span>≡</span><span>Sign in</span><span>✕</span></div>
<p style='color:#566;margin:14px 0 0'>Drag handle · Environment switcher · Actions · Menu · Sign in · Close</p></div>"""), 860)
F['sk-bulk'] = (win('SharePoint or Google Drive: select files, then use the Sidekick', "<table>" + row(['Name', 'Modified'], True)
  + row(["☑ about-us", 'Today']) + row(["☑ contact", 'Today']) + row(["☑ products/overview", 'Yesterday']) + row(["☐ drafts/new-idea", '3 days ago']) + "</table>"
  + "<div style='padding:12px 18px'><span class='pill blue'>Bulk Preview</span> &nbsp;<span class='pill ok'>Bulk Publish</span> &nbsp;<span class='pill grey'>Copy URLs</span></div>"), 860)
F['sk-unpublish'] = (win('Sidekick ellipsis menu on a published page', """<div style='padding:18px'><div style='display:inline-block;border:1px solid #dde3f0;border-radius:10px;padding:6px 0;box-shadow:0 8px 20px rgba(0,0,0,.12)'>
<div style='padding:8px 22px'>Open in editor</div><div style='padding:8px 22px'><b>Unpublish</b> <span class='pill warn'>publish role</span></div><div style='padding:8px 22px;color:#c0392b'><b>Delete</b> <span class='pill warn'>type DELETE to confirm</span></div></div>
<div class='note' style='margin:14px 0 0'>Unpublish removes the page from live and production. Delete removes it everywhere. Neither can be undone.</div></div>"""), 760)

THUMBS = {
 'go-live-checklist': ('Go live with <b class=h>confidence</b>', 'The full launch checklist', "<div class='card' style='padding:18px 22px'><b>Go-live checklist</b><br><br>✓ Lighthouse 100<br>✓ Redirects ready<br>✓ HTTPS redirect<br>✓ Push invalidation<br>✓ Tell the on-call team</div>"),
 'cdn-setup': ('Put a <b class=h>CDN</b> in front of your site', 'Cloudflare, Akamai, Fastly, CloudFront or Adobe-managed', "<div class='card' style='padding:22px'><div class='box'>Visitor</div><div class='arrow' style='text-align:center'>↓</div><div class='box' style='border-color:#f6821f'>Your CDN</div><div class='arrow' style='text-align:center'>↓</div><div class='box'>…aem.live</div></div>"),
 'push-invalidation': ('Keep your CDN <b class=h>fresh</b>', 'Push invalidation, step by step', "<div class='card' style='padding:20px 22px'><b>Publish</b> <span class='pill ok'>done</span><br><br>Purge by URL <span class='check'>✓</span><br>Purge by cache tag <span class='check'>✓</span><br><br><span class='pill blue'>www.example.com is fresh</span></div>"),
 'placeholders': ('Manage text with <b class=h>placeholders</b>', 'One spreadsheet, every string', "<div class='card'><table style='font-size:15px'>" + row(['Key', 'Text'], True) + row(['Read more', 'Read more']) + row(['Contact us', 'Contact us']) + row(['Copyright', '© Example Org']) + "</table></div>"),
 'spreadsheets-json': ('Spreadsheets as <b class=h>JSON</b>', 'Serve data from a sheet', "<div class='card'><div class='term' style='font-size:14px'>{ \"total\": 2,\n  \"data\": [\n   { \"title\": \"…\" },\n   { \"title\": \"…\" }\n  ],\n  \":type\": \"sheet\" }</div></div>"),
 'custom-headers': ('Add custom <b class=h>HTTP headers</b>', 'CORS and more, with one config call', "<div class='card'><div class='term' style='font-size:14px'>HTTP/2 <span class='g'>200</span>\naccess-control-allow-origin:\n  <span class='g'>https://www.example.com</span></div></div>"),
 'staging-environments': ('Do you need <b class=h>staging</b>?', 'Branches, previews and the CDN', "<div class='card' style='padding:18px 22px'><div class='pill blue'>.aem.page</div> preview<br><br><div class='pill ok'>.aem.live</div> live and main<br><br><div class='pill warn'>branch--site--org</div> test code</div>"),
 'sidekick': ('Author with the <b class=h>Sidekick</b>', 'Preview, publish and unpublish', "<div class='card' style='padding:18px 20px'><div style='display:inline-flex;gap:12px;align-items:center;background:#1b1f2e;color:#fff;border-radius:12px;padding:10px 14px'><span class='pill' style='background:#3b63fb;color:#fff'>Preview</span>Edit <span class='pill' style='background:#188038;color:#fff'>Publish</span></div></div>"),
}
THUMB_CSS = """<style>*{box-sizing:border-box}body{margin:0;width:1200px;height:675px;background:linear-gradient(135deg,#0c1533,#1d3580);font-family:Inter,Roboto,Arial,sans-serif;color:#fff;display:flex;align-items:center;padding:0 76px;gap:50px}
.l{flex:1}.badge{display:inline-block;background:rgba(255,255,255,.14);padding:10px 22px;border-radius:99px;letter-spacing:.08em;font-size:21px;margin-bottom:26px}
h1{font-size:68px;line-height:1.08;margin:0 0 20px;font-weight:800}.h{color:#6ea8ff}.sub{font-size:27px;color:#b9c8f0;margin:0}.r{width:470px;color:#14192b;font-size:20px}</style>"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        for name, (html, width) in F.items():
            pg = await b.new_page(viewport={'width': width, 'height': 400}, device_scale_factor=1.5)
            await pg.set_content(f"<html><head>{CSS}</head><body>{html}</body></html>")
            await pg.screenshot(path=os.path.join(ROOT, 'images/batch2', name + '.png'), full_page=True)
            await pg.close()
        for slug, (title, sub, card) in THUMBS.items():
            pg = await b.new_page(viewport={'width': 1200, 'height': 675})
            await pg.set_content(f"<html><head>{CSS}{THUMB_CSS}</head><body><div class='l'><div class='badge'>STEP-BY-STEP GUIDE</div><h1>{title}</h1><p class='sub'>{sub}</p></div><div class='r'>{card}</div></body></html>")
            await pg.screenshot(path=os.path.join(ROOT, 'images/thumbs', slug + '.jpg'), type='jpeg', quality=88)
            await pg.close()
        await b.close()
    print(len(F), 'figures,', len(THUMBS), 'thumbnails')
asyncio.run(main())
