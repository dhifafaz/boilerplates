/* Templates — interactive behaviours */

/* Auth tab switching */
document.querySelectorAll('.auth-tab').forEach(tab => {
  tab.addEventListener('click', () => {
    const bar = tab.closest('.auth-tab-bar');
    bar.querySelectorAll('.auth-tab').forEach(t => t.classList.remove('active'));
    tab.classList.add('active');
  });
});

/* Size chip selection */
document.querySelectorAll('.size-chip:not(.unavailable)').forEach(chip => {
  chip.addEventListener('click', () => {
    chip.closest('.size-row').querySelectorAll('.size-chip').forEach(c => c.classList.remove('selected'));
    chip.classList.add('selected');
  });
});
