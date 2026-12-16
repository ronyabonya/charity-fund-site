// "Copy link" button on news pages (KF-061); the other share buttons are plain links
document.querySelectorAll('[data-copy]').forEach(b=>{
 b.hidden=false;
 b.addEventListener('click',async()=>{
  try{await navigator.clipboard.writeText(b.dataset.copy);b.textContent='Посилання скопійовано'}
  catch(_){window.prompt('Скопіюйте посилання:',b.dataset.copy)}
 });
});
