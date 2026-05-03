/* ============================================================
   TACTICAL DESIGN SYSTEM — Catalog Interactions
   ============================================================ */

/* ── Smooth scroll & active sidebar link ── */
function initSidebarNav() {
  const links = document.querySelectorAll('.sidebar-link[href^="#"]');
  const sections = [];

  links.forEach(link => {
    const id = link.getAttribute('href').slice(1);
    const el = document.getElementById(id);
    if (el) sections.push({ link, el });

    link.addEventListener('click', e => {
      e.preventDefault();
      el?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  });

  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const match = sections.find(s => s.el === entry.target);
        if (match) {
          links.forEach(l => l.classList.remove('active'));
          match.link.classList.add('active');
        }
      }
    });
  }, { threshold: 0, rootMargin: '-10% 0px -80% 0px' });

  sections.forEach(s => observer.observe(s.el));
}

/* ── Accordion ── */
function initAccordions() {
  document.querySelectorAll('.accordion-trigger').forEach(trigger => {
    trigger.addEventListener('click', () => {
      const item = trigger.closest('.accordion-item');
      const isOpen = item.classList.contains('open');

      // Close siblings if needed
      item.classList.toggle('open', !isOpen);
    });
  });
}

/* ── Switch toggle ── */
function initSwitches() {
  document.querySelectorAll('.switch[data-toggle]').forEach(sw => {
    sw.addEventListener('click', () => {
      if (!sw.classList.contains('disabled')) {
        sw.classList.toggle('on');
      }
    });
  });
}

/* ── Checkbox toggle ── */
function initCheckboxes() {
  document.querySelectorAll('.checkbox[data-toggle]').forEach(cb => {
    cb.addEventListener('click', () => {
      if (!cb.classList.contains('disabled')) {
        cb.classList.toggle('checked');
      }
    });
  });
}

/* ── Radio toggle ── */
function initRadios() {
  document.querySelectorAll('.radio-group-interactive').forEach(group => {
    group.querySelectorAll('.radio').forEach(r => {
      r.addEventListener('click', () => {
        group.querySelectorAll('.radio').forEach(x => x.classList.remove('checked'));
        r.classList.add('checked');
      });
    });
  });
}

/* ── Tab navigation ── */
function initTabs() {
  document.querySelectorAll('.tab-bar[data-tabs]').forEach(bar => {
    const contentId = bar.dataset.tabs;
    const panels = document.querySelectorAll(`[data-tab-panel="${contentId}"]`);

    bar.querySelectorAll('.tab-item').forEach((tab, i) => {
      tab.addEventListener('click', () => {
        bar.querySelectorAll('.tab-item').forEach(t => t.classList.remove('active'));
        tab.classList.add('active');

        panels.forEach((p, j) => {
          p.style.display = j === i ? 'block' : 'none';
        });
      });
    });
  });
}

/* ── Search / filter ── */
function initSearch() {
  const searchInput = document.querySelector('#catalog-search');
  if (!searchInput) return;

  searchInput.addEventListener('input', () => {
    const q = searchInput.value.trim().toLowerCase();
    document.querySelectorAll('.component-section').forEach(section => {
      const name = section.querySelector('.component-section-title')?.textContent.toLowerCase() ?? '';
      section.style.display = !q || name.includes(q) ? '' : 'none';
    });
  });
}

/* ── Progress bar animation on scroll ── */
function initProgressBars() {
  const fills = document.querySelectorAll('.progress-fill[data-value]');

  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const fill = entry.target;
        fill.style.width = fill.dataset.value + '%';
        observer.unobserve(fill);
      }
    });
  }, { threshold: 0.5 });

  fills.forEach(fill => {
    fill.style.width = '0%';
    observer.observe(fill);
  });
}

/* ── Copy hex on color swatch click ── */
function initColorSwatches() {
  document.querySelectorAll('.color-swatch').forEach(swatch => {
    swatch.addEventListener('click', () => {
      const hex = swatch.querySelector('.color-swatch-label')?.textContent;
      if (!hex) return;

      navigator.clipboard.writeText(hex).catch(() => {});

      const dot = swatch.querySelector('.color-swatch-dot');
      const prev = dot.style.outline;
      dot.style.outline = '2px solid #7CD2F3';
      setTimeout(() => { dot.style.outline = prev; }, 800);
    });

    swatch.title = 'Click to copy hex';
  });
}

/* ── OTP keyboard input ── */
function initOTPInputs() {
  document.querySelectorAll('.otp-cell[contenteditable]').forEach((cell, i, cells) => {
    cell.addEventListener('keydown', e => {
      if (e.key === 'Backspace' && !cell.textContent && cells[i - 1]) {
        cells[i - 1].focus();
      }
    });

    cell.addEventListener('input', () => {
      const v = cell.textContent.replace(/\D/g, '');
      cell.textContent = v.slice(-1);
      cell.classList.toggle('filled', !!v);
      if (v && cells[i + 1]) cells[i + 1].focus();
    });
  });
}

/* ── Tooltip on hover ── */
function initTooltipHovers() {
  document.querySelectorAll('[data-tooltip]').forEach(el => {
    const text = el.dataset.tooltip;
    let tip;

    el.addEventListener('mouseenter', () => {
      tip = document.createElement('div');
      tip.className = 'tooltip tooltip-top';
      tip.textContent = text;
      document.body.appendChild(tip);

      const r = el.getBoundingClientRect();
      const tr = tip.getBoundingClientRect();
      tip.style.position = 'fixed';
      tip.style.top = (r.top - tr.height - 8) + 'px';
      tip.style.left = (r.left + r.width / 2 - tr.width / 2) + 'px';
      tip.style.zIndex = '9999';
    });

    el.addEventListener('mouseleave', () => {
      tip?.remove();
    });
  });
}

/* ── Drawer Menu toggle ── */
function initDrawerMenus() {
  document.querySelectorAll('.drawer-icon-sidebar').forEach(sidebar => {
    const btns = sidebar.querySelectorAll('.drawer-icon-btn');
    btns.forEach(btn => {
      btn.addEventListener('click', () => {
        btns.forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
      });
    });
  });

  document.querySelectorAll('.drawer-list').forEach(list => {
    const items = list.querySelectorAll('.drawer-item');
    items.forEach(item => {
      item.addEventListener('click', () => {
        items.forEach(i => i.classList.remove('active'));
        item.classList.add('active');
      });
    });
  });
}

/* ── Bootstrap all ── */
document.addEventListener('DOMContentLoaded', () => {
  initSidebarNav();
  initAccordions();
  initSwitches();
  initCheckboxes();
  initRadios();
  initTabs();
  initSearch();
  initProgressBars();
  initColorSwatches();
  initOTPInputs();
  initTooltipHovers();
  initDrawerMenus();
});
