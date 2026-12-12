// Temporary: shows on screen what happens to the chat's own Turnstile widget.
(() => {
  const bar = document.createElement('div');
  bar.style.cssText = 'position:fixed;top:0;left:0;right:0;z-index:99999;background:#fff3c4;font:bold 18px system-ui;padding:10px;text-align:center';
  bar.textContent = 'Тест: натисніть «Запитати» внизу праворуч';
  document.addEventListener('DOMContentLoaded', () => document.body.append(bar));
  const say = t => { bar.textContent = t; };
  let ts;
  Object.defineProperty(window, 'turnstile', {
    configurable: true,
    get: () => ts,
    set: v => {
      ts = v;
      const render = v.render.bind(v);
      v.render = (el, o) => {
        say('Перевірка запущена…');
        const t0 = Date.now();
        const cb = o.callback, er = o['error-callback'];
        o.callback = tok => { say('✅ Пройдено за ' + ((Date.now() - t0) / 1000).toFixed(1) + ' с'); if (cb) cb(tok); };
        o['error-callback'] = e => { say('❌ Помилка ' + e); if (er) er(e); return true; };
        const box = el.getBoundingClientRect(), cs = getComputedStyle(el);
        console.log('ts box', box.width, box.height, cs.display);
        return render(el, o);
      };
    },
  });
})();
