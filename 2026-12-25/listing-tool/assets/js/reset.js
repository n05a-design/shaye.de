(() => {
  'use strict';
  const form = document.getElementById('resetForm');
  if (!form) return;
  const msg = document.getElementById('resetMsg');
  form.addEventListener('submit', async e => {
    e.preventDefault();
    msg.textContent = '';
    const fd = new FormData();
    fd.append('action', 'do_reset');
    fd.append('csrf', document.getElementById('resetCsrf').value);
    fd.append('resetToken', document.getElementById('resetToken').value.trim());
    fd.append('newPassword', document.getElementById('resetNewPw').value);
    try {
      const res = await fetch(window.location.href, { method: 'POST', credentials: 'same-origin', body: fd });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
      window.location.href = data.redirect || 'index.php';
    } catch (err) {
      msg.textContent = err.message;
    }
  });
})();
