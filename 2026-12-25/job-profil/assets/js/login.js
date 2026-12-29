// Career Studio V8 Login Script (strict CSP compliant)
(() => {
  const boot = JSON.parse(document.getElementById('login-boot').textContent);
  const form = document.getElementById('loginForm');
  const errEl = document.getElementById('loginError');
  const btn = document.getElementById('loginSubmit');

  form?.addEventListener('submit', async e => {
    e.preventDefault();
    errEl.textContent = '';
    btn.disabled = true;
    try {
      const res = await fetch(`${boot.apiUrl}?route=auth/login`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRF-Token': boot.csrfToken
        },
        body: JSON.stringify({
          username: document.getElementById('loginUser').value.trim(),
          password: document.getElementById('loginPass').value
        })
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        throw new Error(data.message || data.error || 'Anmeldung fehlgeschlagen.');
      }
      window.location.reload();
    } catch (err) {
      errEl.textContent = err.message;
      btn.disabled = false;
    }
  });
})();
