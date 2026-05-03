/* Fusion Design System — Molecules JS */

// Search clear button visibility
const searchInput = document.getElementById('searchInput');
const searchClear = document.getElementById('searchClear');
if (searchInput && searchClear) {
  searchInput.addEventListener('input', () => {
    searchClear.style.display = searchInput.value ? 'block' : 'none';
  });
}

// Accordion toggle
function toggleAccordion(trigger) {
  const content = trigger.nextElementSibling;
  const isOpen  = content.classList.contains('open');
  // Close all
  document.querySelectorAll('.accordion-trigger').forEach(t => {
    t.classList.remove('active');
    t.nextElementSibling.classList.remove('open');
  });
  if (!isOpen) {
    trigger.classList.add('active');
    content.classList.add('open');
  }
}

// Underline tab switching
document.querySelectorAll('.tabs:not(.tabs-pills) .tab-item').forEach(tab => {
  tab.addEventListener('click', () => {
    if (tab.getAttribute('aria-disabled')) return;
    const tabs = tab.closest('.tabs');
    tabs.querySelectorAll('.tab-item').forEach(t => t.classList.remove('active'));
    tab.classList.add('active');
    // Show/hide panels
    const panelKey = tab.getAttribute('data-tab');
    if (panelKey) {
      tabs.querySelectorAll('.tab-panel').forEach(p => p.style.display = 'none');
      const panel = document.getElementById('panel-' + panelKey);
      if (panel) panel.style.display = 'block';
    }
  });
});

// Pill tab switching
document.querySelectorAll('.tabs-pills .tab-item').forEach(tab => {
  tab.addEventListener('click', () => {
    tab.closest('.tabs-list').querySelectorAll('.tab-item').forEach(t => t.classList.remove('active'));
    tab.classList.add('active');
  });
});

// OTP auto-advance
document.querySelectorAll('.otp-input').forEach((input, idx, all) => {
  input.addEventListener('input', () => {
    if (input.value && idx < all.length - 1) all[idx + 1].focus();
    input.classList.toggle('filled', !!input.value);
  });
  input.addEventListener('keydown', e => {
    if (e.key === 'Backspace' && !input.value && idx > 0) all[idx - 1].focus();
  });
});

// Close dropdowns on outside click
document.addEventListener('click', e => {
  document.querySelectorAll('.dropdown.open').forEach(d => {
    if (!d.contains(e.target)) d.classList.remove('open');
  });
});
