<?php
declare(strict_types=1);

if (!defined('LD2_APP')) {
    http_response_code(403);
    exit('Forbidden');
}

const LD2_VERSION = '2.0.3';
const LD2_SCHEMA_VERSION = 2;

if (!defined('LD2_ROOT')) {
    define('LD2_ROOT', dirname(__DIR__));
}

@ini_set('display_errors', '0');
@ini_set('html_errors', '0');

function ld2_test_crash_if(string $point): void
{
    if (
        (PHP_SAPI === 'cli-server' || PHP_SAPI === 'cli')
        && getenv('LD2_ALLOW_LOCAL_HTTP') === '1'
        && getenv('LD2_TEST_CRASH_POINT') === $point
    ) {
        // STDERR is a CLI constant, not available in the built-in HTTP server.
        // A thrown Error here would run the normal catch/rollback instead of
        // leaving the pending journal for restart recovery.
        error_log("LD2_CRASH_INJECTED:{$point}");
        if (PHP_SAPI === 'cli-server') {
            http_response_code(503);
        }
        exit(99);
    }
}

function ld2_safe_temp_dir(): string
{
    $candidates = [];
    $upTmp = ini_get('upload_tmp_dir');
    if (is_string($upTmp) && $upTmp !== '') {
        $candidates[] = $upTmp;
    }
    $sysTmp = @sys_get_temp_dir();
    if (is_string($sysTmp) && $sysTmp !== '') {
        $candidates[] = $sysTmp;
    }
    $candidates[] = LD2_ROOT . '/app';
    foreach ($candidates as $dir) {
        if (@is_dir($dir) && @is_writable($dir)) {
            return rtrim($dir, '/\\');
        }
    }
    return LD2_ROOT;
}

function ld2_is_https(): bool
{
    if (!empty($_SERVER['HTTPS']) && strtolower((string)$_SERVER['HTTPS']) !== 'off') {
        return true;
    }
    if (!empty($_SERVER['REQUEST_SCHEME']) && strtolower((string)$_SERVER['REQUEST_SCHEME']) === 'https') {
        return true;
    }
    return (int)($_SERVER['SERVER_PORT'] ?? 80) === 443;
}

function ld2_is_local_loopback(): bool
{
    return PHP_SAPI === 'cli-server' && getenv('LD2_ALLOW_LOCAL_HTTP') === '1'
        && in_array((string)($_SERVER['REMOTE_ADDR'] ?? ''), ['127.0.0.1', '::1'], true);
}

function ld2_require_secure_transport(): void
{
    if (!ld2_is_https() && !ld2_is_local_loopback()) {
        ld2_send_security_headers(false);
        http_response_code(403);
        header('Content-Type: text/plain; charset=utf-8');
        exit('HTTPS erforderlich. Bitte die verschlüsselte Listing-Desk-Adresse aufrufen.');
    }
}

function ld2_send_security_headers(bool $isHtml = true, string $framePolicy = 'DENY'): void
{
    if (headers_sent()) {
        return;
    }
    header('X-Content-Type-Options: nosniff');
    header('X-Frame-Options: ' . $framePolicy);
    header('Referrer-Policy: no-referrer');
    header('Permissions-Policy: camera=(), microphone=(), geolocation=()');
    header('X-Robots-Tag: noindex, nofollow, noarchive');
    header('Cross-Origin-Opener-Policy: same-origin');
    header('Cross-Origin-Resource-Policy: same-origin');
    if (ld2_is_https()) {
        header('Strict-Transport-Security: max-age=31536000; includeSubDomains');
    }
    header('Cache-Control: no-store, no-cache, must-revalidate, private');
    header('Pragma: no-cache');
    if ($isHtml) {
        header(
            "Content-Security-Policy: default-src 'self'; " .
            "script-src 'self'; " .
            "style-src 'self' 'unsafe-inline'; " .
            "img-src 'self' data: blob:; " .
            "frame-src 'self' blob:; " .
            "object-src 'none'; " .
            "base-uri 'self'; " .
            "frame-ancestors 'none'; " .
            "form-action 'self'"
        );
    }
}

function ld2_base_path(): string
{
    $script = (string)($_SERVER['SCRIPT_NAME'] ?? '/index.php');
    $dir = str_replace('\\', '/', dirname($script));
    if (str_ends_with($dir, '/api')) {
        $dir = dirname($dir);
    }
    if ($dir === '/' || $dir === '.' || $dir === '') {
        return '';
    }
    return rtrim($dir, '/');
}

function ld2_url(string $relative = ''): string
{
    $base = ld2_base_path();
    $rel = ltrim($relative, '/');
    if ($rel === '') {
        return ($base === '' ? '' : $base) . '/';
    }
    return ($base === '' ? '' : $base) . '/' . $rel;
}

function ld2_start_session(): void
{
    if (session_status() === PHP_SESSION_ACTIVE) {
        return;
    }
    $isHttps = ld2_is_https();
    @ini_set('session.use_strict_mode', '1');
    @ini_set('session.use_only_cookies', '1');
    @ini_set('session.cookie_httponly', '1');
    @ini_set('session.gc_maxlifetime', '7200');

    if (class_exists('Config') && Config::isInstalled()) {
        if (!Compat::outsideDocumentRoot(Config::getDataDir()) || !is_dir(Config::getDataDir())) {
            http_response_code(503);
            exit('Privater Speicher nicht verfügbar oder nicht außerhalb des Webroots. Bitte Installations-/Update-Anleitung beachten.');
        }
        $sessDir = rtrim(Config::getDataDir(), '/\\') . '/sessions';
        if (!@is_dir($sessDir)) {
            @mkdir($sessDir, 0700, true);
        } else {
            @chmod($sessDir, 0700);
        }
        if (!@is_dir($sessDir) || !@is_writable($sessDir) || @session_save_path($sessDir) === false) {
            http_response_code(503);
            exit('Privater Sitzungs-Speicher nicht verfügbar.');
        }
    }

    session_name('LD2_SESSID');
    session_set_cookie_params([
        'lifetime' => 0,
        'path' => ld2_base_path() ?: '/',
        'domain' => '',
        'secure' => $isHttps,
        'httponly' => true,
        'samesite' => 'Lax'
    ]);
    if (!session_start()) {
        http_response_code(503);
        exit('Sitzung konnte nicht gestartet werden.');
    }
    if (empty($_SESSION['csrf']) || !is_string($_SESSION['csrf'])) {
        $_SESSION['csrf'] = bin2hex(random_bytes(32));
    }
}

function ld2_json(mixed $data, int $status = 200): never
{
    ld2_send_security_headers(false);
    http_response_code($status);
    header('Content-Type: application/json; charset=utf-8');
    echo json_encode($data, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    exit;
}

function ld2_esc(mixed $val): string
{
    return htmlspecialchars((string)($val ?? ''), ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

function ld2_read_json_body(int $maxBytes = 25 * 1024 * 1024): array
{
    $raw = file_get_contents('php://input', false, null, 0, $maxBytes + 1);
    if ($raw === false || strlen($raw) > $maxBytes) {
        ld2_json(['error' => 'Anfragekörper fehlt oder überschreitet das Limit.'], 413);
    }
    if ($raw === '') {
        return [];
    }
    $decoded = json_decode($raw, true);
    if (!is_array($decoded)) {
        ld2_json(['error' => 'Ungültiges JSON-Format.'], 400);
    }
    return $decoded;
}

require_once __DIR__ . '/Config.php';
require_once __DIR__ . '/Compat.php';
require_once __DIR__ . '/Security.php';
require_once __DIR__ . '/Auth.php';
require_once __DIR__ . '/Schema.php';
require_once __DIR__ . '/PromptBuilder.php';
require_once __DIR__ . '/Storage.php';
require_once __DIR__ . '/Archive.php';
