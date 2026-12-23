// Main script of every page (kept in its own file so the Content-Security-Policy
// can forbid inline scripts). Data comes from data.js. Each part runs only on
// the pages that have its elements.
(()=>{
const KF=window.KF||{base:'',albums:[],news:[]};
const B=KF.base, AL=KF.albums, NW=KF.news;
// album dates are stored as 2023-02-27, 2019-06 or 2021
const MON=['січень','лютий','березень','квітень','травень','червень','липень','серпень','вересень','жовтень','листопад','грудень'];
const fmtDate=d=>{const m=String(d).match(/^(\d{4})(?:-(\d{2}))?(?:-(\d{2}))?$/);if(!m)return d;return m[3]?`${m[3]}.${m[2]}.${m[1]}`:m[2]?`${MON[+m[2]-1]} ${m[1]}`:m[1]};
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const src=p=>B+p;
// soft animations: photos fade in once loaded; new cards rise in one after another
const imgOk=e=>{if(e.target.tagName==='IMG')e.target.classList.add('ok')};
document.addEventListener('load',imgOk,true);document.addEventListener('error',imgOk,true);
document.querySelectorAll('img').forEach(i=>{if(i.complete)i.classList.add('ok')});
document.documentElement.classList.add('fx');
const stagger=(el,prev=0)=>[...el.children].forEach((c,k)=>{if(k<prev)c.classList.add('still');else c.style.setProperty('--i',String(Math.min(k-prev,8)))});
const img=(p,alt,cls='ph',first)=>`<img class="${cls}" src="${esc(src(p))}" alt="${esc(alt)}" ${first?'fetchpriority="high"':'loading="lazy"'} decoding="async">`;

const projects=[
 {c:'r',tag:'З 2017 року',t:'Моя перша стипендія',s:'Підтримка дев\'ятикласників, які прагнуть вчитися, і розвиток громадського активізму.',al:0,news:[2,3,4,13,21,38,35],
  body:['Програму заснували 2017 року. Вона заохочує дев\'ятикласників до навчання, розвиває громадський активізм і готує до подачі на інші стипендійні програми в майбутньому.','Стипендіати отримують не лише фінансову підтримку. Їх чекають курси ораторського мистецтва й тайм-менеджменту, тренінги з психологами, походи в гори, зустрічі з людьми, які надихають, і спільнота однодумців. Кожен новий набір урочисто нагороджують у колі родин і гостей.']},
 {c:'k',tag:'Меценатство',t:'Український католицький університет',s:'Фонд Карпінських підтримує УКУ як меценат.',al:23,news:[24,34,39,4],
  body:['Фонд Карпінських є меценатом Українського католицького університету.','Викладачі УКУ регулярно працюють зі стипендіатами: профорієнтація з о. Павлом Худом, лекції Сергія Трухимовича, зустріч з Юрієм Підлісним про цінності.']},
 {c:'l',tag:'Щороку перед Різдвом',t:'Час казок',s:'Благодійний вечір разом зі школою Christy Languages And Art.',al:7,news:[],
  body:['Щороку напередодні Різдва Фонд Карпінських разом зі школою Christy Languages And Art дарує стриянам справжню казку.','«Час казок» — це благодійний вечір, на якому збирають кошти для малозабезпечених сімей.']},
 {c:'r',tag:'Для стипендіатів',t:'Фестиваль ораторського мистецтва',s:'Сцена для перших виступів: 14 українськомовних і 7 англомовних фестивалів.',al:1,news:[0,1,7,27,36,29],
  body:['Говорити так, щоб тебе почули. Усі стипендіати проходять курс ораторської майстерності з психологинею Іриною Яців, директоркою школи лідерства для підлітків «Шанс».','Фестиваль ораторського мистецтва серед підлітків — це сцена для перших виступів, де вони показують, чого навчилися. Фонд провів уже 14 українськомовних і 7 англомовних фестивалів публічних виступів, а зараз готує 15-й українськомовний.','Новий формат — фестиваль презентацій проєктів зі штучного інтелекту. Другий такий фестиваль відбудеться 17 грудня 2026 року.']},
 {c:'k',tag:'Цінності',t:'Духовно-патріотичний напрям',s:'Підтримуємо активну, свідому молодь, яка творитиме нову історію України.',al:10,news:[14,15,30],
  body:['Одна з найважливіших наших місій — підтримка активної патріотичної й духовної молоді. За нею майбутнє, нова й світла історія України.','Фонд підтримує ініціативи на кшталт рекорду з найбільшого живого прапора в Стрию, зустрічі з істориками й письменниками, спільні перегляди українського кіно.']},
 {c:'l',tag:'Рух',t:'Спорт',s:'Фізичне виховання, походи на Говерлу та Пікуй.',al:14,news:[5,22,28,33,41],
  body:['Для розвитку сучасного суспільства потрібен і спорт. Тому фонд охоче долучається до проєктів, пов\'язаних із фізичним вихованням.','Наша традиція — спільні походи стипендіатів у Карпати: на Говерлу й Пікуй. Вони гартують витривалість і командний дух.']},
 {c:'r',tag:'Турбота',t:'Здоров\'я',s:'Допомога лікарням, людям у скруті та військовим.',nw:18,news:[18,9,6,12],
  body:['Під час пандемії фонд допоміг шести медичним закладам Стрия обладнанням і засобами захисту, а людям, які втратили роботу, — продуктовими наборами.','Після 24 лютого 2022 року фонд підтримує армію медициною, амуніцією й засобами зв\'язку. Для стипендіатів проводимо зустрічі з психологами та курси домедичної допомоги.']},
 {c:'k',tag:'Творчість',t:'Освіта і мистецтво',s:'Інтелектуальні ігри, фотоконкурси, кіно й зустрічі з людьми, які надихають.',al:11,news:[19,23,20,37,31],
  body:['Інтелектуальні ігри Best Brain, фотоконкурси про рідне місто, власний фільм «DREAMBORD», тренінги з тайм-менеджменту та знайомство з бізнесом зблизька.','Ми хочемо, щоб підлітки пробували різне і знаходили те, що їм справді до душі.']}
];
const pCover=p=>p.al!=null&&AL[p.al]?AL[p.al].p[0][0]:(p.nw!=null&&NW[p.nw]&&NW[p.nw].i[0]||'');
const $=id=>document.getElementById(id);
// old one-page addresses (/#news, /#contacts…) lead to the new pages
const PAGE={about:'about.html',projects:'projects.html',news:'news.html',gallery:'gallery.html',reports:'reports.html',join:'join.html',donate:'join.html#donate',contacts:'contacts.html'};
{const h=location.hash.slice(1);if(PAGE[h]&&!$(h)){location.replace(PAGE[h]);return}}

if($('rail'))$('rail').innerHTML=projects.map((p,i)=>{const cv=pCover(p);return `<button type="button" class="tile ${p.c}${cv?' pic':''}" data-proj="${i}">${cv?`<span class="bgi">${img(cv,'')}</span>`:''}<small>${esc(p.tag)}</small><h3>${esc(p.t)}</h3><p>${esc(p.s)}</p><span class="go">Детальніше ›</span></button>`}).join('');

// zoom photo
const zImg=$('zoomImg');
if(zImg){const zp=NW[0]&&NW[0].i.find(p=>/-1024x|-768x/.test(p));
if(zp)zImg.src=src(zp);else document.querySelector('.zoom').hidden=true}

// news list with filter + show more
const chips=$('chips');// first sentence for the card; skips abbreviations like «о.», «м.», «вул.» and keeps it short
const ABBR=/(?:^|[\s(«])(?:[А-ЯІЇЄҐA-Zа-яіїєґ]|вул|ім|св|ст|пр|просп|обл|р|рр|с|см|тис|грн|див|т\.\s?д|т\.\s?п)\.$/;
const lede=s=>{
 const re=/[.!?…](?=\s|$)/g;let m;
 while((m=re.exec(s))){const cut=s.slice(0,m.index+1);if(m[0]!=='.'||!ABBR.test(cut))return cut.length>170?short(s):cut}
 return short(s)};
const short=s=>{if(s.length<=150)return s;const c=s.slice(0,150);return c.slice(0,c.lastIndexOf(' ')).replace(/[,;:—–-]+$/,'')+'…'};
const card=(n,i,lead)=>{
  const pic=n.i[0]?`<span class="img">${img(n.i[0],'','ph',lead)}</span>`:'',H=$('newsList')?'h2':'h3';
  const tx=`<span class="tag">${esc(n.g)}${n.d?` · <time datetime="${esc(n.d)}">${esc(fmtDate(n.d))}</time>`:''}</span><${H}>${esc(n.t)}</${H}><p>${esc(lede(n.s))}</p><span class="more">Читати</span>`;
  // a real link (KF-065): new tab, copy link and search engines work; a plain click still opens the pop-up
  const href=n.u?`news/${esc(n.u)}.html`:`#news-${i}`;
  return `<a class="post${lead?' lead':''}" href="${href}" data-news="${i}">${pic}${lead?`<span class="tx">${tx}</span>`:tx}</a>`};
if(chips){
const tags=['Усі',...new Set(NW.map(n=>n.g))];
let tag='Усі',shown=6;
// KF-074: the first card is already in the page with its photo: keep it, don't draw it again
const L=$('newsList'),lead0=L.querySelector('.post.lead');if(lead0)lead0.dataset.news='0';
chips.innerHTML=tags.map(t=>`<button type="button" aria-pressed="${t==='Усі'}">${esc(t)}</button>`).join('');
const renderNews=(prev=0)=>{
 const list=NW.map((n,i)=>[n,i]).filter(([n])=>tag==='Усі'||n.g===tag);
 const html=list.slice(0,shown).map(([n,i],k)=>card(n,i,k===0&&tag==='Усі'));
 if(lead0&&tag==='Усі'){for(const c of [...L.childNodes])if(c!==lead0)c.remove();if(!lead0.isConnected)L.append(lead0);lead0.insertAdjacentHTML('afterend',html.slice(1).join(''))}
 else L.innerHTML=html.join('');
 stagger(L,prev);
 const mb=$('newsMore');mb.hidden=list.length<=shown;mb.textContent=`Показати ще новини (${list.length-shown})`;
};
chips.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;tag=b.textContent;shown=6;for(const c of chips.children)c.setAttribute('aria-pressed',String(c===b));renderNews()});
$('newsMore').addEventListener('click',()=>{const prev=shown;shown+=9;renderNews(prev)});
renderNews();
}
// home page: three latest news
if($('latestList'))$('latestList').innerHTML=NW.slice(0,3).map((n,i)=>card(n,i,false)).join('');

// calendar (events.html): fund events, city events (kind:'city') and team birthdays for the coming 12 months
if($('cal')){
 const drawCal=only=>{
 const MG=['січня','лютого','березня','квітня','травня','червня','липня','серпня','вересня','жовтня','листопада','грудня'];
 const MN=['Січень','Лютий','Березень','Квітень','Травень','Червень','Липень','Серпень','Вересень','Жовтень','Листопад','Грудень'];
 const today=new Date();today.setHours(0,0,0,0);
 const end=new Date(today);end.setFullYear(end.getFullYear()+1);
 const items=[];
 const evs=(KF.events||[]).filter(e=>!only||(e.kind==='city')===(only==='city'));
 for(const e of evs){const d=new Date(e.d+'T00:00:00');if(d>=today&&d<end)items.push({d,e})}
 if(only!=='city')for(const b of KF.birthdays||[]){const [m,dd]=String(b.md).split('-').map(Number);if(!m||!dd)continue;
  let d=new Date(today.getFullYear(),m-1,dd);if(d<today)d=new Date(today.getFullYear()+1,m-1,dd);items.push({d,b})}
 items.sort((x,y)=>x.d-y.d);
 const iso=d=>`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;
 // KF-066: only https:// links or pages of this site (no scheme), never javascript: and the like
 const safeLink=l=>!!l&&(/^https:\/\//.test(l)||/^[\w-]+(\/[\w.-]+)*(\.html)?(#[\w-]*)?$/.test(l));
 const row=(it,first,past)=>{const d=it.d,isToday=+d===+today;
  const badge=past?'':isToday?'<em>Сьогодні</em>':first?'<em>Найближче</em>':'';
  const body=it.b
   ?`<strong>${esc(it.b.n)} святкує день народження</strong><span>Команда фонду</span>`
   :`<strong>${safeLink(it.e.link)?`<a href="${esc(it.e.link)}"${/^https:/.test(it.e.link)?' target="_blank" rel="noopener"':''}>${esc(it.e.title)}</a>`:esc(it.e.title)}</strong><span>${esc([it.e.kind==='city'?'Подія міста':'',it.e.time,it.e.place].filter(Boolean).join(' · '))}</span>${it.e.text?`<p>${esc(it.e.text)}</p>`:''}${it.e.audience?`<small>Для кого: ${esc(it.e.audience)}</small>`:''}${it.e.src?`<small>Джерело: ${esc(it.e.src)}</small>`:''}${!past&&safeLink(it.e.ics)?`<a class="cal-add" href="${esc(it.e.ics)}" download>Додати в календар</a>`:''}`;
  return `<li class="cal-i ${it.b?'bday':'event'}"><time datetime="${iso(d)}"><b>${d.getDate()}</b><span>${MG[d.getMonth()]}</span></time><i aria-hidden="true">${it.b?'🎂':it.e.kind==='city'?'📍':'★'}</i><div>${badge}${body}</div></li>`};
 if(!items.length)$('cal').innerHTML='<p class="cal-empty">Найближчих подій поки немає.</p>';
 else{
  const groups=new Map();
  for(const it of items){const k=it.d.getFullYear()*12+it.d.getMonth();if(!groups.has(k))groups.set(k,[]);groups.get(k).push(it)}
  let n=0;
  $('cal').innerHTML=[...groups.values()].map(g=>`<section class="cal-m"><h2>${MN[g[0].d.getMonth()]} <small>${g[0].d.getFullYear()}</small></h2><ul>${g.map(it=>row(it,n++===0)).join('')}</ul></section>`).join('');
  stagger($('cal'));
 }
 // KF-047: past fund events of the last 12 months, hidden under a button
 const start=new Date(today);start.setFullYear(start.getFullYear()-1);
 const past=evs.map(e=>({e,d:new Date(e.d+'T00:00:00')})).filter(x=>x.d<today&&x.d>=start).sort((a,b)=>b.d-a.d);
 if(past.length)$('cal').insertAdjacentHTML('beforeend',`<details class="cal-past"><summary>Минулі події · ${past.length}</summary><ul>${past.map(it=>row(it,false,true)).join('')}</ul></details>`);
 };
 drawCal('');
 // KF-047: the filter appears only when there are upcoming city events
 const now=new Date();now.setHours(0,0,0,0);
 if($('calChips')&&(KF.events||[]).some(e=>e.kind==='city'&&new Date(e.d+'T00:00:00')>=now)){
  $('calChips').innerHTML=[['','Усі'],['fund','Події фонду'],['city','Події у Стрию']].map(([k,t])=>`<button type="button" data-k="${k}" aria-pressed="${!k}">${t}</button>`).join('');
  $('calChips').hidden=false;
  $('calChips').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
   for(const x of $('calChips').children)x.setAttribute('aria-pressed',String(x===b));drawCal(b.dataset.k)});
 }
}

// KF-022: "Подати заявку" appears when the fund puts the application form link into data.js (KF.apply, https only)
if($('applyBtn')&&/^https:\/\//.test(KF.apply||'')){const a=$('applyBtn').querySelector('a');a.href=KF.apply;a.target='_blank';$('applyBtn').hidden=false}

// home page: the next fund event as a big card, then up to two more events, city ones too (KF-047)
if($('nextev')){
 const MG=['січня','лютого','березня','квітня','травня','червня','липня','серпня','вересня','жовтня','листопада','грудня'];
 const today=new Date();today.setHours(0,0,0,0);
 const evs=(KF.events||[]).map(e=>({e,d:new Date(e.d+'T00:00:00')})).filter(x=>x.d>=today).sort((a,b)=>a.d-b.d);
 const city=x=>x.e.kind==='city',ev=evs.find(x=>!city(x))||evs[0];
 if(ev){
  const inDays=x=>{const n=Math.round((x.d-today)/864e5);return n===0?'Сьогодні':n===1?'Завтра':`Через ${n} дн.`},when=inDays(ev);
  const more=evs.filter(x=>x!==ev).slice(0,2);
  if(more.length)$('nextevLink').insertAdjacentHTML('afterend',`<div class="nx-more">${more.map(x=>`<a class="nx" href="events.html"><time datetime="${esc(x.e.d)}"><b>${x.d.getDate()}</b><span>${MG[x.d.getMonth()]}</span></time><div><small>${city(x)?'Подія у Стрию':'Подія фонду'} · ${inDays(x)}</small><strong>${esc(x.e.title)}</strong>${x.e.time||x.e.place?`<span>${esc([x.e.time,x.e.place].filter(Boolean).join(' · '))}</span>`:''}</div></a>`).join('')}</div>`);
  $('nextevLink').innerHTML=`<time datetime="${esc(ev.e.d)}"><b>${ev.d.getDate()}</b><span>${MG[ev.d.getMonth()]}</span></time><div><small>${city(ev)?'Подія у Стрию':'Найближча подія фонду'} · ${when}</small><strong>${esc(ev.e.title)}</strong>${ev.e.time||ev.e.place?`<span>${esc([ev.e.time,ev.e.place].filter(Boolean).join(' · '))}</span>`:''}</div><em>Календар <span aria-hidden="true">→</span></em>`;
  $('nextev').hidden=false;
 }
}

// albums
if($('albums')){
let albShown=8;
const renderAlb=(prev=0)=>{
 $('albums').innerHTML=AL.slice(0,albShown).map((a,i)=>`<button type="button" class="alb" data-album="${i}">${img(a.p[0][0],'')}<b>${esc(a.t)}</b><span>${esc(fmtDate(a.d))} · ${a.p.length} фото</span></button>`).join('');
 stagger($('albums'),prev);
 const mb=$('albMore');mb.hidden=AL.length<=albShown;
};
$('albMore').addEventListener('click',()=>{const prev=albShown;albShown=AL.length;renderAlb(prev)});
renderAlb();
$('galStat').textContent=`${AL.length} альбомів і ${AL.reduce((s,a)=>s+a.p.length,0).toLocaleString('uk-UA')} фото`;
}

// sheet (in-site detail view)
const sheet=$('sheet'),body=$('sheetBody');
const thumbs=(list,title)=>`<div class="thumbs">${list.map((p,k)=>`<button type="button" data-lb="${k}" aria-label="Відкрити фото ${k+1}">${img(p[0],'')}</button>`).join('')}</div>`;
let lbSet=[],lbTitle='';
// close a dialog with a short fade instead of making it vanish at once
const shut=d=>{if(!d.open||d.classList.contains('closing'))return;if(reduce){d.close();return}
 d.classList.add('closing');d._t=setTimeout(()=>{d.classList.remove('closing');d.close()},240)};
const openSheet=(html,set,title)=>{
 clearTimeout(sheet._t);sheet.classList.remove('closing');
 body.innerHTML=html;lbSet=set||[];lbTitle=title||'';
 if(!sheet.open)sheet.showModal();
 sheet.scrollTop=0;
};
const showNews=i=>{const n=NW[i];if(!n)return;
 const set=n.i.map(p=>[p,p]);
 openSheet(`${n.i[0]?`<div class="hero-img">${img(n.i[0],'')}</div>`:''}<div class="in"><span class="tag">${esc(n.g)}${n.d?` · <time datetime="${esc(n.d)}">${esc(fmtDate(n.d))}</time>`:''}</span><h3 id="sheetTitle">${esc(n.t)}</h3><p>${esc(n.s)}</p>${set.length>1?`<h4>Фото</h4>${thumbs(set)}`:''}${n.u?`<a class="perma" href="news/${esc(n.u)}.html">Окрема сторінка новини</a>`:''}</div>`,set,n.t)};
const showAlbum=i=>{const a=AL[i];if(!a)return;
 openSheet(`<div class="in"><span class="tag">${esc(fmtDate(a.d))} · ${a.p.length} фото</span><h3 id="sheetTitle">${esc(a.t)}</h3>${thumbs(a.p)}</div>`,a.p,a.t)};
const showProject=i=>{const p=projects[i];if(!p)return;const cv=pCover(p);const a=p.al!=null?AL[p.al]:null;
 openSheet(`${cv?`<div class="hero-img">${img(a?a.p[0][1]:cv,'')}</div>`:''}<div class="in"><span class="tag">${esc(p.tag)}</span><h3 id="sheetTitle">${esc(p.t)}</h3>${p.body.map(t=>`<p>${esc(t)}</p>`).join('')}${a?`<div class="acts"><button type="button" class="pill" data-album="${p.al}">Дивитися фото · ${a.p.length}</button></div>`:''}${p.news.length?`<h4>Новини проєкту</h4><div class="links">${p.news.filter(k=>NW[k]).map(k=>`<button type="button" data-news="${k}">${esc(NW[k].t)}</button>`).join('')}</div>`:''}${KF.pu&&KF.pu[i]?`<a class="perma" href="projects/${esc(KF.pu[i])}.html">Окрема сторінка проєкту</a>`:''}</div>`,[],p.t)};

// hash routing: #news-3, #album-5, #project-0
let fromClick=false;
const route=()=>{
 const m=location.hash.match(/^#(news|album|project)-(\d+)$/);
 if(!m){shut(sheet);return}
 const i=+m[2];const list={news:NW,album:AL,project:projects}[m[1]];
 if(!list[i]){history.replaceState(null,'',location.pathname+location.search);shut(sheet);return}
 ({news:showNews,album:showAlbum,project:showProject})[m[1]](i);
};
const go=h=>{fromClick=true;if(location.hash==='#'+h)route();else location.hash=h};
addEventListener('hashchange',route);
document.addEventListener('click',e=>{
 const t=e.target.closest('[data-slug],[data-news],[data-album],[data-proj],[data-lb],[data-close]');if(!t)return;
 if(t.tagName==='A'){if(e.button||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;e.preventDefault()}
 if(t.dataset.close!=null){if(t.closest('#lb'))shut(lb);else closeSheet();return}
 if(t.dataset.lb!=null){openLb(+t.dataset.lb);return}
 if(t.dataset.slug){const k=NW.findIndex(n=>n.u===t.dataset.slug);if(k<0)location.href=t.href;else go('news-'+k);return}
 if(t.dataset.news!=null)go('news-'+t.dataset.news);
 else if(t.dataset.album!=null)go('album-'+t.dataset.album);
 else if(t.dataset.proj!=null)go('project-'+t.dataset.proj);
});
const closeSheet=()=>{if(fromClick&&history.length>1){fromClick=false;history.back()}else{history.replaceState(null,'',location.pathname+location.search);shut(sheet)}};
sheet.addEventListener('cancel',e=>{e.preventDefault();closeSheet()});
sheet.addEventListener('click',e=>{if(e.target===sheet)closeSheet()});
sheet.addEventListener('close',()=>{if(/^#(news|album|project)-/.test(location.hash))history.replaceState(null,'',location.pathname+location.search)});

// lightbox
const lb=$('lb'),strip=$('lbStrip'),cnt=$('lbCount');
let lbCur=0;
const openLb=k=>{
 strip.innerHTML=lbSet.map((p,j)=>`<figure><img src="${esc(src(p[1]))}" alt="${esc(lbTitle)}, фото ${j+1}" loading="lazy" decoding="async"></figure>`).join('');
 $('lbTitle').textContent=lbTitle;
 clearTimeout(lb._t);lb.classList.remove('closing');
 lb.showModal();
 requestAnimationFrame(()=>{strip.scrollTo({left:k*strip.clientWidth,behavior:'instant'});lbCur=k;cnt.textContent=`${k+1} / ${lbSet.length}`;strip.focus()});
};
const lbGo=d=>{const k=Math.max(0,Math.min(lbSet.length-1,lbCur+d));strip.scrollTo({left:k*strip.clientWidth,behavior:'smooth'})};
strip.addEventListener('scroll',()=>{const k=Math.round(strip.scrollLeft/strip.clientWidth);if(k!==lbCur){lbCur=k;cnt.textContent=`${k+1} / ${lbSet.length}`}},{passive:true});
$('lbPrev').addEventListener('click',()=>lbGo(-1));
$('lbNext').addEventListener('click',()=>lbGo(1));
lb.addEventListener('keydown',e=>{if(e.key==='ArrowRight'){e.preventDefault();lbGo(1)}if(e.key==='ArrowLeft'){e.preventDefault();lbGo(-1)}});
lb.addEventListener('close',()=>{strip.innerHTML=''});
lb.addEventListener('cancel',e=>{e.preventDefault();shut(lb)});

route();
if($('yr'))$('yr').textContent=new Date().getFullYear();

// mobile menu
const menu=$('menu'),burger=$('burger');
burger.addEventListener('click',()=>{const o=menu.classList.toggle('open');burger.setAttribute('aria-expanded',String(o))});
const closeMenu=()=>{menu.classList.remove('open');burger.setAttribute('aria-expanded','false')};
menu.addEventListener('click',e=>{if(e.target.closest('a'))closeMenu()});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&menu.classList.contains('open')){closeMenu();burger.focus()}});
document.addEventListener('click',e=>{if(menu.classList.contains('open')&&!e.target.closest('#menu,#burger'))closeMenu()});

// carousel
// every .rail (projects, reviews) scrolls with the arrows of its own section
for(const rail of document.querySelectorAll('.rail')){
const step=d=>{const t=rail.firstElementChild;rail.scrollBy({left:d*((t?t.offsetWidth:320)+20),behavior:'smooth'})};
for(const b of rail.closest('section').querySelectorAll('.arrows button'))b.addEventListener('click',()=>step(+b.dataset.dir));
rail.addEventListener('keydown',e=>{if(e.key==='ArrowRight'){e.preventDefault();step(1)}if(e.key==='ArrowLeft'){e.preventDefault();step(-1)}});
}

// copy email
// when the clipboard is blocked the text gets selected; phones have no Ctrl+C
const SEL_HINT=()=>matchMedia('(pointer:coarse)').matches?'Виділено, утримуйте, щоб скопіювати':'Виділено, натисніть Ctrl+C';
const copyBtn=$('copy');
if(copyBtn)copyBtn.addEventListener('click',()=>{
 const t=$('mail').textContent;
 const ok=()=>{copyBtn.textContent='Скопійовано';setTimeout(()=>copyBtn.textContent='Скопіювати адресу',1800)};
 const sel=()=>{const r=document.createRange();r.selectNodeContents($('mail'));const s=getSelection();s.removeAllRanges();s.addRange(r);copyBtn.textContent=SEL_HINT()};
 try{navigator.clipboard.writeText(t).then(ok,sel)}catch(e){sel()}
});

const ibanBtn=$('copyIban');
// IBAN is shown in groups of 4 for reading and copied without spaces
if(ibanBtn)ibanBtn.addEventListener('click',()=>{
 const el=$('iban'),t=el.textContent.replace(/\s/g,'');
 const ok=()=>{ibanBtn.textContent='IBAN скопійовано';setTimeout(()=>ibanBtn.textContent='Скопіювати IBAN',1800)};
 const sel=()=>{const r=document.createRange();r.selectNodeContents(el);const s=getSelection();s.removeAllRanges();s.addRange(r);ibanBtn.textContent=SEL_HINT()};
 try{navigator.clipboard.writeText(t).then(ok,sel)}catch(e){sel()}
});

const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;

// split mission text into words
const mp=document.querySelector('[data-words]');
const words=[];
if(mp)for(const node of [...mp.childNodes]){
 const red=node.nodeType===1;
 const frag=document.createDocumentFragment();
 node.textContent.split(/(\s+)/).forEach(w=>{
  if(!w)return;
  if(/^\s+$/.test(w)){frag.append(w);return}
  const s=document.createElement('span');s.textContent=w;if(red)s.className='red';frag.append(s);words.push(s);
 });
 node.replaceWith(frag);
}

// count-up numbers
const counted=new WeakSet();
const countUp=el=>{
 if(counted.has(el))return;counted.add(el);
 const end=+el.dataset.count,suf=el.dataset.suffix||'';if(reduce){el.textContent=end+suf;return}
 const t0=performance.now(),dur=1400;
 const tick=t=>{const k=Math.min(1,(t-t0)/dur),e=1-Math.pow(1-k,3);el.textContent=Math.round(end*e)+(k<1?'':suf);if(k<1)requestAnimationFrame(tick)};
 el.textContent='0';requestAnimationFrame(tick);
};

// reveal below-the-fold blocks
const blocks=document.querySelectorAll('.h2,.sub,.stats,.about .txt,.dirs,.big,.news,.albums,.reps,.ways,.contact,.rail');
const io=new IntersectionObserver(es=>{
 for(const e of es){if(!e.isIntersecting)continue;
  const el=e.target;el.classList.add('shown');el.classList.remove('pre');
  el.querySelectorAll?.('[data-count]').forEach(countUp);
  if(el.matches('[data-count]'))countUp(el);
  if(el.id==='bars')el.classList.remove('wait');
  io.unobserve(el);
 }
},{threshold:.18});
for(const el of blocks){if(!reduce&&el.getBoundingClientRect().top>innerHeight)el.classList.add('pre');io.observe(el)}
if($('bars'))io.observe($('bars'));
// home page: intakes 1–19, always five at a time, switched with the arrows (newest first)
if($('barsPager')){
 const bars=[...$('bars').querySelectorAll('.bar')],per=Math.min(5,bars.length),last=bars.length-per,pg=$('barsPager'),pos=pg.querySelector('span');
 const R=['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV','XV','XVI','XVII','XVIII','XIX','XX','XXI','XXII','XXIII','XXIV','XXV'];
 let p=last;
 const show=anim=>{const a=p,b=p+per;bars.forEach((el,k)=>{el.hidden=k<a||k>=b});
  pos.textContent=`${R[a]}–${R[b-1]} набори з ${bars.length}`;
  pg.querySelector('[data-step="-1"]').disabled=p===0;pg.querySelector('[data-step="1"]').disabled=p===last;
  if(anim&&!reduce&&!$('bars').classList.contains('wait')){$('bars').classList.add('wait');requestAnimationFrame(()=>requestAnimationFrame(()=>$('bars').classList.remove('wait')))}};
 pg.hidden=false;show(false);
 pg.addEventListener('click',e=>{const b=e.target.closest('[data-step]');if(!b||b.disabled)return;p=Math.max(0,Math.min(last,p+per* +b.dataset.step));show(true)});
}
document.querySelectorAll('.big [data-count]').forEach(el=>io.observe(el));

// scroll effects on the home page: hero parallax, mission words, zoom photo
const heroIn=$('heroIn'),hero=$('hero');
if(hero){
let ticking=false;
const onScroll=()=>{
 ticking=false;
 const y=scrollY,h=hero.offsetHeight;
 if(!reduce&&y<h){const k=y/h;heroIn.style.transform=`translateY(${k*80}px) scale(${1-k*.08})`;heroIn.style.opacity=String(1-k*1.1)}
 if(mp){const r=mp.getBoundingClientRect();
 const prog=reduce?1:Math.min(1,Math.max(0,(innerHeight*.85-r.top)/(r.height+innerHeight*.35)));
 const n=Math.round(prog*words.length);
 words.forEach((w,i)=>w.classList.toggle('lit',i<n))}
 const zf=$('zoomFrame');
 if(zf&&!reduce){const zr=zf.parentNode.getBoundingClientRect();const k=Math.min(1,Math.max(0,(innerHeight-zr.top)/(innerHeight*.9)));const w=Math.min(innerWidth,1120);zf.style.width=`${(innerWidth-44)+(innerWidth-(innerWidth-44))*k}px`;zf.style.maxWidth=`${w+(innerWidth-w)*k}px`;zf.style.borderRadius=`${28*(1-k)}px`}
};
addEventListener('scroll',()=>{if(!ticking){ticking=true;requestAnimationFrame(onScroll)}},{passive:true});
addEventListener('resize',onScroll);
onScroll();
}
/* Join page form (KF-006): browser checks only help people; the worker checks everything again. */
const jf=$('jform');
if(jf){
 const URL_FORM='https://kf-assistant.drugaposhta64.workers.dev/form',SITEKEY='0x4AAAAAAGs0qsBdRj1jqmTY';
 const st=$('jstatus'),btn=jf.querySelector('button[type=submit]');
 const say=(t,k)=>{st.textContent=t;st.className='status'+(k?' '+k:'')};
 let tsId=null,tsTok='',tsWait=null;
 const loadTs=()=>{if(tsId!==null||document.getElementById('tsapi'))return;const sc=document.createElement('script');sc.id='tsapi';sc.src='https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';sc.async=true;
  sc.onload=()=>{tsId=turnstile.render($('jts'),{sitekey:SITEKEY,appearance:'interaction-only',size:'flexible',
   callback:t=>{if(tsWait){tsWait(t);tsWait=null}else tsTok=t},'expired-callback':()=>{tsTok=''},'error-callback':()=>{tsTok='';if(tsWait){tsWait('');tsWait=null}}})};
  document.head.append(sc)};
 const token=()=>tsTok?Promise.resolve(tsTok):new Promise(res=>{tsWait=res;setTimeout(()=>{if(tsWait===res){tsWait=null;res('')}},15000)});
 jf.addEventListener('focusin',loadTs,{once:true});
 // KF-043: join.html?alumni#jform from alumni.html fills in the topic and the first line
 if(/[?&]alumni\b/.test(location.search)&&!jf.elements.message.value){jf.elements.topic.value='Інше';jf.elements.message.value="Я випускник(ця) програми «Моя перша стипендія», набір: . Хочу на зустріч випускників і долучитися до спільноти."}
 const msgs={name:"Вкажіть ім'я.",email:'Перевірте адресу пошти.',topic:'Оберіть тему.',message:'Напишіть повідомлення, хоча б одне речення.'};
 jf.addEventListener('submit',async e=>{
  e.preventDefault();
  let bad=null;
  for(const k of Object.keys(msgs)){const el=jf.elements[k];el.value=el.value.trim();const v=el.checkValidity();el.setAttribute('aria-invalid',v?'false':'true');if(!v&&!bad)bad=k}
  if(bad){say(msgs[bad],'err');jf.elements[bad].focus();return}
  loadTs();btn.disabled=true;btn.textContent='Надсилаємо…';say('Надсилаємо… Це може тривати до хвилини, не закривайте сторінку.');
  try{
   const tok=await token();
   const r=await fetch(URL_FORM,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:jf.elements.name.value,email:jf.elements.email.value,topic:jf.elements.topic.value,message:jf.elements.message.value,website:jf.elements.website.value,token:tok})});
   const d=await r.json().catch(()=>({}));
   if(!r.ok)throw new Error(d.error||'Не вдалося надіслати. Напишіть, будь ласка, на karpinskyy.fund@gmail.com.');
   if(d.relay&&/^https:\/\/formsubmit\.co\/ajax\//.test(d.relay)){
    // The worker checked the message, but FormSubmit refused the worker; send it from this browser.
    const r2=await fetch(d.relay,{method:'POST',headers:{'Content-Type':'application/json',Accept:'application/json'},body:JSON.stringify(d.data)});
    const d2=await r2.json().catch(()=>({}));
    if(String(d2.success)!=='true'){
     if(/activat/i.test(d2.message||'')){jf.reset();say('Форму ще не активовано: на пошту фонду надіслано лист для активації.','ok');return}
     throw new Error('Не вдалося надіслати. Напишіть, будь ласка, на karpinskyy.fund@gmail.com.')}
   }
   jf.reset();say('Дякуємо! Повідомлення надіслано, ми відповімо на вашу пошту.','ok');
  }catch(err){say(err.message,'err')}
  finally{btn.disabled=false;btn.textContent='Надіслати';tsTok='';if(tsId!==null)try{turnstile.reset(tsId)}catch(_){}}
 });
}

})();
