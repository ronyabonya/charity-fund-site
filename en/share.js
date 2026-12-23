// Made by tools/build_en.py from share.js, do not edit here.
const copyOld=t=>{const i=document.createElement('textarea');i.value=t;i.setAttribute('readonly','');i.style.cssText='position:fixed;opacity:0';document.body.append(i);i.select();let ok=false;try{ok=document.execCommand('copy')}catch(_){}i.remove();return ok};
document.querySelectorAll('[data-copy]').forEach(b=>{
 b.hidden=false;
 b.addEventListener('click',async()=>{
  const t=b.dataset.copy;
  let ok=false;
  try{await navigator.clipboard.writeText(t);ok=true}catch(_){ok=copyOld(t)}
  if(ok){b.textContent='Link copied';return}
  const s=document.createElement('input');s.value=t;s.readOnly=true;s.setAttribute('aria-label','Link to the news item');s.className='copyurl';
  b.replaceWith(s);s.focus();s.select();
 });
});
