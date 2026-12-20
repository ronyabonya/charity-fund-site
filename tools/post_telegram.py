"""KF-044: posts new site news to the fund's Telegram channel.

Run by .github/workflows/telegram.yml. Needs repository secrets TELEGRAM_BOT_TOKEN
(from @BotFather; the bot is an admin of the channel) and TELEGRAM_CHAT_ID
(@channel_name or a numeric id). Without them it does nothing.

A news item is posted once: its slug goes into tools/telegram_posted.json.
It is posted only when its page is already live on GitHub Pages, so the link
and the photo work. Usage: python tools/post_telegram.py [--dry-run]
"""
import json, os, pathlib, re, sys, urllib.parse, urllib.request

root = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://ronyabonya.github.io/charity-fund-site/'
STATE = root / 'tools' / 'telegram_posted.json'
MAX_PER_RUN = 3  # a burst of old news must not flood the channel

dry = '--dry-run' in sys.argv
token, chat = os.environ.get('TELEGRAM_BOT_TOKEN', ''), os.environ.get('TELEGRAM_CHAT_ID', '')
if not dry and not (token and chat):
    print('TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID is not set: nothing to do')
    sys.exit(0)

raw = (root / 'data.js').read_text(encoding='utf8').strip()
news = json.loads(re.sub(r';\s*$', '', raw.replace('window.KF=', '', 1)))['news']
posted = set(json.loads(STATE.read_text(encoding='utf8'))['posted']) if STATE.exists() else None
if posted is None:
    # first run: everything already on the site counts as posted
    STATE.write_text(json.dumps({'posted': sorted(n['u'] for n in news)}, ensure_ascii=False, indent=1) + '\n', encoding='utf8')
    print('state created, nothing posted')
    sys.exit(0)


def live(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, method='HEAD'), timeout=20) as r:
            return r.status == 200
    except Exception:
        return False


def first_sentence(s, limit=300):
    m = re.match(r'(.+?[.!?»])(\s|$)', s)
    t = m.group(1) if m else s
    return t if len(t) <= limit else t[:limit].rsplit(' ', 1)[0] + '…'


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def call(method, params):
    data = urllib.parse.urlencode(params).encode()
    with urllib.request.urlopen(f'https://api.telegram.org/bot{token}/{method}', data, timeout=30) as r:
        res = json.load(r)
    if not res.get('ok'):
        raise RuntimeError(res.get('description', 'Telegram error'))


new = [n for n in reversed(news) if n['u'] not in posted]  # oldest first
done = 0
for n in new:
    if done >= MAX_PER_RUN:
        break
    url = SITE + f'news/{n["u"]}.html'
    if not live(url):
        print('not live yet:', url)
        continue
    caption = f'<b>{esc(n["t"])}</b>\n\n{esc(first_sentence(n["s"]))}\n\n<a href="{url}">Читати на сайті фонду</a>'
    photo = SITE + 'img/' + n['i'][0] if n.get('i') else ''
    if dry:
        print('would post:', n['t'], '|', photo)
    else:
        if photo and live(photo):
            call('sendPhoto', {'chat_id': chat, 'photo': photo, 'caption': caption, 'parse_mode': 'HTML'})
        else:
            call('sendMessage', {'chat_id': chat, 'text': caption, 'parse_mode': 'HTML'})
        print('posted:', n['t'])
    posted.add(n['u'])
    done += 1

if not dry:
    STATE.write_text(json.dumps({'posted': sorted(posted)}, ensure_ascii=False, indent=1) + '\n', encoding='utf8')
