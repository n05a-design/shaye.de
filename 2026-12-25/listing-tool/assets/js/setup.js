(() => {
  'use strict';
  const boot = JSON.parse(document.getElementById('setup-boot').textContent);
  const root = document.getElementById('setup-app');

  let state = {
    step: 1,
    installCode: '',
    selectedDir: boot.compat.candidates.find(c => c.writable)?.path || boot.compat.candidates[0]?.path || '',
    username: '',
    password: '',
    passwordConfirm: '',
    busy: false,
    error: ''
  };

  function el(tag, attrs = {}, ...children) {
    const node = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (k === 'class') node.className = v;
      else if (k === 'text') node.textContent = v;
      else if (k.startsWith('on') && typeof v === 'function') node.addEventListener(k.slice(2), v);
      else node.setAttribute(k, v);
    }
    for (const ch of children.flat()) {
      if (ch === null || ch === undefined || ch === false) continue;
      node.append(typeof ch === 'string' ? document.createTextNode(ch) : ch);
    }
    return node;
  }

  async function postJson(action, body) {
    const res = await fetch(`${boot.setupUrl}?action=${encodeURIComponent(action)}`, {
      method: 'POST',
      credentials: 'same-origin',
      headers: {
        'Content-Type': 'application/json',
        'X-CSRF-Token': boot.csrfToken
      },
      body: JSON.stringify(body)
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || data.message || `HTTP ${res.status}`);
    return data;
  }

  function render() {
    root.replaceChildren();
    const c = boot.compat;
    const card = el('div', { class: 'card' });

    if (state.error) {
      card.append(el('div', { class: 'notice danger', style: 'margin-bottom:14px', text: state.error }));
    }

    if (state.step === 1) {
      card.append(
        el('div', { class: 'eyebrow', text: 'SCHRITT 1 VON 3' }),
        el('h2', { text: 'Server- & Sicherheitsprüfung' }),
        el('p', { class: 'muted', text: `Installationspfad: ${c.installPath} · PHP ${c.phpVersion}` })
      );

      const list = el('div', { style: 'display:grid;gap:8px;margin:14px 0' });
      for (const chk of c.checks) {
        const cls = chk.status === 'ok' ? 'ok' : (chk.status === 'warn' ? 'warn' : 'danger');
        list.append(
          el('div', { class: `notice ${cls}` },
            el('strong', { text: chk.name + ': ' }),
            el('span', { text: chk.detail })
          )
        );
      }
      card.append(list);

      const hasWritableCandidate = c.candidates.some(x => x.writable);
      if (!hasWritableCandidate) {
        card.append(el('div', {
          class: 'notice danger',
          style: 'margin-bottom:12px',
          text: 'Kein beschreibbarer Speicherordner außerhalb des Webroots gefunden. Bitte Subdomain im CloudPit unterhalb von /html/ einrichten oder Schreibrechte oberhalb von /html prüfen.'
        }));
      }

      const btnNext = el('button', {
        type: 'button',
        class: 'primary',
        text: 'Weiter zur Code-Verifikation →',
        onclick: () => { state.error = ''; state.step = 2; render(); }
      });
      if (!c.criticalPassed) btnNext.disabled = true;
      card.append(el('div', { class: 'actions-row' }, btnNext));
    } else if (state.step === 2) {
      card.append(
        el('div', { class: 'eyebrow', text: 'SCHRITT 2 VON 3' }),
        el('h2', { text: 'Einmaligen Installationscode prüfen' }),
        el('p', { class: 'muted', text: 'Gib den Code aus deiner lokalen Datei INSTALLATIONS-CODE.txt ein.' })
      );
      const inp = el('input', {
        type: 'text',
        id: 'setup-code-input',
        placeholder: 'LD2-XXXX-XXXX-XXXX-XXXX-XXXX',
        value: state.installCode,
        autocomplete: 'off'
      });
      inp.addEventListener('input', e => { state.installCode = e.target.value; });

      const form = el('form', {
        style: 'display:grid;gap:12px;margin-top:12px',
        onsubmit: async e => {
          e.preventDefault();
          state.error = '';
          state.busy = true;
          render();
          try {
            await postJson('verify_code', { installCode: state.installCode.trim() });
            state.step = 3;
          } catch (err) {
            state.error = err.message;
          } finally {
            state.busy = false;
            render();
          }
        }
      },
      el('label', { class: 'field' }, 'Installationscode', inp),
      el('div', { class: 'actions-row' },
        el('button', { type: 'button', text: '← Zurück', onclick: () => { state.error = ''; state.step = 1; render(); } }),
        el('button', { type: 'submit', class: 'primary', id: 'setup-verify-btn', text: state.busy ? 'Prüfe…' : 'Code bestätigen →' })
      ));
      card.append(form);
    } else if (state.step === 3) {
      card.append(
        el('div', { class: 'eyebrow', text: 'SCHRITT 3 VON 3' }),
        el('h2', { text: 'Privaten Speicher & Konto anlegen' }),
        el('p', { class: 'muted', text: 'Alle Daten, Artikel und Fotos werden ausschließlich außerhalb des öffentlichen Webroots gespeichert.' })
      );

      const dirSelect = el('select', { id: 'setup-datadir-select' });
      for (const cand of c.candidates) {
        const opt = el('option', {
          value: cand.path,
          text: `${cand.path} (${cand.writable ? 'beschreibbar' : 'nicht beschreibbar: ' + cand.reason})`
        });
        if (!cand.writable) opt.disabled = true;
        if (cand.path === state.selectedDir) opt.selected = true;
        dirSelect.append(opt);
      }
      dirSelect.addEventListener('change', e => { state.selectedDir = e.target.value; });

      const customInput = el('input', {
        type: 'text',
        id: 'setup-datadir-custom',
        value: state.selectedDir,
        placeholder: '/pfad/ausserhalb/webroot'
      });
      customInput.addEventListener('input', e => { state.selectedDir = e.target.value; });

      const userInp = el('input', { type: 'text', id: 'setup-user', required: 'true', minlength: '3', autocomplete: 'username', value: state.username, placeholder: 'z. B. shaye' });
      userInp.addEventListener('input', e => { state.username = e.target.value; });

      const pwInp = el('input', { type: 'password', id: 'setup-pass', required: 'true', minlength: '12', autocomplete: 'new-password', value: state.password, placeholder: 'Mindestens 12 Zeichen' });
      pwInp.addEventListener('input', e => { state.password = e.target.value; });

      const pw2Inp = el('input', { type: 'password', id: 'setup-pass2', required: 'true', minlength: '12', autocomplete: 'new-password', value: state.passwordConfirm });
      pw2Inp.addEventListener('input', e => { state.passwordConfirm = e.target.value; });

      const form = el('form', {
        style: 'display:grid;gap:12px;margin-top:12px',
        onsubmit: async e => {
          e.preventDefault();
          state.error = '';
          if (state.password !== state.passwordConfirm) {
            state.error = 'Passwörter stimmen nicht überein.';
            render();
            return;
          }
          state.busy = true;
          render();
          try {
            const res = await postJson('complete', {
              username: state.username.trim(),
              password: state.password,
              dataDir: state.selectedDir.trim()
            });
            window.location.href = res.redirect;
          } catch (err) {
            state.error = err.message;
            state.busy = false;
            render();
          }
        }
      },
      c.candidates.length ? el('label', { class: 'field' }, 'Erkannter privater Speicherort', dirSelect) : null,
      el('label', { class: 'field' }, 'Speicherpfad (außerhalb DocumentRoot)', customInput),
      el('label', { class: 'field' }, 'Benutzername (3–64 Zeichen)', userInp),
      el('label', { class: 'field' }, 'Passwort (mind. 12 Zeichen)', pwInp),
      el('label', { class: 'field' }, 'Passwort wiederholen', pw2Inp),
      el('div', { class: 'actions-row' },
        el('button', { type: 'button', text: '← Zurück', onclick: () => { state.error = ''; state.step = 2; render(); } }),
        el('button', { type: 'submit', class: 'primary', id: 'setup-complete-btn', text: state.busy ? 'Richte ein…' : 'Einrichtung abschließen & starten →' })
      ));
      card.append(form);
    }

    root.append(card);
  }

  render();
})();
