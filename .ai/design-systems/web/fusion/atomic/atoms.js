/* Fusion Design System — Atoms JS */

// Password visibility toggle
const togglePwd = document.getElementById('togglePwd');
if (togglePwd) {
  togglePwd.addEventListener('click', () => {
    const input = togglePwd.closest('.input-addon-wrap').querySelector('input');
    const isPassword = input.type === 'password';
    input.type = isPassword ? 'text' : 'password';
    togglePwd.classList.toggle('ph-eye', !isPassword);
    togglePwd.classList.toggle('ph-eye-slash', isPassword);
  });
}

// Indeterminate checkbox
const indeterminate = document.getElementById('indeterminate');
if (indeterminate) {
  indeterminate.indeterminate = true;
  indeterminate.addEventListener('change', () => {
    indeterminate.indeterminate = false;
  });
}
