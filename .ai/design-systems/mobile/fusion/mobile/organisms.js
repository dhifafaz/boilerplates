/* Organisms — interactive behaviours */

/* ── Dropdown ── */
function toggleDropdown(id) {
  const dd = document.getElementById(id);
  const isOpen = dd.classList.contains('open');
  document.querySelectorAll('.dropdown-menu.open').forEach(d => d.classList.remove('open'));
  if (!isOpen) dd.classList.add('open');
}

document.addEventListener('click', e => {
  if (!e.target.closest('.dropdown-wrap')) {
    document.querySelectorAll('.dropdown-menu.open').forEach(d => d.classList.remove('open'));
  }
});

/* ── Dialog ── */
function openDialog(id) {
  const el = document.getElementById(id);
  el.classList.add('open');
  document.body.style.overflow = 'hidden';
}

function closeDialog(id) {
  const el = document.getElementById(id);
  el.classList.remove('open');
  document.body.style.overflow = '';
}

function closeDialogOnOverlay(e, id) {
  if (e.target === e.currentTarget) closeDialog(id);
}

/* ── Toast ── */
let toastId = 0;

function showToast(msg, iconClass, type = 'default') {
  const container = document.getElementById('toast-container');
  const id = `toast-${toastId++}`;

  const toast = document.createElement('div');
  toast.className = `toast ${type !== 'default' ? type : ''}`;
  toast.id = id;
  toast.innerHTML = `
    ${iconClass ? `<i class="ph ${iconClass} toast-icon"></i>` : ''}
    <span class="toast-msg">${msg}</span>
    <button class="toast-close" onclick="removeToast('${id}')"><i class="ph ph-x"></i></button>`;

  container.prepend(toast);
  setTimeout(() => removeToast(id), 4000);
}

function removeToast(id) {
  const el = document.getElementById(id);
  if (!el) return;
  el.style.opacity = '0';
  el.style.transform = 'scale(0.9)';
  el.style.transition = 'all 0.25s ease';
  setTimeout(() => el.remove(), 260);
}

/* ── Calendar ── */
function buildCalendar(year, month) {
  const root = document.getElementById('calendar-root');
  if (!root) return;

  const today = new Date();
  const firstDay = new Date(year, month, 1);
  const lastDay  = new Date(year, month + 1, 0);
  const startDow = firstDay.getDay();

  const monthNames = ['January','February','March','April','May','June',
                      'July','August','September','October','November','December'];

  const days = [];
  for (let i = 0; i < startDow; i++) {
    const d = new Date(year, month, -startDow + i + 1);
    days.push({ date: d, other: true });
  }
  for (let d = 1; d <= lastDay.getDate(); d++) {
    days.push({ date: new Date(year, month, d), other: false });
  }
  while (days.length < 42) {
    const d = new Date(year, month + 1, days.length - lastDay.getDate() - startDow + 1);
    days.push({ date: d, other: true });
  }

  const isToday = d => d.toDateString() === today.toDateString();

  root.innerHTML = `
    <div class="calendar">
      <div class="calendar-header">
        <button class="btn btn-ghost btn-icon btn-sm" onclick="buildCalendar(${month === 0 ? year - 1 : year},${month === 0 ? 11 : month - 1})">
          <i class="ph ph-caret-left"></i>
        </button>
        <span class="calendar-month">${monthNames[month]} ${year}</span>
        <button class="btn btn-ghost btn-icon btn-sm" onclick="buildCalendar(${month === 11 ? year + 1 : year},${month === 11 ? 0 : month + 1})">
          <i class="ph ph-caret-right"></i>
        </button>
      </div>
      <div class="calendar-grid">
        <div class="calendar-weekdays">
          ${['Su','Mo','Tu','We','Th','Fr','Sa'].map(d => `<div class="calendar-weekday">${d}</div>`).join('')}
        </div>
        <div class="calendar-days">
          ${days.map(({ date, other }) => `
            <div class="cal-day ${other ? 'other-month' : ''} ${isToday(date) ? 'today' : ''}"
                 onclick="selectDay(this)">
              ${date.getDate()}
            </div>`).join('')}
        </div>
      </div>
    </div>`;
}

function selectDay(el) {
  document.querySelectorAll('.cal-day.selected').forEach(d => d.classList.remove('selected'));
  el.classList.add('selected');
}

/* ── Filter chips ── */
function selectFilter(el) {
  el.closest('.filter-bar').querySelectorAll('.filter-chip').forEach(c => c.classList.remove('active'));
  el.classList.add('active');
}

/* ── Drawer ── */
function openDrawer() {
  document.getElementById('drawer-overlay').classList.add('open');
  document.getElementById('main-drawer').classList.add('open');
  document.body.style.overflow = 'hidden';
}

function closeDrawer() {
  document.getElementById('drawer-overlay').classList.remove('open');
  document.getElementById('main-drawer').classList.remove('open');
  document.body.style.overflow = '';
}

/* Init */
document.addEventListener('DOMContentLoaded', () => {
  const now = new Date();
  buildCalendar(now.getFullYear(), now.getMonth());
});
