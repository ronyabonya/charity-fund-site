"""Makes 1200x630 preview pictures for sharing news in Telegram, Viber and Facebook (KF-061).

For every news item with photos it crops the first photo to 1200x630 and saves it as
img/og/news/<slug>.jpg; projects get img/og/projects/<slug>.jpg the same way. tools/build_pages.py uses that file for og:image when it exists.

Needs Pillow (pip install pillow), so it runs on your computer, not in CI.
Run after tools/build_pages.py (it gives new news their addresses), then build again:
    python tools/build_pages.py
    python tools/make_og.py
    python tools/build_pages.py
sources.json remembers which photo each preview was made from: when the cover of a
news item changes, its preview is made again (KF-079).
"""
import html, json, pathlib, re

from PIL import Image, ImageOps

W, H = 1200, 630
root = pathlib.Path(__file__).resolve().parent.parent
data = json.loads(re.sub(r';\s*$', '', (root / 'data.js').read_text(encoding='utf8').strip().replace('window.KF=', '', 1)))
out = root / 'img' / 'og' / 'news'
out.mkdir(parents=True, exist_ok=True)

src_path = out / 'sources.json'
sources = json.loads(src_path.read_text(encoding='utf8')) if src_path.exists() else {}
made = 0
# (key in sources.json, preview file, photo): news covers, then project covers from the built pages
jobs = [(n['u'], out / f"{n['u']}.jpg", n['i'][0]) for n in data['news'] if n.get('i') and n.get('u')]
pout = root / 'img' / 'og' / 'projects'
pout.mkdir(parents=True, exist_ok=True)
for page in sorted((root / 'projects').glob('*.html')):
    m = re.search(r'<img class="hero" src="\.\./img/([^"]+)"', page.read_text(encoding='utf8'))
    if m:
        jobs.append((f'projects/{page.stem}', pout / f'{page.stem}.jpg', html.unescape(m.group(1))))
for key, dst, photo in jobs:
    if dst.exists() and sources.get(key, photo) == photo:
        sources[key] = photo
        continue
    im = ImageOps.exif_transpose(Image.open(root / 'img' / photo)).convert('RGB')
    # tall photos: keep the upper part, where faces usually are
    top = 0.1 if key.startswith('projects/') and im.height >= im.width else 0.35
    im = ImageOps.fit(im, (W, H), Image.LANCZOS, centering=(0.5, top))
    im.save(dst, 'JPEG', quality=80, optimize=True, progressive=True)
    sources[key] = photo
    made += 1
live = {key for key, _, _ in jobs}
sources = {k: v for k, v in sorted(sources.items()) if k in live}
src_path.write_text(json.dumps(sources, ensure_ascii=False, indent=1) + '\n', encoding='utf8', newline='\n')
print(f'made {made} preview pictures in img/og')
