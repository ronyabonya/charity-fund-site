"""Builds assistant/knowledge.txt from index.html and data.js.

The AI assistant's Cloudflare Worker downloads this file from the live site,
so after any content change on the site run:  python assistant/build_knowledge.py
"""
import json, re, html, pathlib

root = pathlib.Path(__file__).resolve().parent.parent
# the site's pages, home first; sections are found by id in any of them
PAGES = ['index.html', 'about.html', 'projects.html', 'news.html', 'gallery.html', 'reports.html', 'join.html', 'contacts.html', 'events.html', 'faq.html', 'alumni.html']
page = '\n'.join((root / f).read_text(encoding='utf8') for f in PAGES)
appjs = (root / 'app.js').read_text(encoding='utf8')  # the projects live in the main script
raw = (root / 'data.js').read_text(encoding='utf8').strip()
data = json.loads(re.sub(r';\s*$', '', raw.replace('window.KF=', '', 1)))

def text(fragment):
    fragment = re.sub(r'(?is)<(script|style|svg)\b.*?</\1>', ' ', fragment)
    fragment = re.sub(r'(?i)<br\s*/?>|</(p|div|li|h\d|dd|dt)>', '\n', fragment)
    fragment = html.unescape(re.sub(r'<[^>]+>', ' ', fragment))
    lines = (re.sub(r'[ \t]+', ' ', l).strip() for l in fragment.split('\n'))
    return '\n'.join(l for l in lines if l and l not in ('↗', '›'))

out = ['# Сайт Фонду Карпінських (Стрий): усе, що на ньому є', '']

for sid, name in [('hero', 'Головний екран'), ('mission', 'Місія'), ('about', 'Про нас'),
                  ('scholarship', 'Програма «Моя перша стипендія»'), ('reviews', 'Відгуки стипендіатів'), ('reports', 'Звіти'),
                  ('join', 'Як долучитися'), ('contacts', 'Контакти'), ('faq', 'Питання і відповіді (сторінка faq.html)'), ('alumni', 'Випускники (сторінка alumni.html)'), ('stories', 'Історії випускників'), ('meet', 'Зустріч випускників')]:
    m = re.search(r'(?is)<section[^>]*id="%s".*?</section>' % sid, page)
    if m:
        out += ['## %s (розділ #%s)' % (name, sid), text(m.group(0)), '']

js = re.search(r'(?s)const projects=\[(.*?)\n\];', appjs).group(1)
JS_STR = r"'((?:\\.|[^'\\])*)'"   # a single-quoted JS string with \' escapes
def jstr(s): return re.sub(r"\\(.)", r"\1", s)
out.append('## Проєкти (кожен відкривається за адресою #project-N)')
for i, block in enumerate(re.findall(r"(?s)\{c:.*?body:\[.*?\]\}", js)):
    t = jstr(re.search(r"\bt:" + JS_STR, block).group(1))
    body = [jstr(b) for b in re.findall(JS_STR, re.search(r"(?s)body:\[(.*)\]", block).group(1))]
    out.append('### #project-%d · %s\n%s' % (i, t, '\n'.join(body)))
out.append('')

out.append('## Новини (кожна відкривається за адресою #news-N; від новіших до старіших)')
for i, n in enumerate(data['news']):
    out.append('### #news-%d · %s · тема: %s · дата: %s\n%s' % (i, n['t'], n.get('g', ''), n.get('d', 'невідома'), n.get('s', '')))
out.append('')

out.append('## Календар подій фонду (сторінка events.html)')
for e in (x for x in data.get('events', []) if x.get('kind') != 'city'):
    out.append('- %s%s · %s · %s · для кого: %s. %s' % (e['d'], ', ' + e['time'] if e.get('time') else '', e['title'], e.get('place', ''), e.get('audience', ''), e.get('text', '')))
out.append('')
city = [x for x in data.get('events', []) if x.get('kind') == 'city']
if city:
    out.append('## Події міста Стрия, які організовує не фонд (сторінка events.html)')
    for e in city:
        out.append('- %s%s · %s · %s. %s Джерело: %s' % (e['d'], ', ' + e['time'] if e.get('time') else ' (час не вказано)', e['title'], e.get('place', ''), e.get('text', ''), e.get('src', '')))
    out.append('')

out.append('## Фотоальбоми галереї (кожен відкривається за адресою #album-N)')
for i, a in enumerate(data['albums']):
    out.append('- #album-%d · %s · %s · фото: %d' % (i, a['t'], a.get('d', ''), len(a['p'])))
out.append('')
out.append('Instagram: https://www.instagram.com/karpinskyy.foundation/')
out.append('Facebook: https://www.facebook.com/karpinskyy.foundation/')

dest = root / 'assistant' / 'knowledge.txt'
dest.write_text('\n'.join(out) + '\n', encoding='utf8', newline='\n')
print(dest, dest.stat().st_size, 'bytes')
