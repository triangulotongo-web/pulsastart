/* Browser-language preference; no geolocation or server request. */
(() => {
  'use strict';
  const KEY = 'pulsastart.language';
  const allowed = ['auto', 'en', 'es'];
  const url = new URL(location.href);
  let mode = 'auto';
  try { const saved = localStorage.getItem(KEY); if (allowed.includes(saved)) mode = saved; } catch (_) {}
  // URL fallback keeps a manual choice usable when storage is unavailable.
  const explicit = url.searchParams.get('lang');
  if (allowed.includes(explicit)) mode = explicit;
  try { if (allowed.includes(explicit)) localStorage.setItem(KEY, mode); } catch (_) {}
  const detected = String(navigator.language || 'en').toLowerCase().startsWith('es') ? 'es' : 'en';
  function destination(preference) {
    const target = preference === 'auto' ? detected : preference;
    const base = url.pathname.replace(/^\/es(?=\/|$)/, '') || '/';
    const next = new URL(url);
    next.pathname = target === 'es' ? '/es' + base : base;
    next.searchParams.set('lang', preference);
    return next;
  }
  const select = document.getElementById('site-language');
  if (select) {
    select.value = mode;
    select.addEventListener('change', () => {
      mode = select.value;
      try { localStorage.setItem(KEY, mode); } catch (_) {}
      location.assign(destination(mode).href);
    });
  }
  const actual = document.documentElement.lang;
  const target = mode === 'auto' ? detected : mode;
  const automaticDestination = destination(mode);
  if (actual !== target && automaticDestination.pathname !== url.pathname) location.replace(automaticDestination.href);
  // Keep choices across navigation even when browser storage is disabled.
  if (mode !== 'auto') {
    for (const link of document.querySelectorAll('a[href]')) {
      const raw = link.getAttribute('href');
      if (!raw || raw.startsWith('#')) continue;
      const next = new URL(raw, location.href);
      if (next.origin === url.origin && /(?:\/|\.html)$/.test(next.pathname)) {
        next.searchParams.set('lang', mode);
        link.href = next.href;
      }
    }
  }
})();
