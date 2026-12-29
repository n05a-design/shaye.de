<?php
declare(strict_types=1);

define('CS8_APP', true);
define('CS8_ROOT', __DIR__);

require_once CS8_ROOT . '/app/bootstrap.php';

cs8_require_secure_transport();
cs8_start_session();
cs8_send_security_headers(true);

if (!Config::isInstalled()) {
    header('Location: ' . cs8_url('setup.php'));
    exit;
}

if (!Auth::isAuthenticated()) {
    $loginBoot = [
        'apiUrl' => cs8_url('api/index.php'),
        'setupResetUrl' => cs8_url('setup.php?mode=reset'),
        'csrfToken' => $_SESSION['csrf'],
        'https' => cs8_is_https()
    ];
    ?><!doctype html>
<html lang="de" data-theme="system">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Anmelden · Career Studio V8</title>
  <link rel="stylesheet" href="<?= cs8_esc(cs8_url('assets/css/tokens.css')) ?>">
  <link rel="stylesheet" href="<?= cs8_esc(cs8_url('assets/css/layout.css')) ?>">
  <link rel="stylesheet" href="<?= cs8_esc(cs8_url('assets/css/components.css')) ?>">
</head>
<body>
  <main style="max-width:440px;margin:64px auto;padding:0 16px">
    <div class="card">
      <div class="eyebrow">PRIVATER ARBEITSBEREICH · V8</div>
      <h1 style="margin-bottom:4px">Career Studio<span style="color:var(--accent)">.</span></h1>
      <p class="muted" style="margin-bottom:18px">Melde dich an, um auf dein Profil, deine Arbeitsproben und Stellenakten zuzugreifen.</p>
      <?php if (!cs8_is_https() && !cs8_is_local_loopback()): ?>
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
          <a href="<?= cs8_esc(cs8_url('setup.php?mode=reset')) ?>" class="tiny">Passwort vergessen?</a>
          <button type="submit" class="primary" id="loginSubmit">Anmelden →</button>
        </div>
      </form>
    </div>
  </main>
  <script type="application/json" id="login-boot"><?= json_encode($loginBoot, JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) ?></script>
  <script src="<?= cs8_esc(cs8_url('assets/js/login.js')) ?>"></script>
</body>
</html><?php
    exit;
}

$acc = Auth::readAccount();
$recKey = Auth::ensureRecoveryKey();
$cfg = Config::getRuntimeConfig() ?? [];
$catalog = cs8_load_catalog();
$boot = [
    'version' => CS8_VERSION,
    'schemaVersion' => CS8_SCHEMA_VERSION,
    'installId' => hash('sha256', Config::getDataDir() . '|' . cs8_url('')),
    'baseUrl' => cs8_url(''),
    'apiUrl' => cs8_url('api/index.php'),
    'csrfToken' => $_SESSION['csrf'],
    'username' => $acc['username'] ?? '',
    'recoveryKey' => $recKey['recoveryKey'],
    'recoveryKeyVersion' => $recKey['recoveryKeyVersion'],
    'storageMode' => $cfg['storageMode'] ?? 'outside-webroot',
    'limits' => Compat::getLimits(),
    'https' => cs8_is_https()
];
?><!doctype html>
<html lang="de" data-theme="system">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Career Studio V8 · Discover. Create. Evolve.</title>
  <link rel="stylesheet" href="<?= cs8_esc(cs8_url('assets/css/tokens.css')) ?>">
  <link rel="stylesheet" href="<?= cs8_esc(cs8_url('assets/css/layout.css')) ?>">
  <link rel="stylesheet" href="<?= cs8_esc(cs8_url('assets/css/components.css')) ?>">
  <link rel="stylesheet" href="<?= cs8_esc(cs8_url('assets/css/views.css')) ?>">
  <link rel="stylesheet" href="<?= cs8_esc(cs8_url('assets/css/print.css')) ?>">
</head>
<body>
  <div class="shell">
    <aside class="sidebar">
      <div class="brand">
        <div class="brand-title">Career Studio<span class="brand-dot">.</span></div>
        <div class="brand-sub">Web Edition V8 · Privat</div>
      </div>
      <nav class="nav-list" id="v8-nav" aria-label="Hauptnavigation"></nav>
      <div class="sidebar-level" id="v8-sidebar-level" hidden></div>
    </aside>

    <main class="main">
      <header class="topbar">
        <div class="topbar-left">
          <span class="status-pill" id="v8-save-status" role="status">Verbinde mit Server…</span>
        </div>
        <div class="topbar-right">
          <button type="button" class="sm" id="v8-cmd-btn" title="Schnellsuche (⌘K)">Suchen ⌘K</button>
          <button type="button" class="sm" id="v8-theme-btn" aria-label="Farbschema wechseln">Design: System</button>
          <button type="button" class="sm" id="v8-import-btn">Backup öffnen</button>
          <button type="button" class="sm primary" id="v8-backup-btn">Sichern & Konto</button>
          <button type="button" class="sm" id="v8-logout-btn" title="Sicher abmelden">Abmelden</button>
          <input type="file" id="v8-global-file" accept=".career,.enc,.json,.zip,application/json" hidden>
        </div>
      </header>
      <div class="wrap" id="v8-app"></div>
    </main>
  </div>

  <dialog id="studio-dialog" class="v8-dialog"></dialog>
  <dialog id="palette-dialog" class="v8-palette"></dialog>
  <div id="toast-stack" class="toast-stack" aria-live="polite"></div>

  <script type="application/json" id="v8-boot"><?= json_encode($boot, JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) ?></script>
  <script type="application/json" id="v8-catalog"><?= json_encode($catalog, JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) ?: '{}' ?></script>
  <script type="module" src="<?= cs8_esc(cs8_url('assets/js/app.js')) ?>"></script>
</body>
</html>
