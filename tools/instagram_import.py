"""KF-045: turns new Instagram posts of the fund into site news.

Run by .github/workflows/instagram.yml once a day. It never publishes on its own:
the workflow opens a pull request, and someone from the fund checks the text and
photos (especially photos of children, KF-001) before pressing Merge.

Needs the secret IG_TOKEN: a long-lived token of the Instagram API with Instagram
Login for the professional account @karpinskyy.foundation (valid 60 days).
Only posts newer than "since" in tools/instagram_state.json are taken; older
ones were already added by hand.

Local run:  IG_TOKEN=... python tools/instagram_import.py
"""
import datetime, io, json, os, pathlib, re, sys, urllib.parse, urllib.request

from PIL import Image, ImageOps

root = pathlib.Path(__file__).resolve().parent.parent
STATE = root / 'tools' / 'instagram_state.json'
API = 'https://graph.instagram.com/v23.0/me/media'
FIELDS = 'id,caption,media_type,media_url,thumbnail_url,permalink,timestamp,children{media_type,media_url,thumbnail_url}'
MAX_PHOTOS = 12
DEFAULT_TAG = 'Стипендія'  # the reviewer changes it in the pull request if needed


def get(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return r.read()


def clean(caption):
    """Caption without hashtags, @mentions and emoji, as one paragraph like the other news."""
    s = re.sub(r'(^|\s)#\S+', ' ', caption)
    s = re.sub(r'@([\w.]+)', '', s)
    s = re.sub('[\U0001F000-\U0001FAFF☀-➿️‍]', '', s)
    s = re.sub(r'\s*\n\s*', ' ', s)
    return re.sub(r'\s{2,}', ' ', s).strip()


def title_of(text):
    first = re.split(r'(?<=[.!?…])\s', text, 1)[0].strip()
    if len(first) > 90:
        first = first[:90].rsplit(' ', 1)[0].rstrip(',;:—-') + '…'
    return first


def shift_project_news(appjs, by):
    """New news go first, so every news index of the projects moves by `by`."""
    appjs = re.sub(r'\bnw:(\d+)', lambda m: f'nw:{int(m.group(1)) + by}', appjs)
    return re.sub(r'news:\[([\d,\s]*)\]',
                  lambda m: 'news:[' + ','.join(str(int(x) + by) for x in m.group(1).split(',') if x.strip()) + ']',
                  appjs)


def bump_versions(names):
    for f in list(root.glob('*.html')):
        t = f.read_text(encoding='utf8')
        t2 = t
        for n in names:
            t2 = re.sub(r'(%s\?v=)(\d+)' % re.escape(n), lambda m: m.group(1) + str(int(m.group(2)) + 1), t2)
        if t2 != t:
            f.write_text(t2, encoding='utf8', newline='\n')


def main():
    token = os.environ.get('IG_TOKEN', '').strip()
    if not token:
        print('IG_TOKEN is not set: nothing to do')
        return
    state = json.loads(STATE.read_text(encoding='utf8'))
    since = state['since']
    url = API + '?' + urllib.parse.urlencode({'fields': FIELDS, 'limit': 25, 'access_token': token})
    try:
        posts = json.loads(get(url))['data']
    except urllib.error.HTTPError as e:
        body = e.read().decode('utf8', 'replace')
        if '"code":190' in body:
            sys.exit('::error::Instagram token expired: make a new one and update the IG_TOKEN secret')
        sys.exit(f'::error::Instagram API error {e.code}: {body[:300]}')

    fresh = sorted((p for p in posts if p['timestamp'] > since and p.get('caption')), key=lambda p: p['timestamp'])
    if not fresh:
        print('no new posts since', since)
        return

    data_path = root / 'data.js'
    data = json.loads(re.sub(r';\s*$', '', data_path.read_text(encoding='utf8').strip().replace('window.KF=', '', 1)))
    added = []
    for p in fresh:
        items = p.get('children', {}).get('data') or [p]
        urls = [c.get('media_url') if c.get('media_type') != 'VIDEO' else c.get('thumbnail_url') for c in items]
        urls = [u for u in urls if u][:MAX_PHOTOS]
        day = p['timestamp'][:10]
        folder = root / 'img' / day[:4] / day[5:7]
        folder.mkdir(parents=True, exist_ok=True)
        rels = []
        for k, u in enumerate(urls, 1):
            im = ImageOps.exif_transpose(Image.open(io.BytesIO(get(u)))).convert('RGB')
            if im.width < 600:  # video covers are tiny and full of text
                continue
            h = round(im.height * 768 / im.width)
            rel = f'{day[:4]}/{day[5:7]}/ig-{p["id"]}-{k:02d}-768x{h}.jpg'
            im.resize((768, h), Image.LANCZOS).save(root / 'img' / rel, 'JPEG', quality=80, optimize=True, progressive=True)
            rels.append(rel)
        if not rels:
            print('skip (no photos):', p['permalink'])
            continue
        text = clean(p['caption'])
        first_line = clean(next((l for l in p['caption'].split('\n') if clean(l)), text))
        added.append({'g': DEFAULT_TAG, 't': title_of(first_line), 'd': day, 's': text, 'i': rels, 'ig': p['permalink']})

    state['since'] = fresh[-1]['timestamp']
    STATE.write_text(json.dumps(state, indent=1) + '\n', encoding='utf8', newline='\n')
    if not added:
        return

    added.reverse()  # newest first, like the rest of the news
    data['news'] = added + data['news']
    data_path.write_text('window.KF=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n',
                         encoding='utf8', newline='\n')
    appjs = root / 'app.js'
    appjs.write_text(shift_project_news(appjs.read_text(encoding='utf8'), len(added)), encoding='utf8', newline='\n')
    bump_versions(['data.js', 'app.js'])

    today = datetime.date.today().isoformat()
    titles = '; '.join(f'«{n["t"]}»' for n in added)
    bl_path = root / 'backlog.json'
    bl = json.loads(bl_path.read_text(encoding='utf8'))
    bl['updated'] = today
    line = f'Нові новини з Instagram ({len(added)}): {titles} (KF-045).'
    if bl['log'] and bl['log'][0]['date'] == today:
        bl['log'][0]['items'].append(line)
    else:
        bl['log'].insert(0, {'date': today, 'items': [line]})
    bl_path.write_text(json.dumps(bl, ensure_ascii=False, indent=1) + '\n', encoding='utf8', newline='\n')
    ch = root / 'CHANGELOG.md'
    head = '## Зміни та доповнення\n\n'
    entry = f'### {today}: новини з Instagram (KF-045)\n\n' + ''.join(f'- {n["d"]}: {n["t"]} ({n["ig"]})\n' for n in added) + '\n'
    ch.write_text(ch.read_text(encoding='utf8').replace(head, head + entry, 1), encoding='utf8', newline='\n')

    out = os.environ.get('GITHUB_OUTPUT')
    if out:
        with open(out, 'a', encoding='utf8') as f:
            f.write(f'added={len(added)}\ntitles={titles}\n')
    print('added', len(added), titles)


if __name__ == '__main__':
    main()
