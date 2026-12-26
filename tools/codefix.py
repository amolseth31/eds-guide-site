"""Turn paragraphs that hold commands or code into <pre><code> blocks (used by import_docx.py and as a one-off fixer)."""
import re
from bs4 import BeautifulSoup, NavigableString

START = re.compile(r'''^\s*(
 \$[A-Za-z_][\w:.]*\s*(=|\.|\|)|\$env:|\$\(|
 (Invoke|Test|Get|Set|New|Remove|Copy|Move|Add|Select|ConvertTo|ConvertFrom|Write|Out|Start|Stop|Import|Export|Compare|Where|ForEach|Format|Join|Split|Read|Resolve|Expand|Sort|Measure|Clear|Rename)-[A-Z]\w+|
 (notepad|curl|git|npm|npx|pnpm|yarn|node|aem|cd|mkdir|rmdir|rm|cp|mv|ls|cat|echo|export|chmod|rsync|robocopy|ssh|scp|python3?|pip3?|brew|sudo|apt|touch|source|tar|unzip|wget|open|code|dir|copy|type|set|findstr|grep|sed|awk|jq|gh|docker|make|ls|pwd|which|where|aio|wrangler)\s+[-\w./:<"'\\$~@%]|
 (curl|git|npm|npx|pnpm|aem|cd|ls|pwd|node|aio)\s*$|
 [\{\}\[\]]\s*$|[\{\[]\s*"|"[\w\-./]+"\s*:|
 (const|let|var|function|import|export|async|await|return|if|for|while|try|catch|else)\b[\s({]|\}\s*(else|catch)?\s*[\{)]?\s*$|
 //\s|/\*|\*\s|\)\s*[;{]\s*$|[\w\]\)]+\s*\([^)]*\)\s*;\s*$|
 -[A-Za-z]+\s+["'$@\w]|--[a-z][\w-]*|
 \#\s*\d*\.?\s*[A-Za-z]|
 [\w.-]+:\s*(\||>|$)|-\s+[\w./*]+\s*$|
 <[\w/!][^>]*>|
 https?://\S+\s*$|
 \.[\w-]+\s*\{|[\w.#:\-\s,>]+\{\s*$
)''', re.X)
STRICT = re.compile(r'^\s*(\$[A-Za-z_][\w:.]*\s*=|\$env:|(Invoke|Test|Get|Set|New|Remove|Copy|Add|Select|ConvertTo|Write|Out|Start|Import|Export|Resolve|Where|ForEach)-[A-Z]\w+|(notepad|curl|git|npm|npx|pnpm|node|aem|cd|mkdir|rm|cp|mv|cat|echo|export|chmod|rsync|robocopy|ssh|python3?|pip3?|brew|sudo|touch|gh|aio|ls|pwd)(\s+\S|\s*$)|const |let |var |function |import |export |\{\s*$|\}\s*$|<[\w!/])')

def lines_of(p):
    out, cur = [], ''
    for ch in p.children:
        if getattr(ch, 'name', None) == 'br': out.append(cur); cur = ''
        elif isinstance(ch, NavigableString): cur += str(ch).replace('\n', '')
        else: cur += ch.get_text()
    out.append(cur)
    return [l.replace('\xa0', ' ') for l in out]

def is_code_para(p):
    if p.name != 'p' or p.find(['strong', 'em', 'a', 'img', 'figure']) and not p.find('code'):
        # bold/link heavy paragraphs are prose; allow only plain or code-only paragraphs
        return False
    ls = [l for l in lines_of(p) if l.strip()]
    if not ls: return False
    text = ' '.join(ls)
    if re.search(r'\b(Cause|Fix):', text): return False
    if len(ls) == 1:
        l = ls[0]
        if re.match(r'^[A-Z][a-z]+(\s+[a-z]+){3,}.*[.:]$', l.strip()) and not STRICT.match(l): return False
        return bool(STRICT.match(l)) and not l.rstrip().endswith('.') or bool(re.match(r'^\s*(\$|#\s*\d|curl |git |npm |Invoke-|aem |cd )', l))
    if all(l.lstrip().startswith('#') for l in ls): return True
    hits = sum(1 for l in ls if STRICT.match(l) or START.match(l) or l.startswith((' ', '\t')) or l.strip() in '{}[]()')
    return hits / len(ls) >= 0.7 and any(STRICT.match(l) for l in ls)

def codeblocks(soup):
    n = 0
    paras = [p for p in soup.find_all('p') if not p.find_parent('pre')]
    for p in paras:
        if is_code_para(p):
            ls = lines_of(p)
            pre = soup.new_tag('pre'); code = soup.new_tag('code'); code.string = '\n'.join(l.rstrip() for l in ls).strip('\n')
            pre.append(code); p.replace_with(pre); n += 1
    # merge adjacent pre blocks (ignoring whitespace between them)
    for pre in soup.find_all('pre'):
        if pre.parent is None: continue
        while True:
            nxt = pre.next_sibling
            while isinstance(nxt, NavigableString) and not nxt.strip(): nxt = nxt.next_sibling
            if nxt is not None and getattr(nxt, 'name', None) == 'pre':
                pre.code.string = pre.code.get_text() + '\n\n' + nxt.get_text(); nxt.decompose()
            else: break
    return n


INLINE = [
    r'aem up --print-index', r'aem up', r'git checkout -b [\w-]+', r'git add -f( \w+)*', r'git init -b main', r'git add \.', r'git commit -m "[^"]+"',
    r'git remote add origin \S+?\.git', r'git status( --ignored)?', r'git ignores?', r'\.gitignore', r'package\.json', r'scripts/aem\.js', r'og:title', r'localhost:3000',
    r'Invoke-RestMethod', r'Invoke-WebRequest', r'\$token = "PASTE_ADMIN_TOKEN"', r'\$h = @\{ "x-auth-token" = \$token \}', r'curl\.exe', r'-X, -H and --data',
]
INLINE_RE = re.compile('(' + '|'.join(INLINE) + ')')

def inline_code(soup):
    n = 0
    for node in list(soup.find_all(string=True)):
        if node.find_parent(['pre', 'code', 'a', 'h1', 'h2', 'h3', 'h4']): continue
        txt = str(node)
        if not INLINE_RE.search(txt): continue
        frag = []; last = 0
        for m in INLINE_RE.finditer(txt):
            frag.append(txt[last:m.start()])
            c = soup.new_tag('code'); c.string = m.group(0); frag.append(c); last = m.end(); n += 1
        frag.append(txt[last:])
        for f in frag: node.insert_before(f)
        node.extract()
    return n
