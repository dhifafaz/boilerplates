/* Fusion Design System — Pages JS */

// Cart quantity controls
document.querySelectorAll('.cart-qty').forEach(qty => {
  const val = qty.querySelector('.cart-qty-val');
  qty.querySelector('.cart-qty-btn:first-child').addEventListener('click', () => {
    const n = parseInt(val.textContent);
    if (n > 1) val.textContent = n - 1;
  });
  qty.querySelector('.cart-qty-btn:last-child').addEventListener('click', () => {
    val.textContent = parseInt(val.textContent) + 1;
  });
});

// Category chip selection
document.querySelectorAll('.category-chip').forEach(chip => {
  chip.addEventListener('click', () => {
    chip.closest('.category-chips').querySelectorAll('.category-chip').forEach(c => c.classList.remove('active'));
    chip.classList.add('active');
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

// Product gallery thumbnail selection
document.querySelectorAll('.product-thumb').forEach(thumb => {
  thumb.addEventListener('click', () => {
    thumb.closest('.product-thumbs').querySelectorAll('.product-thumb').forEach(t => t.classList.remove('active'));
    thumb.classList.add('active');
  });
});

// Wishlist toggle
document.querySelectorAll('.product-card-wishlist').forEach(btn => {
  btn.addEventListener('click', e => {
    e.stopPropagation();
    btn.classList.toggle('active');
    const icon = btn.querySelector('i');
    if (btn.classList.contains('active')) {
      icon.className = 'ph-fill ph-heart-fill';
    } else {
      icon.className = 'ph ph-heart';
    }
  });
});

// Tab switching in PDP
document.querySelectorAll('.pdp-tabs-section .tab-item').forEach(tab => {
  tab.addEventListener('click', () => {
    tab.closest('.tabs-list').querySelectorAll('.tab-item').forEach(t => t.classList.remove('active'));
    tab.classList.add('active');
  });
});

// Sidebar nav active state
document.querySelectorAll('.sidebar-item').forEach(item => {
  item.addEventListener('click', () => {
    item.closest('.sidebar-body, .sidebar-footer').querySelectorAll('.sidebar-item').forEach(i => {
      if (i.closest('.sidebar-footer') !== item.closest('.sidebar-footer') || i.closest('.sidebar-body') !== item.closest('.sidebar-body')) return;
    });
    const sidebar = item.closest('.sidebar');
    sidebar.querySelectorAll('.sidebar-item').forEach(i => i.classList.remove('active'));
    item.classList.add('active');
  });
});
