"""KF-023: run by .github/workflows/admin-build.yml after a commit from the admin panel.

Bumps ?v= of data.js (and app.js when the admin panel moved project news numbers)
on every page and writes the change into backlog.json and CHANGELOG.md, as AGENTS.md asks.
Usage: python tools/admin_after.py "Адмінка: нова новина «…»"
"""
import datetime, json, pathlib, re, subprocess, sys

root = pathlib.Path(__file__).resolve().parent.parent
msg = sys.argv[1].strip() if len(sys.argv) > 1 else 'Адмінка: зміни'
what = msg.split(':', 1)[1].strip() if ':' in msg else msg

changed = subprocess.run(['git', 'diff', '--name-only', 'HEAD~1', 'HEAD'], capture_output=True, text=True, cwd=root).stdout.split()
names = ['data.js'] + (['app.js'] if 'app.js' in changed else [])
for f in root.glob('*.html'):
    t = f.read_text(encoding='utf8')
    t2 = t
    for n in names:
        t2 = re.sub(r'(%s\?v=)(\d+)' % re.escape(n), lambda m: m.group(1) + str(int(m.group(2)) + 1), t2)
    if t2 != t:
        f.write_text(t2, encoding='utf8', newline='\n')

today = datetime.date.today().isoformat()
bl_path = root / 'backlog.json'
bl = json.loads(bl_path.read_text(encoding='utf8'))
bl['updated'] = today
line = f'Через адмінку: {what} (KF-023).'
if bl['log'] and bl['log'][0]['date'] == today:
    bl['log'][0]['items'].append(line)
else:
    bl['log'].insert(0, {'date': today, 'items': [line]})
bl_path.write_text(json.dumps(bl, ensure_ascii=False, indent=1) + '\n', encoding='utf8', newline='\n')

ch = root / 'CHANGELOG.md'
head = '## Зміни та доповнення\n\n'
ch.write_text(ch.read_text(encoding='utf8').replace(head, head + f'### {today}: зміни через адмінку (KF-023)\n\n- {what}\n\n', 1),
              encoding='utf8', newline='\n')
print('bumped', names, '|', line)
