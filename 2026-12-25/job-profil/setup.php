<?php
declare(strict_types=1);

define('CS8_APP', true);
define('CS8_ROOT', __DIR__);

require_once CS8_ROOT . '/app/bootstrap.php';

cs8_require_secure_transport();
cs8_start_session();
cs8_send_security_headers(true);

$mode = (string)($_GET['mode'] ?? '');
$installed = Config::isInstalled();

// Handle documented FTP-token password reset when explicitly requested via ?mode=reset
if ($installed && $mode === 'reset') {
    if ($_SERVER['REQUEST_METHOD'] === 'POST' && ($_POST['action'] ?? '') === 'do_reset') {
        try {
            Security::verifyCsrf();
            Auth::resetPasswordWithToken((string)($_POST['resetToken'] ?? ''), (string)($_POST['newPassword'] ?? ''));
            cs8_json(['ok' => true, 'redirect' => cs8_url('index.php')]);
        } catch (Throwable $e) {
            cs8_json(['error' => $e->getMessage()], 400);
        }
    }
    $hasResetTokenFile = is_file(Config::getDataDir() . '/reset-password.token');
    ?><!doctype html>
<html lang="de" data-theme="system">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Passwort zurücksetzen · Career Studio V8</title>
  <link rel="stylesheet" href="<?= cs8_esc(cs8_url('assets/css/tokens.css')) ?>">
  <link rel="stylesheet" href="<?= cs8_esc(cs8_url('assets/css/components.css')) ?>">
  <link rel="stylesheet" href="<?= cs8_esc(cs8_url('assets/css/layout.css')) ?>">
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
        <a href="<?= cs8_esc(cs8_url('index.php')) ?>"><button type="button">Zurück zum Login</button></a>
      <?php else: ?>
        <form id="resetForm">
          <input type="hidden" id="resetCsrf" value="<?= cs8_esc($_SESSION['csrf']) ?>">
          <label class="field">Reset-Token (aus reset-password.token)
            <input type="text" id="resetToken" required autocomplete="off">
          </label>
          <label class="field" style="margin-top:10px">Neues Passwort (mind. 12 Zeichen)
            <input type="password" id="resetNewPw" required minlength="12" autocomplete="new-password">
          </label>
          <p id="resetMsg" class="tiny" style="color:var(--danger);margin-top:8px"></p>
          <div class="actions-row" style="margin-top:14px">
            <button type="submit" class="primary">Passwort neu setzen</button>
            <a href="<?= cs8_esc(cs8_url('index.php')) ?>"><button type="button">Abbrechen</button></a>
          </div>
        </form>
        <script src="<?= cs8_esc(cs8_url('assets/js/reset.js')) ?>"></script>
      <?php endif; ?>
    </div>
  </main>
</body>
</html><?php
    exit;
}

// Permanently lock installer once installed!
if ($installed) {
    http_response_code(403);
    ?><!doctype html>
<html lang="de" data-theme="system">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Installer gesperrt · Career Studio V8</title>
  <link rel="stylesheet" href="<?= cs8_esc(cs8_url('assets/css/tokens.css')) ?>">
  <link rel="stylesheet" href="<?= cs8_esc(cs8_url('assets/css/components.css')) ?>">
</head>
<body>
  <main style="max-width:520px;margin:64px auto;padding:0 16px">
    <div class="card">
      <div class="eyebrow">SETUP GESPERRT</div>
      <h1>Bereits eingerichtet.</h1>
      <p class="muted">Career Studio V8 wurde bereits installiert. Der Ersteinrichtungs-Assistent ist dauerhaft gesperrt, um bestehende Daten und Zugänge zu schützen.</p>
      <a href="<?= cs8_esc(cs8_url('index.php')) ?>"><button type="button" class="primary">Zur Anmeldung →</button></a>
    </div>
  </main>
</body>
</html><?php
    exit;
}

// --- Active First-Run Setup Wizard ---
$action = (string)($_GET['action'] ?? '');

if ($action === 'verify_code' && $_SERVER['REQUEST_METHOD'] === 'POST') {
    Security::verifyCsrf();
    $body = cs8_read_json_body(32 * 1024);
    $code = trim((string)($body['installCode'] ?? ''));

    $tokenFile = Config::installTokenPath();
    if (!is_file($tokenFile)) {
        cs8_json(['error' => 'Installationscode-Datei fehlt auf dem Server (app/install-token.php).'], 500);
    }
    $tokenCfg = require $tokenFile;
    $hash = (string)($tokenCfg['hash'] ?? '');

    $rlFile = cs8_safe_temp_dir() . '/cs8_setup_rl_' . hash('sha256', CS8_ROOT) . '.json';
    $actor = Security::actorFingerprint();
    $rl = Security::checkRateLimit($rlFile, 'setup:' . $actor, 5);
    if (!$rl['allowed']) {
        cs8_json(['error' => "Zu viele ungültige Installationscodes. Bitte {$rl['retryAfter']} Sekunden warten."], 429);
    }

    if ($code === '' || $hash === '' || !password_verify($code, $hash)) {
        Security::recordRateFailure($rlFile, 'setup:' . $actor, 5);
        cs8_json(['error' => 'Installationscode ungültig. Prüfe INSTALLATIONS-CODE.txt.'], 403);
    }

    Security::clearRateLimit($rlFile, 'setup:' . $actor);
    $_SESSION['setup_code_verified'] = true;
    cs8_json(['ok' => true]);
}

if ($action === 'prepare_probe') {
    cs8_json(['error' => 'Webroot-Speicher wird nicht mehr unterstützt. Bitte privaten Speicher wählen.'], 400);
}

if ($action === 'complete' && $_SERVER['REQUEST_METHOD'] === 'POST') {
    Security::verifyCsrf();
    if (empty($_SESSION['setup_code_verified'])) {
        cs8_json(['error' => 'Installationscode wurde nicht verifiziert.'], 403);
    }

    // Lock against concurrent first-run setups
    $lockFile = cs8_safe_temp_dir() . '/cs8_install_' . hash('sha256', CS8_ROOT) . '.lock';
    $lockFp = fopen($lockFile, 'c+');
    if ($lockFp === false || !flock($lockFp, LOCK_EX)) {
        cs8_json(['error' => 'Parallele Installation blockiert.'], 409);
    }

    try {
        if (is_file(Config::configPath())) {
            cs8_json(['error' => 'Anwendung wurde bereits installiert.'], 409);
        }

        $compat = Compat::run();
        if (!$compat['criticalPassed']) {
            cs8_json(['error' => 'Kritische Server-Voraussetzungen nicht erfüllt.'], 400);
        }

        $body = cs8_read_json_body(64 * 1024);
        $username = (string)($body['username'] ?? '');
        $password = (string)($body['password'] ?? '');
        $dataDir = rtrim((string)($body['dataDir'] ?? ''), '/\\');
        $storageMode = (string)($body['storageMode'] ?? 'outside-webroot');
        $probeVerified = !empty($body['inWebrootProbeBlocked']);

        if ($dataDir === '' || str_contains($dataDir, '..') || str_contains($dataDir, "\0")) {
            cs8_json(['error' => 'Ungültiges Speicherverzeichnis angegeben.'], 400);
        }
        if ($storageMode !== 'outside-webroot' || !Compat::outsideDocumentRoot($dataDir)) {
            cs8_json(['error' => 'Nur private Speicherpfade außerhalb des DocumentRoot sind erlaubt.'], 400);
        }
        // Never take over an existing workspace or another nonempty directory.
        if (is_dir($dataDir) && count(array_diff(scandir($dataDir) ?: [], ['.', '..'])) > 0) {
            cs8_json(['error' => 'Speicherordner ist nicht leer. Bitte einen neuen privaten Ordner verwenden.'], 400);
        }
        $probeDir = Compat::probeWritableDir($dataDir);
        if (!$probeDir['ok']) cs8_json(['error' => 'Privater Speicher nicht beschreibbar.'], 400);

        Storage::ensureDirectories($dataDir);
        Storage::initializeFreshState($dataDir);
        $acc = Auth::createInitialAccount($dataDir, $username, $password);
        Config::writeLocalConfig([
            'installed' => true,
            'version' => CS8_VERSION,
            'schemaVersion' => CS8_SCHEMA_VERSION,
            'dataDir' => $dataDir,
            'storageMode' => $storageMode,
            'installedAt' => gmdate('c')
        ]);

        // Invalidate & overwrite one-time install token (keep CS8_APP guard)
        $tokenPath = Config::installTokenPath();
        file_put_contents($tokenPath, "<?php\ndeclare(strict_types=1);\nif (!defined('CS8_APP')) { http_response_code(403); exit('Forbidden'); }\n// Consumed during installation\nreturn ['hash' => ''];\n");

        // Auto-sign in cleanly inside the new isolated <dataDir>/sessions store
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

        cs8_json(['ok' => true, 'redirect' => cs8_url('index.php')]);
    } catch (Throwable $e) {
        cs8_json(['error' => $e->getMessage()], 400);
    } finally {
        flock($lockFp, LOCK_UN);
        fclose($lockFp);
    }
}

$compat = Compat::run();
$setupBoot = [
    'csrfToken' => $_SESSION['csrf'],
    'setupUrl' => cs8_url('setup.php'),
    'compat' => $compat
];
?><!doctype html>
<html lang="de" data-theme="system">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Ersteinrichtung · Career Studio V8</title>
  <link rel="stylesheet" href="<?= cs8_esc(cs8_url('assets/css/tokens.css')) ?>">
  <link rel="stylesheet" href="<?= cs8_esc(cs8_url('assets/css/layout.css')) ?>">
  <link rel="stylesheet" href="<?= cs8_esc(cs8_url('assets/css/components.css')) ?>">
</head>
<body>
  <main style="max-width:760px;margin:32px auto;padding:0 16px">
    <div class="hero-card">
      <div class="eyebrow">CAREER STUDIO V8 · ERSTEINRICHTUNG</div>
      <h1>Willkommen auf deiner Web-Edition.</h1>
      <p>Dieser einmalige Assistent prüft dein Hosting, richtet einen geschützten Speicherort ein und erstellt dein privates Konto.</p>
    </div>
    <div id="setup-app"></div>
  </main>
  <script type="application/json" id="setup-boot"><?= json_encode($setupBoot, JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) ?></script>
  <script src="<?= cs8_esc(cs8_url('assets/js/setup.js')) ?>"></script>
</body>
</html>
