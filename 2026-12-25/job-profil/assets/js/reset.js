// Career Studio V8 Documented FTP-Token Password Reset Script
(() => {
  const form = document.getElementById('resetForm');
  const msg = document.getElementById('resetMsg');
  form?.addEventListener('submit', async e => {
    e.preventDefault();
    msg.textContent = '';
    const fd = new URLSearchParams();
    fd.set('action', 'do_reset');
    fd.set('csrf', document.getElementById('resetCsrf').value);
    fd.set('resetToken', document.getElementById('resetToken').value.trim());
    fd.set('newPassword', document.getElementById('resetNewPw').value);

    try {
      const res = await fetch(window.location.href, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded',
          'X-CSRF-Token': document.getElementById('resetCsrf').value
        },
        body: fd.toString()
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(data.error || 'Reset fehlgeschlagen.');
      window.location.href = data.redirect || 'index.php';
    } catch (err) {
      msg.textContent = err.message;
    }
  });
})();
