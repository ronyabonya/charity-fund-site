"""Checks the site for broken HTML, missing photos and wrong links.

Run from the repository root:  python tools/check_site.py
Exits with an error if anything is wrong (used by .github/workflows/check.yml).
"""
import re, json, os, sys, html, glob
from html.parser import HTMLParser
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
PAGES = ['index.html', 'about.html', 'projects.html', 'news.html', 'gallery.html', 'reports.html', 'join.html', 'contacts.html', 'events.html', 'privacy.html', 'faq.html', 'alumni.html']
TEXT = {f: open(f, encoding='utf8').read() for f in PAGES}
page = '\n'.join(TEXT.values())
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
IDS = {}
parsed = {}
for f in PAGES:
    p = P()
    # strip inline scripts so template strings don't confuse the parser
    p.feed(re.sub(r'(?s)(<script[^>]*>).*?(</script>)', r'\1\2', TEXT[f])); p.close()
    parsed[f] = p; IDS[f] = p.ids
    for t, pos in p.stack: issues.append(f'{f}: unclosed <{t}> at line {pos[0]}')
    for k, v in p.ids.items():
        if v > 1: issues.append(f'{f}: duplicate id "{k}" x{v}')
    for a in p.imgs:
        if 'alt' not in a: issues.append(f'{f}: img without alt: {a.get("src")}')
    for s_ in p.srcs:
        if not s_.startswith(('http', 'data:')) and not os.path.exists(s_.split('?')[0]): issues.append(f'{f}: missing file referenced by src: {s_}')
    for b in p.buttons:
        if 'type' not in b: issues.append(f'{f}: button without type attribute: {b}')
    # every page shares the same menu
    menu = re.search(r'(?s)<ul class="menu" id="menu">.*?</ul>', TEXT[f])
    if f != 'privacy.html':
        if not menu: issues.append(f'{f}: no menu')
        elif re.sub(r' class="on" aria-current="page"|(?<=href=")en/[^"]*', '', menu.group(0)) != re.sub(r' class="on" aria-current="page"|(?<=href=")en/[^"]*', '', re.search(r'(?s)<ul class="menu" id="menu">.*?</ul>', TEXT['index.html']).group(0)):
            issues.append(f'{f}: menu differs from index.html')
for f, p in parsed.items():
    for t, h in p.hrefs:
        if h.startswith(('http', 'mailto:', 'tel:')):
            if 'karpinskyy.foundation' in h and not re.match(r'https://www\.(instagram|facebook)\.com/karpinskyy\.foundation/$', h):
                issues.append(f'{f}: link to old site / bad social link: {h}')
            continue
        target, _, frag = h.split('?')[0].partition('#')
        target = target or f
        if target in ('./', '.'): target = 'index.html'
        if target.endswith('/'): target += 'index.html'
        if not os.path.exists(target): issues.append(f'{f}: link to missing file {h}')
        elif frag and target in IDS and frag not in IDS[target]: issues.append(f'{f}: anchor {h} has no target id')
p = parsed['index.html']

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
# KF-059: every link in llms.txt points to a file of this site
if os.path.exists('llms.txt'):
    for l in re.findall(r'\]\((https://ronyabonya\.github\.io/charity-fund-site/[^)]*)\)', open('llms.txt', encoding='utf8').read()):
        f = l.split('/charity-fund-site/', 1)[1] or 'index.html'
        if not os.path.exists(f):
            issues.append(f'llms.txt links to a missing page: {l}')
# KF-066: event links are https:// or an existing page of this site
for e in KF.get('events', []):
    l = e.get('link')
    if not l:
        continue
    if l.startswith('https://'):
        continue
    if not re.fullmatch(r'[\w-]+(/[\w.-]+)*(\.html)?(#[\w-]*)?', l) or not os.path.exists(l.split('#')[0]):
        issues.append(f'event {e.get("d")} has a bad link: {l}')
NA, NN = len(KF['albums']), len(KF['news'])
for m in re.finditer(r'data-news="(\d+)"', page):
    if int(m.group(1)) >= NN: issues.append(f'data-news={m.group(1)} out of range')
# KF-078: links by page address; a year on the card must be the year of that news
for m in re.finditer(r'(?s)data-slug="([^"]+)"[^>]*><b>([^<]*)</b>', page):
    n = next((x for x in KF['news'] if x.get('u') == m.group(1)), None)
    if not n: issues.append(f'data-slug="{m.group(1)}" has no news')
    elif re.fullmatch(r'20\d\d', m.group(2)) and m.group(2) not in n['t'] + n.get('d', ''): issues.append(f'card {m.group(2)} opens "{n["t"]}"')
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
print('pages', len(PAGES), 'links', sum(len(x.hrefs) for x in parsed.values()))
# files tracked vs img dir: unreferenced images
ref = set()
for a in KF['albums']:
    for th, big in a['p']: ref.add(th); ref.add(big)
for n in KF['news']: ref.update(n['i'])
allimg = set()
for d, _, fs in os.walk('img'):
    for f in fs: allimg.add(os.path.relpath(os.path.join(d, f), 'img').replace(os.sep, '/'))
# KF-076: logos, page pictures and link previews (img/og) are used by the pages themselves, not by data.js
used = set(ref) | {'og/news/sources.json'}  # sources.json belongs to tools/make_og.py
for f in glob.glob('*.html') + glob.glob('news/*.html') + glob.glob('projects/*.html') + ['app.js', 'style.css', 'en/index.html']:
    used.update(html.unescape(m) for m in re.findall(r'img/([^"\'()\s?#]+)', open(f, encoding='utf8').read()))
unused = sorted(allimg - used)
print('images on disk', len(allimg), 'in albums and news', len(ref), 'unused', len(unused), *unused[:20])
# generated news/project pages: every local link and photo must exist
for f in glob.glob('news/*.html') + glob.glob('projects/*.html'):
    t = open(f, encoding='utf8').read()
    for m in re.finditer(r'(?:src|href)="(\.\./[^"#?]+)"', t):
        target = os.path.normpath(os.path.join(os.path.dirname(f), html.unescape(m.group(1))))
        if not os.path.exists(target): issues.append(f'{f}: missing {m.group(1)}')
for n in KF['news']:
    if not os.path.exists(f"news/{n.get('u')}.html"):
        issues.append(f'no page for news "{n["t"]}": run python tools/build_pages.py')

# KF-061: every page has a complete preview for social networks, and the picture exists
for f in PAGES + sorted(glob.glob('news/*.html') + glob.glob('projects/*.html')):
    meta = dict(re.findall(r'<meta (?:property|name)="((?:og|twitter):[^"]+)" content="([^"]*)"', open(f, encoding='utf8').read()))
    for k in ('og:title', 'og:description', 'og:url', 'og:image', 'og:image:width', 'og:image:height', 'og:image:alt', 'twitter:card'):
        if not meta.get(k): issues.append(f'{f}: no {k}')
    pic = html.unescape(meta.get('og:image', '')).split('/charity-fund-site/', 1)[-1]
    if pic and not os.path.exists(pic): issues.append(f'{f}: og:image is missing: {pic}')

# KF-055: news, projects and gallery lists are in the HTML, not only drawn by app.js
for page, pat, want in [('news.html', r'<a class="post[^"]*" href="news/', NN),
                        ('projects.html', r'<a class="tile[^"]*" href="projects/', len(KF.get('pu', []))),
                        ('gallery.html', r'<a class="alb" href="img/', NA)]:
    got = len(re.findall(pat, open(page, encoding='utf8').read()))
    if got != want: issues.append(f'{page}: {got} items in the HTML, data.js has {want}: run python tools/build_pages.py')

# KF-082: the English site in en/ is complete, up to date and has no Ukrainian texts of the site itself
sys.path.insert(0, 'tools')
import build_en
en = build_en.English()
en_files = en.build()
en_site, en_data = en.untranslated()
for k in en_site: issues.append(f'tools/en.json: no translation for [{en.missing[k]}] {k}')
print('English pages', len(en.pages), 'news and event texts not translated yet', len(en_data), *(k[:60] for k in en_data[:5]))
for name, want in en_files.items():
    if not os.path.exists('en/' + name) or open('en/' + name, encoding='utf8').read() != want:
        issues.append(f'en/{name} is out of date: run python tools/build_pages.py')
en_ids = {n: set(re.findall(r'\bid="([^"]+)"', t)) for n, t in en_files.items()}
for name in en.pages:
    t = en_files[name]
    if f'<link rel="alternate" hreflang="en" href="{build_en.SITE}en/{"" if name == "index.html" else name}">' not in t: issues.append(f'en/{name}: no hreflang')
    refs = [html.unescape(x) for x in re.findall(r'\s(?:href|src)="([^"]*)"', t)]
    refs += [x.strip().split(' ')[0] for s in re.findall(r'srcset="([^"]*)"', t) for x in s.split(',')]
    for h in refs:
        if re.match(r'[a-z]+:', h): continue
        path, _, frag = h.partition('#')
        path = path.split('?')[0]
        target = os.path.normpath(os.path.join('en', os.path.dirname(name), path)).replace(os.sep, '/') if path else 'en/' + name
        if os.path.isdir(target): target = os.path.normpath(target + '/index.html').replace(os.sep, '/')
        if not os.path.exists(target): issues.append(f'en/{name}: link to missing file {h}')
        elif frag and target.startswith('en/') and frag not in en_ids[target[3:]] and not re.match(r'(news|project|album)-\d+$', frag): issues.append(f'en/{name}: anchor {h} has no target id')
for e in en.kf().get('events', []):
    if e.get('ics') and not os.path.exists('en/' + e['ics']): issues.append(f'en/{e["ics"]} is missing')

# backlog.json (KF-027): valid JSON, every item complete, ids unique, known priority and status
try:
    B = json.load(open('backlog.json', encoding='utf8'))
except Exception as e:
    B = None; issues.append(f'backlog.json: cannot read ({e})')
if B:
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(B.get('updated', ''))): issues.append('backlog.json: "updated" must be a date like 2026-12-13')
    seen = set()
    for it in B.get('items', []):
        iid = it.get('id', '?')
        if not re.fullmatch(r'KF-\d{3}', iid): issues.append(f'backlog.json: bad id {iid!r}')
        if iid in seen: issues.append(f'backlog.json: duplicate id {iid}')
        seen.add(iid)
        for k in ('title', 'category', 'description', 'why', 'steps'):
            if not it.get(k): issues.append(f'backlog.json: {iid} has no "{k}"')
        if it.get('priority') not in B.get('priorities', {}): issues.append(f'backlog.json: {iid} has unknown priority {it.get("priority")!r}')
        if it.get('status') not in B.get('statuses', {}): issues.append(f'backlog.json: {iid} has unknown status {it.get("status")!r}')
    for x in B.get('log', []):
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(x.get('date', ''))) or not x.get('items'): issues.append(f'backlog.json: bad log entry {x.get("date")!r}')
for f in ('backlog.html', 'backlog.js', 'AGENTS.md', 'CLAUDE.md'):
    if not os.path.exists(f): issues.append(f'{f} is missing (KF-027)')

print('\n'.join(issues) if issues else 'NO ISSUES')
sys.exit(1 if issues else 0)
