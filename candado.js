/* Candado: la web solo se ve con contraseña mientras se rehace.
   No es seguridad de verdad (el código es público); solo cierra la puerta.
   Para quitarlo: python _datos/candado.py --quitar */
(function () {
  var HASH = '3ec8dce15c811d2e574baf7cf994900c0dce49423249a38c322c30e2552f97d8';
  var KEY = 'pulsastart-candado';
  try { if (localStorage.getItem(KEY) === HASH) return; } catch (e) {}

  var css = document.createElement('style');
  css.id = 'candado-css';
  css.textContent =
    'body>*:not(#candado){display:none!important}' +
    'html,body{background:#f4efe3!important;margin:0}' +
    '#candado{position:fixed;inset:0;display:flex;align-items:center;justify-content:center;' +
    'font-family:"IBM Plex Sans",system-ui,sans-serif;color:#2b2b22}' +
    '#candado form{background:#fffdf7;border:1px solid #d8d0bc;border-radius:10px;padding:28px 26px;' +
    'width:min(340px,88vw);box-shadow:0 8px 30px rgba(0,0,0,.08)}' +
    '#candado h1{font:600 20px/1.3 "Source Serif 4",Georgia,serif;margin:0 0 6px}' +
    '#candado p{margin:0 0 16px;font-size:14px;color:#6b6653}' +
    '#candado input{width:100%;box-sizing:border-box;padding:10px 12px;font-size:16px;' +
    'border:1px solid #c9c0a8;border-radius:6px;background:#fff}' +
    '#candado button{margin-top:12px;width:100%;padding:10px;font-size:15px;font-weight:600;' +
    'background:#46552f;color:#fff;border:0;border-radius:6px;cursor:pointer}' +
    '#candado .mal{color:#a33;font-size:13px;margin:10px 0 0;min-height:1em}';
  document.documentElement.appendChild(css);

  async function sha(t) {
    var b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(t));
    return Array.from(new Uint8Array(b)).map(function (x) { return x.toString(16).padStart(2, '0'); }).join('');
  }

  function montar() {
    var d = document.createElement('div');
    d.id = 'candado';
    d.innerHTML =
      '<form><h1>Web en obras</h1><p>Solo con contraseña.</p>' +
      '<input type="password" autocomplete="current-password" placeholder="Contraseña" autofocus>' +
      '<button type="submit">Entrar</button><p class="mal"></p></form>';
    document.body.appendChild(d);
    var f = d.querySelector('form'), i = d.querySelector('input'), m = d.querySelector('.mal');
    i.focus();
    f.addEventListener('submit', async function (ev) {
      ev.preventDefault();
      var h = await sha('pulsastart:' + i.value.trim());
      if (h === HASH) {
        try { localStorage.setItem(KEY, HASH); } catch (e) {}
        d.remove(); css.remove();
      } else {
        m.textContent = 'No es esa.'; i.select();
      }
    });
  }
  if (document.body) montar(); else document.addEventListener('DOMContentLoaded', montar);
})();
