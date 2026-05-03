/* Atoms — interactive behaviours */

function togglePwd() {
  const el = document.getElementById('pwd');
  const icon = document.getElementById('pwd-icon');
  if (!el) return;
  const isHidden = el.type === 'password';
  el.type = isHidden ? 'text' : 'password';
  icon.className = isHidden ? 'ph ph-eye-slash' : 'ph ph-eye';
}

function updateSlider(sliderId, valId, unit, prefix = false) {
  const slider = document.getElementById(sliderId);
  const valEl  = document.getElementById(valId);
  if (!slider || !valEl) return;
  const val = slider.value;
  valEl.textContent = prefix ? `${unit}${val}` : `${val}${unit}`;
  const pct = ((val - slider.min) / (slider.max - slider.min)) * 100;
  slider.style.backgroundSize = `${pct}% 100%`;
}

function handleSwitch(el, labelId) {
  const lbl = document.getElementById(labelId);
  if (!lbl) return;
  const strong = lbl.querySelector('strong');
  if (strong) strong.textContent = el.checked ? 'On' : 'Off';
}

/* Indeterminate checkbox */
document.addEventListener('DOMContentLoaded', () => {
  const cb = document.getElementById('indeterminate-cb');
  if (cb) cb.indeterminate = true;

  /* Slider initial fill */
  ['vol-slider', 'price-slider'].forEach(id => {
    const el = document.getElementById(id);
    if (!el) return;
    const pct = ((el.value - el.min) / (el.max - el.min)) * 100;
    el.style.backgroundSize = `${pct}% 100%`;
  });

  /* Swatch tooltips via title already handled by CSS :hover */
});
