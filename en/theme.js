// Made by tools/build_en.py from theme.js, do not edit here.
(()=>{
const root=document.documentElement;
let saved=null;try{saved=localStorage.getItem('kf-theme')}catch(e){}
const set=t=>{root.dataset.theme=t;
 for(const b of document.querySelectorAll('[data-theme-toggle]')){b.setAttribute('aria-pressed',String(t==='dark'));b.setAttribute('aria-label',t==='dark'?'Switch to light theme':'Switch to dark theme');b.title=b.getAttribute('aria-label')}};
set(saved==='dark'?'dark':'light');
document.addEventListener('DOMContentLoaded',()=>{
 set(root.dataset.theme);
 document.addEventListener('click',e=>{const b=e.target.closest('[data-theme-toggle]');if(!b)return;
  const t=root.dataset.theme==='dark'?'light':'dark';
  const go=()=>{set(t);try{localStorage.setItem('kf-theme',t)}catch(err){}};
  if(document.startViewTransition&&!matchMedia('(prefers-reduced-motion: reduce)').matches)document.startViewTransition(go);else go()});
});
})();
