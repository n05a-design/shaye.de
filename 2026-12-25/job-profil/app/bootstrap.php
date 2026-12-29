<?php
declare(strict_types=1);

if (!defined('CS8_APP')) {
    http_response_code(403);
    exit('Forbidden');
}

const CS8_VERSION = '8.0.5';
const CS8_SCHEMA_VERSION = 8;

if (!defined('CS8_ROOT')) {
    define('CS8_ROOT', dirname(__DIR__));
}

@ini_set('display_errors', '0');
@ini_set('html_errors', '0');

function cs8_safe_temp_dir(): string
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
    $candidates[] = CS8_ROOT . '/app';
    foreach ($candidates as $dir) {
        if (@is_dir($dir) && @is_writable($dir)) {
            return rtrim($dir, '/\\');
        }
    }
    return CS8_ROOT;
}

function cs8_is_https(): bool
{
    if (!empty($_SERVER['HTTPS']) && strtolower((string)$_SERVER['HTTPS']) !== 'off') {
        return true;
    }
    if (!empty($_SERVER['REQUEST_SCHEME']) && strtolower((string)$_SERVER['REQUEST_SCHEME']) === 'https') {
        return true;
    }
    return (int)($_SERVER['SERVER_PORT'] ?? 80) === 443;
}

function cs8_is_local_loopback(): bool
{
    return PHP_SAPI === 'cli-server' && getenv('CS8_ALLOW_LOCAL_HTTP') === '1'
        && in_array((string)($_SERVER['REMOTE_ADDR'] ?? ''), ['127.0.0.1', '::1'], true);
}

function cs8_require_secure_transport(): void
{
    if (!cs8_is_https() && !cs8_is_local_loopback()) {
        cs8_send_security_headers(false);
        http_response_code(403);
        header('Content-Type: text/plain; charset=utf-8');
        exit('HTTPS erforderlich. Bitte die verschlüsselte Studio-Adresse aufrufen.');
    }
}

function cs8_send_security_headers(bool $isHtml = true, string $framePolicy = 'DENY'): void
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
    if (cs8_is_https()) {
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
            "media-src 'self' blob:; " .
            "frame-src 'self' blob:; " .
            "object-src 'none'; " .
            "base-uri 'self'; " .
            "frame-ancestors 'none'; " .
            "form-action 'self'"
        );
    }
}

function cs8_start_session(): void
{
    if (session_status() === PHP_SESSION_ACTIVE) {
        return;
    }
    $isHttps = cs8_is_https();
    @ini_set('session.use_strict_mode', '1');
    @ini_set('session.use_only_cookies', '1');
    @ini_set('session.cookie_httponly', '1');
    @ini_set('session.gc_maxlifetime', '7200');

    // Isolate sessions out of shared hosting global /tmp when configured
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

    session_name('CS8_SESSID');
    session_set_cookie_params([
        'lifetime' => 0,
        'path' => cs8_base_path() ?: '/',
        'domain' => '',
        'secure' => $isHttps,
        'httponly' => true,
        'samesite' => 'Lax'
    ]);
    if (!session_start()) { http_response_code(503); exit('Sitzung konnte nicht gestartet werden.'); }
    if (empty($_SESSION['csrf']) || !is_string($_SESSION['csrf'])) {
        $_SESSION['csrf'] = bin2hex(random_bytes(32));
    }
}

function cs8_base_path(): string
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

function cs8_url(string $relative = ''): string
{
    $base = cs8_base_path();
    $rel = ltrim($relative, '/');
    if ($rel === '') {
        return ($base === '' ? '' : $base) . '/';
    }
    return ($base === '' ? '' : $base) . '/' . $rel;
}

function cs8_json(mixed $data, int $status = 200): never
{
    cs8_send_security_headers(false);
    http_response_code($status);
    header('Content-Type: application/json; charset=utf-8');
    echo json_encode($data, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    exit;
}

function cs8_esc(mixed $val): string
{
    return htmlspecialchars((string)($val ?? ''), ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

function cs8_read_json_body(int $maxBytes = 25 * 1024 * 1024): array
{
    $raw = file_get_contents('php://input', false, null, 0, $maxBytes + 1);
    if ($raw === false || strlen($raw) > $maxBytes) {
        cs8_json(['error' => 'Anfragekörper fehlt oder überschreitet das Limit.'], 413);
    }
    if ($raw === '') {
        return [];
    }
    $decoded = json_decode($raw, true);
    if (!is_array($decoded)) {
        cs8_json(['error' => 'Ungültiges JSON-Format.'], 400);
    }
    return $decoded;
}

function cs8_load_catalog(): array
{
    static $cache = null;
    if ($cache !== null) {
        return $cache;
    }
    $path = __DIR__ . '/catalog.json';
    $raw = file_get_contents($path);
    $cache = is_string($raw) ? (json_decode($raw, true) ?: []) : [];
    return $cache;
}

require_once __DIR__ . '/Config.php';
require_once __DIR__ . '/Compat.php';
require_once __DIR__ . '/Security.php';
require_once __DIR__ . '/Auth.php';
require_once __DIR__ . '/Migration.php';
require_once __DIR__ . '/Storage.php';
require_once __DIR__ . '/Checkpoints.php';
require_once __DIR__ . '/PartialArchive.php';
require_once __DIR__ . '/SelectiveRestore.php';
require_once __DIR__ . '/Archive.php';
