(() => {
  'use strict';
  const boot = JSON.parse(document.getElementById('login-boot').textContent);
  const form = document.getElementById('loginForm');
  const errEl = document.getElementById('loginError');
  const btn = document.getElementById('loginSubmit');

  form.addEventListener('submit', async e => {
    e.preventDefault();
    errEl.textContent = '';
    btn.disabled = true;
    try {
      const url = new URL(boot.apiUrl, window.location.href);
      url.searchParams.set('route', 'auth/login');
      const res = await fetch(url.toString(), {
        method: 'POST',
        credentials: 'same-origin',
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
        throw new Error(data.message || data.error || `HTTP ${res.status}`);
      }
      window.location.reload();
    } catch (err) {
      errEl.textContent = err.message;
      btn.disabled = false;
    }
  });
})();
