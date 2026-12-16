// "Copy link" button on news pages (KF-061); the other share buttons are plain links
const copyOld=t=>{const i=document.createElement('textarea');i.value=t;i.setAttribute('readonly','');i.style.cssText='position:fixed;opacity:0';document.body.append(i);i.select();let ok=false;try{ok=document.execCommand('copy')}catch(_){}i.remove();return ok};
document.querySelectorAll('[data-copy]').forEach(b=>{
 b.hidden=false;
 b.addEventListener('click',async()=>{
  const t=b.dataset.copy;
  let ok=false;
  try{await navigator.clipboard.writeText(t);ok=true}catch(_){ok=copyOld(t)}
  if(ok){b.textContent='Посилання скопійовано';return}
  // some in-app browsers allow no copying at all: show the address so it can be copied by hand
  const s=document.createElement('input');s.value=t;s.readOnly=true;s.setAttribute('aria-label','Посилання на новину');s.className='copyurl';
  b.replaceWith(s);s.focus();s.select();
 });
});
