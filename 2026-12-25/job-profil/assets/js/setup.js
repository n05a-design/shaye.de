// Career Studio V8 First-Run Setup Wizard (strict CSP compliant, zero inline scripts)
(() => {
  const boot = JSON.parse(document.getElementById('setup-boot').textContent);
  const root = document.getElementById('setup-app');

  const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  }[c]));

  let codeVerified = false;
  let selectedIdx = Math.max(0, (boot.compat.candidates || []).findIndex(c => c.writable));
  if (selectedIdx < 0) selectedIdx = 0;

  async function postAction(action, payload) {
    const res = await fetch(`${boot.setupUrl}?action=${encodeURIComponent(action)}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-CSRF-Token': boot.csrfToken
      },
      body: JSON.stringify(payload)
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || `Fehler (${res.status})`);
    return data;
  }

  function render() {
    const c = boot.compat;
    const candidates = c.candidates || [];
    const freeGb = c.freeDiskBytes ? (c.freeDiskBytes / (1024 * 1024 * 1024)).toFixed(2) + ' GB frei' : 'unbekannt';
    const maxMb = ((c.limits?.effectiveSingleUploadBytes || 0) / (1024 * 1024)).toFixed(1) + ' MB';

    root.innerHTML = `
      <div class="card">
        <div class="eyebrow">SCHRITT 1 · HOSTING-KOMPATIBILITÄT</div>
        <h2>Systemprüfung (${esc(c.phpVersion)} · Pfad ${esc(c.installPath)})</h2>
        ${!c.criticalPassed ? `<div class="notice danger">Kritische Voraussetzungen fehlen. Bitte behebe die rot markierten Punkte in deinem Hosting-Panel.</div>` : ''}
        ${(c.warnings || []).map(w => `<div class="notice warn">${esc(w)}</div>`).join('')}
        <div>
          ${(c.checks || []).map(chk => `
            <div class="lineitem">
              <div>
                <b>${esc(chk.name)}</b>
                <div class="tiny">${esc(chk.detail)}</div>
              </div>
              <span class="chip ${chk.status === 'ok' ? '' : chk.status === 'warn' ? 'warn' : 'danger'}">${chk.status === 'ok' ? 'OK' : chk.status === 'warn' ? 'Hinweis' : 'Fehler'}</span>
            </div>
          `).join('')}
        </div>
        <p class="tiny" style="margin-top:10px">Upload-Limit pro Request: <b>${esc(maxMb)}</b> (größere Dateien werden automatisch in Chunks übertragen) · Speicherplatz: <b>${esc(freeGb)}</b></p>
      </div>

      ${c.criticalPassed ? `
        <div class="card">
          <div class="eyebrow">SCHRITT 2 · EINMALIGER INSTALLATIONS-CODE</div>
          <h2>Berechtigung bestätigen</h2>
          ${codeVerified ? `
            <div class="notice">Installationscode bestätigt ✓</div>
          ` : `
            <p class="muted">Gib den Installationscode aus deiner separaten Datei <code>INSTALLATIONS-CODE.txt</code> ein (nicht auf den Server hochladen).</p>
            <form id="verifyCodeForm" class="actions-row">
              <input type="text" id="setupCodeInp" required placeholder="CS8-…" style="flex:1;min-width:220px;padding:9px 11px;border-radius:8px;border:1px solid var(--line-strong)">
              <button type="submit" class="primary">Code prüfen</button>
            </form>
            <p id="codeErr" class="tiny" style="color:var(--danger)"></p>
          `}
        </div>
      ` : ''}

      ${c.criticalPassed && codeVerified ? `
        <div class="card">
          <div class="eyebrow">SCHRITT 3 & 4 · KONTO & SICHERER SPEICHERORT</div>
          <h2>Persönliches Konto & Datenspeicher einrichten</h2>
          <form id="completeSetupForm">
            <div class="fields-grid">
              <label class="field">Benutzername (3–64 Zeichen)
                <input type="text" id="setupUser" required minlength="3" maxlength="64" pattern="[A-Za-z0-9._@\\-]+" placeholder="z. B. meinname" autocomplete="username">
              </label>
              <label class="field">Passwort (mind. 12 Zeichen)
                <input type="password" id="setupPass1" required minlength="12" autocomplete="new-password">
              </label>
              <label class="field full">Passwort wiederholen
                <input type="password" id="setupPass2" required minlength="12" autocomplete="new-password">
              </label>
            </div>

            <div style="margin-top:14px">
              <b style="font-size:13.5px">Speicherort wählen:</b>
              ${candidates.map((cand, idx) => `
                <label class="lineitem" style="cursor:pointer">
                  <div style="display:flex;align-items:flex-start;gap:10px">
                    <input type="radio" name="storageChoice" value="${idx}" ${idx === selectedIdx ? 'checked' : ''} ${!cand.writable ? 'disabled' : ''}>
                    <div>
                      <b>${esc(cand.label)}</b>
                      <div class="tiny"><code>${esc(cand.path)}</code> · ${esc(cand.reason)}</div>
                    </div>
                  </div>
                  <span class="chip ${cand.writable ? '' : 'danger'}">${cand.writable ? 'Verfügbar' : 'Gesperrt'}</span>
                </label>
              `).join('')}
            </div>

            <p id="setupErr" class="tiny" style="color:var(--danger);margin-top:10px" role="alert"></p>
            <div class="actions-row" style="margin-top:16px">
              <button type="submit" class="primary" id="setupSubmitBtn">Installation abschließen & Studio öffnen →</button>
            </div>
          </form>
        </div>
      ` : ''}
    `;

    root.querySelector('#verifyCodeForm')?.addEventListener('submit', async e => {
      e.preventDefault();
      const errEl = root.querySelector('#codeErr');
      try {
        errEl.textContent = 'Prüfe…';
        await postAction('verify_code', { installCode: root.querySelector('#setupCodeInp').value });
        codeVerified = true;
        render();
      } catch (err) {
        errEl.textContent = err.message;
      }
    });

    root.querySelectorAll('input[name="storageChoice"]').forEach(r => {
      r.addEventListener('change', () => { selectedIdx = Number(r.value); });
    });

    root.querySelector('#completeSetupForm')?.addEventListener('submit', async e => {
      e.preventDefault();
      const errEl = root.querySelector('#setupErr');
      const btn = root.querySelector('#setupSubmitBtn');
      const u = root.querySelector('#setupUser').value.trim();
      const p1 = root.querySelector('#setupPass1').value;
      const p2 = root.querySelector('#setupPass2').value;
      if (p1 !== p2) {
        errEl.textContent = 'Die beiden Passwörter stimmen nicht überein.';
        return;
      }
      const cand = candidates[selectedIdx];
      if (!cand || !cand.writable) {
        errEl.textContent = 'Bitte ein beschreibbares Speicherverzeichnis wählen.';
        return;
      }

      btn.disabled = true;
      errEl.textContent = 'Prüfe Speicherschutz und richte Studio ein…';
      try {
        const res = await postAction('complete', {
          username: u,
          password: p1,
          dataDir: cand.path,
          storageMode: cand.mode
        });
        window.location.href = res.redirect || 'index.php';
      } catch (err) {
        errEl.textContent = err.message;
        btn.disabled = false;
      }
    });
  }

  render();
})();
