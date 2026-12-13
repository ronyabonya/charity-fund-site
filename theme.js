// Light/dark theme. White is the default; the visitor's choice is remembered.
// Loaded in <head> without defer so the page never flashes the wrong colours.
(()=>{
const root=document.documentElement;
let saved=null;try{saved=localStorage.getItem('kf-theme')}catch(e){}
const set=t=>{root.dataset.theme=t;
 for(const b of document.querySelectorAll('[data-theme-toggle]')){b.setAttribute('aria-pressed',String(t==='dark'));b.setAttribute('aria-label',t==='dark'?'Увімкнути світлу тему':'Увімкнути темну тему');b.title=b.getAttribute('aria-label')}};
set(saved==='dark'?'dark':'light');
document.addEventListener('DOMContentLoaded',()=>{
 set(root.dataset.theme);
 document.addEventListener('click',e=>{const b=e.target.closest('[data-theme-toggle]');if(!b)return;
  const t=root.dataset.theme==='dark'?'light':'dark';
  const go=()=>{set(t);try{localStorage.setItem('kf-theme',t)}catch(err){}};
  if(document.startViewTransition&&!matchMedia('(prefers-reduced-motion: reduce)').matches)document.startViewTransition(go);else go()});
});
})();
