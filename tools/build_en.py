"""KF-082: builds the English site in en/ from the Ukrainian pages.

Every page of en/ is the Ukrainian page with its texts replaced from tools/en.json, so the
design, photos and order are always the same. Never edit files in en/ by hand: change the
Ukrainian page or tools/en.json and run  python tools/build_pages.py  (it calls this file).

    python tools/build_en.py          list texts that have no translation yet
    python tools/build_en.py --json   the same as JSON, ready to be filled in and added to en.json

A text without a translation stays Ukrainian on the English page, nothing breaks.
Keys: the text as people see it; links and bold inside a sentence are <0>…</0>, <1>…</1>.
"""
import glob, hashlib, html, json, os, pathlib, re, sys
from urllib.parse import quote, unquote

SITE = 'https://ronyabonya.github.io/charity-fund-site/'
root = pathlib.Path(__file__).resolve().parent.parent
MAIN = ['index.html', 'about.html', 'projects.html', 'news.html', 'gallery.html', 'reports.html', 'join.html',
        'contacts.html', 'events.html', 'privacy.html', 'faq.html', 'alumni.html']
SCRIPTS = ['data.js', 'app.js', 'theme.js', 'share.js', 'assistant/chat.js']  # these have texts, so en/ gets its own copies
CYR = re.compile('[А-Яа-яІіЇїЄєҐґ]')
MON = ['січень', 'лютий', 'березень', 'квітень', 'травень', 'червень', 'липень', 'серпень', 'вересень', 'жовтень', 'листопад', 'грудень']
MON_EN = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
SERVER = [  # answers of assistant/worker.js that people can see
    "Вкажіть ім'я.", "Ім'я задовге: до 100 символів.", 'Перевірте адресу пошти.', 'Оберіть тему.',
    'Напишіть повідомлення, хоча б одне речення.', 'Повідомлення задовге: до 2000 символів.',
    'Забагато повідомлень. Спробуйте за 10 хвилин або напишіть на karpinskyy.fund@gmail.com.', 'Задовге повідомлення.',
    'Не вдалося перевірити, що ви не робот. Оновіть сторінку й спробуйте ще раз.',
    'Не вдалося надіслати. Напишіть, будь ласка, на karpinskyy.fund@gmail.com.', 'Помічник зараз недоступний.',
    'Забагато запитань поспіль. Спробуйте за кілька хвилин.']


def lede(s, n=160):  # the same as in build_pages.py
    s = re.sub(r'\s+', ' ', s).strip()
    if len(s) <= n:
        return s
    return s[:n].rsplit(' ', 1)[0].rstrip(',;:—-') + '…'


class English:
    def __init__(self):
        self.dic = json.loads((root / 'tools/en.json').read_text(encoding='utf8'))
        self.extra = {}      # shortened texts, made from the full ones
        self.missing = {}    # text -> where it was met first
        self.where = ''
        self.data = json.loads(re.sub(r';\s*$', '', (root / 'data.js').read_text(encoding='utf8').strip().replace('window.KF=', '', 1)))
        self.pages = MAIN + sorted(p.relative_to(root).as_posix() for d in ('news', 'projects') for p in (root / d).glob('*.html'))
        self.pageset = set(self.pages)
        for n in self.data['news']:
            self.shorten(n['s'], (160, 300))
            if n['t'] in self.dic:
                self.extra[n['t'][:110]] = self.dic[n['t']][:110]
        js = re.search(r'(?s)const projects=\[(.*?)\n\];', (root / 'app.js').read_text(encoding='utf8')).group(1)
        for b in re.findall(r'(?s)body:\[(.*?)\]\}', js):
            parts = [re.sub(r'\\(.)', r'\1', x) for x in re.findall(r"'((?:\\.|[^'\\])*)'", b)]
            if all(p in self.dic for p in parts):
                self.extra[lede(' '.join(parts))] = lede(' '.join(self.dic[p] for p in parts))

    def shorten(self, s, sizes):
        if s in self.dic:
            for n in sizes:
                self.extra[lede(s, n)] = lede(self.dic[s], n)

    # one text
    def tr(self, s):
        if not CYR.search(s) and not re.fullmatch(r'\s*\d\d\.\d\d\.\d{4}\s*', s):
            return s
        pre, core, post = re.match(r'(?s)^(\s*)(.*?)(\s*)$', s).groups()
        key = re.sub(r'\s+', ' ', core)
        return pre + self.find(key) + post

    def find(self, key):
        for d in (self.dic, self.extra):
            if d.get(key):
                return d[key]
        m = re.fullmatch(r'(\d\d)\.(\d\d)\.(\d{4})', key)
        if m:
            return f'{int(m[1])} {MON_EN[int(m[2]) - 1]} {m[3]}'
        m = re.fullmatch(r'(\w+) (\d{4})', key)
        if m and m[1] in MON:
            return f'{MON_EN[MON.index(m[1])]} {m[2]}'
        for pat, to in ((r'(\d+) фото', r'\1 photos'), (r'Фото (\d+)', r'Photo \1'), (r'(\d+) стипендіат[а-яі]*', r'\1 scholars'),
                        (r'([IVX]+) набір', r'Intake \1')):
            if re.fullmatch(pat, key):
                return re.sub(pat, to, key)
        if ' · ' in key:
            return ' · '.join(self.find(p) if CYR.search(p) else p for p in key.split(' · '))
        if key.endswith(' ·'):
            return self.find(key[:-2]) + ' ·'
        self.missing.setdefault(key, self.where)
        return key

    # addresses: pages stay inside en/, everything else is one folder higher
    def absolute(self, u):
        def one(m):
            path = m.group(1)
            return SITE + ('en/' + path if path == '' or path in self.pageset else path)
        return re.sub(re.escape(SITE) + r'([\w./-]*)', one, u)

    def link(self, u, page):
        if u.startswith(SITE):
            return self.absolute(u)
        if u.startswith('mailto:') and '?subject=' in u:
            a, s = u.split('?subject=', 1)
            return a + '?subject=' + quote(self.tr(unquote(s)), safe='')
        if re.match(r'https://t\.me/share|https://www\.facebook\.com/sharer|viber:', u):
            own = quote(SITE, safe='')
            u = u.replace(own, own + 'en%2F')
            return re.sub(r'(text=)(.*?)(?=%20https|$)', lambda m: m[1] + quote(self.tr(unquote(m[2])), safe=''), u)
        if re.match(r'[a-z]+:|#|/', u):
            return u
        path = re.split(r'[?#]', u)[0]
        name = os.path.normpath(os.path.join(os.path.dirname(page), path)).replace(os.sep, '/')
        if name == '.' or name in self.pageset:
            return u
        if name in SCRIPTS:
            return f'{path}?v={self.versions[name]}'
        return '../' + u

    def tag(self, t, page):
        def attr(m):
            k, v = m.group(1), html.unescape(m.group(2))
            if k in ('href', 'src', 'data-copy'):
                v = self.link(v, page)
            elif k == 'srcset':
                v = ', '.join(self.link(x.strip(), page) for x in v.split(','))
            elif k == 'content' and v.startswith(SITE):
                v = self.absolute(v)
            elif k in ('content', 'alt', 'aria-label', 'title', 'placeholder'):
                v = self.tr(v)
            else:
                return m.group(0)
            return f' {k}="{html.escape(v, quote=True).replace("&#x27;", chr(39))}"'
        return re.sub(r'\s([\w-]+)="([^"]*)"', attr, t)

    def text(self, s):
        return html.escape(self.tr(html.unescape(s)), quote=False)

    # a sentence with links or bold words inside is translated as a whole
    INLINE = re.compile(r'</?(a|strong|em|b|code)\b[^>]*>')

    def run(self, toks, page):
        depth, own, tags, ok = 0, False, 0, True
        for t in toks:
            if t[0] == '<':
                tags += 1
                depth += -1 if t[1] == '/' else 1
                ok = ok and depth >= 0
            elif depth == 0 and re.search(r'\w', t):
                own = True
        if not (ok and depth == 0 and own and tags and CYR.search(''.join(toks))):
            return ''.join(self.tag(t, page) if t[0] == '<' else self.text(t) for t in toks)
        key, opened, stack = '', [], []
        for t in toks:
            if t[0] != '<':
                key += html.unescape(t)
            elif t[1] == '/':
                key += f'</{stack.pop()}>'
            else:
                stack.append(len(opened)); key += f'<{len(opened)}>'
                opened.append(t)
        out = self.tr(key)
        marks = lambda s: sorted(re.findall(r'</?\d+>', s))
        if marks(out) != marks(key):
            raise SystemExit(f'tools/en.json: different <0>…</0> marks in the translation of: {key}')
        out = re.sub(r'&lt;(/?\d+)&gt;', r'<\1>', html.escape(out, quote=False))
        out = re.sub(r'<(\d+)>', lambda m: self.tag(opened[int(m[1])], page), out)
        return re.sub(r'</(\d+)>', lambda m: '</' + re.match(r'<(\w+)', opened[int(m[1])])[1] + '>', out)

    def ld(self, o):
        if isinstance(o, dict):
            return {k: 'en' if k == 'inLanguage' else self.ld(v) for k, v in o.items()}
        if isinstance(o, list):
            return [self.ld(v) for v in o]
        return (self.absolute(o) if o.startswith(SITE) else self.tr(o)) if isinstance(o, str) else o

    def page(self, name):
        self.where = name
        t = (root / name).read_text(encoding='utf8')
        up = '../' * (name.count('/') + 1)
        uk = up + ('' if name == 'index.html' else name)
        t = re.sub(r'<!--.*?-->', '', t, flags=re.S)
        t = re.sub(r'<link rel="alternate" type="application/rss\+xml"[^>]*>\n?', '', t)
        alt = re.findall(r'<link rel="alternate" hreflang="[^>]*>', t)
        t = re.sub(r'(<link rel="alternate" hreflang=")[^>]*>', '<x-alt>', t)
        t = t.replace('<html lang="uk">', '<html lang="en">').replace('content="uk_UA"', 'content="en_GB"')
        t = t.replace('fonts/inter-cyrillic.woff2" as="font"', 'fonts/inter-latin.woff2" as="font"')
        t = t.replace('/img/og.jpg', '/img/og-en.jpg')
        t = re.sub(r'<a class="lang"[^>]*>EN</a>', '<x-lang>', t)
        t = re.sub(r'<li class="m-lang">.*?</li>', '<x-mlang>', t)
        # the fund reads the topic in Ukrainian, so the sent value stays the same
        t = re.sub(r'<option>([^<]+)</option>', r'<option value="@@\1@@">\1</option>', t)
        if name == 'join.html':  # bank transfers need the exact Ukrainian name
            t = t.replace('<dd>Благодійна організація «Фонд Карпінських»</dd>', '<dd><x-uk></x-uk> (Karpinskyy Foundation charity)</dd>')
        out, run = [], []

        def flush():
            if run:
                out.append(self.run(run, name)); run.clear()
        for tok in re.findall(r'(?s)<script.*?</script>|<style.*?</style>|<[^>]+>|[^<]+', t):
            if tok[0] != '<' or self.INLINE.fullmatch(tok):
                run.append(tok); continue
            flush()
            if tok.startswith('<script type="application/ld+json"'):
                a, body, z = re.match(r'(?s)(<script[^>]*>)(.*)(</script>)', tok).groups()
                out.append(a + json.dumps(self.ld(json.loads(body)), ensure_ascii=False).replace('</', '<\\/') + z)
            elif tok.startswith('<style'):
                out.append(re.sub(r'url\((?!data:|https?:|/)', 'url(../', tok))
            else:
                out.append(self.tag(tok, name))
        flush()
        t = ''.join(out)
        t = re.sub(r'value="@@(.*?)@@"', r'value="\1"', t)
        for a in alt:
            t = t.replace('<x-alt>', a, 1)
        t = t.replace('<x-uk></x-uk>', 'Благодійна організація «Фонд Карпінських»')
        return (t.replace('<x-lang>', f'<a class="lang" href="{uk}" hreflang="uk" lang="uk" aria-label="Українська версія">UA</a>')
                 .replace('<x-mlang>', f'<li class="m-lang"><a href="{uk}" hreflang="uk" lang="uk">Українська</a></li>'))

    # scripts: texts inside quotes and templates
    def script(self, name):
        self.where = name
        if name == 'data.js':
            return 'window.KF=' + json.dumps(self.kf(), ensure_ascii=False, separators=(',', ':')) + ';\n'
        t = (root / name).read_text(encoding='utf8')
        for a, b in PATCHES.get(name, []):
            if a not in t:
                raise SystemExit(f'tools/build_en.py: {name} has changed, update PATCHES: {a}')
            t = t.replace(a, b)
        t = re.sub(r'(?m)^\s*//.*\n', '', t)
        t = re.sub(r'(?m);\s*//.*$', ';', t)
        say = lambda s: self.tr(s).replace("'", '’')
        t = re.sub(r'"([^"\n<>{}$]*\'[^"\n<>{}$]*)"', lambda m: f'"{say(m[1])}"' if CYR.search(m[1]) else m[0], t)
        t = re.sub(r"(?:\\'|[^'\"`<>{}$\n])+", lambda m: say(m[0].replace("\\'", "'")) if CYR.search(m[0]) else m[0], t)
        t = re.sub(r'@@U([0-9a-f ]+)@@', lambda m: ''.join(chr(int(x, 16)) for x in m[1].split()), t)
        if '@@SERVER@@' in t:
            t = t.replace('@@SERVER@@', json.dumps({k: self.tr(k) for k in SERVER}, ensure_ascii=False))
        return '// Made by tools/build_en.py from ' + name + ', do not edit here.\n' + t

    def kf(self):
        d = json.loads(json.dumps(self.data))
        d['base'] = '../' + d['base']
        for n in d['news']:
            n.update({k: self.tr(n[k]) for k in ('t', 's', 'g')})
        for a in d['albums']:
            a['t'] = self.tr(a['t'])
        for e in d.get('events', []):
            e.update({k: self.tr(e[k]) for k in ('title', 'place', 'audience', 'text', 'src') if e.get(k)})
        for b in d.get('birthdays', []):
            b['n'] = self.tr(b['n'])
        for r in d.get('reviews', []):
            r.update(n=self.tr(r['n']), r=self.tr(r['r']), t=[self.tr(x) for x in r['t']])
        return d

    def build(self):
        files, self.versions = {}, {}
        for s in SCRIPTS:
            files[s] = self.script(s)
            self.versions[s] = hashlib.sha256(files[s].encode('utf8')).hexdigest()[:8]
        for p in self.pages:
            files[p] = self.page(p)
        return files

    def untranslated(self):
        """(texts of the site itself, texts of news and events added later from data.js)"""
        own = json.dumps(self.data, ensure_ascii=False)
        data = {k for k in self.missing if json.dumps(k.rstrip('…'), ensure_ascii=False)[1:-1] in own}
        return sorted(set(self.missing) - data), sorted(data)


def keep(s):
    """Text that must stay as it is in the English script."""
    return '@@U' + ' '.join(format(ord(c), 'x') for c in s) + '@@'


ERR = "\nconst KF_ERR=@@SERVER@@;const KF_SRV=m=>m&&(KF_ERR[m]||'Something went wrong. Please try again.');"
PATCHES = {
    'app.js': [
        ('(()=>{\nconst KF=', '(()=>{' + ERR + '\nconst KF='),
        ('${m[3]}.${m[2]}.${m[1]}', '${+m[3]} ${MON[+m[2]-1]} ${m[1]}'),
        ('А-ЯІЇЄҐA-Zа-яіїєґ]|вул|ім|св|ст|пр|просп|обл|р|рр|с|см|тис|грн|див|т\\.\\s?д|т\\.\\s?п', 'A-Z]|Fr|St|Mr|Mrs|Dr|No'),
        ("topic.value='Інше'", "topic.value='" + keep('Інше') + "'"),
        ("toLocaleString('uk-UA')", "toLocaleString('en-GB')"),
        ('new Error(d.error||', 'new Error(KF_SRV(d.error)||'),
    ],
    'assistant/chat.js': [
        ('(() => {\n', '(() => {' + ERR + '\n'),
        ('new Error(e.error || ', 'new Error(KF_SRV(e.error) || '),
        ('/[а-яіїє]/i.test(e.message)', 'Object.values(KF_ERR).includes(e.message)'),
        ("'assistant/chat.css", "'../assistant/chat.css"),
    ],
}


def write():
    en = English()
    files = en.build()
    out = root / 'en'
    for old in out.rglob('*'):
        if old.suffix in ('.html', '.js') and old.relative_to(out).as_posix() not in files:
            old.unlink()
    for name, t in files.items():
        f = out / name
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(t, encoding='utf8', newline='\n')
    site, data = en.untranslated()
    print(len(en.pages), 'English pages; without translation:', len(site), 'site texts,', len(data), 'news and event texts')
    return en


if __name__ == '__main__':
    en = English()
    en.build()
    site, data = en.untranslated()
    if '--json' in sys.argv:
        print(json.dumps({k: '' for k in site + data}, ensure_ascii=False, indent=1))
    else:
        for k in site + data:
            print(f'[{en.missing[k]}] {k}')
        print(len(site), 'site texts,', len(data), 'news and event texts')
