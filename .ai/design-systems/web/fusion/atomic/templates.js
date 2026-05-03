/* Fusion Design System — Templates JS */

// Product gallery thumbnail selection
document.querySelectorAll('.product-thumb').forEach(thumb => {
  thumb.addEventListener('click', () => {
    thumb.closest('.product-thumbs').querySelectorAll('.product-thumb').forEach(t => t.classList.remove('active'));
    thumb.classList.add('active');
  });
});

// Color swatch selection
document.querySelectorAll('.option-swatch-color').forEach(swatch => {
  swatch.addEventListener('click', () => {
    swatch.closest('.option-swatches').querySelectorAll('.option-swatch-color').forEach(s => s.classList.remove('active'));
    swatch.classList.add('active');
  });
});

// Size option selection
document.querySelectorAll('.option-size:not(.out-of-stock)').forEach(size => {
  size.addEventListener('click', () => {
    size.closest('.option-sizes').querySelectorAll('.option-size').forEach(s => s.classList.remove('active'));
    size.classList.add('active');
  });
});

// Settings nav active state
document.querySelectorAll('.settings-nav-item').forEach(item => {
  item.addEventListener('click', () => {
    item.closest('.settings-nav').querySelectorAll('.settings-nav-item').forEach(i => i.classList.remove('active'));
    item.classList.add('active');
  });
});
