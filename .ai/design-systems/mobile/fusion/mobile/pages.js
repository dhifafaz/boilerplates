/* Pages — interactive behaviours */

/* Filter chips inside pages */
document.querySelectorAll('.filter-bar').forEach(bar => {
  bar.querySelectorAll('.filter-chip').forEach(chip => {
    chip.addEventListener('click', () => {
      bar.querySelectorAll('.filter-chip').forEach(c => c.classList.remove('active'));
      chip.classList.add('active');
    });
  });
});

/* Qty controls */
document.querySelectorAll('.qty-control').forEach(ctrl => {
  const minus = ctrl.querySelector('.qty-btn:first-child');
  const plus  = ctrl.querySelector('.qty-btn:last-of-type');
  const val   = ctrl.querySelector('.qty-value');

  if (minus && plus && val) {
    minus.addEventListener('click', () => {
      const n = parseInt(val.textContent, 10);
      if (n > 1) val.textContent = n - 1;
    });
    plus.addEventListener('click', () => {
      val.textContent = parseInt(val.textContent, 10) + 1;
    });
  }
});
