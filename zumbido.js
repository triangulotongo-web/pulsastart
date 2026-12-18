/* Zumbido de fluorescente generado en el navegador (no descarga nada). */
(function () {
  var b = document.querySelector('[data-zumbido]');
  if (!b) return;
  var ctx, salida, vivo = false, tic;
  function montar() {
    ctx = new (window.AudioContext || window.webkitAudioContext)();
    salida = ctx.createGain(); salida.gain.value = 0; salida.connect(ctx.destination);
    // red eléctrica de 50 Hz: el tubo zumba en 100 Hz y armónicos
    [[100, .5], [200, .25], [300, .12], [400, .08], [1000, .015]].forEach(function (p) {
      var o = ctx.createOscillator(), g = ctx.createGain();
      o.type = p[0] === 100 ? 'sawtooth' : 'sine'; o.frequency.value = p[0] + Math.random() * .6;
      g.gain.value = p[1] * .25; o.connect(g); g.connect(salida); o.start();
    });
    // un poco de soplido
    var n = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate), d = n.getChannelData(0);
    for (var i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * .02;
    var s = ctx.createBufferSource(); s.buffer = n; s.loop = true;
    var f = ctx.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 3000;
    s.connect(f); f.connect(salida); s.start();
  }
  function parpadeo() {
    if (!vivo) return;
    var t = ctx.currentTime;
    if (Math.random() < .25) {           // corte breve, como un tubo que falla
      salida.gain.setValueAtTime(.35, t);
      salida.gain.linearRampToValueAtTime(.05, t + .04);
      salida.gain.linearRampToValueAtTime(.35, t + .12);
    }
    tic = setTimeout(parpadeo, 800 + Math.random() * 3000);
  }
  b.addEventListener('click', function () {
    if (!ctx) montar();
    vivo = !vivo;
    ctx.resume();
    salida.gain.setTargetAtTime(vivo ? .35 : 0, ctx.currentTime, .15);
    b.classList.toggle('on', vivo);
    b.textContent = vivo ? '■ Parar el zumbido' : '▶ Escuchar el zumbido';
    clearTimeout(tic); if (vivo) parpadeo();
  });
})();
