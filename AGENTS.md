# Правила для тих, хто змінює сайт

Ці правила для людей і для AI-агентів (Claude Code, Codex та інших), які працюють із цим репозиторієм.

## Головне правило: кожна зміна сайту оновлює беклог

Беклог — це `backlog.json`, а подивитися його можна на сторінці [`backlog.html`](https://ronyabonya.github.io/charity-fund-site/backlog.html).

Після кожної зміни сайту в тому самому коміті:

1. Знайди в `backlog.json` пункт, якого стосується зміна (`KF-0NN`), і онови його:
   - `status`: `todo` (треба зробити), `in_progress` (в роботі або чекає на когось), `done` (зроблено);
   - `description`: допиши одним-двома реченнями, що зроблено і що лишилося, з датою.
2. Якщо зміна не стосується жодного пункту, додай новий з наступним номером: `id`, `title`, `category`, `priority` (`urgent`, `important`, `improve`, `idea`), `status`, `description`, `why`, `steps`.
3. Онови `updated` (дата у форматі `2026-12-13`) і додай рядок у `log` за сьогодні: коротко, що зроблено.
4. Запиши зміну в `CHANGELOG.md`.
5. Запусти `python tools/check_site.py`: він перевіряє і сайт, і `backlog.json`. Має бути `NO ISSUES`.

Не видаляй пункти з беклогу: виконані лишаються зі статусом `done`.

## Інші правила

- Новини, альбоми й проєкти живуть у `data.js`. Після їх зміни запусти `python tools/build_pages.py`, `python tools/make_og.py` (прев'ю для соцмереж, потрібен Pillow), ще раз `python tools/build_pages.py` і `python assistant/build_knowledge.py` і закоміть результат: CI перевіряє, що вони актуальні.
- Новини з Instagram приходять pull request'ом від GitHub Action «News from Instagram» (`tools/instagram_import.py`). Перед Merge перевір текст, рубрику й фото дітей.
- Новини й події можна змінювати без коду на сторінці `admin.html` (токен GitHub). Її коміти починаються з «Адмінка:», а `.github/workflows/admin-build.yml` сам перебудовує сторінки, версії, беклог і CHANGELOG.
- Англійські сторінки в `en/` не редагуй руками: їх робить `tools/build_en.py` (його запускає `tools/build_pages.py`) з українських сторінок. Після будь-якої зміни тексту на сайті, у `data.js` чи в `app.js` додай переклад у `tools/en.json` (`python tools/build_en.py` показує, чого бракує) і запусти `python tools/build_pages.py`.
- На сторінках діє CSP: жодних вбудованих `<script>` і `onclick`, скрипти лише окремими файлами.
- При зміні `data.js`, `app.js`, `style.css`, `theme.js` чи `assistant/chat.js` збільш номер версії (`?v=N`) у підключенні на всіх сторінках.
- Ключі й секрети ніколи не потрапляють у репозиторій: вони лише в налаштуваннях воркера в Cloudflare.
- Тексти сайту українською, без канцеляризмів.
