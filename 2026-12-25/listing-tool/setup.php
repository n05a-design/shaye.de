<?php
declare(strict_types=1);

define('LD2_APP', true);
define('LD2_ROOT', __DIR__);

require_once LD2_ROOT . '/app/bootstrap.php';

ld2_require_secure_transport();
ld2_start_session();
ld2_send_security_headers(true);

$mode = (string)($_GET['mode'] ?? '');
$installed = Config::isInstalled();

if ($installed && $mode === 'reset') {
    if ($_SERVER['REQUEST_METHOD'] === 'POST' && ($_POST['action'] ?? '') === 'do_reset') {
        try {
            Security::verifyCsrf();
            Auth::resetPasswordWithToken((string)($_POST['resetToken'] ?? ''), (string)($_POST['newPassword'] ?? ''));
            ld2_json(['ok' => true, 'redirect' => ld2_url('index.php')]);
        } catch (Throwable $e) {
            ld2_json(['error' => $e->getMessage()], 400);
        }
    }
    $hasResetTokenFile = is_file(Config::getDataDir() . '/reset-password.token');
    ?><!doctype html>
<html lang="de" data-theme="system">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%232152cc'/%3E%3Ctext x='16' y='21.5' text-anchor='middle' font-family='system-ui,sans-serif' font-weight='800' font-size='14' fill='white'%3ELD%3C/text%3E%3C/svg%3E">
  <title>Passwort zurücksetzen · Listing Desk V2</title>
  <link rel="stylesheet" href="<?= ld2_esc(ld2_url('assets/css/tokens.css')) ?>">
  <link rel="stylesheet" href="<?= ld2_esc(ld2_url('assets/css/layout.css')) ?>">
  <link rel="stylesheet" href="<?= ld2_esc(ld2_url('assets/css/components.css')) ?>">
</head>
<body>
  <main style="max-width:520px;margin:48px auto;padding:0 16px">
    <div class="card">
      <div class="eyebrow">DOKUMENTIERTES RESET-VERFAHREN</div>
      <h1>Passwort zurücksetzen</h1>
      <?php if (!$hasResetTokenFile): ?>
        <div class="notice warn">
          Kein <code>reset-password.token</code> im geschützten Datenverzeichnis gefunden. Bitte folge der Anleitung in <code>SICHERHEITSKONZEPT.md</code> und lade die Token-Datei per FTP hoch.
        </div>
        <a href="<?= ld2_esc(ld2_url('index.php')) ?>"><button type="button">Zurück zum Login</button></a>
      <?php else: ?>
        <form id="resetForm">
          <input type="hidden" id="resetCsrf" value="<?= ld2_esc($_SESSION['csrf']) ?>">
          <label class="field">Reset-Token (aus reset-password.token)
            <input type="text" id="resetToken" required autocomplete="off">
          </label>
          <label class="field" style="margin-top:10px">Neues Passwort (mind. 12 Zeichen)
            <input type="password" id="resetNewPw" required minlength="12" autocomplete="new-password">
          </label>
          <p id="resetMsg" class="tiny" style="color:var(--danger);margin-top:8px"></p>
          <div class="actions-row" style="margin-top:14px">
            <button type="submit" class="primary">Passwort neu setzen</button>
            <a href="<?= ld2_esc(ld2_url('index.php')) ?>"><button type="button">Abbrechen</button></a>
          </div>
        </form>
        <script src="<?= ld2_esc(ld2_url('assets/js/reset.js')) ?>"></script>
      <?php endif; ?>
    </div>
  </main>
</body>
</html><?php
    exit;
}

if ($installed) {
    http_response_code(403);
    ?><!doctype html>
<html lang="de" data-theme="system">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%232152cc'/%3E%3Ctext x='16' y='21.5' text-anchor='middle' font-family='system-ui,sans-serif' font-weight='800' font-size='14' fill='white'%3ELD%3C/text%3E%3C/svg%3E">
  <title>Installer gesperrt · Listing Desk V2</title>
  <link rel="stylesheet" href="<?= ld2_esc(ld2_url('assets/css/tokens.css')) ?>">
  <link rel="stylesheet" href="<?= ld2_esc(ld2_url('assets/css/components.css')) ?>">
</head>
<body>
  <main style="max-width:520px;margin:64px auto;padding:0 16px">
    <div class="card">
      <div class="eyebrow">SETUP GESPERRT</div>
      <h1>Bereits eingerichtet.</h1>
      <p class="muted">Listing Desk V2 wurde bereits installiert. Der Ersteinrichtungs-Assistent ist dauerhaft gesperrt, um deine Artikeldaten und Zugänge zu schützen.</p>
      <a href="<?= ld2_esc(ld2_url('index.php')) ?>"><button type="button" class="primary">Zur Anmeldung →</button></a>
    </div>
  </main>
</body>
</html><?php
    exit;
}

$action = (string)($_GET['action'] ?? '');

if ($action === 'verify_code' && $_SERVER['REQUEST_METHOD'] === 'POST') {
    Security::verifyCsrf();
    $body = ld2_read_json_body(32 * 1024);
    $code = trim((string)($body['installCode'] ?? ''));

    $tokenFile = Config::installTokenPath();
    if (!is_file($tokenFile)) {
        ld2_json(['error' => 'Installationscode-Datei fehlt auf dem Server (app/install-token.php).'], 500);
    }
    $tokenCfg = require $tokenFile;
    $hash = (string)($tokenCfg['hash'] ?? '');

    $rlFile = ld2_safe_temp_dir() . '/ld2_setup_rl_' . hash('sha256', LD2_ROOT) . '.json';
    $actor = Security::actorFingerprint();
    $rl = Security::checkRateLimit($rlFile, 'setup:' . $actor, 5);
    if (!$rl['allowed']) {
        ld2_json(['error' => "Zu viele ungültige Installationscodes. Bitte {$rl['retryAfter']} Sekunden warten."], 429);
    }

    if ($code === '' || $hash === '' || !password_verify($code, $hash)) {
        Security::recordRateFailure($rlFile, 'setup:' . $actor, 5);
        ld2_json(['error' => 'Installationscode ungültig. Prüfe INSTALLATIONS-CODE.txt.'], 403);
    }

    Security::clearRateLimit($rlFile, 'setup:' . $actor);
    $_SESSION['setup_code_verified'] = true;
    ld2_json(['ok' => true]);
}

if ($action === 'complete' && $_SERVER['REQUEST_METHOD'] === 'POST') {
    Security::verifyCsrf();
    if (empty($_SESSION['setup_code_verified'])) {
        ld2_json(['error' => 'Installationscode wurde nicht verifiziert.'], 403);
    }

    $lockFile = ld2_safe_temp_dir() . '/ld2_install_' . hash('sha256', LD2_ROOT) . '.lock';
    $lockFp = fopen($lockFile, 'c+');
    if ($lockFp === false || !flock($lockFp, LOCK_EX | LOCK_NB)) {
        if ($lockFp) {
            fclose($lockFp);
        }
        ld2_json(['error' => 'Parallele Installation erkannt und blockiert.'], 409);
    }

    $createdDataDir = null;
    try {
        if (is_file(Config::configPath())) {
            ld2_json(['error' => 'Anwendung wurde bereits installiert.'], 409);
        }

        $compat = Compat::run();
        if (!$compat['criticalPassed']) {
            ld2_json(['error' => 'Kritische Server-Voraussetzungen nicht erfüllt.'], 400);
        }

        $body = ld2_read_json_body(64 * 1024);
        $username = (string)($body['username'] ?? '');
        $password = (string)($body['password'] ?? '');
        $dataDir = rtrim((string)($body['dataDir'] ?? ''), '/\\');

        if ($dataDir === '' || str_contains($dataDir, '..') || str_contains($dataDir, "\0")) {
            ld2_json(['error' => 'Ungültiges Speicherverzeichnis angegeben.'], 400);
        }
        if (!Compat::outsideDocumentRoot($dataDir)) {
            ld2_json(['error' => 'Nur private Speicherpfade außerhalb des DocumentRoot / Webspace-Webroots (ohne Symlinks) sind erlaubt.'], 400);
        }
        $existedBefore = is_dir($dataDir);
        if ($existedBefore && count(array_diff(scandir($dataDir) ?: [], ['.', '..'])) > 0) {
            ld2_json(['error' => 'Speicherordner ist nicht leer. Bitte einen neuen privaten Ordner verwenden.'], 400);
        }
        $probeDir = Compat::probeWritableDir($dataDir);
        if (!$probeDir['ok']) {
            ld2_json(['error' => 'Privater Speicher nicht beschreibbar: ' . $probeDir['reason']], 400);
        }

        $createdDataDir = $dataDir;
        Storage::ensureDirectories($dataDir);
        Storage::initializeFreshState($dataDir);
        $acc = Auth::createInitialAccount($dataDir, $username, $password);

        ld2_test_crash_if('setup_before_config');

        Config::writeLocalConfig([
            'installed' => true,
            'version' => LD2_VERSION,
            'schemaVersion' => LD2_SCHEMA_VERSION,
            'dataDir' => $dataDir,
            'storageMode' => 'outside-webroot',
            'installedAt' => gmdate('c')
        ]);
        $createdDataDir = null; // Setup committed; never roll back from here!

        $tokenPath = Config::installTokenPath();
        file_put_contents($tokenPath, "<?php\ndeclare(strict_types=1);\nif (!defined('LD2_APP')) { http_response_code(403); exit('Forbidden'); }\nreturn ['hash' => ''];\n");

        $sessDir = $dataDir . '/sessions';
        if (!@is_dir($sessDir)) {
            @mkdir($sessDir, 0700, true);
        }
        $_SESSION = [];
        session_write_close();
        if (@is_dir($sessDir) && @is_writable($sessDir)) {
            @session_save_path($sessDir);
        }
        session_id(bin2hex(random_bytes(16)));
        session_start();
        $_SESSION['auth_user'] = $acc['username'];
        $_SESSION['auth_gen'] = (int)$acc['sessionGeneration'];
        $_SESSION['auth_started_ts'] = time();
        $_SESSION['auth_last_ts'] = time();
        $_SESSION['csrf'] = bin2hex(random_bytes(32));

        ld2_json(['ok' => true, 'redirect' => ld2_url('index.php')]);
    } catch (Throwable $e) {
        // Rollback incomplete setup data directory so retry starts cleanly
        if ($createdDataDir !== null && !is_file(Config::configPath())) {
            Archive::removeDirectory($createdDataDir);
        }
        ld2_json(['error' => $e->getMessage()], 400);
    } finally {
        flock($lockFp, LOCK_UN);
        fclose($lockFp);
    }
}

$compat = Compat::run();
$setupBoot = [
    'csrfToken' => $_SESSION['csrf'],
    'setupUrl' => ld2_url('setup.php'),
    'compat' => $compat
];
?><!doctype html>
<html lang="de" data-theme="system">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%232152cc'/%3E%3Ctext x='16' y='21.5' text-anchor='middle' font-family='system-ui,sans-serif' font-weight='800' font-size='14' fill='white'%3ELD%3C/text%3E%3C/svg%3E">
  <title>Ersteinrichtung · Listing Desk V2</title>
  <link rel="stylesheet" href="<?= ld2_esc(ld2_url('assets/css/tokens.css')) ?>">
  <link rel="stylesheet" href="<?= ld2_esc(ld2_url('assets/css/layout.css')) ?>">
  <link rel="stylesheet" href="<?= ld2_esc(ld2_url('assets/css/components.css')) ?>">
</head>
<body>
  <main style="max-width:760px;margin:32px auto;padding:0 16px">
    <div class="hero-card">
      <div class="eyebrow">LISTING DESK V2 · ERSTEINRICHTUNG</div>
      <h1>Willkommen auf deiner eBay-Artikelplattform.</h1>
      <p>Dieser einmalige Assistent prüft dein Hosting, richtet einen geschützten Speicherort ein und erstellt dein privates Konto.</p>
    </div>
    <div id="setup-app"></div>
  </main>
  <script type="application/json" id="setup-boot"><?= json_encode($setupBoot, JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) ?></script>
  <script src="<?= ld2_esc(ld2_url('assets/js/setup.js')) ?>"></script>
</body>
</html>
