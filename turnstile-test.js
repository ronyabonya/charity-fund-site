// Temporary: A = default options, B = the options the chat uses. Both under the site's CSP.
(() => {
  const K = '0x4AAAAAAGs0qsBdRj1jqmTY';
  const run = (id, opts) => {
    const r = document.getElementById('r' + id);
    const t = setTimeout(() => { r.textContent = 'Немає відповіді за 20 секунд'; }, 20000);
    window.turnstile.render('#w' + id, Object.assign({
      sitekey: K,
      callback: tok => { clearTimeout(t); r.textContent = '✅ Пройдено'; },
      'error-callback': e => { clearTimeout(t); r.textContent = '❌ Помилка ' + e; return true; },
    }, opts));
  };
  const s = document.createElement('script');
  s.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';
  s.async = true;
  s.onload = () => { run('a', {}); run('b', { appearance: 'interaction-only', size: 'flexible' }); };
  document.head.append(s);
})();
