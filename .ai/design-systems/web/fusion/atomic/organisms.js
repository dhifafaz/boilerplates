/* Fusion Design System — Organisms JS */

// Toast system
const TOAST_CONFIGS = {
  default: { icon: 'ph-bell',         cls: '',              title: 'Notification', desc: 'You have a new notification.' },
  success: { icon: 'ph-check-circle', cls: 'toast-success', title: 'Order placed!', desc: 'Your order #FUS-8821 has been confirmed.' },
  error:   { icon: 'ph-x-circle',     cls: 'toast-error',   title: 'Payment failed', desc: 'Unable to process payment. Please retry.' },
  warning: { icon: 'ph-warning',      cls: 'toast-warning', title: 'Low stock', desc: 'Only 2 units remaining in your cart.' },
  info:    { icon: 'ph-info',         cls: 'toast-info',    title: 'Heads up!', desc: 'Your wishlist item is back in stock.' },
};

function showToast(type) {
  const container = document.getElementById('toastContainer');
  if (!container) return;
  const cfg  = TOAST_CONFIGS[type] || TOAST_CONFIGS.default;
  const toast = document.createElement('div');
  toast.className = `toast ${cfg.cls}`;
  toast.innerHTML = `
    <i class="ph ${cfg.icon} toast-icon"></i>
    <div class="toast-body">
      <div class="toast-title">${cfg.title}</div>
      <div class="toast-desc">${cfg.desc}</div>
    </div>
    <i class="ph ph-x toast-close" onclick="this.closest('.toast').remove()"></i>
  `;
  container.appendChild(toast);
  setTimeout(() => toast.remove(), 4000);
}

// Command palette keyboard shortcut
document.addEventListener('keydown', e => {
  if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
    e.preventDefault();
    const palette = document.getElementById('cmdPalette');
    if (palette) {
      palette.classList.toggle('open');
      if (palette.classList.contains('open')) {
        const input = palette.querySelector('.command-input');
        if (input) input.focus();
      }
    }
  }
  if (e.key === 'Escape') {
    document.querySelectorAll('.modal-overlay.open, .drawer-overlay.open, .command-palette-overlay.open')
      .forEach(el => el.classList.remove('open'));
  }
});

// Table row selection
document.querySelectorAll('.table tbody tr').forEach(row => {
  const cb = row.querySelector('.checkbox-input');
  if (!cb) return;
  row.addEventListener('click', e => {
    if (e.target.tagName === 'BUTTON' || e.target.closest('button')) return;
    cb.checked = !cb.checked;
    row.classList.toggle('selected', cb.checked);
  });
  cb.addEventListener('change', () => row.classList.toggle('selected', cb.checked));
});

// Select all checkbox
const selectAll = document.querySelector('.table th .checkbox-input');
if (selectAll) {
  selectAll.addEventListener('change', () => {
    document.querySelectorAll('.table tbody .checkbox-input').forEach(cb => {
      cb.checked = selectAll.checked;
      cb.closest('tr').classList.toggle('selected', selectAll.checked);
    });
  });
}
