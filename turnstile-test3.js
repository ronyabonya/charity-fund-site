// Temporary: a banner the test copy of chat.js writes the Turnstile result into.
(() => {
  const bar = document.createElement('div');
  bar.id = 'tsbar';
  bar.style.cssText = 'position:fixed;top:0;left:0;right:0;z-index:99999;background:#fff3c4;color:#000;font:bold 18px system-ui;padding:10px;text-align:center';
  bar.textContent = 'Тест: натисніть «Запитати» внизу праворуч і поставте запитання';
  document.addEventListener('DOMContentLoaded', () => document.body.append(bar));
  let t0 = 0;
  window.tsSay = (kind, x) => {
    if (kind === 'start') { t0 = Date.now(); bar.textContent = 'Перевірка запущена…'; }
    if (kind === 'ok') bar.textContent = '✅ Пройдено за ' + ((Date.now() - t0) / 1000).toFixed(1) + ' с';
    if (kind === 'err') bar.textContent = '❌ Помилка ' + x;
    if (kind === 'sent') bar.textContent += x ? ' · токен надіслано' : ' · токен НЕ надіслано';
  };
})();
