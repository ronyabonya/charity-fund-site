// Made by tools/build_en.py from assistant/chat.js, do not edit here.
(() => {
const KF_ERR={"Вкажіть ім'я.": "Enter your name.", "Ім'я задовге: до 100 символів.": "The name is too long: 100 characters at most.", "Перевірте адресу пошти.": "Check the email address.", "Оберіть тему.": "Choose a topic.", "Напишіть повідомлення, хоча б одне речення.": "Write a message, at least one sentence.", "Повідомлення задовге: до 2000 символів.": "The message is too long: 2000 characters at most.", "Забагато повідомлень. Спробуйте за 10 хвилин або напишіть на karpinskyy.fund@gmail.com.": "Too many messages. Try again in 10 minutes or write to karpinskyy.fund@gmail.com.", "Задовге повідомлення.": "The message is too long.", "Не вдалося перевірити, що ви не робот. Оновіть сторінку й спробуйте ще раз.": "We could not check that you are not a robot. Refresh the page and try again.", "Не вдалося надіслати. Напишіть, будь ласка, на karpinskyy.fund@gmail.com.": "The message could not be sent. Please write to karpinskyy.fund@gmail.com.", "Помічник зараз недоступний.": "The assistant is unavailable right now.", "Забагато запитань поспіль. Спробуйте за кілька хвилин.": "Too many questions in a row. Try again in a few minutes."};const KF_SRV=m=>m&&(KF_ERR[m]||'Something went wrong. Please try again.');
  const AI_URL = 'https://kf-assistant.drugaposhta64.workers.dev';
  const TURNSTILE_SITEKEY = '0x4AAAAAAGs0qsBdRj1jqmTY';

  const EMAIL = 'karpinskyy.fund@gmail.com';
  const SUGGEST = ['What is “My First Scholarship”?', 'How do I become a volunteer?', 'What is the latest news?', 'How do I contact the foundation?'];
  const icon = '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M12 3l1.9 4.6L18.5 9.5l-4.6 1.9L12 16l-1.9-4.6L5.5 9.5l4.6-1.9z" fill="currentColor"/><path d="M18.5 15l.9 2.1 2.1.9-2.1.9-.9 2.1-.9-2.1-2.1-.9 2.1-.9z" fill="currentColor"/></svg>';

  const fab = document.createElement('button');
  fab.type = 'button';
  fab.className = 'ai-fab';
  fab.setAttribute('aria-label', 'Open the assistant');
  fab.innerHTML = icon + '<span>Ask</span>';

  const panel = document.createElement('section');
  panel.className = 'ai-panel';
  panel.hidden = true;
  panel.setAttribute('aria-label', 'Foundation assistant');
  panel.innerHTML = `
    <div class="ai-head"><span class="dot">${icon}</span><div><b>Foundation assistant</b><small>Artificial intelligence · can make mistakes</small></div>
      <button type="button" class="ai-x" aria-label="Close the assistant"><svg width="12" height="12" viewBox="0 0 14 14" aria-hidden="true"><path d="M2 2l10 10M12 2L2 12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></button></div>
    <div class="ai-log" role="log" aria-live="polite"></div>
    <div class="ai-chips"></div>
    <form class="ai-form"><textarea rows="1" maxlength="1000" placeholder="Ask about the foundation…" aria-label="Your question"></textarea>
      <button type="submit" aria-label="Send" disabled><svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 19V5M5 12l7-7 7 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></button></form>
    <div class="ai-ts"></div>
    <p class="ai-note">Do not send personal data (<a href="privacy.html">how we handle it</a>). For exact answers: <a href="mailto:${EMAIL}">${EMAIL}</a></p>`;
  const css = document.createElement('link');
  css.rel = 'stylesheet';
  css.href = '../assistant/chat.css?v=4';
  css.onload = () => document.body.append(fab, panel);
  document.head.append(css);

  const log = panel.querySelector('.ai-log');
  const chips = panel.querySelector('.ai-chips');
  const form = panel.querySelector('.ai-form');
  const input = form.querySelector('textarea');
  const send = form.querySelector('button');
  const history = [];
  let busy = false;

  const esc = s => s.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const safeHref = h => /^#[a-z0-9-]+$/i.test(h) || /^mailto:[^\s"]+$/.test(h) || /^tel:\+?[\d ]+$/.test(h) ||
    /^https:\/\/www\.(instagram|facebook)\.com\/karpinskyy\.foundation\/?$/.test(h);
  function render(md) {
    const inline = t => esc(t)
      .replace(/\*\*([^*]+)\*\*/g, '<b>$1</b>')
      .replace(/\[([^\]]+)\]\(((?:[^()\s]|\([^()\s]*\))+)\)/g, (m, txt, href) => {
        href = href.replace(/&amp;/g, '&');
        if (!safeHref(href)) return txt;
        const ext = href.startsWith('https:');
        return `<a href="${esc(href)}"${ext ? ' target="_blank" rel="noopener"' : ''}>${txt}</a>`;
      })
      .replace(/(^|[\s(]|<b>)([\w.+-]+@[\w-]+\.[\w.]+)/g, '$1<a href="mailto:$2">$2</a>');
    return md.trim().split(/\n{2,}/).map(block => {
      const lines = block.split('\n');
      if (lines.every(l => /^\s*[-•*]\s+/.test(l))) {
        return '<ul>' + lines.map(l => '<li>' + inline(l.replace(/^\s*[-•*]\s+/, '')) + '</li>').join('') + '</ul>';
      }
      return '<p>' + lines.map(inline).join('<br>') + '</p>';
    }).join('');
  }

  function bubble(role, html) {
    const el = document.createElement('div');
    el.className = 'ai-msg ' + role;
    el.innerHTML = html;
    log.append(el);
    log.scrollTop = log.scrollHeight;
    return el;
  }

  function showChips() {
    chips.innerHTML = SUGGEST.map(s => `<button type="button">${esc(s)}</button>`).join('');
  }
  let tsId = null, tsToken = '', tsLoading = false;
  const tsWait = [];
  function loadTurnstile() {
    if (!TURNSTILE_SITEKEY || tsId !== null || tsLoading) return;
    tsLoading = true;
    const s = document.createElement('script');
    s.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';
    s.async = true;
    s.onload = () => {
      tsId = window.turnstile.render(panel.querySelector('.ai-ts'), {
        sitekey: TURNSTILE_SITEKEY, appearance: 'interaction-only', size: 'flexible',
        callback: t => { const w = tsWait.shift(); if (w) w(t); else tsToken = t; },
        'expired-callback': () => { tsToken = ''; },
        'error-callback': () => { tsToken = ''; tsWait.splice(0).forEach(w => w('')); },
      });
    };
    document.head.append(s);
  }
  function humanToken() {
    if (!TURNSTILE_SITEKEY) return Promise.resolve(undefined);
    loadTurnstile();
    if (tsToken) { const t = tsToken; tsToken = ''; return Promise.resolve(t); }
    return new Promise(res => {
      const f = t => res(t);
      tsWait.push(f);
      setTimeout(() => { const k = tsWait.indexOf(f); if (k >= 0) { tsWait.splice(k, 1); res(''); } }, 15000);
    });
  }
  function nextToken() {
    if (tsId !== null) try { window.turnstile.reset(tsId); } catch (_) { /* widget gone */ }
  }

  let greeted = false;
  function open() {
    panel.hidden = false;
    loadTurnstile();
    fab.classList.add('hide');
    if (!greeted) {
      greeted = true;
      bubble('bot', render('Hello! I am the Karpinskyy Foundation assistant. Ask me about the “My First Scholarship” programme, our projects, news or how to get involved.'));
      showChips();
    }
    setTimeout(() => input.focus(), 50);
  }
  function close() {
    panel.hidden = true;
    fab.classList.remove('hide');
    fab.focus();
  }

  async function ask(text) {
    text = text.trim().slice(0, 1000);
    if (!text || busy) return;
    busy = true;
    send.disabled = true;
    chips.innerHTML = '';
    bubble('me', esc(text));
    history.push({ role: 'user', content: text });
    const out = bubble('bot wait', '<i></i><i></i><i></i>');
    let answer = '';
    try {
      if (!AI_URL) throw new Error('not configured');
      const token = await humanToken();
      nextToken();
      const r = await fetch(AI_URL, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ messages: history.slice(-12), token }),
      });
      if (!r.ok || !r.body) {
        const e = await r.json().catch(() => ({}));
        throw new Error(KF_SRV(e.error) || 'HTTP ' + r.status);
      }
      out.className = 'ai-msg bot typing';
      const reader = r.body.getReader();
      const dec = new TextDecoder();
      for (;;) {
        const { value, done } = await reader.read();
        if (done) break;
        answer += dec.decode(value, { stream: true });
        out.innerHTML = render(answer);
        log.scrollTop = log.scrollHeight;
      }
      if (!answer.trim()) throw new Error('empty');
      history.push({ role: 'assistant', content: answer });
    } catch (e) {
      history.pop();
      const why = e.message && Object.values(KF_ERR).includes(e.message) ? e.message + ' ' : '';
      answer = why + (AI_URL ? 'Could not get an answer.' : 'The assistant is still being set up.') +
        ` Write to the foundation at ${EMAIL} or call +38 050 406 65 54.`;
    }
    out.className = 'ai-msg bot';
    out.innerHTML = render(answer);
    log.scrollTop = log.scrollHeight;
    busy = false;
    send.disabled = !input.value.trim();
  }

  fab.addEventListener('click', open);
  panel.querySelector('.ai-x').addEventListener('click', close);
  panel.addEventListener('keydown', e => { if (e.key === 'Escape') close(); });
  chips.addEventListener('click', e => { const b = e.target.closest('button'); if (b) ask(b.textContent); });
  form.addEventListener('submit', e => {
    e.preventDefault();
    if (busy || !input.value.trim()) return;
    const t = input.value; input.value = ''; input.style.height = ''; ask(t);
  });
  input.addEventListener('input', () => {
    send.disabled = busy || !input.value.trim();
    input.style.height = '';
    input.style.height = Math.min(input.scrollHeight, 120) + 'px';
  });
  input.addEventListener('keydown', e => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); form.requestSubmit(); } });
  log.addEventListener('click', e => {
    const a = e.target.closest('a[href^="#"]');
    if (a && matchMedia('(max-width:560px)').matches) close();
  });
})();
