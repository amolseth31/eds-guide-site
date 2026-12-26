# Moves the English pages into content/en/, points every internal link at a language folder,
# and writes content/redirects.json for the old root URLs. Executed at the end of gen_content.py.
import json
LANGS = ['en', 'de', 'zh']
ASSET_ROOTS = ('images', 'videos', 'icons', 'fonts', 'scripts', 'styles', 'blocks', 'tools')
en_dir = os.path.join(OUT, 'en')
os.makedirs(en_dir, exist_ok=True)
root_pages = [f for f in os.listdir(OUT) if f.endswith('.html')]
for f in root_pages:
    shutil.move(os.path.join(OUT, f), os.path.join(en_dir, f))

exists = {l: {f[:-5] for f in os.listdir(os.path.join(OUT, l)) if f.endswith('.html')} for l in LANGS}
HREF = re.compile(r'href="(/[^"#?]*)([#?][^"]*)?"')

def fix(loc):
    def sub(m):
        path, tail = m.group(1), m.group(2) or ''
        first = path.split('/')[1] if len(path) > 1 else ''
        if first in LANGS or first in ASSET_ROOTS or '.' in path.rsplit('/', 1)[-1]:
            return m.group(0)
        slug = path.strip('/') or 'index'
        if path == '/':
            return f'href="/{loc}/{tail}"'
        target = loc if slug in exists[loc] else 'en'
        return f'href="/{target}/{path.strip("/")}{tail}"'
    return sub

for loc in LANGS:
    d = os.path.join(OUT, loc)
    for f in os.listdir(d):
        if not f.endswith('.html'):
            continue
        fp = os.path.join(d, f)
        txt = open(fp, encoding='utf-8').read()
        open(fp, 'w', encoding='utf-8').write(HREF.sub(fix(loc), txt))

# redirects sheet: old root URLs -> English folder, plus the root itself
rows = [{'Source': '/', 'Destination': '/en/'}]
for slug in sorted(exists['en']):
    if slug in ('nav', 'footer', 'index'):
        continue
    rows.append({'Source': f'/{slug}', 'Destination': f'/en/{slug}'})
rows += [{'Source': '/create-carousel-block', 'Destination': '/en/create-a-block'},
         {'Source': '/languages', 'Destination': '/en/translate-site'}]
sheet = {'total': len(rows), 'limit': len(rows), 'offset': 0, 'data': rows, ':type': 'sheet'}
json.dump(sheet, open(os.path.join(OUT, 'redirects.json'), 'w'), indent=2)
open(os.path.join(OUT, 'redirects.tsv'), 'w').write('Source\tDestination\n' + ''.join(f"{r['Source']}\t{r['Destination']}\n" for r in rows))
