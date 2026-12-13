// Renders backlog.json. Kept from the backlog artifact; only moved out of the page for the CSP.
{
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const ORDER=['urgent','important','improve','idea'];
const HINT={urgent:'Зробити якомога швидше.',important:'Зробити найближчим часом.',improve:'Зробить сайт кращим.',idea:'Можна обдумати пізніше.'};
let data,cat='Усі';
const card=i=>{const S=data.statuses;return `
   <details id="${esc(i.id)}" class="p-${esc(i.priority)} s-${esc(i.status)}">
    <summary><span class="id">${esc(i.id)}</span><span class="t">${esc(i.title)}
     <span class="tags"><span class="tag st-${esc(i.status)}">${esc(S[i.status]||i.status)}</span><span class="tag">${esc(data.priorities[i.priority]||i.priority)}</span><span class="tag">${esc(i.category)}</span>${i.preventive&&i.status!=='done'?'<span class="tag prev">На майбутнє: поки цього немає на сайті</span>':''}</span></span></summary>
    <div class="body">
     <h3>${i.status==='done'?'Що було':'Що не так або що додати'}</h3><p>${esc(i.description)}</p>
     <h3>${i.status==='done'?'Чому це було важливо':'Для чого це'}</h3><p>${esc(i.why)}</p>
     <h3>${i.status==='done'?'Як виправляли':'Як реалізувати'}</h3><ol>${(i.steps||[]).map(s=>`<li>${esc(s)}</li>`).join('')}</ol>
    </div>
   </details>`};
const byPrio=(list,empty)=>ORDER.map(p=>{const g=list.filter(i=>i.priority===p);if(!g.length)return'';
 return `<h2>${esc(data.priorities[p]||p)}<small>${g.length}</small></h2><p class="hint">${HINT[p]||''}</p><div class="grid">${g.map(card).join('')}</div>`}).join('')||`<p class="hint">${empty}</p>`;
const render=()=>{
 const items=data.items;
 const done=items.filter(i=>i.status==='done').length,pct=items.length?Math.round(done*100/items.length):0;
 document.getElementById('progBar').style.width=pct+'%';
 document.getElementById('prog').setAttribute('aria-valuenow',pct);
 const cnt=s=>items.filter(i=>i.status===s).length;
 document.getElementById('nums').innerHTML=`<span><b>${pct}%</b> готово</span><span>Готово: <b>${done}</b> з ${items.length}</span><span>В роботі: <b>${cnt('in_progress')}</b></span><span>Треба зробити: <b>${cnt('todo')}</b></span><span>Оновлено: ${esc(data.updated)}</span>`;
 document.getElementById('c-done').textContent=done;document.getElementById('c-progress').textContent=cnt('in_progress');document.getElementById('c-todo').textContent=cnt('todo');
 const todo=items.filter(i=>i.status==='todo');
 const cats=['Усі',...new Set(todo.map(i=>i.category))];
 if(!cats.includes(cat))cat='Усі';
 document.getElementById('cats').innerHTML=cats.map(c=>`<button type="button" aria-pressed="${c===cat}">${esc(c)}</button>`).join('');
 document.getElementById('list-todo').innerHTML=byPrio(todo.filter(i=>cat==='Усі'||i.category===cat),'Тут порожньо. Спробуй іншу категорію.');
 document.getElementById('list-progress').innerHTML=byPrio(items.filter(i=>i.status==='in_progress'),'Зараз нічого не в роботі.');
 document.getElementById('list-done').innerHTML=`<div class="grid">${items.filter(i=>i.status==='done').map(card).join('')}</div>`;
};
document.getElementById('cats').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;cat=b.textContent;render()});
const TABS=['done','progress','todo','security'];
const showTab=(t,push)=>{if(!TABS.includes(t))t='done';for(const x of TABS){document.getElementById('p-'+x).hidden=x!==t;document.getElementById('t-'+x).setAttribute('aria-selected',String(x===t))}
 if(push&&location.hash!=='#'+t)history.replaceState(null,'','#'+t)};
document.querySelector('.tabrow').addEventListener('click',e=>{const b=e.target.closest('[data-tab]');if(b){showTab(b.dataset.tab,true);scrollTo({top:document.querySelector('header').offsetHeight,behavior:'smooth'})}});
const tabOf=id=>{const i=data.items.find(x=>x.id===id);return i?({done:'done',in_progress:'progress',todo:'todo'})[i.status]:null};
const openItem=id=>{const t=tabOf(id);if(!t)return;showTab(t,false);if(t==='todo'&&!document.getElementById(id)){cat='Усі';render()}const el=document.getElementById(id);if(el){el.open=true;el.scrollIntoView({block:'start'})}};
const route=()=>{const h=location.hash.slice(1);if(TABS.includes(h))showTab(h,false);else if(/^KF-\d+$/.test(h))openItem(h);else showTab('done',false)};
addEventListener('hashchange',()=>data&&route());
const renderResearch=R=>{const el=document.getElementById('research');if(!R||!R.length)return;const cls=v=>/Легко/.test(v)?'easy':/складн/i.test(v)?'hard':'mid';
 el.innerHTML=`<h2>Перевірка можливостей</h2><p class="hint">Чи можна автоматизувати новини і соцмережі. Перевірено ${esc(String(data.updated).split('-').reverse().join('.'))}.</p>${R.map(r=>`<div class="rs"><h3>${esc(r.title)}</h3><span class="v ${cls(r.verdict)}">${esc(r.verdict)}</span><p>${esc(r.summary)}</p><div class="links">${r.item?`<a href="#${esc(r.item)}" data-open="${esc(r.item)}">Кроки: ${esc(r.item)}</a>`:''}${(r.links||[]).map(([t,u])=>/^https:\/\//.test(u)?`<a href="${esc(u)}" target="_blank" rel="noopener">${esc(t)}</a>`:'').join('')}</div></div>`).join('')}`;el.hidden=false};
const renderSec=S=>{const el=document.getElementById('sec');if(!S)return;const fmt=s=>{const[y,m,dd]=String(s).split('-');return `${dd}.${m}.${y}`};
 el.innerHTML=`<h2>Перевірка безпеки та коду</h2><p class="hint">Остання перевірка: ${esc(fmt(S.date))}. ${esc(S.summary)}</p><div class="chk">${(S.checks||[]).map(([st,t,x])=>`<div class="${st==='ok'?'ok':'warn'}"><b><span class="st">${st==='ok'?'OK':'УВАГА'}</span>${esc(t)}</b>${esc(x)}</div>`).join('')}</div>`;el.hidden=false};
const renderCongrats=c=>{const el=document.getElementById('congrats');if(!c)return;el.innerHTML=`<h2>${esc(c.title)}</h2><p>${esc(c.text)}</p>`;el.hidden=false};
const renderKudos=k=>{const el=document.getElementById('kudos');if(!k)return;
 el.innerHTML=`<h2>${esc(k.title)}</h2><p>${esc(k.intro)}</p><div class="cols"><div><h3>Що вже зроблено</h3><ul class="ok">${(k.done||[]).map(t=>`<li>${esc(t)}</li>`).join('')}</ul></div><div><h3>Що варто зробити далі</h3><ul class="nx">${(k.next||[]).map(t=>`<li>${esc(t)}</li>`).join('')}</ul></div></div>${k.outro?`<p class="out">${esc(k.outro)}</p>`:''}`;el.hidden=false};
const renderLog=L=>{const el=document.getElementById('log');if(!L||!L.length)return;
 const d=new Date(),today=`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;
 const fmt=s=>{const[y,m,dd]=String(s).split('-');return `${dd}.${m}.${y}`};
 el.innerHTML=`<h2>Що зроблено</h2>${L.map(x=>`<div class="day${x.date===today?' today':''}"><h3>${esc(x.title)}<small>${esc(fmt(x.date))}</small>${x.date===today?'<span class="now">сьогодні</span>':''}</h3><ul>${(x.items||[]).map(t=>`<li>${esc(t)}</li>`).join('')}</ul></div>`).join('')}`;el.hidden=false};
const renderErrs=(E,items)=>{const el=document.getElementById('errs');if(!E||!E.length)return;const st=Object.fromEntries((items||[]).map(i=>[i.id,i.status]));
 el.innerHTML=`<h2 style="margin-top:28px">Аналіз знайдених помилок</h2><p class="hint">Що зламано, чому так стається і як можна виправити. Зелена рамка: варіант, який радимо.</p>${E.map(x=>`<div class="err-c${st[x.item]==='done'?' fixed':''}"><h3>${esc(x.title)}${st[x.item]==='done'?'<span class="fx">Виправлено</span>':''}</h3><p class="where">${esc(x.where)}</p><h4>Чому це стається</h4><p>${esc(x.cause)}</p><h4>Варіанти рішення</h4><div class="opts">${(x.options||[]).map(o=>`<div class="opt${o.recommended?' rec':''}"><b>${esc(o.label)}${o.recommended?'<span class="rb">радимо</span>':''}</b>${esc(o.text)}</div>`).join('')}</div>${x.item?`<a class="go" href="#${esc(x.item)}" data-open="${esc(x.item)}">Кроки виправлення: ${esc(x.item)}</a>`:''}</div>`).join('')}`;el.hidden=false};
document.addEventListener('click',e=>{const a=e.target.closest('[data-open]');if(!a)return;e.preventDefault();history.replaceState(null,'','#'+a.dataset.open);openItem(a.dataset.open)});
fetch('backlog.json',{cache:'no-cache'}).then(r=>{if(!r.ok)throw new Error(r.status);return r.json()}).then(j=>{data=j;document.getElementById('about').textContent=j.about||'';renderCongrats(j.congrats);renderKudos(j.kudos);renderLog(j.log);renderErrs(j.errors,j.items);renderResearch(j.research);renderSec(j.security);render();route()})
 .catch(e=>{document.getElementById('list').innerHTML=`<div class="err">Не вдалося завантажити backlog.json (${esc(e.message)}). Якщо відкриваєш файл просто з диска, запусти локальний сервер: <code>python3 -m http.server</code></div>`});
}
