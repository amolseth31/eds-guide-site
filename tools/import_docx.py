"""Convert a Word guide into a da.live page body (content-src/<slug>.body.html) and copy its screenshots.
Usage: python3 tools/import_docx.py <file.docx> <slug>
Needs: pandoc, beautifulsoup4, Pillow."""
import sys, os, re, html, zipfile, subprocess, tempfile, shutil
from bs4 import BeautifulSoup
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import codefix

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')

def code_paragraphs(docx):
    d = zipfile.ZipFile(docx).read('word/document.xml').decode()
    out = []
    for m in re.finditer(r'<w:p[ >].*?</w:p>', d, re.S):
        p = m.group(0)
        if 'w:val="Code"' not in p:
            continue
        txt = ''
        for t in re.finditer(r'<w:t[^>]*>(.*?)</w:t>|<w:br/>|<w:tab/>', p, re.S):
            if t.group(0).startswith('<w:br'): txt += '\n'
            elif t.group(0).startswith('<w:tab'): txt += '    '
            else: txt += html.unescape(t.group(1))
        out.append(txt.strip('\n'))
    return out

def norm(s): return re.sub(r'\s+', '', s)

def convert(docx, slug):
    tmp = tempfile.mkdtemp()
    subprocess.run(['pandoc', docx, '-t', 'html', '--wrap=none', f'--extract-media={tmp}/m', '-o', f'{tmp}/o.html'], check=True)
    soup = BeautifulSoup(open(f'{tmp}/o.html').read(), 'html.parser')
    codes = code_paragraphs(docx)
    for h1 in soup.find_all('h1'): h1.decompose()
    for p in soup.find_all('p'):
        if '· @' in p.get_text() and len(p.get_text()) < 80: p.decompose()
    # code
    cmap = {norm(c): c for c in codes}
    used = 0
    for p in soup.find_all('p'):
        key = norm(p.get_text())
        if key in cmap and p.find('br') is not None or key in cmap and len(cmap[key]) > 40:
            pre = soup.new_tag('pre'); code = soup.new_tag('code'); code.string = cmap[key]; pre.append(code)
            p.replace_with(pre); used += 1
    codefix.codeblocks(soup)
    for p in soup.find_all('p'):
        if re.match(r'^\[Figure to upload', p.get_text().strip()): p.decompose()
    # tables -> data-table blocks (raw tables get rewritten into odd blocks by da.live)
    for t in soup.find_all('table'):
        blk = soup.new_tag('div', **{'class': 'data-table'})
        for tr in t.find_all('tr'):
            row = soup.new_tag('div')
            for c in tr.find_all(['th', 'td']):
                cell = soup.new_tag('div')
                for ch in list(c.children): cell.append(ch.extract())
                row.append(cell)
            blk.append(row)
        t.replace_with(blk)
    # docs without heading styles: bold-only paragraphs are headings
    if not soup.find('h2'):
        first = True
        for p in soup.find_all('p', recursive=False):
            st = p.find('strong')
            if not (st and p.get_text(strip=True) == st.get_text(strip=True)): continue
            t = st.get_text(strip=True)
            if first:
                first = False; p.decompose(); continue
            if t in ('Errors met here','Security','Open items to confirm') or re.match(r'[A-Z]\d+\.', t) or t.endswith('.') or t.endswith(':'):
                h = soup.new_tag('h3'); h.string = t.rstrip('.:')
            else:
                h = soup.new_tag('h2'); h.string = t
            p.replace_with(h)
    # a paragraph that is only a long inline code span -> code block
    for p in soup.find_all('p'):
        c = p.find('code')
        if c and p.get_text(strip=True) == c.get_text(strip=True) and len(c.get_text()) > 25 and not p.find_parent('li'):
            pre = soup.new_tag('pre'); cd = soup.new_tag('code'); cd.string = c.get_text(); pre.append(cd); p.replace_with(pre); used += 1
    # images -> figure blocks
    imgdir = os.path.join(ROOT, 'images', slug); os.makedirs(imgdir, exist_ok=True)
    for p in soup.find_all('p'):
        img = p.find('img')
        if img and not p.get_text(strip=True):
            src = os.path.join(tmp, 'm', 'media', os.path.basename(img['src']))
            name = os.path.basename(src)
            im = Image.open(src)
            if im.width > 1400: im = im.resize((1400, round(im.height * 1400 / im.width)))
            im.save(os.path.join(imgdir, name))
            alt = img.get('alt', '')
            blk = soup.new_tag('div', **{'class': 'figure'})
            row = soup.new_tag('div'); c1 = soup.new_tag('div'); c2 = soup.new_tag('div')
            c1.string = f'/images/{slug}/{name}'; c2.string = alt
            row.append(c1); row.append(c2); blk.append(row)
            p.replace_with(blk)
    # images anywhere else (inside list items etc.) -> plain <img> with a copied, resized file
    for img in soup.find_all('img'):
        src = os.path.join(tmp, 'm', 'media', os.path.basename(img['src']))
        name = os.path.basename(src)
        im = Image.open(src)
        if im.width > 1400: im = im.resize((1400, round(im.height * 1400 / im.width)))
        im.save(os.path.join(imgdir, name))
        img.replace_with(f"[[img:/images/{slug}/{name}|{img.get('alt','')}]]")
    # Step paragraphs -> h3
    for p in soup.find_all('p'):
        st = p.find('strong')
        if st and p.get_text(strip=True) == st.get_text(strip=True) and re.match(r'(Step \d+|Part \d+)', st.get_text()):
            h = soup.new_tag('h3'); h.string = st.get_text(); p.replace_with(h)
    # ordered lists -> steps block
    for ol in soup.find_all('ol'):
        lis = ol.find_all('li', recursive=False)
        if len(lis) < 2 or ol.find_parent('li'): continue
        blk = soup.new_tag('div', **{'class': 'steps'})
        for li in lis:
            row = soup.new_tag('div'); cell = soup.new_tag('div')
            for ch in list(li.children): cell.append(ch.extract())
            for p in cell.find_all('p', recursive=False):
                pass
            row.append(cell); blk.append(row)
        ol.replace_with(blk)
    for ol in soup.find_all('ol'): ol.attrs.pop('type', None)
    for h in soup.find_all(['h2', 'h3']): h.attrs.pop('id', None)
    body = ''.join(str(x) for x in soup.contents).replace('\xa0', ' ')
    body = re.sub(r'\n+', '\n', body)
    open(os.path.join(ROOT, 'content-src', f'{slug}.body.html'), 'w').write(body)
    shutil.rmtree(tmp)
    print(slug, 'code blocks', used, 'of', len(codes), 'images', len(os.listdir(imgdir)))

if __name__ == '__main__':
    convert(sys.argv[1], sys.argv[2])
