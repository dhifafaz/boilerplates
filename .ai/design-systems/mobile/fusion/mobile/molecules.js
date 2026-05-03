/* Molecules — interactive behaviours */

function selectRadioCard(el, groupName) {
  document.querySelectorAll(`[name="${groupName}"]`).forEach(r => {
    r.closest('.radio-card').classList.remove('selected');
    r.checked = false;
  });
  el.classList.add('selected');
  const radio = el.querySelector('input[type="radio"]');
  if (radio) radio.checked = true;
}

function selectSegment(el) {
  const parent = el.closest('.segmented');
  parent.querySelectorAll('.segmented-item').forEach(b => b.classList.remove('active'));
  el.classList.add('active');
}

function toggleAccordion(id) {
  const item = document.getElementById(id);
  item.classList.toggle('open');
}

function dismissAlert(id) {
  const el = document.getElementById(id);
  if (el) { el.style.opacity = '0'; el.style.transform = 'translateY(-8px)'; setTimeout(() => el.remove(), 300); }
}

function togglePopover(id) {
  const pop = document.getElementById(id);
  const isOpen = pop.classList.contains('open');
  document.querySelectorAll('.popover.open').forEach(p => p.classList.remove('open'));
  if (!isOpen) pop.classList.add('open');
}

document.addEventListener('click', e => {
  if (!e.target.closest('.popover-wrap')) {
    document.querySelectorAll('.popover.open').forEach(p => p.classList.remove('open'));
  }
});

function triggerUpload() { document.getElementById('file-input').click(); }

function handleFiles(files) {
  const list = document.getElementById('file-list');
  Array.from(files).forEach(file => {
    const item = document.createElement('div');
    item.className = 'upload-file-item';
    const icon = file.type.startsWith('image') ? 'ph-image' : 'ph-file';
    const size = file.size > 1048576
      ? `${(file.size / 1048576).toFixed(1)} MB`
      : `${Math.round(file.size / 1024)} KB`;
    item.innerHTML = `
      <i class="ph ${icon} upload-file-icon"></i>
      <div class="upload-file-info">
        <div class="upload-file-name">${file.name}</div>
        <div class="upload-file-size">${size}</div>
      </div>
      <button class="upload-file-remove" onclick="this.closest('.upload-file-item').remove()"><i class="ph ph-x"></i></button>`;
    list.appendChild(item);
  });
}

function handleDrop(e) {
  e.preventDefault();
  document.getElementById('upload-zone').classList.remove('dragover');
  handleFiles(e.dataTransfer.files);
}

/* OTP auto-advance */
document.querySelectorAll('.otp-input').forEach((input, i, inputs) => {
  input.addEventListener('input', () => {
    if (input.value && i < inputs.length - 1) inputs[i + 1].focus();
  });
  input.addEventListener('keydown', e => {
    if (e.key === 'Backspace' && !input.value && i > 0) inputs[i - 1].focus();
  });
});
