"""Builds a separate HTML page for every news item and project, plus sitemap.xml.

robots.txt only works at the root of a domain (ronyabonya.github.io/robots.txt),
not inside this project folder, so submit sitemap.xml in Google Search Console instead.

The main page keeps its quick pop-up windows; these pages give every news item
and project its own address that Google can index and people can share.

Run after any change to data.js or to the projects in index.html
(twice for new news: make_og.py needs the page address, and the page needs the preview):
    python tools/build_pages.py
    python tools/make_og.py
    python tools/build_pages.py
then also:
    python assistant/build_knowledge.py
"""
import datetime, html, json, pathlib, re
from urllib.parse import quote

SITE = 'https://ronyabonya.github.io/charity-fund-site/'
root = pathlib.Path(__file__).resolve().parent.parent
page = (root / 'index.html').read_text(encoding='utf8')
appjs = (root / 'app.js').read_text(encoding='utf8')  # the projects live in the main script
data_path = root / 'data.js'
data = json.loads(re.sub(r';\s*$', '', data_path.read_text(encoding='utf8').strip().replace('window.KF=', '', 1)))

TR = dict(zip('абвгґдеєжзиіїйклмнопрстуфхцчшщьюя',
              ['a', 'b', 'v', 'h', 'g', 'd', 'e', 'ie', 'zh', 'z', 'y', 'i', 'i', 'i', 'k', 'l', 'm', 'n', 'o', 'p',
               'r', 's', 't', 'u', 'f', 'kh', 'ts', 'ch', 'sh', 'shch', '', 'iu', 'ia']))

def slugify(title, taken):
    s = ''.join(TR.get(c, c) for c in title.lower())
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:70].strip('-') or 'page'
    base, k = s, 2
    while s in taken:
        s, k = f'{base}-{k}', k + 1
    taken.add(s)
    return s

MON = ['січень','лютий','березень','квітень','травень','червень','липень','серпень','вересень','жовтень','листопад','грудень']


def fmt_date(d):
    y, m, dd = (d.split('-') + [None, None])[:3]
    return f'{dd}.{m}.{y}' if dd else f'{MON[int(m) - 1]} {y}' if m else y


def esc(s):
    return html.escape(s, quote=True)

def lede(s, n=160):
    s = re.sub(r'\s+', ' ', s).strip()
    if len(s) <= n:
        return s
    cut = s[:n].rsplit(' ', 1)[0]
    return cut.rstrip(',;:—-') + '…'

# projects from the inline script of index.html (same parsing as assistant/build_knowledge.py)
JS_STR = r"'((?:\\.|[^'\\])*)'"
def jstr(s): return re.sub(r"\\(.)", r"\1", s)
js = re.search(r'(?s)const projects=\[(.*?)\n\];', appjs).group(1)
projects = []
for block in re.findall(r"(?s)\{c:.*?body:\[.*?\]\}", js):
    get = lambda k: (m := re.search(r"\b%s:" % k + JS_STR, block)) and jstr(m.group(1))
    al = re.search(r"\bal:(\d+)", block)
    nw = re.search(r"\bnw:(\d+)", block)
    news = re.search(r"\bnews:\[([\d,\s]*)\]", block)
    projects.append({
        't': get('t'), 'tag': get('tag'), 's': get('s') or '', 'c': get('c') or 'l',
        'body': [jstr(b) for b in re.findall(JS_STR, re.search(r"(?s)body:\[(.*)\]", block).group(1))],
        'al': int(al.group(1)) if al else None, 'nw': int(nw.group(1)) if nw else None,
        'news': [int(x) for x in news.group(1).split(',') if x.strip()] if news else [],
    })

NEWS, ALBUMS = data['news'], data['albums']
# KF-080: a page address never changes once given, so a corrected headline keeps old links working
taken = {n['u'] for n in NEWS if n.get('u')}
for n in NEWS:
    if not n.get('u'):
        n['u'] = slugify(n['t'], taken)
taken = set()
pslugs = [slugify(p['t'], taken) for p in projects]

CSS = """@font-face{font-family:Inter;font-weight:400 800;font-display:swap;src:url(../fonts/inter-cyrillic.woff2) format('woff2');unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116}
@font-face{font-family:Inter;font-weight:400 800;font-display:swap;src:url(../fonts/inter-latin.woff2) format('woff2');unicode-range:U+0000-00FF,U+2000-206F,U+20AC,U+2122}
:root{color-scheme:light;--bg:light-dark(#fff,#000);--alt:light-dark(#f5f5f7,#111113);--ink:light-dark(#1d1d1f,#f5f5f7);--mute:light-dark(#6e6e73,#a1a1a6);--line:light-dark(#d2d2d7,#38383b);--redtxt:light-dark(#c4122a,#ff4d5e)}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 Inter,system-ui,sans-serif;-webkit-font-smoothing:antialiased}
.w{max-width:820px;margin:0 auto;padding:0 max(22px,env(safe-area-inset-left,0px))}
header{border-bottom:1px solid var(--line)}header .w{display:flex;justify-content:space-between;align-items:center;gap:16px;min-height:56px}
a{color:var(--redtxt)}header a{color:var(--ink);text-decoration:none;font-weight:600;display:inline-flex;align-items:center;min-height:44px}
.brand{white-space:nowrap}.brand::before{content:'';width:26px;height:26px;margin-right:8px;background:url(../favicon.svg) center/contain no-repeat}
main{padding:40px 0 64px}.tag{color:var(--redtxt);font-size:14px;font-weight:600}
h1{font-size:clamp(30px,5vw,46px);line-height:1.1;letter-spacing:-.03em;margin:8px 0 20px}
h2{font-size:22px;margin:40px 0 14px}.hero{width:100%;border-radius:20px;margin:8px 0 28px;aspect-ratio:3/2;object-fit:cover;background:var(--alt)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,220px),1fr));gap:10px}
.grid a{display:block}.grid img{width:100%;aspect-ratio:1;object-fit:cover;border-radius:12px;background:var(--alt);display:block}
ul.l{padding-left:20px}ul.l li{margin:6px 0}
.back{display:inline-flex;align-items:center;min-height:44px;margin-top:36px;padding:0 20px;border-radius:999px;background:#d7192d;color:#fff;text-decoration:none;font-weight:600}
.share{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin-top:36px}.share b{width:100%;font-size:15px}
.share a,.share button{display:inline-flex;align-items:center;min-height:44px;padding:0 18px;border-radius:999px;border:1px solid var(--line);background:transparent;color:var(--ink);font:inherit;font-size:15px;font-weight:600;text-decoration:none;cursor:pointer}.share a:hover,.share button:hover{background:var(--alt)}.copyurl{flex:1 1 260px;min-height:44px;padding:0 14px;border-radius:12px;border:1px solid var(--line);background:var(--bg);color:var(--ink);font:inherit;font-size:15px}
footer{background:var(--alt);color:var(--mute);font-size:13px}footer .w{padding-block:24px}footer a{color:inherit}:root[data-theme=dark]{color-scheme:dark}.theme{width:40px;height:40px;border-radius:50%;border:0;background:transparent;color:var(--ink);display:grid;place-items:center;cursor:pointer;margin-left:auto}.theme:hover{background:var(--alt)}.theme .sun,[data-theme=dark] .theme .moon{display:none}[data-theme=dark] .theme .sun{display:block}
@media(max-width:380px){header .w{gap:4px;padding-inline:max(14px,env(safe-area-inset-left,0px))}header a{font-size:15px}.brand::before{width:22px;height:22px;margin-right:6px}.theme{width:36px;height:36px}}
.lang{min-width:40px;justify-content:center;font-size:14px}@media(max-width:480px){.all{display:none!important}}"""

PUBLISHER = {'@type': 'NGO', 'name': 'Благодійна організація «Фонд Карпінських»', 'url': SITE,
             'logo': {'@type': 'ImageObject', 'url': SITE + 'img/logo.png'}}


def ld_json(objs):
    # KF-057: data from data.js goes through json.dumps; '</' is escaped so text can't close the tag
    return ''.join('\n<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False).replace('</', '<\\/') + '</script>'
                   for o in objs)


def crumbs(*items):
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': k + 1, 'name': name, 'item': link} for k, (name, link) in enumerate(items)]}


def doc(path, title, desc, image, body, og=None, published=None, ld=()):
    url = SITE + path
    # og: a ready 1200x630 crop from tools/make_og.py; img/og.jpg is 1200x630 too
    if og or not image:
        img_url = SITE + 'img/' + (og or 'og.jpg')
        size = '\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">'
    else:
        img_url, size = SITE + 'img/' + image, ''
    extra = f'\n<meta property="article:published_time" content="{esc(published)}">' if published else ''
    return f"""<!DOCTYPE html>
<html lang="uk">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; script-src 'self'; object-src 'none'; base-uri 'self'">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{esc(title)} · Фонд Карпінських</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="uk" href="{url}">
<link rel="alternate" hreflang="en" href="{SITE}en/{path}">
<link rel="icon" href="../favicon.svg" type="image/svg+xml">
<meta name="theme-color" content="#d7192d">
<meta property="og:type" content="article">
<meta property="og:locale" content="uk_UA">
<meta property="og:site_name" content="Фонд Карпінських">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{esc(img_url)}">{size}
<meta property="og:image:alt" content="{esc(title)}">{extra}
<meta name="twitter:card" content="summary_large_image">{ld_json(ld)}
<script src="../theme.js?v=1"></script>{'<script src="../share.js?v=2" defer></script>' if 'data-copy' in body else ''}
<style>{CSS}</style>
</head>
<body>
<header><div class="w"><a class="brand" href="../">Фонд Карпінських</a><button type="button" class="theme" data-theme-toggle aria-pressed="false" aria-label="Увімкнути темну тему"><svg class="moon" width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z" fill="currentColor"/></svg><svg class="sun" width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.5" fill="currentColor"/><path d="M12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22M4.9 4.9l1.8 1.8M17.3 17.3l1.8 1.8M4.9 19.1l1.8-1.8M17.3 6.7l1.8-1.8" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></button><a class="lang" href="../en/{path}" hreflang="en" lang="en" aria-label="English version">EN</a><a class="all" href="../news.html">Усі новини</a></div></header>
<main><div class="w">
{body}
</div></main>
<footer><div class="w">© Благодійна організація «Фонд Карпінських», Стрий · <a href="mailto:karpinskyy.fund@gmail.com">karpinskyy.fund@gmail.com</a> · Хочете прибрати своє фото з сайту? <a href="mailto:karpinskyy.fund@gmail.com?subject=%D0%9F%D1%80%D0%B8%D0%B1%D1%80%D0%B0%D1%82%D0%B8%20%D1%84%D0%BE%D1%82%D0%BE%20%D0%B7%20%D1%81%D0%B0%D0%B9%D1%82%D1%83">Напишіть нам</a>. <a href="../privacy.html">Конфіденційність</a></div></footer>
</body>
</html>
"""

def photos(list_):
    return '<div class="grid">' + ''.join(
        f'<a href="../img/{esc(big)}"><img src="../img/{esc(small)}" alt="Фото {k + 1}" loading="lazy" decoding="async"></a>'
        for k, (small, big) in enumerate(list_)) + '</div>'

pages = {}
for i, n in enumerate(NEWS):
    hero = f'<img class="hero" src="../img/{esc(n["i"][0])}" alt="">' if n['i'] else ''
    more = f'<h2>Фото</h2>{photos([(p, p) for p in n["i"][1:]])}' if len(n['i']) > 1 else ''
    when = f' · <time datetime="{esc(n["d"])}">{esc(fmt_date(n["d"]))}</time>' if n.get('d') else ''
    url = SITE + f'news/{n["u"]}.html'
    u, t = quote(url, safe=''), quote(n['t'], safe='')
    # share buttons are plain links, no third-party scripts (KF-061)
    share = ('<div class="share"><b>Поділитися новиною</b>'
             f'<a href="https://t.me/share/url?url={u}&amp;text={t}" target="_blank" rel="noopener">Telegram</a>'
             f'<a href="https://www.facebook.com/sharer/sharer.php?u={u}" target="_blank" rel="noopener">Facebook</a>'
             f'<a href="viber://forward?text={t}%20{u}">Viber</a>'
             f'<button type="button" data-copy="{esc(url)}" hidden>Скопіювати посилання</button></div>')
    body = (f'<span class="tag">{esc(n["g"])}{when}</span><h1>{esc(n["t"])}</h1>{hero}<p>{esc(n["s"])}</p>{more}{share}'
            f'<a class="back" href="../news.html#news-{i}">Усі новини фонду</a>')
    og = f'og/news/{n["u"]}.jpg'
    art = {'@context': 'https://schema.org', '@type': 'NewsArticle', 'headline': n['t'][:110],
           'description': lede(n['s']), 'image': [SITE + 'img/' + x for x in n['i'][:3]],
           'publisher': PUBLISHER, 'author': PUBLISHER, 'mainEntityOfPage': url, 'inLanguage': 'uk'}
    if n.get('d'):
        art['datePublished'] = n['d']
    ld = (art, crumbs(('Головна', SITE), ('Новини', SITE + 'news.html'), (n['t'], url)))
    pages[f'news/{n["u"]}.html'] = doc(f'news/{n["u"]}.html', n['t'], lede(n['s']), n['i'][0] if n['i'] else '', body,
                                       og if (root / 'img' / og).exists() else None, n.get('d'), ld)

for i, (p, slug) in enumerate(zip(projects, pslugs)):
    a = ALBUMS[p['al']] if p['al'] is not None and p['al'] < len(ALBUMS) else None
    cover = a['p'][0][1] if a else (NEWS[p['nw']]['i'][0] if p['nw'] is not None and NEWS[p['nw']]['i'] else '')
    hero = f'<img class="hero" src="../img/{esc(cover)}" alt="">' if cover else ''
    text = ''.join(f'<p>{esc(t)}</p>' for t in p['body'])
    news = [k for k in p['news'] if k < len(NEWS)]
    links = ('<h2>Новини проєкту</h2><ul class="l">' + ''.join(
        f'<li><a href="../news/{NEWS[k]["u"]}.html">{esc(NEWS[k]["t"])}</a></li>' for k in news) + '</ul>') if news else ''
    gallery = f'<h2>Фото · {len(a["p"])}</h2>{photos(a["p"][:24])}' if a else ''
    body = (f'<span class="tag">{esc(p["tag"])}</span><h1>{esc(p["t"])}</h1>{hero}{text}{links}{gallery}'
            f'<a class="back" href="../projects.html#project-{i}">Усі проєкти фонду</a>')
    purl = SITE + f'projects/{slug}.html'
    pog = f'og/projects/{slug}.jpg'
    art = {'@context': 'https://schema.org', '@type': 'Article', 'headline': p['t'], 'description': lede(' '.join(p['body'])),
           'publisher': PUBLISHER, 'author': PUBLISHER, 'mainEntityOfPage': purl, 'inLanguage': 'uk'}
    if cover:
        art['image'] = SITE + 'img/' + cover
    ld = (art, crumbs(('Головна', SITE), ('Проєкти', SITE + 'projects.html'), (p['t'], purl)))
    pages[f'projects/{slug}.html'] = doc(f'projects/{slug}.html', p['t'], lede(' '.join(p['body'])), cover, body,
                                         pog if (root / 'img' / pog).exists() else None, ld=ld)

# write pages, remove pages of deleted items
for folder in ('news', 'projects'):
    (root / folder).mkdir(exist_ok=True)
    for old in (root / folder).glob('*.html'):
        if f'{folder}/{old.name}' not in pages:
            old.unlink()
for rel, content in pages.items():
    (root / rel).write_text(content, encoding='utf8', newline='\n')

# slugs go back into data.js so the pop-ups can link to the pages
data['pu'] = pslugs

# KF-047: an .ics file per fund event ("Додати в календар"), works with Google Calendar and iPhone without keys
def ics_text(v):
    return v.replace('\\', '\\\\').replace(';', '\\;').replace(',', '\\,').replace('\n', '\\n')

def ics_fold(line):
    out, b = [], line.encode('utf8')
    while len(b) > 73:
        cut = 73
        while (b[cut] & 0xC0) == 0x80:
            cut -= 1
        out.append(b[:cut].decode('utf8')); b = b[cut:]
    out.append(b.decode('utf8'))
    return '\r\n '.join(out)

def make_ics(events, out, site, who, town):
    out.mkdir(parents=True, exist_ok=True)
    keep = set()
    for e in events:
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', e.get('d', '')):
            continue
        name = e['ics'].split('/')[-1]
        keep.add(name)
        day = e['d'].replace('-', '')
        tm = re.findall(r'(\d{1,2})[:.](\d{2})', e.get('time', ''))
        if tm:
            h, m = map(int, tm[0])
            h2, m2 = map(int, tm[1]) if len(tm) > 1 else (min(h + 2, 23), m)
            when = [f'DTSTART;TZID=Europe/Kyiv:{day}T{h:02d}{m:02d}00', f'DTEND;TZID=Europe/Kyiv:{day}T{h2:02d}{m2:02d}00']
        else:
            nxt = (datetime.date.fromisoformat(e['d']) + datetime.timedelta(days=1)).strftime('%Y%m%d')
            when = [f'DTSTART;VALUE=DATE:{day}', f'DTEND;VALUE=DATE:{nxt}']
        link = e.get('link', '')
        link = link if link.startswith('https://') else (site + link if link else site + 'events.html')
        desc = ' '.join(x for x in (e.get('text', ''), (who + e['audience']) if e.get('audience') else '', link) if x)
        lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Fond Karpinskykh//Site//UK', 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH',
                 'BEGIN:VEVENT', f'UID:{name[:-4]}@ronyabonya.github.io', f'DTSTAMP:{day}T000000Z', *when,
                 'SUMMARY:' + ics_text(e['title']), 'DESCRIPTION:' + ics_text(desc), 'URL:' + link]
        if e.get('place'):
            lines.append('LOCATION:' + ics_text(e['place'] + ('' if e.get('kind') == 'city' else town)))
        lines += ['END:VEVENT', 'END:VCALENDAR']
        (out / name).write_bytes(('\r\n'.join(ics_fold(l) for l in lines) + '\r\n').encode('utf8'))
    for old in out.glob('*.ics'):
        if old.name not in keep:
            old.unlink()

for e in data.get('events', []):
    if re.fullmatch(r'\d{4}-\d{2}-\d{2}', e.get('d', '')):
        e['ics'] = f"ics/{e['d']}-{slugify(e['title'], set())[:50].strip('-')}.ics"
make_ics(data.get('events', []), root / 'ics', SITE, 'Для кого: ', ', Стрий')
data_path.write_text('window.KF=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n',
                     encoding='utf8', newline='\n')

# KF-055: the lists on news.html, projects.html and gallery.html are in the HTML itself,
# so people and robots without JavaScript see them; app.js redraws them with filters.
def put(page, name, inner):
    f = root / page
    t = f.read_text(encoding='utf8')
    pat = re.compile(r'(<!-- build:%s -->).*?(<!-- /build:%s -->)' % (name, name), re.S)
    if not pat.search(t):
        raise SystemExit(f'{page}: no <!-- build:{name} --> markers')
    f.write_text(pat.sub(lambda m: m.group(1) + inner + m.group(2), t), encoding='utf8', newline='\n')

def when(d):
    return f' · <time datetime="{esc(d)}">{esc(fmt_date(d))}</time>' if d else ''

def pic(path, cls='ph', first=False):
    # KF-074: the first news photo is the largest thing on the page, so it must not wait
    how = 'fetchpriority="high"' if first else 'loading="lazy"'
    return f'<img class="{cls}" src="img/{esc(path)}" alt="" {how} decoding="async">'

cards = []
for k, n in enumerate(NEWS):
    im = f'<span class="img">{pic(n["i"][0], first=k == 0)}</span>' if n['i'] else ''
    tag = f'<span class="tag">{esc(n["g"])}{when(n.get("d"))}</span><h2>{esc(n["t"])}</h2><p>{esc(lede(n["s"]))}</p><span class="more">Читати</span>'
    cards.append(f'<a class="post lead" href="news/{n["u"]}.html">{im}<span class="tx">{tag}</span></a>' if k == 0
                 else f'<a class="post" href="news/{n["u"]}.html">{im}{tag}</a>')
put('news.html', 'news', ''.join(cards))

tiles = []
for p_, slug in zip(projects, pslugs):
    a = ALBUMS[p_['al']] if p_['al'] is not None and p_['al'] < len(ALBUMS) else None
    cv = a['p'][0][0] if a else (NEWS[p_['nw']]['i'][0] if p_['nw'] is not None and NEWS[p_['nw']]['i'] else '')
    bg = f'<span class="bgi">{pic(cv)}</span>' if cv else ''
    tiles.append(f'<a class="tile {esc(p_["c"])}{" pic" if cv else ""}" href="projects/{slug}.html">{bg}<small>{esc(p_["tag"])}</small>'
                 f'<h3>{esc(p_["t"])}</h3><p>{esc(p_["s"])}</p><span class="go">Детальніше ›</span></a>')
put('projects.html', 'projects', ''.join(tiles))

albs = [f'<a class="alb" href="img/{esc(a["p"][0][1])}">{pic(a["p"][0][0])}<b>{esc(a["t"])}</b>'
        f'<span>{esc(fmt_date(a["d"]))} · {len(a["p"])} фото</span></a>' for a in ALBUMS]
put('gallery.html', 'albums', ''.join(albs))

# scholars' reviews on the home page (KF-042): texts exactly as the fund sent them
revs = [f'<figure class="rv"><figcaption><img src="img/{esc(r["ph"])}" alt="{esc(r["n"])}" width="64" height="64" loading="lazy" decoding="async">'
        f'<span><b>{esc(r["n"])}</b><small>{esc(r["r"])}</small></span></figcaption>'
        f'<blockquote>{"".join(f"<p>{esc(t)}</p>" for t in r["t"])}</blockquote></figure>' for r in data.get('reviews', [])]
put('index.html', 'reviews', ''.join(revs))

MAIN_PAGES = ['about.html', 'projects.html', 'news.html', 'gallery.html', 'reports.html', 'join.html', 'contacts.html', 'events.html', 'privacy.html']
EXTRA_PAGES = [f for f in ('faq.html', 'alumni.html', 'apply.html') if (root / f).exists()]
full = lambda d: d if d and re.fullmatch(r'\d{4}-\d{2}-\d{2}', d) else None
newest = max((full(n.get('d')) for n in NEWS if full(n.get('d'))), default=None)
# KF-057: <lastmod> only where the date is known; it must not change from build to build (CI compares)
lastmod = {SITE: newest, SITE + 'news.html': newest}
for n in NEWS:
    lastmod[SITE + f'news/{n["u"]}.html'] = full(n.get('d'))
urls = [SITE] + [SITE + f for f in MAIN_PAGES + EXTRA_PAGES] + [SITE + rel for rel in pages]
urls += [SITE + 'en/' + u[len(SITE):] for u in urls if not u.endswith('apply.html')]  # KF-082
(root / 'sitemap.xml').write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + ''.join(f'  <url><loc>{esc(u)}</loc>' + (f'<lastmod>{lastmod[u]}</lastmod>' if lastmod.get(u) else '') + '</url>\n'
              for u in urls) + '</urlset>\n', encoding='utf8', newline='\n')

# KF-046: RSS of the news with an exact date (for Make/Zapier/Buffer, readers and the Telegram bot)
import email.utils
dated = sorted((n for n in NEWS if full(n.get('d'))), key=lambda n: n['d'], reverse=True)[:20]
def rfc822(d):
    y, m, dd = map(int, d.split('-'))
    return email.utils.format_datetime(datetime.datetime(y, m, dd, 12, tzinfo=datetime.timezone.utc))
items = ''.join(
    f'<item><title>{esc(n["t"])}</title><link>{SITE}news/{n["u"]}.html</link><guid>{SITE}news/{n["u"]}.html</guid>'
    f'<pubDate>{rfc822(n["d"])}</pubDate><description>{esc(lede(n["s"], 300))}</description>'
    + (f'<enclosure url="{SITE}img/{esc(n["i"][0])}" type="image/jpeg" length="{(root / "img" / n["i"][0]).stat().st_size}"/>' if n['i'] else '')
    + '</item>\n' for n in dated)
(root / 'rss.xml').write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>\n'
    f'<title>Фонд Карпінських: новини</title><link>{SITE}news.html</link>'
    f'<atom:link href="{SITE}rss.xml" rel="self" type="application/rss+xml"/>'
    '<description>Новини благодійного фонду Карпінських зі Стрия</description><language>uk</language>\n'
    + items + '</channel></rss>\n', encoding='utf8', newline='\n')

# KF-059: llms.txt, a short Markdown description of the site for AI assistants
proj_lines = ''.join(f'- [{p["t"]}]({SITE}projects/{slug}.html): {lede(" ".join(p["body"]), 140)}\n' for p, slug in zip(projects, pslugs))
news_lines = ''.join(f'- [{n["t"]}]({SITE}news/{n["u"]}.html)' + (f' ({n["d"]})' if n.get('d') else '') + '\n' for n in NEWS[:10])
extra = ''.join(f'- [{t}]({SITE}{f})\n' for f, t in (('faq.html', 'Питання і відповіді'), ('alumni.html', 'Випускники'),
                                                     ('apply.html', 'Заявка на стипендію'), ('en/', 'The whole site in English'))
                if f in EXTRA_PAGES or f == 'en/')
(root / 'llms.txt').write_text(f"""# Фонд Карпінських

> Благодійна організація «Фонд Карпінських» зі Стрия (Львівська область), працює з 2017 року. Головна програма «Моя перша стипендія» підтримує дев'ятикласників Стрия та Стрийської ОТГ: навчання ораторського мистецтва, англійської, роботи зі штучним інтелектом, фестивалі публічних виступів і стипендія наприкінці курсу. Фонд також підтримує УКУ, військових, лікарні, освітні й культурні проєкти міста.

## Про фонд
- [Головна]({SITE}): місія, програма «Моя перша стипендія», найближча подія
- [Про нас]({SITE}about.html)
- [Підсумки і звіти]({SITE}reports.html)
- [Календар подій]({SITE}events.html)
{extra}
## Проєкти
{proj_lines}
## Новини (останні 10)
{news_lines}
## Як допомогти
- [Долучитися, реквізити для пожертв]({SITE}join.html)

## Контакти
- [Контакти]({SITE}contacts.html): karpinskyy.fund@gmail.com, Стрий
""", encoding='utf8', newline='\n')

# KF-082: the English site is made from the finished Ukrainian pages
import build_en
en = build_en.write()
make_ics(en.kf().get('events', []), root / 'en' / 'ics', SITE + 'en/', 'For: ', ', Stryi')

print(len(pages), 'pages,', len(urls), 'URLs in sitemap')
