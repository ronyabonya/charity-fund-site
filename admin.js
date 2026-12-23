// KF-023: admin panel. Edits news and events in data.js through the GitHub API and
// publishes everything as one commit "Адмінка: …". The workflow admin-build.yml then
// rebuilds news pages, previews and the assistant's knowledge (like tools/*.py by hand).
// The token stays in this browser (sessionStorage) until the tab is closed (KF-075).
(() => {
'use strict';
const REPO = 'ronyabonya/charity-fund-site', BRANCH = 'main', API = 'https://api.github.com/repos/' + REPO;
const $ = id => document.getElementById(id);
localStorage.removeItem('kfAdminToken');  // older versions could keep the token here forever
let token = sessionStorage.getItem('kfAdminToken') || '';
let base = null;          // {sha, dataText, appText, KF}
let news = [], events = [];
let uploads = new Map();  // 'YYYY/MM/name.jpg' -> {b64, url}
let changes = [];         // human-readable list for the commit message

// ---------- GitHub API ----------
async function gh(path, opt = {}) {
  const r = await fetch(path.startsWith('http') ? path : API + path, {
    ...opt,
    headers: {Authorization: 'Bearer ' + token, Accept: opt.raw ? 'application/vnd.github.raw+json' : 'application/vnd.github+json',
              'X-GitHub-Api-Version': '2022-11-28', ...(opt.body ? {'Content-Type': 'application/json'} : {})}
  });
  if (!r.ok) {
    const t = await r.text().catch(() => '');
    const e = new Error(r.status + ' ' + t.slice(0, 200)); e.status = r.status; throw e;
  }
  return opt.raw ? r.text() : r.json();
}
const utf8b64 = s => bytesB64(new TextEncoder().encode(s));
function bytesB64(bytes) {
  let s = '';
  for (let i = 0; i < bytes.length; i += 0x8000) s += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
  return btoa(s);
}

// what went wrong, in words the fund understands
function why(err) {
  if (err.status === 403) return 'токен може лише читати сайт. На сторінці токена в GitHub виберіть Only select repositories → charity-fund-site і дозвіл Contents: Read and write, натисніть Update';
  if (err.status === 401) return 'токен закінчився або його видалили. Скопіюйте свої тексти, створіть новий токен і ввійдіть ще раз';
  if (err instanceof TypeError) return 'немає зв\'язку з GitHub. Перевірте інтернет';
  return err.message;
}

async function fetchBase(sha) {
  const [dataText, appText] = await Promise.all([
    gh('/contents/data.js?ref=' + sha, {raw: true}), gh('/contents/app.js?ref=' + sha, {raw: true})]);
  const KF = JSON.parse(dataText.trim().replace(/^window\.KF=/, '').replace(/;\s*$/, ''));
  return {sha, dataText, appText, KF};
}
// The rebuild after each publish adds its own commit, and other pages of the site may change too.
// If nobody touched news, events or the form link, move the unpublished edits onto the new version.
const essence = KF => JSON.stringify([KF.news.map(({u, ...n}) => n), (KF.events || []).map(({ics, ...e}) => e), KF.apply || '']);
async function rebase(sha) {
  const next = await fetchBase(sha);
  if (essence(next.KF) !== essence(base.KF)) return false;
  for (const n of news) if (n._orig !== null && next.KF.news[n._orig].u) n.u = next.KF.news[n._orig].u;
  base = next;
  return true;
}

async function load() {
  const ref = await gh('/git/ref/heads/' + BRANCH);
  base = await fetchBase(ref.object.sha);
  const KF = base.KF;
  news = KF.news.map((n, k) => ({...n, i: [...n.i], _orig: k}));
  events = (KF.events || []).map(e => ({...e}));
  uploads = new Map(); changes = [];
  $('applyUrl').value = KF.apply || '';
  render();
}

// ---------- sign in ----------
$('loginForm').addEventListener('submit', async e => {
  e.preventDefault();
  token = $('token').value.trim();
  $('loginMsg').className = 'msg'; $('loginMsg').textContent = 'Перевіряємо…';
  try {
    const repo = await gh('');
    if (!repo.permissions || !repo.permissions.push) throw new Error('no push');
    // the repository is public, so any token can read it: check writing too (an unused blob changes nothing on the site)
    try { await gh('/git/blobs', {method: 'POST', body: JSON.stringify({content: 'admin sign-in check', encoding: 'utf-8'})}); }
    catch (e2) { throw e2.status === 403 || e2.status === 404 ? new Error('no push') : e2; }
    sessionStorage.setItem('kfAdminToken', token);
    await start();
  } catch (err) {
    token = '';
    $('loginMsg').className = 'msg err';
    $('loginMsg').textContent = err.message === 'no push'
      ? 'Токен може лише читати сайт. На сторінці токена в GitHub виберіть Only select repositories → charity-fund-site і дозвіл Contents: Read and write, натисніть Update і ввійдіть ще раз.'
      : 'Не вдалося увійти. Перевірте токен (він міг закінчитися) і спробуйте ще раз.';
  }
});
$('logout').addEventListener('click', () => {
  if (changes.length && !confirm('Є неопубліковані зміни. Вийти без збереження?')) return;
  sessionStorage.removeItem('kfAdminToken'); location.reload();
});
async function start() {
  $('login').hidden = true; $('app').hidden = false; $('logout').hidden = false;
  try { await load(); } catch (err) { say('Не вдалося завантажити дані сайту: ' + why(err) + '.', 'err'); }
}

// ---------- rendering ----------
const el = (tag, props = {}, ...kids) => { const n = Object.assign(document.createElement(tag), props); n.append(...kids); return n; };
const fmt = d => d ? d.split('-').reverse().join('.') : 'без дати';
const imgSrc = p => uploads.has(p) ? uploads.get(p).url : 'img/' + p;

function render() {
  $('newsList').replaceChildren(...news.map((n, k) => {
    const pic = n.i[0] ? el('img', {src: imgSrc(n.i[0]), alt: '', loading: 'lazy'}) : el('img', {alt: ''});
    return el('li', {className: n._dirty ? 'changed' : ''}, pic,
      el('span', {className: 'tx'}, el('b', {textContent: n.t}), el('small', {textContent: `${n.g} · ${fmt(n.d)} · фото: ${n.i.length}`})),
      el('span', {className: 'btns'},
        el('button', {type: 'button', className: 'small ghost', textContent: 'Змінити', onclick: () => editNews(k)}),
        el('button', {type: 'button', className: 'small danger', textContent: 'Видалити', onclick: () => delNews(k)})));
  }));
  const ev = events.map((e, k) => ({e, k})).sort((a, b) => a.e.d.localeCompare(b.e.d));
  $('eventList').replaceChildren(...ev.map(({e, k}) => el('li', {className: e._dirty ? 'changed' : ''},
    el('span', {className: 'tx'}, el('b', {textContent: e.title}), el('small', {textContent: [e.kind === 'city' ? 'місто' : '', fmt(e.d), e.time, e.place].filter(Boolean).join(' · ')})),
    el('span', {className: 'btns'},
      el('button', {type: 'button', className: 'small ghost', textContent: 'Змінити', onclick: () => editEvent(k)}),
      el('button', {type: 'button', className: 'small danger', textContent: 'Видалити', onclick: () => delEvent(k)})))));
  $('tags').replaceChildren(...[...new Set(news.map(n => n.g))].sort().map(g => el('option', {value: g})));
  $('pending').textContent = changes.length ? `Ще не на сайті: ${changes.length}. Натисніть «Опублікувати зміни»` : 'Змін немає';
  $('pending').className = changes.length ? 'wait' : ''; say('');
  $('save').disabled = $('discard').disabled = !changes.length;
}
function say(t, cls = '') { $('saveMsg').className = 'msg ' + cls; $('saveMsg').textContent = t; }

for (const b of document.querySelectorAll('.tabs button')) b.addEventListener('click', () => {
  for (const x of document.querySelectorAll('.tabs button')) x.setAttribute('aria-selected', String(x === b));
  $('tab-news').hidden = b.dataset.tab !== 'news'; $('tab-events').hidden = b.dataset.tab !== 'events';
});
window.addEventListener('beforeunload', e => { if (changes.length) e.preventDefault(); });

// ---------- news ----------
let draftPhotos = [];
function drawPhotos() {
  $('photos').replaceChildren(...draftPhotos.map((p, k) => el('figure', {},
    el('img', {src: imgSrc(p), alt: 'Фото ' + (k + 1)}),
    el('span', {className: 'pb'},
      ...(k ? [el('button', {type: 'button', title: 'Зробити обкладинкою', 'aria-label': 'Зробити обкладинкою', textContent: '★',
        onclick: () => { draftPhotos.unshift(draftPhotos.splice(k, 1)[0]); drawPhotos(); }})] : []),
      el('button', {type: 'button', title: 'Прибрати фото', 'aria-label': 'Прибрати фото', textContent: '✕',
        onclick: () => { draftPhotos.splice(k, 1); drawPhotos(); }})))));
}
// photos are made 768px wide in the browser, like all news photos on the site
async function addPhotos(files) {
  const now = new Date(), folder = `${now.getFullYear()}/${String(now.getMonth() + 1).padStart(2, '0')}`;
  const stem = 'news-' + now.getTime().toString(36);
  let k = 0;
  for (const f of files) {
    try {
      const bmp = await createImageBitmap(f, {imageOrientation: 'from-image'});
      const w = Math.min(768, bmp.width), h = Math.round(bmp.height * w / bmp.width);
      const c = el('canvas', {width: w, height: h}); c.getContext('2d').drawImage(bmp, 0, 0, w, h);
      const blob = await new Promise(r => c.toBlob(r, 'image/jpeg', .82));
      const path = `${folder}/${stem}-${String(++k).padStart(2, '0')}-${w}x${h}.jpg`;
      uploads.set(path, {b64: bytesB64(new Uint8Array(await blob.arrayBuffer())), url: URL.createObjectURL(blob)});
      draftPhotos.push(path);
    } catch { alert('Не вдалося відкрити файл ' + f.name + '. Потрібне фото у форматі JPG, PNG або WebP.'); }
  }
  drawPhotos();
}
$('photoInput').addEventListener('change', e => { addPhotos([...e.target.files]); e.target.value = ''; });

function openNews(n, onOk) {
  const f = $('newsForm');
  f.t.value = n.t || ''; f.g.value = n.g || ''; f.d.value = /^\d{4}-\d{2}-\d{2}$/.test(n.d || '') ? n.d : ''; f.s.value = n.s || '';
  f.d.dataset.orig = n.d || '';
  draftPhotos = [...(n.i || [])]; drawPhotos();
  const dlg = $('newsDlg');
  dlg.onclose = () => {
    if (dlg.returnValue !== 'ok') return;
    if (!draftPhotos.length && !confirm('У новини немає фото. Зберегти без фото?')) return;
    onOk({t: f.t.value.trim(), g: f.g.value.trim(), d: f.d.value || f.d.dataset.orig, s: f.s.value.trim(), i: [...draftPhotos]});
    render();
  };
  dlg.returnValue = ''; dlg.showModal();
}
$('addNews').addEventListener('click', () => openNews({}, v => {
  // newest first: a new item goes before the first older one
  let at = news.findIndex(n => (n.d || '') < (v.d || ''));
  if (at < 0) at = news.length;
  news.splice(at, 0, {...v, _orig: null, _dirty: true});
  changes.push('нова новина «' + v.t + '»');
}));
function editNews(k) {
  openNews(news[k], v => { Object.assign(news[k], v, {_dirty: true}); changes.push('змінено новину «' + v.t + '»'); });
}
function delNews(k) {
  if (!confirm('Видалити новину «' + news[k].t + '»? Вона зникне з сайту після публікації.')) return;
  changes.push('видалено новину «' + news[k].t + '»'); news.splice(k, 1); render();
}

// ---------- events ----------
function openEvent(e, onOk) {
  const f = $('eventForm');
  for (const k of ['title', 'd', 'time', 'kind', 'place', 'audience', 'text', 'link', 'src']) f[k].value = e[k] || '';
  const dlg = $('eventDlg');
  dlg.onclose = () => {
    if (dlg.returnValue !== 'ok') return;
    const v = {};
    for (const k of ['d', 'time', 'title', 'kind', 'place', 'audience', 'text', 'link', 'src']) { const x = f[k].value.trim(); if (x) v[k] = x; }
    if (v.link && !/^https:\/\//.test(v.link) && !/^[\w-]+(\/[\w.-]+)*(\.html)?(#[\w-]*)?$/.test(v.link)) {
      alert('Посилання має починатися з https:// або бути сторінкою сайту, наприклад join.html. Його не збережено.'); delete v.link;
    }
    onOk(v); render();
  };
  dlg.returnValue = ''; dlg.showModal();
}
$('applyUrl').addEventListener('change', e => {
  const v = e.target.value.trim();
  if (v && !/^https:\/\//.test(v)) { alert('Посилання має починатися з https://'); e.target.value = base.KF.apply || ''; return; }
  changes = changes.filter(c => !c.startsWith('посилання на анкету'));
  if (v !== (base.KF.apply || '')) changes.push('посилання на анкету набору');
  render();
});
$('addEvent').addEventListener('click', () => openEvent({}, v => { events.push({...v, _dirty: true}); changes.push('нова подія «' + v.title + '»'); }));
function editEvent(k) {
  openEvent(events[k], v => { const keep = events[k].type; events[k] = {...v, _dirty: true}; if (keep) events[k].type = keep; changes.push('змінено подію «' + v.title + '»'); });
}
function delEvent(k) {
  if (!confirm('Видалити подію «' + events[k].title + '»?')) return;
  changes.push('видалено подію «' + events[k].title + '»'); events.splice(k, 1); render();
}

// ---------- publish ----------
// projects in app.js refer to news by position: move the numbers with the news, drop deleted ones
function remapProjects(appText) {
  const map = new Map(news.map((n, k) => [n._orig, k]).filter(([o]) => o !== null));
  return appText
    .replace(/\bnw:(\d+),?/g, (m, x) => map.has(+x) ? m.replace(x, map.get(+x)) : '')
    .replace(/news:\[([\d,\s]*)\]/g, (m, xs) => 'news:[' + xs.split(',').filter(x => x.trim()).map(Number)
      .filter(x => map.has(x)).map(x => map.get(x)).join(',') + ']');
}
const clean = o => Object.fromEntries(Object.entries(o).filter(([k]) => !k.startsWith('_')));

$('save').addEventListener('click', async () => {
  $('save').disabled = true; say('Публікуємо…');
  try {
    const ref = await gh('/git/ref/heads/' + BRANCH);
    if (ref.object.sha !== base.sha && !await rebase(ref.object.sha)) {
      say('Поки ви редагували, сайт змінився (хтось інший щось опублікував). Скопіюйте свої тексти, оновіть сторінку й внесіть зміни ще раз.', 'err');
      $('save').disabled = false; return;
    }
    const apply = $('applyUrl').value.trim();
    const KF = {...base.KF, apply, news: news.map(clean), events: events.map(clean).sort((a, b) => a.d.localeCompare(b.d))};
    const files = [['data.js', utf8b64('window.KF=' + JSON.stringify(KF) + ';\n')]];
    const app = remapProjects(base.appText);
    if (app !== base.appText) files.push(['app.js', utf8b64(app)]);
    const used = new Set(news.flatMap(n => n.i));
    for (const [p, u] of uploads) if (used.has(p)) files.push(['img/' + p, u.b64]);
    const tree = [];
    for (const [path, content] of files) {
      const b = await gh('/git/blobs', {method: 'POST', body: JSON.stringify({content, encoding: 'base64'})});
      tree.push({path, mode: '100644', type: 'blob', sha: b.sha});
    }
    const parent = await gh('/git/commits/' + base.sha);
    const t = await gh('/git/trees', {method: 'POST', body: JSON.stringify({base_tree: parent.tree.sha, tree})});
    const msg = 'Адмінка: ' + changes.slice(0, 5).join('; ') + (changes.length > 5 ? ` і ще ${changes.length - 5}` : '');
    const c = await gh('/git/commits', {method: 'POST', body: JSON.stringify({message: msg, tree: t.sha, parents: [base.sha]})});
    await gh('/git/refs/heads/' + BRANCH, {method: 'PATCH', body: JSON.stringify({sha: c.sha})});
    await load();
    say('Опубліковано. Сайт оновиться за 2–4 хвилини (сторінки новин і прев\'ю для соцмереж збираються автоматично).', 'ok');
  } catch (err) {
    say('Не вдалося опублікувати: ' + why(err) + '. Зміни не втрачено, спробуйте ще раз.', 'err');
    $('save').disabled = false;
  }
});
$('discard').addEventListener('click', () => { if (confirm('Скасувати всі неопубліковані зміни?')) load(); });

if (token) start();
})();
