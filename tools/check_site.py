"""Checks the site for broken HTML, missing photos and wrong links.

Run from the repository root:  python tools/check_site.py
Exits with an error if anything is wrong (used by .github/workflows/check.yml).
"""
import re, json, os, sys, html, glob
from html.parser import HTMLParser
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
page = open('index.html', encoding='utf8').read()
appjs = open('app.js', encoding='utf8').read()
raw = open('data.js', encoding='utf8').read().strip()
KF = json.loads(re.sub(r';\s*$', '', raw.replace('window.KF=', '', 1)))
issues = []

VOID = {'area','base','br','col','embed','hr','img','input','link','meta','source','track','wbr','path','circle','rect','line','polyline','polygon','ellipse','stop','use'}
class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.stack=[]; s.ids={}; s.imgs=[]; s.hrefs=[]; s.srcs=[]; s.buttons=[]
    def handle_starttag(s, t, a):
        a = dict(a)
        if 'id' in a: s.ids[a['id']] = s.ids.get(a['id'], 0) + 1
        if t == 'img': s.imgs.append(a)
        if 'href' in a: s.hrefs.append((t, a['href']))
        if 'src' in a: s.srcs.append(a['src'])
        if t == 'button': s.buttons.append(a)
        if t not in VOID: s.stack.append((t, s.getpos()))
    def handle_startendtag(s, t, a):
        a = dict(a)
        if 'id' in a: s.ids[a['id']] = s.ids.get(a['id'], 0) + 1
    def handle_endtag(s, t):
        if t in VOID: return
        if s.stack and s.stack[-1][0] == t: s.stack.pop(); return
        names = [x[0] for x in s.stack]
        if t in names:
            while s.stack[-1][0] != t:
                tag, pos = s.stack.pop(); issues.append(f'unclosed <{tag}> opened at line {pos[0]} (closed by </{t}>)')
            s.stack.pop()
        else:
            issues.append(f'stray </{t}> at line {s.getpos()[0]}')
p = P()
# strip inline scripts so template strings don't confuse the parser
p.feed(re.sub(r'(?s)(<script[^>]*>).*?(</script>)', r'\1\2', page)); p.close()
for t, pos in p.stack: issues.append(f'unclosed <{t}> at line {pos[0]}')
for k, v in p.ids.items():
    if v > 1: issues.append(f'duplicate id "{k}" x{v}')
for a in p.imgs:
    if 'alt' not in a: issues.append(f'img without alt: {a.get("src")}')
for t, h in p.hrefs:
    if h.startswith('#') and len(h) > 1 and h[1:] not in p.ids: issues.append(f'anchor {h} has no target id')
    if 'karpinskyy.foundation' in h and not re.match(r'https://www\.(instagram|facebook)\.com/karpinskyy\.foundation/$', h):
        issues.append(f'link to old site / bad social link: {h}')
for s in p.srcs:
    f = s.split('?')[0]
    if not s.startswith(('http', 'data:')) and not os.path.exists(f): issues.append(f'missing file referenced by src: {s}')
for t, h in p.hrefs:
    if t == 'link':
        f = h.split('?')[0]
        if not h.startswith('http') and not os.path.exists(f): issues.append(f'missing stylesheet: {h}')
for b in p.buttons:
    if 'type' not in b: issues.append(f'button without type attribute: {b}')

# data integrity
base = KF['base']
missing = 0
for i, a in enumerate(KF['albums']):
    if not a['p']: issues.append(f'empty album {i}')
    for th, big in a['p']:
        for f in (th, big):
            if not os.path.exists(base + f): missing += 1; issues.append(f'album {i} missing {f}') if missing < 10 else None
for i, n in enumerate(KF['news']):
    for f in n['i']:
        if not os.path.exists(base + f): missing += 1; issues.append(f'news {i} missing {f}') if missing < 10 else None
    for k in ('t', 's', 'g'):
        if not n.get(k): issues.append(f'news {i} has empty field {k}')
if missing: issues.append(f'TOTAL missing images: {missing}')
NA, NN = len(KF['albums']), len(KF['news'])
for m in re.finditer(r'data-news="(\d+)"', page):
    if int(m.group(1)) >= NN: issues.append(f'data-news={m.group(1)} out of range')
js = re.search(r'(?s)const projects=\[(.*?)\n\];', appjs).group(1)
for m in re.finditer(r'\bal:(\d+)', js):
    if int(m.group(1)) >= NA: issues.append(f'project al:{m.group(1)} out of range')
for m in re.finditer(r'\bnw:(\d+)', js):
    if int(m.group(1)) >= NN: issues.append(f'project nw:{m.group(1)} out of range')
for m in re.finditer(r'news:\[([\d,\s]*)\]', js):
    for x in filter(None, m.group(1).split(',')):
        if int(x) >= NN: issues.append(f'project news index {x} out of range')
# chips vs news tags
tags = sorted(set(n['g'] for n in KF['news']))
print('albums', NA, 'news', NN, 'tags', tags)
print('ids', len(p.ids), 'imgs', len(p.imgs), 'hrefs', len(p.hrefs))
# files tracked vs img dir: unreferenced images
ref = set()
for a in KF['albums']:
    for th, big in a['p']: ref.add(th); ref.add(big)
for n in KF['news']: ref.update(n['i'])
allimg = set()
for d, _, fs in os.walk('img'):
    for f in fs: allimg.add(os.path.relpath(os.path.join(d, f), 'img').replace(os.sep, '/'))
print('images on disk', len(allimg), 'referenced', len(ref), 'unreferenced', len(allimg - ref))
# generated news/project pages: every local link and photo must exist
for f in glob.glob('news/*.html') + glob.glob('projects/*.html'):
    t = open(f, encoding='utf8').read()
    for m in re.finditer(r'(?:src|href)="(\.\./[^"#?]+)"', t):
        target = os.path.normpath(os.path.join(os.path.dirname(f), html.unescape(m.group(1))))
        if not os.path.exists(target): issues.append(f'{f}: missing {m.group(1)}')
for n in KF['news']:
    if not os.path.exists(f"news/{n.get('u')}.html"):
        issues.append(f'no page for news "{n["t"]}": run python tools/build_pages.py')
print('\n'.join(issues) if issues else 'NO ISSUES')
sys.exit(1 if issues else 0)
