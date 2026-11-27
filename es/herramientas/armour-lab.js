/* Original geometric teaching model. No ballistic claims or stored inputs. */
(() => {
  'use strict';
  const thickness = document.getElementById('plate');
  const angle = document.getElementById('angle');
  if (!thickness || !angle) return;
  const set = (id, value) => { document.getElementById(id).textContent = value; };
  function draw() {
    const t = Number(thickness.value), degrees = Number(angle.value);
    const rad = degrees * Math.PI / 180;
    const distance = t / Math.cos(rad);
    set('plate-label', `${t} mm`);
    set('angle-label', `${degrees}°`);
    set('path', `${distance.toFixed(1)} mm`);
    set('multiple', `${(distance / t).toFixed(2)} × el grosor físico`);
    // Keep the whole crossing in frame, with one consistent scale per drawing.
    const scale = Math.min(1.4, 320 / distance);
    const half = distance * scale / 2;
    const shear = Math.tan(rad);
    const y = 90;
    document.getElementById('slab').setAttribute('points',
      `${260-half-y*shear},${165+y} ${260+half-y*shear},${165+y} ${260+half+y*shear},${165-y} ${260-half+y*shear},${165-y}`);
    document.getElementById('inside').setAttribute('d', `M${260-half} 165H${260+half}`);
    document.getElementById('normal').setAttribute('d', `M260 165L${260+70*Math.cos(rad)} ${165+70*Math.sin(rad)}`);
    document.getElementById('diagram-desc').textContent = `Una placa de ${t} mm a ${degrees} grados respecto a su normal tiene un recorrido geométrico de ${distance.toFixed(1)} mm. No es un modelo de penetración.`;
  }
  thickness.addEventListener('input', draw);
  angle.addEventListener('input', draw);
  document.querySelectorAll('[data-angle]').forEach(button => button.addEventListener('click', () => {
    angle.value = button.dataset.angle; draw();
  }));
  draw();
})();
