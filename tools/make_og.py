"""Makes 1200x630 preview pictures for sharing news in Telegram, Viber and Facebook (KF-061).

For every news item with photos it crops the first photo to 1200x630 and saves it as
img/og/news/<slug>.jpg. tools/build_pages.py uses that file for og:image when it exists.

Needs Pillow (pip install pillow), so it runs on your computer, not in CI.
Run after adding news, before tools/build_pages.py:
    python tools/make_og.py
Existing files are kept; delete one to make it again.
"""
import json, pathlib, re

from PIL import Image, ImageOps

W, H = 1200, 630
root = pathlib.Path(__file__).resolve().parent.parent
data = json.loads(re.sub(r';\s*$', '', (root / 'data.js').read_text(encoding='utf8').strip().replace('window.KF=', '', 1)))
out = root / 'img' / 'og' / 'news'
out.mkdir(parents=True, exist_ok=True)

made = 0
for n in data['news']:
    if not n.get('i') or not n.get('u'):
        continue
    dst = out / f"{n['u']}.jpg"
    if dst.exists():
        continue
    im = ImageOps.exif_transpose(Image.open(root / 'img' / n['i'][0])).convert('RGB')
    # tall photos: keep the upper part, where faces usually are
    im = ImageOps.fit(im, (W, H), Image.LANCZOS, centering=(0.5, 0.35))
    im.save(dst, 'JPEG', quality=80, optimize=True, progressive=True)
    made += 1
print(f'made {made} preview pictures in img/og/news')
