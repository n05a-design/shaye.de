<?php
declare(strict_types=1);

define('LD2_APP', true);
define('LD2_ROOT', __DIR__);

require_once LD2_ROOT . '/app/bootstrap.php';

ld2_require_secure_transport();
ld2_start_session();
ld2_send_security_headers(true);

if (!Config::isInstalled()) {
    header('Location: ' . ld2_url('setup.php'));
    exit;
}

if (!Auth::isAuthenticated()) {
    $loginBoot = [
        'apiUrl' => ld2_url('api/index.php'),
        'setupResetUrl' => ld2_url('setup.php?mode=reset'),
        'csrfToken' => $_SESSION['csrf'],
        'https' => ld2_is_https()
    ];
    ?><!doctype html>
<html lang="de" data-theme="system">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%232152cc'/%3E%3Ctext x='16' y='21.5' text-anchor='middle' font-family='system-ui,sans-serif' font-weight='800' font-size='14' fill='white'%3ELD%3C/text%3E%3C/svg%3E">
  <title>Anmelden · Listing Desk V2</title>
  <link rel="stylesheet" href="<?= ld2_esc(ld2_url('assets/css/tokens.css')) ?>">
  <link rel="stylesheet" href="<?= ld2_esc(ld2_url('assets/css/layout.css')) ?>">
  <link rel="stylesheet" href="<?= ld2_esc(ld2_url('assets/css/components.css')) ?>">
</head>
<body>
  <main style="max-width:440px;margin:64px auto;padding:0 16px">
    <div class="card">
      <div class="eyebrow">PRIVATER ARBEITSBEREICH · V2</div>
      <h1 style="margin-bottom:4px">Listing Desk<span style="color:var(--accent)">.</span></h1>
      <p class="muted" style="margin-bottom:18px">Melde dich an, um auf deine eBay-Artikel, Produktfotos, Vorlagen und ChatGPT-Briefings zuzugreifen.</p>
      <?php if (!ld2_is_https() && !ld2_is_local_loopback()): ?>
        <div class="notice warn">Achtung: Verbindung nicht über HTTPS! Rufe deine Subdomain bitte über <code>https://</code> auf.</div>
      <?php endif; ?>
      <form id="loginForm">
        <label class="field">Benutzername
          <input type="text" id="loginUser" required autocomplete="username">
        </label>
        <label class="field" style="margin-top:10px">Passwort
          <input type="password" id="loginPass" required autocomplete="current-password">
        </label>
        <p id="loginError" class="tiny" style="color:var(--danger);margin-top:8px" role="alert"></p>
        <div class="actions-row" style="justify-content:space-between;margin-top:16px">
          <a href="<?= ld2_esc(ld2_url('setup.php?mode=reset')) ?>" class="tiny">Passwort vergessen?</a>
          <button type="submit" class="primary" id="loginSubmit">Anmelden →</button>
        </div>
      </form>
    </div>
  </main>
  <script type="application/json" id="login-boot"><?= json_encode($loginBoot, JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) ?></script>
  <script src="<?= ld2_esc(ld2_url('assets/js/login.js')) ?>"></script>
</body>
</html><?php
    exit;
}

$acc = Auth::readAccount();
$recKey = Auth::ensureRecoveryKey();
$cfg = Config::getRuntimeConfig() ?? [];
$boot = [
    'version' => LD2_VERSION,
    'schemaVersion' => LD2_SCHEMA_VERSION,
    'installId' => hash('sha256', Config::getDataDir() . '|' . ld2_url('')),
    'baseUrl' => ld2_url(''),
    'apiUrl' => ld2_url('api/index.php'),
    'csrfToken' => $_SESSION['csrf'],
    'username' => $acc['username'] ?? '',
    'recoveryKey' => $recKey['recoveryKey'],
    'recoveryKeyVersion' => $recKey['recoveryKeyVersion'],
    'storageMode' => $cfg['storageMode'] ?? 'outside-webroot',
    'limits' => Compat::getLimits(),
    'https' => ld2_is_https()
];
?><!doctype html>
<html lang="de" data-theme="system">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%232152cc'/%3E%3Ctext x='16' y='21.5' text-anchor='middle' font-family='system-ui,sans-serif' font-weight='800' font-size='14' fill='white'%3ELD%3C/text%3E%3C/svg%3E">
  <title>Listing Desk V2 · eBay Artikel Management</title>
  <link rel="stylesheet" href="<?= ld2_esc(ld2_url('assets/css/tokens.css')) ?>">
  <link rel="stylesheet" href="<?= ld2_esc(ld2_url('assets/css/layout.css')) ?>">
  <link rel="stylesheet" href="<?= ld2_esc(ld2_url('assets/css/components.css')) ?>">
  <link rel="stylesheet" href="<?= ld2_esc(ld2_url('assets/css/views.css')) ?>">
  <link rel="stylesheet" href="<?= ld2_esc(ld2_url('assets/css/print.css')) ?>">
</head>
<body>
  <div class="shell">
    <aside class="sidebar">
      <div class="brand">
        <div class="brand-logo" aria-hidden="true">LD</div>
        <div>
          <div class="brand-title">Listing Desk<span class="brand-dot">.</span></div>
          <div class="brand-sub">eBay Studio V2 · Privat</div>
        </div>
      </div>
      <nav class="nav-list" id="ld2-nav" aria-label="Hauptnavigation"></nav>
      <div class="sidebar-quick" id="ld2-sidebar-articles"></div>
    </aside>

    <main class="main">
      <header class="topbar">
        <div class="topbar-left">
          <span class="status-pill" id="ld2-save-status" role="status">Verbinde mit Server…</span>
        </div>
        <div class="topbar-right">
          <button type="button" class="sm primary" id="ld2-quick-new-btn">+ Neuer Artikel</button>
          <button type="button" class="sm" id="ld2-cmd-btn" title="Schnellsuche (⌘K)">Suchen ⌘K</button>
          <button type="button" class="sm" id="ld2-theme-btn" aria-label="Farbschema wechseln">Design: System</button>
          <button type="button" class="sm" id="ld2-import-btn">Import</button>
          <button type="button" class="sm" id="ld2-logout-btn" title="Sicher abmelden">Abmelden</button>
          <input type="file" id="ld2-global-file" accept=".listingpack,.zip,.json,.enc,application/json" hidden>
        </div>
      </header>
      <div class="wrap" id="ld2-app"></div>
    </main>
  </div>

  <dialog id="ld2-dialog" class="ld2-dialog"></dialog>
  <dialog id="ld2-palette" class="ld2-palette"></dialog>
  <div id="toast-stack" class="toast-stack" aria-live="polite"></div>

  <script type="application/json" id="ld2-boot"><?= json_encode($boot, JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) ?></script>
  <script type="module" src="<?= ld2_esc(ld2_url('assets/js/app.js')) ?>"></script>
</body>
</html>
